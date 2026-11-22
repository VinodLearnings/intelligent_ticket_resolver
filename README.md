# TicketSense — Multi-Agent Support Intelligence Platform

> **A fully automated, agentic support ticket resolution system** built with Python + Streamlit.  
> Tickets submitted by users are classified, routed, grounded in a real knowledge base, and resolved by a 5-agent AI pipeline — with Atlassian Jira Cloud sync, role-based dashboards, and user-driven ticket reopening.

---

## ✅ What Actually Works (Verified)

| Feature | Status | Entry Point |
|---|---|---|
| React-inspired Streamlit UI | ✅ Working | `app.py` |
| Role-based login (Admin / User) | ✅ Working | `app.py` → Login screen |
| 5-Agent AI pipeline (auto-resolution) | ✅ Working | `intelligent_support/orchestrator.py` |
| TF-IDF RAG over KDI + SOP + Resolved Tickets | ✅ Working | `intelligent_support/agents/retriever_agent.py` |
| Ticket reopen by user (with reason + history) | ✅ Working | `app.py` → User dashboard |
| Jira Cloud sync (live + simulated fallback) | ✅ Working | `app.py` → `sync_to_jira()` |
| Admin dashboard (stats, all tickets, KB viewer) | ✅ Working | `app.py` → Admin tabs |
| Agent pipeline step visualization | ✅ Working | `app.py` → Ticket submission |
| Hugging Face LLM integration (Llama/Qwen/Mistral) | ✅ Working | `intelligent_support/hf_client.py` |
| Offline fallback (no API key needed) | ✅ Working | `intelligent_support/agents/response_agent.py` |
| LSTM + GPT-4o evaluation pipeline | ✅ Working | `main.py` |
| Jira polling agent (background service) | ✅ Working | `jira_polling_agent.py` |

---

## 🏗️ Project Structure

```
ticketsense/
│
├── app.py                          # Main Streamlit app — login, dashboards, ticket UI
├── main.py                         # ML pipeline: LSTM training + GPT-4o evaluation (Steps 1–12)
├── backend_server.py               # FastAPI backend server (REST API layer)
├── jira_polling_agent.py           # Background polling agent — syncs Jira issues to local DB
├── generate_data.py                # Synthetic dataset generator for ML training
├── requirements.txt                # All Python dependencies
├── .gitignore                      # Git exclusions (secrets, cache, logs)
│
├── intelligent_support/            # Core multi-agent AI package
│   ├── orchestrator.py             # Master coordinator — runs the 5-agent pipeline
│   ├── hf_client.py                # Hugging Face InferenceClient wrapper + fallback
│   ├── __init__.py
│   │
│   ├── agents/
│   │   ├── classifier_agent.py     # Agent 1: Category, priority, sentiment classification
│   │   ├── router_agent.py         # Agent 2: Department routing with confidence score
│   │   ├── retriever_agent.py      # Agent 3: TF-IDF RAG over KDI + SOP + resolved tickets
│   │   ├── escalation_agent.py     # Agent 4: Escalation level (1–3) & human handover
│   │   ├── response_agent.py       # Agent 5: Grounded resolution generation (LLM or fallback)
│   │   └── __init__.py
│   │
│   └── knowledge_base/
│       ├── kdi/                    # Knowledge Database Items (technical guides)
│       │   ├── KDI-001_bluetooth_connectivity.md
│       │   ├── KDI-002_battery_drain_troubleshooting.md
│       │   ├── KDI-003_cloud_sync_conflict.md
│       │   ├── KDI-004_account_login_access_recovery.md
│       │   ├── KDI-005_cloud_backup_encryption_security.md
│       │   ├── KDI-006_software_crash_error_reporting.md
│       │   ├── KDI-007_subscription_plan_upgrade_downgrade.md
│       │   └── KDI-008_network_connectivity_vpn_firewall.md
│       │
│       ├── sop/                    # Standard Operating Procedures (agent workflows)
│       │   ├── SOP-101_duplicate_billing_refund.md
│       │   ├── SOP-102_defective_hardware_replacement.md
│       │   ├── SOP-103_account_suspension_reinstatement.md
│       │   ├── SOP-104_data_security_compliance_inquiry.md
│       │   ├── SOP-105_feature_request_product_escalation.md
│       │   └── SOP-106_data_loss_backup_recovery.md
│       │
│       └── resolved_tickets/
│           └── historical_resolved_tickets.json  # 10 real resolved case examples
│
├── src/                            # ML research pipeline components
│   ├── lstm_model.py               # PyTorch LSTM baseline model
│   ├── llm_client.py               # OpenAI GPT-4o client + structured output
│   ├── evaluator.py                # Zero-shot / few-shot / reasoning evaluation
│   └── prompts.py                  # Prompt templates for GPT-4o experiments
│
└── data/
    ├── ticketsense_dataset.csv     # Synthetic ML training dataset (sentiment classification)
    ├── tickets_db.json             # Live ticket database (runtime — gitignored for prod)
    ├── users_db.json               # User accounts (seed data)
    ├── jira_config.json            # Jira credentials (gitignored — use env vars in prod)
    └── admin_config.json           # LLM provider config (gitignored — use env vars in prod)
```

---

## 🤖 5-Agent Pipeline (How It Works)

Every ticket submitted goes through this sequential pipeline:

```
Customer Ticket
      │
      ▼
┌─────────────────────┐
│  Agent 1: Classifier │  → Category (Technical/Billing/Account/Feature/General)
│                      │    Priority (Low/Medium/High/Urgent)
│                      │    Sentiment (positive/neutral/negative)
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│  Agent 2: Router     │  → Primary department + backup department
│                      │    Routing confidence score (0–1)
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│  Agent 3: Retriever  │  → TF-IDF cosine similarity search over:
│  (RAG Engine)        │    • KDI docs (8 technical guides)
│                      │    • SOP docs (6 operating procedures)
│                      │    • Historical resolved tickets (10 cases)
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│  Agent 4: Escalation │  → Level 1 (auto-resolve)
│                      │    Level 2 (Tier 2 specialist)
│                      │    Level 3 (crisis/safety — human immediately)
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│  Agent 5: Response   │  → LLM call (Hugging Face: Llama 3.1 / Qwen 2.5 / Mistral)
│                      │    OR deterministic fallback from retrieved KB docs
│                      │    Outputs: customer response + citations + SLA note
└──────────┬──────────┘
           ▼
    Resolution Saved → Jira Synced → User Notified
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure environment (optional — works offline without)
```bash
# Copy and fill in your credentials
cp .env.example .env

# .env variables:
# HF_TOKEN=hf_...            (Hugging Face API token for LLM generation)
# OPENAI_API_KEY=sk-...      (OpenAI key for main.py ML pipeline only)
# JIRA_EMAIL=you@domain.com
# JIRA_API_TOKEN=...
# JIRA_BASE_URL=https://yourinstance.atlassian.net
```

### 3. Run the Streamlit app
```bash
streamlit run app.py
```
App opens at `http://localhost:8501`

### 4. (Optional) Run the ML evaluation pipeline
```bash
python main.py
```

### 5. (Optional) Run the Jira polling background agent
```bash
python jira_polling_agent.py                # continuous polling (60s interval)
python jira_polling_agent.py --interval 30  # custom interval
python jira_polling_agent.py --once         # single poll and exit
python jira_polling_agent.py --dry-run      # poll but don't post comments
```

---

## 👥 Default Login Accounts

| Username | Password | Role | Capabilities |
|----------|----------|------|--------------|
| `vinod` | `temp` | **Admin** 👑 | All tickets, Jira config, LLM settings, user management, KB viewer |
| `chowdary` | `temp` | **User** 👤 | Submit tickets, view own history, reopen resolved tickets |
| `mounica` | `temp` | **User** 🌸 | Submit tickets, view own history, reopen resolved tickets |

> Default password for all accounts: **`temp`**  
> Admin can create additional accounts from the User Management tab.

---

## 📋 Ticket Lifecycle & Status Flow

```
OPEN  →  AI_RESOLVED  →  (closed)
                │
                └──[User reopens]──▶  REOPENED  →  AI_RESOLVED (re-processed)
                                                 or ESCALATED_TIER_2
OPEN  →  ESCALATED_TIER_2  →  (human handles)
                │
                └──[User reopens]──▶  REOPENED
```

| Status | Badge Color | Description |
|---|---|---|
| `OPEN` | 🟡 Yellow | Newly submitted, being processed |
| `AI_RESOLVED` | 🟢 Green | Auto-resolved by 5-agent pipeline |
| `ESCALATED_TIER_2` | 🔴 Red | Escalated to human specialist |
| `REOPENED` | 🔵 Blue | User reopened with reason — requires re-review |

---

## 📚 Knowledge Base Coverage

### KDI Documents (Technical Guides)
| ID | Topic | Category |
|---|---|---|
| KDI-001 | Bluetooth & Wireless Peripheral Connectivity | Technical |
| KDI-002 | Battery Drain & Power Management | Technical |
| KDI-003 | CloudSync App Crashes & Sync Conflicts (ERR_SYNC_409) | Technical |
| KDI-004 | Account Login, Password Reset & Access Recovery | Account |
| KDI-005 | Cloud Backup Encryption & Security Architecture (AES-256, SOC 2) | Security |
| KDI-006 | Application Crash, Error Codes & Software Failure Diagnosis | Technical |
| KDI-007 | Subscription Plan Upgrade, Downgrade & Cancellation | Billing |
| KDI-008 | Network Connectivity, VPN & Corporate Firewall Issues | Technical |

### SOP Documents (Operating Procedures)
| ID | Topic | Priority |
|---|---|---|
| SOP-101 | Duplicate Billing & Immediate Refund | High/Urgent |
| SOP-102 | Defective Hardware Replacement (RMA) | Urgent (Safety) |
| SOP-103 | Account Suspension & Reinstatement | High |
| SOP-104 | Data Security & Encryption Compliance Inquiries | Low/Informational |
| SOP-105 | Feature Request Intake & Product Engineering Escalation | Low/Medium |
| SOP-106 | Data Loss, Corrupted File & Backup Recovery | High/Urgent |

### Historical Resolved Tickets (RAG Training Cases)
10 real resolved cases covering: password reset email failure, transit-damaged hardware, invoice export UX confusion, Bluetooth audio latency, cloud encryption inquiry, unauthorized subscription cancellation, cross-device sync failure, accidental folder deletion, corporate firewall blocking, and plan downgrade billing question.

---

## ⚙️ Configuration

### LLM Provider (Admin → LLM & Token Station tab)
| Model | Provider | Use Case |
|---|---|---|
| Qwen 2.5 72B | Hugging Face | Best reasoning quality |
| Llama 3.1 8B | Hugging Face | Fast + accurate (default) |
| Mistral 7B v0.3 | Hugging Face | Lightweight standard |
| GPT-4o | OpenAI | ML pipeline (`main.py`) only |

**Works fully offline** — if no HF token is configured, the system uses deterministic knowledge-grounded resolution synthesized directly from the retrieved KDI/SOP documents.

### Jira Integration (Admin → Atlassian Jira Cloud Bridge tab)
- Configured with live Atlassian credentials → creates real Jira issues and posts AI resolution as a comment.
- Without credentials → uses high-fidelity simulated bridge with auto-generated `KAN-XXXX` keys.

---

## 🧪 ML Research Pipeline (`main.py`)

Implements the 12-step TicketSense assessment evaluation:

| Step | Description |
|---|---|
| 1 | Dataset Understanding (ticketsense_dataset.csv) |
| 2 | 80/20 stratified train/test split |
| 3–4 | PyTorch LSTM baseline — training + evaluation |
| 5–8 | GPT-4o: Zero-shot, Few-shot, Reasoning-based prompting |
| 9 | Performance comparison: Accuracy / Precision / Recall / F1 |
| 10 | Best prompt technique selection with justification |
| 11–12 | Structured output via OpenAI Pydantic response model |

---

## 🛡️ Security Notes

> [!CAUTION]
> Never commit `data/jira_config.json` or `data/admin_config.json` to git — they contain API tokens.
> These files are in `.gitignore`. Use environment variables in production deployments.

For production deployment:
- Set `HF_TOKEN`, `OPENAI_API_KEY`, `JIRA_EMAIL`, `JIRA_API_TOKEN` as environment variables.
- Use Streamlit Secrets (`secrets.toml`) for cloud deployments on Streamlit Community Cloud.
- Rotate all API tokens after any accidental exposure.

---

## 🔧 Requirements

```
Python >= 3.10
torch >= 2.0.0
scikit-learn >= 1.3.0
pandas >= 2.0.0
numpy >= 1.24.0
huggingface_hub >= 0.20.0
transformers >= 4.35.0
sentence-transformers >= 2.2.0
openai >= 1.12.0
pydantic >= 2.0.0
streamlit >= 1.30.0
requests >= 2.28.0
```

---

## 📄 License

MIT License — see `LICENSE` file for details.

---

*Built with Python, Streamlit, Hugging Face, scikit-learn, PyTorch, and Atlassian Jira Cloud API.*
