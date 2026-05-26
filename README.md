# 🧠 Hermes: The God — Your AI Co-Founder

**Persistent AI brain (cloud) + execution agents (laptop) orchestrated via Telegram.**

Talk to your co-founder on Telegram. It thinks, decomposes work, creates tasks on a shared Kanban board. When your laptop is on, local agents (Codex, OpenCode, Antigravity) execute those tasks. Results sync back. You get notified. Everything is remembered.

---

## Architecture

```
YOU (Telegram / Laptop)
        │
        ▼
┌──────────────────────────────────┐
│     CLOUD VM (always on)         │
│  ┌──────────────────────────┐    │
│  │ Hermes Agent (Brain)     │    │
│  │ ├─ Telegram gateway      │    │
│  │ ├─ Sync API (port 9120)  │    │
│  │ ├─ Kanban board          │    │
│  │ ├─ Cron (daily routines) │    │
│  │ └─ Memory (persistent)   │    │
│  └──────────────────────────┘    │
└────────────┬─────────────────────┘
             │ HTTP API (no git)
             │
┌────────────▼─────────────────────┐
│    LOCAL LAPTOP (on demand)      │
│  ┌──────────────────────────┐    │
│  │ Hermes Laptop Agent      │    │
│  │ ├─ Syncs memory from VM  │    │
│  │ ├─ Claims kanban tasks   │    │
│  │ ├─ Runs: Codex CLI       │    │
│  │ │       OpenCode CLI      │    │
│  │ │       Antigravity       │    │
│  │ └─ Pushes results back   │    │
│  └──────────────────────────┘    │
└──────────────────────────────────┘
```

## Setup

### 1. Cloud VM (already running)

The Sync API runs on the cloud VM at port **9120**:
```
http://40.82.138.94:9120
```

### 2. On Your Laptop (Windows / PowerShell)

Run the startup script:
```powershell
# Option A: Single pass (sync + run one task)
.\laptop-agent\hermes-startup.ps1 -RunOnce

# Option B: Watch mode (keeps checking every 30s)
.\laptop-agent\hermes-startup.ps1

# Option C: Already have a tunnel? Skip SSH
.\laptop-agent\hermes-startup.ps1 -NoTunnel -RunOnce
```

Or use the raw Python script:
```powershell
# SSH tunnel first
ssh -L 9120:localhost:9120 azureuser@40.82.138.94 -N

# Then run agent
python laptop-agent/agent.py --api-url http://localhost:9120 --watch
```

### 3. Prerequisites on Laptop

- Python 3.10+
- Codex CLI (optional — for coding tasks)
- OpenCode CLI (optional — for coding tasks)
- Antigravity (optional — for codebase knowledge tasks)
  ```bash
  pip install "git+https://github.com/study8677/antigravity-workspace-template.git#subdirectory=cli"
  pip install "git+https://github.com/study8677/antigravity-workspace-template.git#subdirectory=engine"
  ```
- SSH access to cloud VM (for tunnel)

## How It Works Daily

| Time | You | Co-founder does |
|---|---|---|
| Morning | Check Telegram | Delivers overnight research, priority list |
| Day | Reply with approvals | Syncs memory, creates tasks |
| Even when offline | Telegram notification | Reports progress from completed tasks |
| Power on laptop | Run startup script | Agents claim & execute pending work |
| Power off laptop | Walk away | Results auto-sync to cloud |

## API Endpoints

| Method | Path | What |
|---|---|---|
| GET | `/health` | Brain alive? |
| GET | `/memory` | Pull latest memory |
| POST | `/memory` | Push new facts |
| POST | `/memory/summarize` | Store session summary |
| GET | `/tasks` | List pending tasks |
| POST | `/tasks/create` | Create new task |
| POST | `/tasks/claim` | Claim a task (laptop) |
| POST | `/tasks/complete` | Mark task done |
| POST | `/notify` | Queue Telegram notification |

## Limitations

- Laptop must be on AND connected to internet for local agents to work
- Cloud VM has low specs — uses API for heavy work (NVIDIA/OpenRouter)
- Antigravity needs separate installation for codebase Q&A
- Dashboard exposed on public IP — kill after use

---

Built for Rarestar Creative Studio LLP. Manoj H V.

---
## 🚀 Placement Prep Kit

**AI-powered tools for college placements. ₹99 only.**

🔗 [Landing Page](https://79d41663db1c6e.lhr.life/landing.html)
📄 [Google Doc](https://docs.google.com/document/d/1tWgl50eTZ5jXObvCC-LRyGYfwUvCNbs0WDTbkGQvwyA/edit)
💳 UPI: 8310251158@paytm

Includes: Resume scorer, GD prep generator, interview question generator, placement tracker.

