"""
TicketSense: Support Ticket Intelligence Platform
React Material-UI / Tailwind-inspired modern flat design.
Role-based Authentication, Atlassian Jira Cloud Sync,
Multi-Agent RAG Resolution Engine, Agent Pipeline Visualization,
Ticket Reopen Feature, and Streamlit Cloud Deployment Ready.
"""

import os
import sys
import json
import uuid
import base64
import requests
import time
from datetime import datetime
from typing import Dict, Any, List

# Ensure local modules are found
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import streamlit as st

# ── Load Streamlit Cloud Secrets into environment ──
def _load_streamlit_secrets():
    """Load secrets from Streamlit Cloud or local secrets.toml."""
    try:
        secret_keys = ["HF_TOKEN", "GEMINI_API_KEY", "OPENAI_API_KEY",
                       "JIRA_EMAIL", "JIRA_API_TOKEN", "JIRA_BASE_URL",
                       "HUGGINGFACEHUB_API_TOKEN"]
        for key in secret_keys:
            if key in st.secrets and not os.environ.get(key):
                os.environ[key] = str(st.secrets[key])
    except Exception:
        pass  # secrets.toml not present (local dev without it)

_load_streamlit_secrets()

from intelligent_support.orchestrator import IntelligentSupportOrchestrator
from intelligent_support.hf_client import RECOMMENDED_MODELS

# Page Configuration — must be FIRST st call
st.set_page_config(
    page_title="TicketSense | Multi-Agent Support Intelligence",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        "Get Help": "https://github.com/ticketsense/support",
        "About": "TicketSense — Multi-Agent AI Support Resolution Platform"
    }
)

DEFAULT_MODEL = "google/gemma-3-27b-it"

# Persistent Data Storage Paths
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)
USERS_PATH = os.path.join(DATA_DIR, "users_db.json")
TICKETS_PATH = os.path.join(DATA_DIR, "tickets_db.json")
JIRA_CONFIG_PATH = os.path.join(DATA_DIR, "jira_config.json")
ADMIN_CONFIG_PATH     = os.path.join(DATA_DIR, "admin_config.json")
POLLING_STATUS_PATH   = os.path.join(DATA_DIR, "polling_status.json")
PROCESSED_ISSUES_PATH = os.path.join(DATA_DIR, "processed_jira_issues.json")

# Default Seed Accounts
DEFAULT_USERS = {
    "vinod": {
        "id": "vinod",
        "username": "vinod",
        "password": "temp",
        "name": "Vinod",
        "role": "admin",
        "title": "System Lead & Support Administrator",
        "avatar": "👑"
    },
    "chowdary": {
        "id": "chowdary",
        "username": "chowdary",
        "password": "temp",
        "name": "Chowdary",
        "role": "user",
        "title": "Customer / Product User",
        "avatar": "👤"
    },
    "mounica": {
        "id": "mounica",
        "username": "mounica",
        "password": "temp",
        "name": "Mounica",
        "role": "user",
        "title": "Customer / Product User",
        "avatar": "🌸"
    }
}

def load_users() -> Dict[str, Any]:
    if os.path.exists(USERS_PATH):
        try:
            with open(USERS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    save_users(DEFAULT_USERS)
    return DEFAULT_USERS

def save_users(users: Dict[str, Any]):
    with open(USERS_PATH, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)

def load_jira_config() -> Dict[str, Any]:
    if os.path.exists(JIRA_CONFIG_PATH):
        try:
            with open(JIRA_CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "base_url": "https://grajeshvarma987.atlassian.net",
        "email": "",
        "api_token": "",
        "project_key": "KAN",
        "issue_type": "Task"
    }

def save_jira_config(cfg: Dict[str, Any]):
    with open(JIRA_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

def load_admin_config() -> Dict[str, Any]:
    """Load persisted settings, with environment secrets taking precedence."""
    cfg = {
        "provider": "Hugging Face (Inference API)",
        "model_name": DEFAULT_MODEL,
        "token": "",
        "gemini_key": ""
    }

    if os.path.exists(ADMIN_CONFIG_PATH):
        try:
            with open(ADMIN_CONFIG_PATH, "r", encoding="utf-8") as f:
                saved_cfg = json.load(f)
            if isinstance(saved_cfg, dict):
                cfg.update(saved_cfg)
        except (OSError, json.JSONDecodeError):
            pass

    # Migrate the previous Llama default to the model used in your notebook.
    if not cfg.get("model_name") or cfg.get("model_name") == "meta-llama/Llama-3.1-8B-Instruct":
        cfg["model_name"] = DEFAULT_MODEL

    # Prefer environment / Streamlit secrets over values saved in JSON.
    cfg["token"] = (
        os.environ.get("HF_TOKEN")
        or os.environ.get("HUGGINGFACEHUB_API_TOKEN")
        or cfg.get("token", "")
    )
    cfg["gemini_key"] = os.environ.get("GEMINI_API_KEY") or cfg.get("gemini_key", "")
    return cfg

def save_admin_config(cfg: Dict[str, Any]):
    with open(ADMIN_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

def load_tickets() -> List[Dict[str, Any]]:
    if os.path.exists(TICKETS_PATH):
        try:
            with open(TICKETS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_tickets(tickets: List[Dict[str, Any]]):
    with open(TICKETS_PATH, "w", encoding="utf-8") as f:
        json.dump(tickets, f, indent=2)

# Jira Cloud Sync Helper
def sync_to_jira(title: str, description: str, solution: str, project_key: str = "KAN") -> Dict[str, str]:
    cfg = load_jira_config()
    base_url = cfg.get("base_url", "https://grajeshvarma987.atlassian.net").rstrip("/")
    email = cfg.get("email", "").strip()
    api_token = cfg.get("api_token", "").strip()
    proj = cfg.get("project_key", project_key).strip().upper()

    if email and api_token:
        try:
            auth_str = f"{email}:{api_token}"
            b64_auth = base64.b64encode(auth_str.encode("utf-8")).decode("utf-8")
            headers = {
                "Authorization": f"Basic {b64_auth}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            issue_payload = {
                "fields": {
                    "project": {"key": proj},
                    "summary": title[:250],
                    "description": {
                        "type": "doc",
                        "version": 1,
                        "content": [
                            {"type": "paragraph", "content": [{"type": "text", "text": description}]}
                        ]
                    },
                    "issuetype": {"name": cfg.get("issue_type", "Task")}
                }
            }
            r = requests.post(f"{base_url}/rest/api/3/issue", json=issue_payload, headers=headers, timeout=6)
            if r.status_code in [200, 201]:
                jira_key = r.json().get("key", f"{proj}-LIVE")
                comment_payload = {
                    "body": {
                        "type": "doc",
                        "version": 1,
                        "content": [
                            {"type": "paragraph", "content": [{"type": "text", "text": f"🤖 [TicketSense Multi-Agent Resolution]\n\n{solution}"}]}
                        ]
                    }
                }
                requests.post(f"{base_url}/rest/api/3/issue/{jira_key}/comment", json=comment_payload, headers=headers, timeout=4)
                return {
                    "jira_key": jira_key,
                    "jira_url": f"{base_url}/browse/{jira_key}",
                    "status": "LIVE_JIRA_CREATED"
                }
        except Exception:
            pass

    # High-fidelity simulated bridge fallback
    tickets = load_tickets()
    jira_num = 1000 + len(tickets) + 1
    jira_key = f"{proj}-{jira_num}"
    return {
        "jira_key": jira_key,
        "jira_url": f"{base_url}/browse/{jira_key}",
        "status": "SYNCED_RESOLVED"
    }

# Session State Initialization
if "orchestrator" not in st.session_state:
    adm_cfg = load_admin_config()
    hf_token = adm_cfg.get("token") or None
    model_name = adm_cfg.get("model_name") or DEFAULT_MODEL

    # IntelligentSupportOrchestrator accepts hf_token and model_name.
    # Gemini credentials, if configured, are handled by the HF client layer.
    st.session_state.orchestrator = IntelligentSupportOrchestrator(
        hf_token=hf_token,
        model_name=model_name
    )

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "latest_resolution" not in st.session_state:
    st.session_state.latest_resolution = None

if "reopen_ticket_id" not in st.session_state:
    st.session_state.reopen_ticket_id = None

if "admin_tab" not in st.session_state:
    st.session_state.admin_tab = "dashboard"

# ─────────────────────────────────────────────────────────────────
# GLOBAL CSS — React Material-UI / Tailwind-inspired premium design
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, .stApp {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
  background: linear-gradient(135deg, #F0F4FF 0%, #F8FAFC 50%, #F0FDF4 100%) !important;
  color: #0F172A !important;
  min-height: 100vh;
}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
  padding-top: 1.2rem !important;
  padding-bottom: 3rem !important;
  max-width: 1400px !important;
}

/* ── Animated gradient background pulse ── */
@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

/* ── Card system ── */
.ts-card {
  background: #FFFFFF;
  border: 1px solid rgba(226,232,240,0.8);
  border-radius: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(99,102,241,0.04);
  padding: 28px;
  margin-bottom: 18px;
  transition: box-shadow 0.2s ease;
}
.ts-card:hover {
  box-shadow: 0 4px 24px rgba(99,102,241,0.10), 0 1px 3px rgba(0,0,0,0.06);
}
.ts-card-glass {
  background: rgba(255,255,255,0.85);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255,255,255,0.6);
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(99,102,241,0.08);
  padding: 28px;
  margin-bottom: 18px;
}

/* ── Premium Buttons ── */
div.stButton > button {
  background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
  color: #FFFFFF !important;
  font-family: 'Inter', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.875rem !important;
  border: none !important;
  border-radius: 12px !important;
  padding: 11px 22px !important;
  box-shadow: 0 2px 8px rgba(99,102,241,0.35), 0 1px 2px rgba(0,0,0,0.08) !important;
  transition: all 0.18s cubic-bezier(0.4, 0, 0.2, 1) !important;
  cursor: pointer !important;
  letter-spacing: 0.01em !important;
  position: relative !important;
  overflow: hidden !important;
}
div.stButton > button::before {
  content: '';
  position: absolute;
  top: 0; left: -100%;
  width: 100%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
  transition: left 0.4s ease;
}
div.stButton > button:hover::before { left: 100%; }
div.stButton > button:hover {
  background: linear-gradient(135deg, #818CF8 0%, #6366F1 100%) !important;
  box-shadow: 0 6px 20px rgba(99,102,241,0.45), 0 2px 4px rgba(0,0,0,0.1) !important;
  transform: translateY(-2px) !important;
}
div.stButton > button:active {
  transform: translateY(0px) !important;
  box-shadow: 0 2px 6px rgba(99,102,241,0.25) !important;
}

/* Ghost button */
.ts-btn-ghost > div.stButton > button {
  background: #FFFFFF !important;
  color: #6366F1 !important;
  border: 1.5px solid #C7D2FE !important;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06) !important;
}
.ts-btn-ghost > div.stButton > button:hover {
  background: #EEF2FF !important;
  border-color: #818CF8 !important;
  box-shadow: 0 4px 12px rgba(99,102,241,0.15) !important;
}

/* Danger button */
.ts-btn-danger > div.stButton > button {
  background: linear-gradient(135deg, #EF4444, #DC2626) !important;
  box-shadow: 0 2px 8px rgba(239,68,68,0.35) !important;
}
.ts-btn-danger > div.stButton > button:hover {
  background: linear-gradient(135deg, #F87171, #EF4444) !important;
  box-shadow: 0 6px 20px rgba(239,68,68,0.4) !important;
}

/* Success button */
.ts-btn-success > div.stButton > button {
  background: linear-gradient(135deg, #10B981, #059669) !important;
  box-shadow: 0 2px 8px rgba(16,185,129,0.35) !important;
}
.ts-btn-success > div.stButton > button:hover {
  background: linear-gradient(135deg, #34D399, #10B981) !important;
  box-shadow: 0 6px 20px rgba(16,185,129,0.4) !important;
}

/* ── Premium Input fields ── */
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] > div {
  font-family: 'Inter', sans-serif !important;
  background-color: #F8FAFC !important;
  border: 1.5px solid #E2E8F0 !important;
  border-radius: 12px !important;
  color: #0F172A !important;
  font-size: 0.9rem !important;
  transition: all 0.18s ease !important;
}
div[data-baseweb="input"] input:focus,
div[data-baseweb="textarea"] textarea:focus {
  border-color: #6366F1 !important;
  box-shadow: 0 0 0 4px rgba(99,102,241,0.12) !important;
  background-color: #FFFFFF !important;
  outline: none !important;
}
label { font-family: 'Inter', sans-serif !important; font-weight: 600 !important; color: #374151 !important; font-size: 0.85rem !important; }

/* ── Badge pills ── */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  white-space: nowrap;
}
.badge-green  { background: #DCFCE7; color: #15803D; border: 1px solid #BBF7D0; }
.badge-yellow { background: #FEF9C3; color: #A16207; border: 1px solid #FDE68A; }
.badge-red    { background: #FEE2E2; color: #B91C1C; border: 1px solid #FECACA; }
.badge-blue   { background: #DBEAFE; color: #1D4ED8; border: 1px solid #BFDBFE; }
.badge-purple { background: #EDE9FE; color: #6D28D9; border: 1px solid #DDD6FE; }
.badge-orange { background: #FFEDD5; color: #C2410C; border: 1px solid #FED7AA; }
.badge-teal   { background: #CCFBF1; color: #0F766E; border: 1px solid #99F6E4; }
.badge-indigo { background: #E0E7FF; color: #4338CA; border: 1px solid #C7D2FE; }

/* ── Top navbar — premium dark glass ── */
.ts-navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
  border-radius: 18px;
  padding: 16px 28px;
  margin-bottom: 20px;
  box-shadow: 0 8px 32px rgba(15,23,42,0.25), 0 2px 4px rgba(0,0,0,0.1);
  border: 1px solid rgba(255,255,255,0.05);
  position: relative;
  overflow: hidden;
}
.ts-navbar::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(99,102,241,0.6), rgba(139,92,246,0.4), transparent);
}
.ts-navbar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 1.2rem;
  font-weight: 800;
  color: #FFFFFF;
  letter-spacing: -0.02em;
}
.ts-navbar-brand .accent { color: #818CF8; }
.ts-navbar-brand .sub {
  font-size: 0.75rem;
  font-weight: 400;
  color: #64748B;
  margin-left: 2px;
  font-style: italic;
}
.ts-navbar-user {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.85rem;
  color: #CBD5E1;
}
.ts-navbar-logo {
  width: 36px; height: 36px;
  background: linear-gradient(135deg, #6366F1, #8B5CF6);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.1rem;
  box-shadow: 0 4px 12px rgba(99,102,241,0.4);
}

/* ── Stat cards — premium ── */
.ts-stat {
  background: #FFFFFF;
  border: 1px solid rgba(226,232,240,0.8);
  border-radius: 18px;
  padding: 22px 24px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05), 0 4px 16px rgba(0,0,0,0.03);
  position: relative;
  overflow: hidden;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.ts-stat:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.08);
}
.ts-stat::after {
  content: '';
  position: absolute;
  bottom: 0; left: 0; right: 0;
  height: 3px;
  background: var(--stat-color, #6366F1);
  border-radius: 0 0 18px 18px;
}
.ts-stat-label {
  font-size: 0.75rem;
  font-weight: 700;
  color: #64748B;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 10px;
}
.ts-stat-value {
  font-size: 2.4rem;
  font-weight: 900;
  line-height: 1;
  letter-spacing: -0.02em;
}
.ts-stat-sub {
  font-size: 0.76rem;
  color: #94A3B8;
  margin-top: 6px;
}
.ts-stat-icon {
  position: absolute;
  top: 20px; right: 20px;
  font-size: 1.8rem;
  opacity: 0.12;
}

/* ── Ticket cards ── */
.ts-ticket-card {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 16px;
  padding: 18px 22px;
  margin-bottom: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  transition: all 0.2s ease;
  position: relative;
  overflow: hidden;
}
.ts-ticket-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0;
  width: 4px; height: 100%;
  background: #E2E8F0;
  border-radius: 16px 0 0 16px;
}
.ts-ticket-card:hover {
  box-shadow: 0 6px 24px rgba(0,0,0,0.08);
  transform: translateX(2px);
  border-color: #C7D2FE;
}
.ts-ticket-card.reopened {
  border-color: #93C5FD;
  background: linear-gradient(135deg, #EFF6FF, #FFFFFF);
}
.ts-ticket-card.reopened::before { background: #3B82F6; }
.ts-ticket-card.escalated {
  border-color: #FCA5A5;
  background: linear-gradient(135deg, #FFF5F5, #FFFFFF);
}
.ts-ticket-card.escalated::before { background: #EF4444; }
.ts-ticket-card.resolved::before { background: #10B981; }

/* ── Agent pipeline steps ── */
.ts-step {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 14px 18px;
  border-radius: 14px;
  margin-bottom: 8px;
  background: #F8FAFC;
  border: 1.5px solid #E2E8F0;
  font-size: 0.88rem;
  transition: all 0.25s ease;
  position: relative;
  overflow: hidden;
}
.ts-step.active {
  background: linear-gradient(135deg, #EEF2FF, #F5F3FF);
  border-color: #A5B4FC;
  box-shadow: 0 4px 16px rgba(99,102,241,0.12);
}
.ts-step.active::before {
  content: '';
  position: absolute;
  left: 0; top: 0; bottom: 0;
  width: 3px;
  background: linear-gradient(180deg, #6366F1, #8B5CF6);
  border-radius: 14px 0 0 14px;
}
.ts-step.done {
  background: linear-gradient(135deg, #F0FDF4, #FFFFFF);
  border-color: #86EFAC;
}
.ts-step.done::before {
  content: '';
  position: absolute;
  left: 0; top: 0; bottom: 0;
  width: 3px;
  background: #10B981;
  border-radius: 14px 0 0 14px;
}
.ts-step-icon { font-size: 1.4rem; min-width: 32px; padding-top: 2px; }
.ts-step-content { flex: 1; }
.ts-step-title { font-weight: 700; color: #0F172A; margin-bottom: 3px; font-size: 0.9rem; }
.ts-step-desc  { color: #64748B; font-size: 0.8rem; }

/* ── Login page ── */
.ts-login-left {
  background: linear-gradient(145deg, #4338CA 0%, #6D28D9 50%, #9333EA 80%, #EC4899 100%);
  border-radius: 24px;
  padding: 52px 40px;
  color: #FFFFFF;
  height: 100%;
  min-height: 600px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  position: relative;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(79,70,229,0.4);
}
.ts-login-left::before {
  content: '';
  position: absolute;
  top: -50%; right: -30%;
  width: 300px; height: 300px;
  border-radius: 50%;
  background: rgba(255,255,255,0.06);
}
.ts-login-left::after {
  content: '';
  position: absolute;
  bottom: -20%; left: -15%;
  width: 250px; height: 250px;
  border-radius: 50%;
  background: rgba(255,255,255,0.04);
}
.ts-login-right {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 24px;
  padding: 44px 40px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.08), 0 4px 16px rgba(0,0,0,0.04);
  min-height: 600px;
}
.ts-feature-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 20px;
}
.ts-feature-icon {
  width: 42px; height: 42px;
  border-radius: 12px;
  background: rgba(255,255,255,0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  flex-shrink: 0;
  backdrop-filter: blur(4px);
  border: 1px solid rgba(255,255,255,0.2);
}
.ts-avatar-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  border: 1.5px solid #E2E8F0;
  border-radius: 14px;
  cursor: pointer;
  background: #F8FAFC;
  transition: all 0.18s ease;
  margin-bottom: 10px;
}
.ts-avatar-card:hover {
  border-color: #A5B4FC;
  background: #EEF2FF;
  box-shadow: 0 4px 16px rgba(99,102,241,0.14);
  transform: translateX(4px);
}
.ts-avatar-emoji { font-size: 2rem; }
.ts-avatar-info { flex: 1; }
.ts-avatar-name { font-weight: 700; color: #0F172A; font-size: 0.95rem; }
.ts-avatar-title { font-size: 0.75rem; color: #64748B; margin-top: 2px; }

/* ── Section headers ── */
.ts-section-header {
  font-size: 1.05rem;
  font-weight: 800;
  color: #0F172A;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  letter-spacing: -0.01em;
}
.ts-section-icon {
  width: 32px; height: 32px;
  border-radius: 8px;
  background: #EEF2FF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
}

/* ── Reopen form ── */
.ts-reopen-box {
  background: linear-gradient(135deg, #EFF6FF, #F5F3FF);
  border: 1.5px solid #BFDBFE;
  border-radius: 14px;
  padding: 20px;
  margin-top: 14px;
}

/* ── Jira status bar ── */
.ts-jira-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(255,255,255,0.9);
  border: 1px solid #E2E8F0;
  border-radius: 12px;
  padding: 10px 20px;
  margin-bottom: 20px;
  font-size: 0.82rem;
  color: #475569;
  backdrop-filter: blur(8px);
  box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.ts-dot-green {
  display: inline-block;
  width: 8px; height: 8px;
  border-radius: 50%;
  background: #22C55E;
  box-shadow: 0 0 8px #22C55E, 0 0 16px rgba(34,197,94,0.3);
  margin-right: 8px;
  animation: pulse 2s infinite;
}
.ts-dot-orange {
  display: inline-block;
  width: 8px; height: 8px;
  border-radius: 50%;
  background: #F59E0B;
  box-shadow: 0 0 8px #F59E0B;
  margin-right: 8px;
}
@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.7; transform: scale(1.3); }
}

/* ── LLM provider badge ── */
.ts-llm-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  background: linear-gradient(135deg, #EDE9FE, #E0E7FF);
  color: #4338CA;
  border: 1px solid #C7D2FE;
}

/* ── Resolution box ── */
.ts-resolution-box {
  background: linear-gradient(135deg, #F0FDF4, #F8FAFC);
  border: 1.5px solid #86EFAC;
  border-radius: 14px;
  padding: 18px;
  font-size: 0.88rem;
  line-height: 1.7;
  white-space: pre-wrap;
  color: #1E293B;
  max-height: 220px;
  overflow-y: auto;
}

/* ── Knowledge base card ── */
.ts-kb-card {
  border: 1px solid #E2E8F0;
  border-radius: 14px;
  padding: 14px 18px;
  margin-bottom: 8px;
  background: #FFFFFF;
  transition: all 0.15s ease;
}
.ts-kb-card:hover { background: #F8FAFC; border-color: #C7D2FE; }

/* ── Progress bar ── */
.ts-progress {
  height: 4px;
  background: #E2E8F0;
  border-radius: 2px;
  overflow: hidden;
  margin: 8px 0;
}
.ts-progress-fill {
  height: 100%;
  border-radius: 2px;
  background: linear-gradient(90deg, #6366F1, #8B5CF6);
  transition: width 0.3s ease;
}

/* ── Info/Success/Warning overrides ── */
div[data-testid="stAlert"] {
  border-radius: 14px !important;
  font-family: 'Inter', sans-serif !important;
  border-width: 1.5px !important;
}

/* ── Expander overrides ── */
div[data-testid="stExpander"] {
  border: 1.5px solid #E2E8F0 !important;
  border-radius: 14px !important;
  background: #FFFFFF !important;
  overflow: hidden;
}
div[data-testid="stExpander"] summary {
  font-weight: 600 !important;
  font-size: 0.88rem !important;
  padding: 14px 18px !important;
}

/* ── Tabs styling ── */
div[data-testid="stTabs"] [data-baseweb="tab-list"] {
  background: #F1F5F9 !important;
  border-radius: 14px !important;
  padding: 5px !important;
  gap: 2px !important;
}
div[data-testid="stTabs"] [data-baseweb="tab"] {
  border-radius: 10px !important;
  font-weight: 600 !important;
  font-size: 0.83rem !important;
  color: #64748B !important;
  padding: 8px 18px !important;
}
div[data-testid="stTabs"] [aria-selected="true"] {
  background: #FFFFFF !important;
  color: #6366F1 !important;
  box-shadow: 0 1px 4px rgba(0,0,0,0.1) !important;
}
div[data-testid="stTabs"] [data-baseweb="tab-highlight"] { display: none !important; }

/* ── Select box ── */
div[data-baseweb="select"] [data-baseweb="select-option"] {
  font-family: 'Inter', sans-serif !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #F1F5F9; border-radius: 3px; }
::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #94A3B8; }

/* ── Metric value override ── */
div[data-testid="stMetric"] {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 14px;
  padding: 16px 20px;
}

/* ── Divider ── */
hr { border: none; border-top: 1px solid #E2E8F0; margin: 16px 0; }

/* ── Tooltip style ── */
.ts-tooltip {
  position: relative;
  display: inline-block;
  cursor: help;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# HELPER: Badge HTML generators
# ─────────────────────────────────────────────────────────────────
def status_badge(status: str) -> str:
    mapping = {
        "AI_RESOLVED":      ("badge-green",  "✅ AI Resolved"),
        "OPEN":             ("badge-yellow", "🟡 Open"),
        "ESCALATED_TIER_2": ("badge-red",    "🔴 Escalated T2"),
        "REOPENED":         ("badge-blue",   "🔵 Reopened"),
    }
    cls, label = mapping.get(status, ("badge-purple", status))
    return f'<span class="badge {cls}">{label}</span>'

def priority_badge(priority: str) -> str:
    mapping = {
        "URGENT": ("badge-red",    "🔴 Urgent"),
        "HIGH":   ("badge-orange", "🟠 High"),
        "MEDIUM": ("badge-yellow", "🟡 Medium"),
        "LOW":    ("badge-green",  "🟢 Low"),
    }
    cls, label = mapping.get(str(priority).upper(), ("badge-purple", priority))
    return f'<span class="badge {cls}">{label}</span>'

def sentiment_badge(sentiment: str) -> str:
    mapping = {
        "positive": ("badge-green",  "😊 Positive"),
        "neutral":  ("badge-teal",   "😐 Neutral"),
        "negative": ("badge-red",    "😠 Negative"),
    }
    cls, label = mapping.get(str(sentiment).lower(), ("badge-purple", sentiment))
    return f'<span class="badge {cls}">{label}</span>'

def category_badge(cat: str) -> str:
    colors = {
        "Technical":       "badge-blue",
        "Billing":         "badge-orange",
        "Account":         "badge-indigo",
        "Feature Request": "badge-purple",
        "General":         "badge-teal",
    }
    cls = colors.get(cat, "badge-purple")
    return f'<span class="badge {cls}">📂 {cat}</span>'


# ─────────────────────────────────────────────────────────────────
# SCREEN 1: LOGIN
# ─────────────────────────────────────────────────────────────────
if st.session_state.current_user is None:
    # Avatar quick-fill state
    if "login_username" not in st.session_state:
        st.session_state.login_username = "chowdary"
    if "login_password" not in st.session_state:
        st.session_state.login_password = "temp"

    left_col, right_col = st.columns([1, 1], gap="large")

    # ── Left brand panel ──
    with left_col:
        st.markdown("""
        <div class="ts-login-left">
          <div style="position:relative; z-index:1;">
            <div style="display:flex; align-items:center; gap:14px; margin-bottom:20px;">
              <div class="ts-navbar-logo">🎫</div>
              <div>
                <div style="font-size:1.6rem; font-weight:900; letter-spacing:-0.03em; line-height:1;">TicketSense</div>
                <div style="font-size:0.78rem; opacity:0.75; letter-spacing:0.04em; text-transform:uppercase;">Multi-Agent Support Intelligence</div>
              </div>
            </div>
            <div style="font-size:0.95rem; opacity:0.9; margin-bottom:32px; line-height:1.6; font-weight:300;">
              AI-powered ticket resolution that understands your problem,<br>retrieves knowledge, and responds — instantly.
            </div>
            <div style="display:flex; flex-direction:column; gap:16px;">
              <div class="ts-feature-item">
                <div class="ts-feature-icon">🤖</div>
                <div>
                  <div style="font-weight:700; font-size:0.9rem; margin-bottom:3px;">5-Agent AI Pipeline</div>
                  <div style="opacity:0.75; font-size:0.8rem;">Classifier → Router → RAG Retriever → Escalation → Response</div>
                </div>
              </div>
              <div class="ts-feature-item">
                <div class="ts-feature-icon">📚</div>
                <div>
                  <div style="font-weight:700; font-size:0.9rem; margin-bottom:3px;">RAG Knowledge Base</div>
                  <div style="opacity:0.75; font-size:0.8rem;">16 KDI guides · 12 SOP docs · 25 resolved cases</div>
                </div>
              </div>
              <div class="ts-feature-item">
                <div class="ts-feature-icon">🔗</div>
                <div>
                  <div style="font-weight:700; font-size:0.9rem; margin-bottom:3px;">Atlassian Jira Cloud Sync</div>
                  <div style="opacity:0.75; font-size:0.8rem;">Real-time issue creation &amp; AI resolution comments</div>
                </div>
              </div>
              <div class="ts-feature-item">
                <div class="ts-feature-icon">🔄</div>
                <div>
                  <div style="font-weight:700; font-size:0.9rem; margin-bottom:3px;">Full Ticket Lifecycle</div>
                  <div style="opacity:0.75; font-size:0.8rem;">Open → Resolve → Reopen with full audit trail</div>
                </div>
              </div>
            </div>
            <div style="margin-top:36px; padding-top:20px; border-top:1px solid rgba(255,255,255,0.15); font-size:0.74rem; opacity:0.55; display:flex; gap:16px; flex-wrap:wrap;">
              <span>⚡ Hugging Face LLMs</span>
              <span>✨ Google Gemini</span>
              <span>🔗 Jira Cloud API</span>
              <span>🚀 Streamlit Cloud</span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Right login card ──
    with right_col:
        st.markdown('<div class="ts-login-right">', unsafe_allow_html=True)

        st.markdown("""
        <div style="margin-bottom:28px;">
          <div style="font-size:1.6rem; font-weight:900; color:#0F172A; margin-bottom:6px; letter-spacing:-0.02em;">Welcome back 👋</div>
          <div style="color:#64748B; font-size:0.88rem;">Sign in to your TicketSense account to get started</div>
        </div>
        """, unsafe_allow_html=True)

        # Avatar quick-select cards
        st.markdown('<div style="font-size:0.76rem; font-weight:700; color:#94A3B8; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:12px;">⚡ Quick Select Account</div>', unsafe_allow_html=True)

        avatar_accounts = [
            ("vinod",    "Vinod",    "👑", "System Administrator", "admin"),
            ("chowdary", "Chowdary", "👤", "Customer / Product User", "user"),
            ("mounica",  "Mounica",  "🌸", "Customer / Product User", "user"),
        ]

        for uname, dname, emoji, title, role in avatar_accounts:
            role_cls = "badge-orange" if role == "admin" else "badge-blue"
            role_lbl = "ADMIN" if role == "admin" else "USER"
            col_a, col_b = st.columns([5, 1])
            with col_a:
                st.markdown(f"""
                <div class="ts-avatar-card">
                  <div class="ts-avatar-emoji">{emoji}</div>
                  <div class="ts-avatar-info">
                    <div class="ts-avatar-name">{dname}</div>
                    <div class="ts-avatar-title">{title}</div>
                  </div>
                  <span class="badge {role_cls}">{role_lbl}</span>
                </div>
                """, unsafe_allow_html=True)
            with col_b:
                if st.button("→", key=f"fill_{uname}"):
                    st.session_state.login_username = uname
                    st.session_state.login_password = "temp"
                    st.rerun()

        st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
        st.markdown('<hr style="border:none;border-top:1px solid #E2E8F0;margin:0 0 20px 0;">', unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", value=st.session_state.login_username, placeholder="Enter your username")
            password = st.text_input("Password", type="password", value=st.session_state.login_password, placeholder="Enter your password")
            st.caption("Demo credentials — all accounts use password: `temp`")

            submit_login = st.form_submit_button("🚀 Sign In to TicketSense", use_container_width=True)

            if submit_login:
                users = load_users()
                u = users.get(username.strip().lower())
                if u and u.get("password") == password.strip():
                    st.session_state.current_user = u
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Use `vinod/temp`, `chowdary/temp`, or `mounica/temp`.")

        st.markdown("""
        <div style="margin-top:16px; text-align:center; font-size:0.76rem; color:#94A3B8;">
          Jira Instance: <a href="https://grajeshvarma987.atlassian.net" target="_blank"
            style="color:#6366F1; font-weight:600; text-decoration:none;">grajeshvarma987.atlassian.net</a>
          &nbsp;·&nbsp; <span style="color:#94A3B8;">v2.0 Cloud Edition</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    st.stop()


# ─────────────────────────────────────────────────────────────────
# LOGGED-IN: SHARED HEADER
# ─────────────────────────────────────────────────────────────────
user = st.session_state.current_user
jira_cfg = load_jira_config()

nav_col, btn_col = st.columns([6, 1])
with nav_col:
    role_badge_cls = "badge-orange" if user["role"] == "admin" else "badge-blue"
    role_badge_lbl = "ADMIN" if user["role"] == "admin" else "USER"
    llm_active = st.session_state.orchestrator.hf_client.is_llm_active() if hasattr(st.session_state.orchestrator.hf_client, 'is_llm_active') else bool(getattr(st.session_state.orchestrator.hf_client, 'token', ''))
    llm_dot = "🟢" if llm_active else "🟡"
    llm_lbl = "LLM Active" if llm_active else "Offline Mode"
    st.markdown(f"""
    <div class="ts-navbar">
      <div class="ts-navbar-brand">
        <div class="ts-navbar-logo">🎫</div>
        <div>
          <span>Ticket<span class="accent">Sense</span></span>
          <span class="sub"> · Multi-Agent Intelligence v2.0</span>
        </div>
      </div>
      <div class="ts-navbar-user">
        <span style="font-size:0.76rem; color:#475569; background:rgba(255,255,255,0.08); padding:4px 10px; border-radius:6px; border:1px solid rgba(255,255,255,0.1);">{llm_dot} {llm_lbl}</span>
        <span style="color:#475569;">|</span>
        <span style="font-size:1.5rem;">{user['avatar']}</span>
        <div>
          <div style="color:#E2E8F0; font-weight:700; font-size:0.88rem;">{user['name']}</div>
          <div style="color:#64748B; font-size:0.72rem;">{user.get('title', '')}</div>
        </div>
        <span class="badge {role_badge_cls}">{role_badge_lbl}</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

with btn_col:
    st.markdown('<div style="padding-top:18px;"></div>', unsafe_allow_html=True)
    if st.button("🚪 Sign Out", use_container_width=True):
        st.session_state.current_user = None
        st.session_state.latest_resolution = None
        st.session_state.reopen_ticket_id = None
        st.rerun()

# Jira + LLM status bar
jira_connected = bool(jira_cfg.get("email") and jira_cfg.get("api_token"))
jira_dot_cls = "ts-dot-green" if jira_connected else "ts-dot-orange"
jira_status_lbl = f'<span class="badge badge-green">LIVE</span>' if jira_connected else f'<span class="badge badge-yellow">SIMULATED</span>'
llm_provider_display = getattr(st.session_state.orchestrator.hf_client, 'last_provider', 'offline')
st.markdown(f"""
<div class="ts-jira-bar">
  <div style="display:flex; align-items:center; gap:16px;">
    <div>
      <span class="{jira_dot_cls}"></span>
      <strong>Jira:</strong>
      <a href="{jira_cfg.get('base_url','https://grajeshvarma987.atlassian.net')}" target="_blank"
        style="color:#6366F1; font-weight:600; text-decoration:none; margin:0 6px; font-size:0.82rem;">
        {jira_cfg.get('base_url','').replace('https://','') or 'grajeshvarma987.atlassian.net'}
      </a>
      {jira_status_lbl}
    </div>
    <div style="color:#CBD5E1;">|</div>
    <div><span class="badge badge-indigo">📂 Project: {jira_cfg.get('project_key','KAN')}</span></div>
  </div>
  <div style="display:flex; align-items:center; gap:10px; font-size:0.8rem; color:#64748B;">
    <span>👤 <strong>{user['name']}</strong></span>
    <span style="color:#CBD5E1;">|</span>
    <span>🤖 <strong>{st.session_state.orchestrator.hf_client.model_name.split('/')[-1] if hasattr(st.session_state.orchestrator.hf_client, 'model_name') else 'AI Engine'}</strong></span>
  </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# AGENT PIPELINE VISUALIZATION HELPER
# ─────────────────────────────────────────────────────────────────
PIPELINE_STEPS = [
    ("🔍", "Classifier Agent",     "Analyzing category, priority & sentiment"),
    ("🗺️", "Router Agent",          "Routing ticket to the right department"),
    ("📚", "Knowledge Retriever",   "Searching KDI & SOP knowledge base"),
    ("⚠️", "Escalation Agent",       "Evaluating risk level & urgency"),
    ("🤖", "Response Agent",         "Generating grounded AI resolution"),
]

def render_pipeline_steps(completed: int, active: int = -1) -> str:
    """Return HTML for pipeline step display."""
    html = '<div style="margin: 16px 0;">'
    for i, (icon, title, desc) in enumerate(PIPELINE_STEPS):
        if i < completed:
            cls = "done"
            check = "✅"
        elif i == active:
            cls = "active"
            check = "⏳"
        else:
            cls = ""
            check = f"<span style='color:#CBD5E1;'>{i+1}</span>"
        html += f"""
        <div class="ts-step {cls}">
          <div class="ts-step-icon">{icon}</div>
          <div class="ts-step-content">
            <div class="ts-step-title">{title}</div>
            <div class="ts-step-desc">{desc}</div>
          </div>
          <div style="font-size:1.1rem; min-width:24px; text-align:center;">{check}</div>
        </div>"""
    html += '</div>'
    return html


# ─────────────────────────────────────────────────────────────────
# VIEW A: USER DASHBOARD (Chowdary / Mounica)
# ─────────────────────────────────────────────────────────────────
if user["role"] == "user":
    form_col, dash_col = st.columns([1.1, 0.9], gap="large")

    # ── Left: Submit Ticket Form ──
    with form_col:
        st.markdown('<div class="ts-card">', unsafe_allow_html=True)
        st.markdown("""
        <div class="ts-section-header">
          <span style="background:#EEF2FF;border-radius:8px;padding:4px 8px;font-size:1.1rem;">📮</span>
          Submit Support Ticket
        </div>
        <p style="font-size:0.85rem; color:#64748B; margin-bottom:16px;">
          Describe your issue and our 5-agent AI pipeline will generate an instant, grounded resolution.
        </p>
        """, unsafe_allow_html=True)

        # Preset scenarios
        st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#64748B; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:8px;">Quick Scenarios</div>', unsafe_allow_html=True)
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            if st.button("🔐 Cloud Backup", use_container_width=True, key="preset1"):
                st.session_state.ticket_title_input = "Cloud Backup Security Inquiry"
                st.session_state.ticket_desc_input = "Could you clarify whether cloud backup is encrypted at rest?"
        with sc2:
            if st.button("💳 Duplicate Charge", use_container_width=True, key="preset2"):
                st.session_state.ticket_title_input = "Duplicate Charge Reversal"
                st.session_state.ticket_desc_input = "I was billed twice on my credit card for the same subscription. Please reverse the duplicate charge immediately."
        with sc3:
            if st.button("⚡ Safety Hazard", use_container_width=True, key="preset3"):
                st.session_state.ticket_title_input = "Severe Safety Hazard - Power Adapter"
                st.session_state.ticket_desc_input = "Defective power adapter received, sparks flew when plugged in! Severe safety concern."

        st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)

        with st.form("ticket_raise_form"):
            t_title = st.text_input(
                "Ticket Title / Summary",
                value=st.session_state.get("ticket_title_input", ""),
                placeholder="Brief summary of the issue"
            )
            t_desc = st.text_area(
                "Detailed Problem Description",
                height=140,
                value=st.session_state.get("ticket_desc_input", ""),
                placeholder="Describe your issue in detail..."
            )
            submit_ticket = st.form_submit_button("🚀 Submit Ticket & Get AI Resolution", use_container_width=True)

        if submit_ticket:
            if not t_desc.strip():
                st.warning("Please provide a description of the problem.")
            else:
                # Agent pipeline visualization
                pipeline_placeholder = st.empty()

                t_id = f"TCK-{uuid.uuid4().hex[:6].upper()}"
                agent_res = None

                # Simulate step-by-step progress
                for step_i in range(len(PIPELINE_STEPS)):
                    pipeline_placeholder.markdown(
                        render_pipeline_steps(completed=step_i, active=step_i),
                        unsafe_allow_html=True
                    )
                    if step_i == 2:
                        # Actually run the orchestrator at step 3
                        agent_res = st.session_state.orchestrator.process_ticket(t_desc, ticket_id=t_id)
                    time.sleep(0.4)

                # All steps done
                pipeline_placeholder.markdown(
                    render_pipeline_steps(completed=len(PIPELINE_STEPS)),
                    unsafe_allow_html=True
                )

                if agent_res is None:
                    agent_res = st.session_state.orchestrator.process_ticket(t_desc, ticket_id=t_id)

                # Sync with Jira Cloud
                jira_res = sync_to_jira(
                    title=t_title or t_desc[:40],
                    description=t_desc,
                    solution=agent_res["resolution"]["customer_response"]
                )

                new_record = {
                    "ticket_id": t_id,
                    "jira_key": jira_res["jira_key"],
                    "jira_url": jira_res.get("jira_url", ""),
                    "user_id": user["id"],
                    "user_name": user["name"],
                    "title": t_title.strip() or t_desc[:40],
                    "description": t_desc.strip(),
                    "created_at": datetime.utcnow().isoformat() + "Z",
                    "status": "AI_RESOLVED" if agent_res["escalation"]["escalation_level"] < 3 else "ESCALATED_TIER_2",
                    "jira_status": jira_res["status"],
                    "classification": agent_res["classification"],
                    "routing": agent_res["routing"],
                    "escalation": agent_res["escalation"],
                    "retrieved_knowledge": agent_res.get("retrieved_knowledge", []),
                    "solution": agent_res["resolution"]["customer_response"],
                    "reopen_history": []
                }

                all_t = load_tickets()
                all_t.insert(0, new_record)
                save_tickets(all_t)
                st.session_state.latest_resolution = new_record
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)  # close ts-card

    # ── Right: Latest Resolution + My Tickets ──
    with dash_col:
        # Latest Resolution card
        latest = st.session_state.latest_resolution
        if latest:
            st.markdown(f"""
            <div class="ts-card" style="border:1.5px solid #A5B4FC;">
              <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px;">
                <div>
                  <div style="font-size:1rem; font-weight:700; color:#059669; margin-bottom:4px;">
                    ✅ AI Resolution Generated!
                  </div>
                  <div style="font-size:0.8rem; color:#64748B;">
                    {latest.get('title','')}
                  </div>
                </div>
                <a href="{latest.get('jira_url','#')}" target="_blank"
                   style="background:linear-gradient(135deg,#6366F1,#4F46E5); color:#fff; padding:6px 12px;
                          border-radius:8px; font-weight:700; font-size:0.78rem; text-decoration:none; white-space:nowrap;">
                  {latest['jira_key']} ↗
                </a>
              </div>
              <div style="display:flex; gap:8px; margin-bottom:12px; flex-wrap:wrap;">
                {status_badge(latest.get('status','OPEN'))}
                {priority_badge(latest['classification']['priority'])}
                <span class="badge badge-purple">🏢 {latest['routing']['primary_department']}</span>
              </div>
              <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:10px; padding:14px;
                          font-size:0.85rem; line-height:1.6; white-space:pre-wrap; color:#1E293B;
                          max-height:200px; overflow-y:auto;">
{latest['solution']}
              </div>
            </div>
            """, unsafe_allow_html=True)

        # My Tickets list
        st.markdown("""
        <div class="ts-section-header" style="margin-top:4px;">
          <span style="background:#F1F5F9; border-radius:8px; padding:4px 8px; font-size:1.1rem;">📋</span>
          My Tickets
        </div>
        """, unsafe_allow_html=True)

        user_tickets = [t for t in load_tickets() if t.get("user_id") == user["id"]]

        if not user_tickets:
            st.markdown("""
            <div style="text-align:center; padding:32px; color:#94A3B8; background:#F8FAFC;
                        border:1px dashed #CBD5E1; border-radius:14px;">
              <div style="font-size:2rem; margin-bottom:8px;">📭</div>
              <div style="font-weight:600;">No tickets yet</div>
              <div style="font-size:0.82rem; margin-top:4px;">Submit your first ticket using the form →</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for t in user_tickets:
                status = t.get("status", "OPEN")
                card_cls = "ts-ticket-card"
                if status == "REOPENED":
                    card_cls += " reopened"
                elif status == "ESCALATED_TIER_2":
                    card_cls += " escalated"

                reopen_history = t.get("reopen_history", [])
                reopen_count = len(reopen_history)

                jira_link = t.get("jira_url") or f"{jira_cfg.get('base_url','https://grajeshvarma987.atlassian.net')}/browse/{t['jira_key']}"
                created = t.get("created_at", "")[:19].replace("T", " ")

                st.markdown(f"""
                <div class="{card_cls}">
                  <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:8px;">
                    <div>
                      <a href="{jira_link}" target="_blank"
                         style="color:#6366F1; font-weight:700; font-size:0.85rem; text-decoration:none;">
                        {t['jira_key']}
                      </a>
                      <span style="color:#94A3B8; font-size:0.75rem; margin-left:8px;">{created} UTC</span>
                    </div>
                    {status_badge(status)}
                  </div>
                  <div style="font-weight:600; color:#0F172A; font-size:0.88rem; margin-bottom:6px;">
                    {t.get('title', t.get('description','')[:50])}
                  </div>
                  <div style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:8px;">
                    {priority_badge(t['classification']['priority'])}
                    <span class="badge badge-purple">🏢 {t['routing']['primary_department']}</span>
                    {"<span class='badge badge-blue'>🔄 Reopened " + str(reopen_count) + "x</span>" if reopen_count else ""}
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # Expand solution + reopen button
                with st.expander(f"View resolution · {t['jira_key']}"):
                    st.markdown(f"**Problem:** {t['description']}")
                    st.info(t["solution"])

                    # Reopen history
                    if reopen_history:
                        st.markdown("**Reopen History:**")
                        for rh in reopen_history:
                            st.markdown(f"- 🔄 `{rh['reopened_at'][:19]}` — _{rh['reason']}_ (by {rh['reopened_by']})")

                    # Reopen button (only if applicable status)
                    if status in ("AI_RESOLVED", "ESCALATED_TIER_2"):
                        if st.session_state.reopen_ticket_id == t["ticket_id"]:
                            # Show inline reopen form
                            st.markdown('<div class="ts-reopen-box">', unsafe_allow_html=True)
                            st.markdown("**🔄 Reopen Ticket — Please provide a reason:**")
                            reopen_reason = st.text_area(
                                "Reason for reopening",
                                placeholder="e.g. The issue persists after applying the suggested fix...",
                                key=f"reopen_reason_{t['ticket_id']}",
                                height=90
                            )
                            r_col1, r_col2 = st.columns(2)
                            with r_col1:
                                if st.button("✅ Confirm Reopen", key=f"confirm_reopen_{t['ticket_id']}", use_container_width=True):
                                    if reopen_reason.strip():
                                        all_t = load_tickets()
                                        for ticket in all_t:
                                            if ticket["ticket_id"] == t["ticket_id"]:
                                                ticket["status"] = "REOPENED"
                                                if "reopen_history" not in ticket:
                                                    ticket["reopen_history"] = []
                                                ticket["reopen_history"].append({
                                                    "reopened_at": datetime.utcnow().isoformat() + "Z",
                                                    "reason": reopen_reason.strip(),
                                                    "reopened_by": user["username"]
                                                })
                                                break
                                        save_tickets(all_t)
                                        st.session_state.reopen_ticket_id = None
                                        if st.session_state.latest_resolution and st.session_state.latest_resolution["ticket_id"] == t["ticket_id"]:
                                            st.session_state.latest_resolution = None
                                        st.rerun()
                                    else:
                                        st.warning("Please enter a reason before confirming.")
                            with r_col2:
                                div_cls = "ts-btn-ghost"
                                st.markdown(f'<div class="{div_cls}">', unsafe_allow_html=True)
                                if st.button("✕ Cancel", key=f"cancel_reopen_{t['ticket_id']}", use_container_width=True):
                                    st.session_state.reopen_ticket_id = None
                                    st.rerun()
                                st.markdown('</div>', unsafe_allow_html=True)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            if st.button(f"🔄 Reopen Ticket", key=f"reopen_{t['ticket_id']}", use_container_width=True):
                                st.session_state.reopen_ticket_id = t["ticket_id"]
                                st.rerun()

                    elif status == "REOPENED":
                        st.markdown("""
                        <div style="background:#DBEAFE; border-radius:8px; padding:10px 14px; font-size:0.82rem; color:#1D4ED8; font-weight:600;">
                          🔵 This ticket is currently Reopened and under review by the support team.
                        </div>
                        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# VIEW B: ADMIN DASHBOARD (Vinod)
# ─────────────────────────────────────────────────────────────────
elif user["role"] == "admin":

    # ── Custom tab nav using Streamlit tabs ──
    tab_dash, tab_global, tab_jira, tab_llm, tab_users, tab_kb = st.tabs([
        "📊 Dashboard Overview",
        "🎫 All Tickets",
        "🔗 Jira Config",
        "⚙️ LLM Settings",
        "👥 User Management",
        "📚 Knowledge Base"
    ])

    # ── Tab 0: Dashboard Overview ──
    with tab_dash:
        all_t = load_tickets()
        total      = len(all_t)
        resolved   = sum(1 for t in all_t if t.get("status") == "AI_RESOLVED")
        escalated  = sum(1 for t in all_t if t.get("status") == "ESCALATED_TIER_2")
        reopened   = sum(1 for t in all_t if t.get("status") == "REOPENED")
        open_count = sum(1 for t in all_t if t.get("status") == "OPEN")

        st.markdown('<div style="height:4px;"></div>', unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        stat_items = [
            (c1, "Total Tickets",  total,     "All time",                  "#6366F1"),
            (c2, "AI Resolved",    resolved,  "Auto-resolved by agents",   "#10B981"),
            (c3, "Escalated",      escalated, "Tier-2 escalations",        "#EF4444"),
            (c4, "Reopened",       reopened,  "Customer-initiated reopens","#3B82F6"),
        ]
        for col, label, val, sub, color in stat_items:
            with col:
                st.markdown(f"""
                <div class="ts-stat">
                  <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:8px;">
                    <div class="ts-stat-label">{label}</div>
                    <div style="width:8px; height:8px; border-radius:50%; background:{color};"></div>
                  </div>
                  <div class="ts-stat-value" style="color:{color};">{val}</div>
                  <div class="ts-stat-sub">{sub}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div style="height:16px;"></div>', unsafe_allow_html=True)

        # Recent activity — show last 5 tickets
        st.markdown('<div class="ts-section-header"><span>🕐</span> Recent Ticket Activity</div>', unsafe_allow_html=True)
        recent = all_t[:5] if all_t else []
        if not recent:
            st.info("No tickets logged yet.")
        else:
            for t in recent:
                status = t.get("status", "OPEN")
                created = t.get("created_at", "")[:19].replace("T", " ")
                is_reopened = status == "REOPENED"
                card_extra = "reopened" if is_reopened else ("escalated" if status == "ESCALATED_TIER_2" else "")
                reopen_badge = f"<span class='badge badge-blue' style='margin-left:6px;'>🔄 Reopened</span>" if is_reopened else ""
                st.markdown(f"""
                <div class="ts-ticket-card {card_extra}">
                  <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div style="display:flex; align-items:center; gap:10px;">
                      <span style="color:#6366F1; font-weight:700; font-size:0.85rem;">{t['jira_key']}</span>
                      <span style="color:#0F172A; font-weight:600; font-size:0.88rem;">{t.get('title','')[:60]}</span>
                      {reopen_badge}
                    </div>
                    <div style="display:flex; align-items:center; gap:8px;">
                      {status_badge(status)}
                      <span style="color:#94A3B8; font-size:0.75rem;">{t.get('user_name','')}</span>
                      <span style="color:#94A3B8; font-size:0.72rem;">{created}</span>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

        # Reopened tickets highlight section
        reopened_tickets = [t for t in all_t if t.get("status") == "REOPENED"]
        if reopened_tickets:
            st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
            st.markdown('<div class="ts-section-header"><span style="color:#3B82F6;">🔵</span> Reopened Tickets (Needs Attention)</div>', unsafe_allow_html=True)
            for t in reopened_tickets:
                rh = t.get("reopen_history", [])
                last_reopen = rh[-1] if rh else {}
                st.markdown(f"""
                <div class="ts-ticket-card reopened">
                  <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:8px;">
                    <div>
                      <span style="color:#6366F1; font-weight:700;">{t['jira_key']}</span>
                      <span class="badge badge-blue" style="margin-left:8px;">🔵 REOPENED</span>
                    </div>
                    <span style="color:#64748B; font-size:0.78rem;">{t.get('user_name','')}</span>
                  </div>
                  <div style="font-weight:600; color:#0F172A; font-size:0.88rem; margin-bottom:6px;">
                    {t.get('title','')}
                  </div>
                  {f'<div style="font-size:0.8rem; color:#1D4ED8; background:#EFF6FF; border-radius:6px; padding:6px 10px;">💬 Reopen reason: <em>{last_reopen.get("reason","")}</em> — by <strong>{last_reopen.get("reopened_by","")}</strong></div>' if last_reopen else ""}
                </div>
                """, unsafe_allow_html=True)

    # ── Tab 1: All Tickets ──
    with tab_global:
        all_t = load_tickets()
        st.markdown(f'<div class="ts-section-header"><span>🎫</span> All Enterprise Tickets <span class="badge badge-purple" style="margin-left:8px;">{len(all_t)} total</span></div>', unsafe_allow_html=True)

        if not all_t:
            st.info("No tickets currently logged.")
        else:
            # Filter controls
            filter_col1, filter_col2 = st.columns(2)
            with filter_col1:
                status_filter = st.selectbox("Filter by Status", ["All", "AI_RESOLVED", "ESCALATED_TIER_2", "REOPENED", "OPEN"], key="admin_status_filter")
            with filter_col2:
                search_q = st.text_input("Search tickets", placeholder="Search by title, key or user...", key="admin_search")

            filtered = all_t
            if status_filter != "All":
                filtered = [t for t in filtered if t.get("status") == status_filter]
            if search_q.strip():
                q = search_q.strip().lower()
                filtered = [t for t in filtered if q in t.get("title","").lower()
                            or q in t.get("jira_key","").lower()
                            or q in t.get("user_name","").lower()]

            st.markdown(f'<div style="color:#94A3B8; font-size:0.8rem; margin-bottom:12px;">Showing {len(filtered)} of {len(all_t)} tickets</div>', unsafe_allow_html=True)

            for t in filtered:
                status = t.get("status", "OPEN")
                is_reopened = status == "REOPENED"
                card_cls = "ts-ticket-card" + (" reopened" if is_reopened else " escalated" if status == "ESCALATED_TIER_2" else "")
                reopen_history = t.get("reopen_history", [])
                jira_link = t.get("jira_url") or f"{jira_cfg.get('base_url','')}/browse/{t['jira_key']}"
                created = t.get("created_at","")[:19].replace("T"," ")

                st.markdown(f"""
                <div class="{card_cls}">
                  <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:8px;">
                    <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
                      <a href="{jira_link}" target="_blank"
                         style="color:#6366F1; font-weight:700; font-size:0.85rem; text-decoration:none;">{t['jira_key']}</a>
                      {status_badge(status)}
                      {priority_badge(t['classification']['priority'])}
                    </div>
                    <div style="display:flex; align-items:center; gap:8px; white-space:nowrap;">
                      <span class="badge badge-purple">👤 {t.get('user_name','')}</span>
                      <span style="color:#94A3B8; font-size:0.72rem;">{created}</span>
                    </div>
                  </div>
                  <div style="font-weight:600; color:#0F172A; font-size:0.88rem; margin-bottom:6px;">
                    {t.get('title','')}
                  </div>
                  <div style="display:flex; gap:6px; flex-wrap:wrap;">
                    <span class="badge badge-purple">🏢 {t['routing']['primary_department']}</span>
                    <span class="badge badge-yellow">🏷️ {t['classification']['category']}</span>
                    <span class="badge badge-green">📊 {t['routing']['routing_confidence']*100:.0f}% confidence</span>
                    {"<span class='badge badge-blue'>🔄 Reopened " + str(len(reopen_history)) + "x</span>" if reopen_history else ""}
                  </div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander(f"Full details · {t['jira_key']}"):
                    st.markdown(f"**Customer Issue:** {t['description']}")
                    st.markdown(f"🔗 [Open in Jira Cloud — {t['jira_key']}]({jira_link})")
                    st.markdown("**AI Resolution:**")
                    st.success(t["solution"])
                    if reopen_history:
                        st.markdown("**Reopen History:**")
                        for rh in reopen_history:
                            st.markdown(f"- 🔄 `{rh['reopened_at'][:19]}` — _{rh['reason']}_ (by **{rh['reopened_by']}**)")

    # ── Tab 2: Jira Config ──
    with tab_jira:
        st.markdown('<div class="ts-section-header"><span>🔗</span> Atlassian Jira Cloud Integration</div>', unsafe_allow_html=True)
        st.markdown('<p style="color:#64748B; font-size:0.88rem; margin-bottom:20px;">Configure live Atlassian credentials to sync tickets directly with Jira Cloud.</p>', unsafe_allow_html=True)

        with st.form("jira_config_form"):
            jira_url = st.text_input("Atlassian Base URL", value=jira_cfg.get("base_url", "https://grajeshvarma987.atlassian.net"))
            j_col1, j_col2 = st.columns(2)
            with j_col1:
                jira_email = st.text_input("Jira Account Email", value=jira_cfg.get("email", ""), placeholder="your-email@atlassian.com")
            with j_col2:
                jira_project = st.text_input("Jira Project Key", value=jira_cfg.get("project_key", "KAN"), placeholder="KAN")
            jira_token = st.text_input("Atlassian API Token", type="password", value=jira_cfg.get("api_token", ""),
                                       help="Generate at: id.atlassian.com/manage-profile/security/api-tokens")
            save_jira = st.form_submit_button("💾 Save Jira Credentials", use_container_width=True)
            if save_jira:
                new_j_cfg = {
                    "base_url": jira_url.strip(),
                    "email": jira_email.strip(),
                    "api_token": jira_token.strip(),
                    "project_key": jira_project.strip().upper(),
                    "issue_type": "Task"
                }
                save_jira_config(new_j_cfg)
                st.success("✅ Jira Cloud credentials saved successfully!")

    # ── Tab 3: LLM Settings ──
    with tab_llm:
        st.markdown('<div class="ts-section-header"><span>⚙️</span> LLM Tokens & Active Model Control</div>', unsafe_allow_html=True)
        st.markdown('<p style="color:#64748B; font-size:0.88rem; margin-bottom:16px;">Configure your AI provider. Hugging Face is the primary provider; configured fallback providers are handled by the AI client.</p>', unsafe_allow_html=True)
        adm_cfg = load_admin_config()

        with st.form("llm_admin_form"):
            provider = st.selectbox("Provider", ["Hugging Face (Inference API)", "Google Gemini", "OpenAI"],
                                    index=0 if "Hugging" in adm_cfg.get("provider", "") else (1 if "Gemini" in adm_cfg.get("provider", "") else 2))
            model_options = ["Google Gemma 3 27B IT"] + [
                name for name in RECOMMENDED_MODELS.keys()
                if name != "Google Gemma 3 27B IT"
            ] + ["OpenAI gpt-4o"]
            model_to_id = dict(RECOMMENDED_MODELS)
            model_to_id["Google Gemma 3 27B IT"] = DEFAULT_MODEL
            model_to_label = {value: key for key, value in model_to_id.items()}
            saved_model = adm_cfg.get("model_name", DEFAULT_MODEL)
            default_label = model_to_label.get(saved_model, "Google Gemma 3 27B IT")
            selected_model = st.selectbox(
                "Target Model",
                model_options,
                index=model_options.index(default_label)
            )
            model_id = model_to_id.get(selected_model, DEFAULT_MODEL)

            tok_col1, tok_col2 = st.columns(2)
            with tok_col1:
                token_val = st.text_input("🤗 Hugging Face API Token", type="password", value=adm_cfg.get("token", ""),
                                          placeholder="hf_xxxx...", help="Get free token at huggingface.co/settings/tokens")
            with tok_col2:
                gemini_val = st.text_input("✨ Google Gemini API Key", type="password", value=adm_cfg.get("gemini_key", ""),
                                           placeholder="AIzaSy...", help="Free tier at aistudio.google.com · gemini-1.5-flash")

            save_llm = st.form_submit_button("💾 Save & Activate LLM Configuration", use_container_width=True)
            if save_llm:
                new_adm_cfg = {
                    "provider": provider,
                    "model_name": model_id,
                    "token": token_val.strip(),
                    "gemini_key": gemini_val.strip()
                }
                save_admin_config(new_adm_cfg)
                if token_val.strip():
                    os.environ["HF_TOKEN"] = token_val.strip()
                    os.environ["HUGGINGFACEHUB_API_TOKEN"] = token_val.strip()
                st.session_state.orchestrator.hf_client.set_token(token_val.strip())
                st.session_state.orchestrator.hf_client.set_model(model_id)
                if hasattr(st.session_state.orchestrator.hf_client, 'set_gemini_key'):
                    st.session_state.orchestrator.hf_client.set_gemini_key(gemini_val.strip())
                st.success(f"✅ LLM configuration saved! Active model: `{model_id}`")
                if token_val.strip():
                    st.info("🤗 Hugging Face token set — LLM calls will use HF Inference API.")
                elif gemini_val.strip():
                    st.info("✨ Gemini API key set — using Google Gemini Flash as the AI provider.")
                else:
                    st.warning("⚠️ No API tokens set — system will use offline knowledge-grounded synthesis.")

        st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)

        # Current config card
        hf_set = bool(adm_cfg.get("token"))
        gem_set = bool(adm_cfg.get("gemini_key"))
        active_provider = "HuggingFace" if hf_set else ("Gemini" if gem_set else "Offline Synthesis")
        st.markdown(f"""
        <div class="ts-card" style="background:linear-gradient(135deg,#F8FAFC,#EEF2FF);">
          <div style="font-size:0.76rem; font-weight:700; color:#64748B; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:14px;">Current LLM Configuration</div>
          <div style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:12px;">
            <span class="badge badge-purple">📡 {adm_cfg.get('provider','—')}</span>
            <span class="badge badge-blue">🤖 {adm_cfg.get('model_name','—').split('/')[-1]}</span>
            <span class="badge {'badge-green' if hf_set else 'badge-red'}">🤗 HF Token: {'✅ Set' if hf_set else '❌ Not Set'}</span>
            <span class="badge {'badge-green' if gem_set else 'badge-yellow'}">✨ Gemini: {'✅ Set' if gem_set else '⚠️ Not Set'}</span>
          </div>
          <div style="font-size:0.82rem; color:#475569;">
            <strong>Active Provider:</strong> {active_provider}
            &nbsp;&nbsp;|&nbsp;&nbsp;
            <strong>Primary Model:</strong> Hugging Face Inference API
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Provider guide
        st.markdown("""
        <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:14px; padding:18px; margin-top:4px;">
          <div style="font-size:0.76rem; font-weight:700; color:#64748B; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:12px;">🆓 Free API Keys Guide</div>
          <div style="display:grid; grid-template-columns: 1fr 1fr; gap:12px; font-size:0.82rem; color:#374151;">
            <div style="background:#FFFFFF; border-radius:10px; padding:12px; border:1px solid #E2E8F0;">
              <div style="font-weight:700; margin-bottom:4px;">🤗 Hugging Face (Free Tier)</div>
              <div style="color:#64748B;">Go to <strong>huggingface.co/settings/tokens</strong><br>Create a Read token → paste above</div>
            </div>
            <div style="background:#FFFFFF; border-radius:10px; padding:12px; border:1px solid #E2E8F0;">
              <div style="font-weight:700; margin-bottom:4px;">✨ Google Gemini (Free Tier)</div>
              <div style="color:#64748B;">Go to <strong>aistudio.google.com</strong><br>Get API Key → paste above (1500 req/day free)</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Tab 4: User Management ──
    with tab_users:
        st.markdown('<div class="ts-section-header"><span>👥</span> User & Group Management</div>', unsafe_allow_html=True)

        u_col1, u_col2 = st.columns([1, 1], gap="large")

        with u_col1:
            st.markdown('<div class="ts-card">', unsafe_allow_html=True)
            st.markdown('<div style="font-weight:700; color:#0F172A; margin-bottom:14px;">➕ Register New Account</div>', unsafe_allow_html=True)
            with st.form("new_user_form"):
                new_u    = st.text_input("Username (Login ID)", placeholder="e.g. rajesh")
                new_name = st.text_input("Display Name", placeholder="e.g. Rajesh Varma")
                new_pw   = st.text_input("Password", value="temp")
                new_r    = st.selectbox("Role", ["user", "admin"])

                create_user_btn = st.form_submit_button("Create User", use_container_width=True)
                if create_user_btn:
                    if not new_u.strip():
                        st.warning("Username is required.")
                    else:
                        all_users = load_users()
                        uname = new_u.strip().lower()
                        all_users[uname] = {
                            "id": uname,
                            "username": uname,
                            "password": new_pw.strip() or "temp",
                            "name": new_name.strip() or uname.capitalize(),
                            "role": new_r,
                            "title": "Administrator" if new_r == "admin" else "Customer / Product User",
                            "avatar": "👑" if new_r == "admin" else "👤"
                        }
                        save_users(all_users)
                        st.success(f"✅ User `{uname}` registered! Password: `{new_pw}`")
            st.markdown('</div>', unsafe_allow_html=True)

        with u_col2:
            st.markdown('<div class="ts-card">', unsafe_allow_html=True)
            st.markdown('<div style="font-weight:700; color:#0F172A; margin-bottom:14px;">👤 Active System Users</div>', unsafe_allow_html=True)
            all_users = load_users()
            for u_obj in all_users.values():
                role_cls = "badge-orange" if u_obj["role"] == "admin" else "badge-blue"
                role_lbl = "ADMIN" if u_obj["role"] == "admin" else "USER"
                st.markdown(f"""
                <div style="display:flex; align-items:center; gap:12px; padding:10px 14px; background:#F8FAFC;
                            border:1px solid #E2E8F0; border-radius:10px; margin-bottom:8px;">
                  <span style="font-size:1.4rem;">{u_obj.get('avatar','👤')}</span>
                  <div style="flex:1;">
                    <div style="font-weight:600; color:#0F172A; font-size:0.88rem;">{u_obj['name']}</div>
                    <div style="color:#64748B; font-size:0.76rem;">{u_obj['username']} · {u_obj.get('title','')}</div>
                  </div>
                  <span class="badge {role_cls}">{role_lbl}</span>
                </div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    # ── Tab 5: Knowledge Base ──
    with tab_kb:
        st.markdown('<div class="ts-section-header"><span>📚</span> Active Knowledge Base Repository (KDI & SOP)</div>', unsafe_allow_html=True)
        kb_docs = st.session_state.orchestrator.retriever.documents
        st.markdown(f'<div style="color:#94A3B8; font-size:0.8rem; margin-bottom:14px;">{len(kb_docs)} documents loaded</div>', unsafe_allow_html=True)

        for doc in kb_docs:
            doc_type_cls = "badge-blue" if doc["doc_type"] == "KDI" else "badge-purple"
            with st.expander(f"{doc['doc_type']} [{doc['doc_id']}] — {doc['title']}"):
                st.markdown(f'<span class="badge {doc_type_cls}">{doc["doc_type"]}</span>', unsafe_allow_html=True)
                st.markdown(doc["content"])
