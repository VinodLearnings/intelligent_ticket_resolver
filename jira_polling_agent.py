"""
TicketSense Jira Polling Agent
==============================
Standalone background service that polls Atlassian Jira Cloud for tickets
assigned to the configured account, runs the Multi-Agent resolution pipeline,
and posts AI-generated solutions as comments on the Jira issues.

Usage:
    python jira_polling_agent.py                   # run continuously (60s interval)
    python jira_polling_agent.py --interval 30     # custom poll interval (seconds)
    python jira_polling_agent.py --once            # single poll and exit
    python jira_polling_agent.py --dry-run         # poll but do NOT post comments

Flow per poll cycle:
    GET /rest/api/3/search?jql=assignee=currentUser()&resolution=Unresolved
        → For each new unresolved issue:
            1. Extract summary + description text
            2. Run IntelligentSupportOrchestrator.process_ticket()
            3. POST AI solution as comment  →  /rest/api/3/issue/{key}/comment
            4. Transition issue to 'In Progress' (if transition available)
            5. Record processed key in data/processed_jira_issues.json
"""

import os
import sys
import json
import base64
import time
import argparse
import requests
import logging
from datetime import datetime
from typing import Dict, Any, List, Set, Optional

# ---------------------------------------------------------------------------
# Path setup — works from any working directory
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from intelligent_support.orchestrator import IntelligentSupportOrchestrator

# ---------------------------------------------------------------------------
# Logging Configuration
# ---------------------------------------------------------------------------
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(message)s"
logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(BASE_DIR, "data", "jira_polling.log"), encoding="utf-8")
    ]
)
log = logging.getLogger("TicketSensePoller")

# ---------------------------------------------------------------------------
# File Paths
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

JIRA_CONFIG_PATH       = os.path.join(DATA_DIR, "jira_config.json")
ADMIN_CONFIG_PATH      = os.path.join(DATA_DIR, "admin_config.json")
PROCESSED_ISSUES_PATH  = os.path.join(DATA_DIR, "processed_jira_issues.json")
POLLING_STATUS_PATH    = os.path.join(DATA_DIR, "polling_status.json")

# ---------------------------------------------------------------------------
# Config Helpers
# ---------------------------------------------------------------------------

def load_jira_config() -> Dict[str, Any]:
    """Load Jira Cloud credentials from data/jira_config.json."""
    if os.path.exists(JIRA_CONFIG_PATH):
        try:
            with open(JIRA_CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            log.error(f"Failed to load jira_config.json: {e}")
    return {
        "base_url": "https://grajeshvarma987.atlassian.net",
        "email": "",
        "api_token": "",
        "project_key": "KAN"
    }


def load_admin_config() -> Dict[str, Any]:
    """Load LLM/HF configuration."""
    if os.path.exists(ADMIN_CONFIG_PATH):
        try:
            with open(ADMIN_CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "model_name": "meta-llama/Llama-3.1-8B-Instruct",
        "token": os.environ.get("HF_TOKEN", "") or os.environ.get("HUGGINGFACEHUB_API_TOKEN", "")
    }


def load_processed_issues() -> Set[str]:
    """Load set of already-processed Jira issue keys."""
    if os.path.exists(PROCESSED_ISSUES_PATH):
        try:
            with open(PROCESSED_ISSUES_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                return set(data.get("processed_keys", []))
        except Exception:
            pass
    return set()


def save_processed_issues(processed: Set[str]):
    """Persist the set of processed Jira issue keys."""
    with open(PROCESSED_ISSUES_PATH, "w", encoding="utf-8") as f:
        json.dump({"processed_keys": sorted(list(processed))}, f, indent=2)


def save_polling_status(status: Dict[str, Any]):
    """Write polling agent status for the Streamlit UI to read."""
    with open(POLLING_STATUS_PATH, "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2)


# ---------------------------------------------------------------------------
# Jira REST API Helpers
# ---------------------------------------------------------------------------

def _jira_headers(email: str, api_token: str) -> Dict[str, str]:
    auth_str = f"{email}:{api_token}"
    b64 = base64.b64encode(auth_str.encode("utf-8")).decode("utf-8")
    return {
        "Authorization": f"Basic {b64}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


def _adf_text(text: str) -> Dict:
    """Wrap plain text in Atlassian Document Format (ADF)."""
    return {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [{"type": "text", "text": text}]
            }
        ]
    }


def fetch_assigned_unresolved_issues(cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Call Jira REST API to get all unresolved issues assigned to the current user
    (the account whose email+token are in cfg).

    Returns a list of Jira issue dicts, each with:
        key, summary, description_text, status_name
    """
    base_url = cfg.get("base_url", "").rstrip("/")
    email    = cfg.get("email", "").strip()
    token    = cfg.get("api_token", "").strip()

    if not (base_url and email and token):
        log.warning("Jira credentials incomplete — skipping poll cycle.")
        return []

    # JQL: assigned to current account, resolution is unresolved, ordered by newest first
    jql = 'assignee=currentUser() AND resolution=Unresolved ORDER BY created DESC'
    params = {
        "jql": jql,
        "fields": "summary,description,status,assignee,comment",
        "maxResults": 50
    }

    try:
        headers = _jira_headers(email, token)
        resp = requests.get(
            f"{base_url}/rest/api/3/search",
            headers=headers,
            params=params,
            timeout=10
        )
        if resp.status_code != 200:
            log.error(f"Jira search API returned {resp.status_code}: {resp.text[:300]}")
            return []

        data = resp.json()
        issues = []
        for item in data.get("issues", []):
            key     = item.get("key", "")
            fields  = item.get("fields", {})
            summary = fields.get("summary", "(no summary)")
            status  = fields.get("status", {}).get("name", "Unknown")

            # Extract plain text from ADF description
            desc_raw = fields.get("description") or {}
            desc_text = _extract_adf_text(desc_raw) or summary

            issues.append({
                "key":          key,
                "summary":      summary,
                "description":  desc_text,
                "status_name":  status
            })
        return issues

    except requests.RequestException as e:
        log.error(f"Network error fetching Jira issues: {e}")
        return []


def _extract_adf_text(adf: Any) -> str:
    """Recursively extract plain text from an Atlassian Document Format object."""
    if not adf or not isinstance(adf, dict):
        return ""
    texts = []
    if adf.get("type") == "text":
        texts.append(adf.get("text", ""))
    for child in adf.get("content", []):
        texts.append(_extract_adf_text(child))
    return " ".join(t for t in texts if t).strip()


def post_comment_to_jira(cfg: Dict[str, Any], issue_key: str, comment_text: str) -> bool:
    """POST an AI-generated comment to the given Jira issue. Returns True on success."""
    base_url = cfg.get("base_url", "").rstrip("/")
    email    = cfg.get("email", "").strip()
    token    = cfg.get("api_token", "").strip()

    if not (base_url and email and token):
        return False

    payload = {"body": _adf_text(comment_text)}
    try:
        headers = _jira_headers(email, token)
        resp = requests.post(
            f"{base_url}/rest/api/3/issue/{issue_key}/comment",
            headers=headers,
            json=payload,
            timeout=8
        )
        if resp.status_code in [200, 201]:
            log.info(f"  ✅ Comment posted to {issue_key}")
            return True
        else:
            log.error(f"  ❌ Comment POST failed for {issue_key}: {resp.status_code} {resp.text[:200]}")
            return False
    except requests.RequestException as e:
        log.error(f"  ❌ Network error posting comment to {issue_key}: {e}")
        return False


def transition_issue_in_progress(cfg: Dict[str, Any], issue_key: str) -> bool:
    """
    Try to find and trigger the 'In Progress' transition on the given issue.
    Returns True if transition was successful.
    """
    base_url = cfg.get("base_url", "").rstrip("/")
    email    = cfg.get("email", "").strip()
    token    = cfg.get("api_token", "").strip()

    if not (base_url and email and token):
        return False

    headers = _jira_headers(email, token)

    # Step 1: Get available transitions
    try:
        tr_resp = requests.get(
            f"{base_url}/rest/api/3/issue/{issue_key}/transitions",
            headers=headers,
            timeout=6
        )
        if tr_resp.status_code != 200:
            return False
        transitions = tr_resp.json().get("transitions", [])
    except requests.RequestException:
        return False

    # Step 2: Look for 'In Progress' or 'Done' transition
    target_names = ["in progress", "done", "resolve", "resolved"]
    target_id = None
    for tr in transitions:
        if tr.get("name", "").lower() in target_names:
            target_id = tr.get("id")
            log.info(f"  🔄 Found transition '{tr['name']}' (id={target_id}) for {issue_key}")
            break

    if not target_id:
        log.info(f"  ℹ️  No 'In Progress'/'Done' transition found for {issue_key} — skipping status change.")
        return False

    # Step 3: Trigger the transition
    try:
        post_resp = requests.post(
            f"{base_url}/rest/api/3/issue/{issue_key}/transitions",
            headers=headers,
            json={"transition": {"id": target_id}},
            timeout=6
        )
        return post_resp.status_code in [200, 204]
    except requests.RequestException:
        return False


# ---------------------------------------------------------------------------
# Core Polling Loop
# ---------------------------------------------------------------------------

class JiraPollingAgent:
    """
    Polls Jira for unresolved assigned tickets, resolves them with the
    Multi-Agent engine, and posts AI comments back to Jira.
    """

    def __init__(self, dry_run: bool = False):
        self.dry_run   = dry_run
        self.processed = load_processed_issues()
        self.resolved_count = 0
        self.error_count    = 0
        self.last_poll_time: Optional[str] = None
        self.resolved_log: List[Dict] = []

        # Load admin config to initialise the orchestrator with the HF token/model
        adm_cfg = load_admin_config()
        log.info("🧠 Initialising IntelligentSupportOrchestrator…")
        self.orchestrator = IntelligentSupportOrchestrator(
            hf_token=adm_cfg.get("token"),
            model_name=adm_cfg.get("model_name", "meta-llama/Llama-3.1-8B-Instruct")
        )
        log.info("✅ Orchestrator ready.")

    def _update_status(self, is_running: bool = True, current_action: str = "idle"):
        """Write current status to polling_status.json for Streamlit UI."""
        status = {
            "is_running":     is_running,
            "last_poll":      self.last_poll_time,
            "resolved_count": self.resolved_count,
            "error_count":    self.error_count,
            "current_action": current_action,
            "dry_run":        self.dry_run,
            "resolved_log":   self.resolved_log[-20:]  # keep last 20 entries
        }
        save_polling_status(status)

    def poll_once(self) -> int:
        """
        Run one poll cycle.
        Returns the number of issues processed in this cycle.
        """
        cfg = load_jira_config()
        self.last_poll_time = datetime.utcnow().isoformat() + "Z"
        self._update_status(current_action="fetching_issues")

        log.info(f"🔍 Polling Jira: {cfg.get('base_url')} (project={cfg.get('project_key', 'KAN')})")
        issues = fetch_assigned_unresolved_issues(cfg)

        new_issues = [i for i in issues if i["key"] not in self.processed]
        log.info(f"   Found {len(issues)} total assigned/unresolved | {len(new_issues)} new this cycle")

        if not new_issues:
            self._update_status(current_action="idle")
            return 0

        processed_this_cycle = 0

        for issue in new_issues:
            key     = issue["key"]
            summary = issue["summary"]
            desc    = issue["description"]

            log.info(f"\n{'='*60}")
            log.info(f"🎫 Processing: {key} — {summary}")
            log.info(f"   Description: {desc[:200]}…" if len(desc) > 200 else f"   Description: {desc}")
            self._update_status(current_action=f"resolving_{key}")

            # --- Run multi-agent resolution ---
            try:
                agent_result = self.orchestrator.process_ticket(
                    ticket_text=desc,
                    ticket_id=key
                )
                solution = agent_result["resolution"]["customer_response"]
                dept     = agent_result["routing"]["primary_department"]
                priority = agent_result["classification"]["priority"]
                category = agent_result["classification"]["category"]
                esc_lvl  = agent_result["escalation"]["escalation_level"]

                log.info(f"   Category: {category} | Priority: {priority} | Dept: {dept} | Escalation: L{esc_lvl}")
                log.info(f"   Solution preview: {solution[:300]}…" if len(solution) > 300 else f"   Solution: {solution}")

            except Exception as e:
                log.error(f"   ❌ Orchestrator failed for {key}: {e}")
                self.error_count += 1
                self.processed.add(key)  # mark as attempted to avoid infinite retry
                save_processed_issues(self.processed)
                continue

            # --- Build comment text ---
            comment = (
                f"🤖 TicketSense Multi-Agent Auto-Resolution\n"
                f"{'─' * 50}\n"
                f"Issue: {key} — {summary}\n"
                f"Category: {category} | Priority: {priority}\n"
                f"Assigned Department: {dept}\n"
                f"Escalation Level: {esc_lvl}/3\n"
                f"{'─' * 50}\n\n"
                f"{solution}\n\n"
                f"{'─' * 50}\n"
                f"Processed by TicketSense AI on {self.last_poll_time}\n"
                f"[Automated comment — do not reply]"
            )

            # --- Post comment to Jira (unless dry run) ---
            if self.dry_run:
                log.info(f"   [DRY RUN] Would post comment to {key}:")
                log.info(f"   {comment[:400]}")
                comment_ok = True
            else:
                comment_ok = post_comment_to_jira(cfg, key, comment)

            # --- Optionally transition to In Progress ---
            if comment_ok and not self.dry_run:
                transition_issue_in_progress(cfg, key)

            # --- Record as processed ---
            if comment_ok or self.dry_run:
                self.processed.add(key)
                save_processed_issues(self.processed)
                self.resolved_count += 1
                processed_this_cycle += 1

                log_entry = {
                    "key":        key,
                    "summary":    summary,
                    "category":   category,
                    "priority":   priority,
                    "dept":       dept,
                    "resolved_at": self.last_poll_time,
                    "dry_run":    self.dry_run,
                    "solution_preview": solution[:200]
                }
                self.resolved_log.append(log_entry)

        self._update_status(current_action="idle")
        log.info(f"✅ Poll cycle done — {processed_this_cycle} issue(s) resolved this cycle\n")
        return processed_this_cycle

    def run_forever(self, interval_seconds: int = 60):
        """Main loop — polls repeatedly at the given interval."""
        log.info(f"🚀 TicketSense Jira Polling Agent started.")
        log.info(f"   Poll interval : {interval_seconds}s")
        log.info(f"   Dry run mode  : {self.dry_run}")
        log.info(f"   Already processed: {len(self.processed)} issue(s)")
        log.info("   Press Ctrl+C to stop.\n")

        self._update_status(is_running=True, current_action="starting")

        try:
            while True:
                try:
                    self.poll_once()
                except Exception as e:
                    log.error(f"Unexpected error in poll cycle: {e}")
                    self.error_count += 1

                self._update_status(current_action="waiting")
                log.info(f"⏳ Next poll in {interval_seconds}s…")
                time.sleep(interval_seconds)

        except KeyboardInterrupt:
            log.info("\n⛔ Polling agent stopped by user.")
        finally:
            self._update_status(is_running=False, current_action="stopped")


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="TicketSense Jira Auto-Resolver — polls Jira and resolves assigned tickets with AI"
    )
    parser.add_argument(
        "--interval", type=int, default=60,
        help="Poll interval in seconds (default: 60)"
    )
    parser.add_argument(
        "--once", action="store_true",
        help="Run a single poll cycle then exit"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Fetch and resolve tickets but do NOT post comments to Jira"
    )
    args = parser.parse_args()

    agent = JiraPollingAgent(dry_run=args.dry_run)

    if args.once:
        agent.poll_once()
    else:
        agent.run_forever(interval_seconds=args.interval)


if __name__ == "__main__":
    main()
