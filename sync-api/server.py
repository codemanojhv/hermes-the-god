"""
🧠 Hermes Co-Founder — Sync API Server
Central memory hub + task orchestrator for cloud-laptop agent collaboration.

Endpoints:
  GET    /health             — Health check
  GET    /memory             — Pull latest memory (user_profile + facts)
  POST   /memory             — Push new knowledge from any agent
  POST   /memory/summarize   — Store session summary for cross-device context
  GET    /tasks              — List available kanban tasks
  POST   /tasks/claim        — Claim a task (laptop agent)
  POST   /tasks/complete     — Mark task complete with results
  POST   /tasks/create       — Create a new task (from Telegram brain)
  POST   /notify             — Send notification to Telegram
"""

import json
import os
import subprocess
import shlex
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ─── Config ────────────────────────────────────────────────────────────────

HERMES_HOME = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
MEMORY_DIR = HERMES_HOME / "memories"
KANBAN_DIR = HERMES_HOME / "kanban"
KANBAN_DB = KANBAN_DIR / "kanban.db"
SYNC_DIR = HERMES_HOME / "sync-history"
HERMES_AGENT_DIR = HERMES_HOME / "hermes-agent"
VENV_DIR = HERMES_AGENT_DIR / ".venv"
VENV_DIR2 = HERMES_AGENT_DIR / "venv"

MEMORY_DIR.mkdir(parents=True, exist_ok=True)
SYNC_DIR.mkdir(parents=True, exist_ok=True)

USER_PROFILE_PATH = MEMORY_DIR / "user_profile.md"
FACTS_PATH = MEMORY_DIR / "memory.md"

app = FastAPI(
    title="Hermes Co-Founder Sync API",
    version="1.0.0",
    description="Central memory + task hub for multi-agent orchestration",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _hermes_cmd(cmd: list[str]) -> tuple[str, int]:
    """Run a hermes CLI command and return (output, exit_code)."""
    venv_python = VENV_DIR / "bin" / "python3"
    if not venv_python.exists():
        venv_python = VENV_DIR2 / "bin" / "python3"
    if not venv_python.exists():
        venv_python = "python3"

    venv_parent = venv_python.parent if isinstance(venv_python, Path) else ""
    env = os.environ.copy()
    env["PATH"] = f"{venv_parent}:{env.get('PATH', '')}" if venv_parent else env.get("PATH", "")

    full_cmd = [str(venv_python), "-m", "hermes_cli"] + cmd
    try:
        r = subprocess.run(full_cmd, capture_output=True, text=True, timeout=30, env=env, cwd=HERMES_AGENT_DIR)
        return r.stdout.strip() or r.stderr.strip(), r.returncode
    except subprocess.TimeoutExpired:
        return "Command timed out", -1
    except Exception as e:
        return str(e), -1


# ─── Pydantic Models ──────────────────────────────────────────────────────

class MemoryPost(BaseModel):
    content: str
    source: str = "local-agent"  # which agent wrote this
    tags: list[str] = []

class SessionSummary(BaseModel):
    session_id: str
    summary: str
    key_decisions: list[str] = []
    date: str = ""

class TaskClaim(BaseModel):
    agent_id: str
    task_id: Optional[int] = None

class TaskComplete(BaseModel):
    agent_id: str
    task_id: int
    result: str
    output_files: list[str] = []

class TaskCreate(BaseModel):
    title: str
    description: str = ""
    priority: str = "medium"
    assignee: str = "any"
    tags: list[str] = []

class NotifyRequest(BaseModel):
    message: str
    urgency: str = "normal"


# ─── API Routes ────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    """Health check — is the brain alive?"""
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "hermes": "co-founder-active",
    }


@app.get("/memory")
def get_memory():
    """Pull the latest memory — user profile + accumulated facts."""
    user_profile = ""
    facts = ""
    
    if USER_PROFILE_PATH.exists():
        user_profile = USER_PROFILE_PATH.read_text()
    if FACTS_PATH.exists():
        facts = FACTS_PATH.read_text()
    
    return {
        "user_profile": user_profile,
        "facts": facts,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/memory")
def push_memory(data: MemoryPost):
    """Push new knowledge. Appends to facts memory."""
    timestamp = datetime.now(timezone.utc).isoformat()
    entry = f"\n## {timestamp} — from {data.source}\n{data.content}\n"
    
    with open(FACTS_PATH, "a") as f:
        f.write(entry)
    
    # Also log sync history
    log = SYNC_DIR / f"memory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    log.write_text(json.dumps(data.model_dump(), indent=2))
    
    return {"status": "stored", "source": data.source, "timestamp": timestamp}


@app.post("/memory/summarize")
def store_summary(data: SessionSummary):
    """Store a session summary for cross-device context continuity."""
    today = data.date or datetime.now().strftime("%Y-%m-%d")
    entry = f"\n## Session: {data.session_id} ({today})\n**Summary:** {data.summary}\n"
    if data.key_decisions:
        entry += "**Key Decisions:**\n" + "\n".join(f"- {d}" for d in data.key_decisions) + "\n"
    
    with open(FACTS_PATH, "a") as f:
        f.write(entry)
    
    return {"status": "stored", "session_id": data.session_id}


@app.get("/tasks")
def list_tasks(status: str = "pending"):
    """List kanban tasks. Returns pending/ready tasks by default."""
    out, code = _hermes_cmd(["kanban", "ls", "--board", "default"])
    if code != 0:
        raise HTTPException(status_code=500, detail=f"Kanban error: {out}")
    return {"tasks": out, "agent": "cloud-brain"}


@app.post("/tasks/create")
def create_task(data: TaskCreate):
    """Create a new kanban task (from Telegram / cloud brain)."""
    cmd = [
        "kanban", "create",
        "--board", "default",
        "--title", data.title,
        "--body", data.description or "(from Telegram)",
        "--priority", data.priority,
    ]
    if data.assignee != "any":
        cmd.extend(["--assignee", data.assignee])
    if data.tags:
        cmd.extend(["--tags", ",".join(data.tags)])
    
    out, code = _hermes_cmd(cmd)
    if code != 0:
        raise HTTPException(status_code=500, detail=f"Create failed: {out}")
    return {"status": "created", "result": out}


@app.post("/tasks/claim")
def claim_task(data: TaskClaim):
    """Claim a task — called by local laptop agent."""
    cmd = ["kanban", "claim", "--board", "default"]
    if data.task_id:
        cmd.extend(["--task-id", str(data.task_id)])
    cmd.extend(["--assignee", data.agent_id])
    
    out, code = _hermes_cmd(cmd)
    if code != 0:
        raise HTTPException(status_code=409, detail=f"Claim failed: {out}")
    return {"status": "claimed", "agent": data.agent_id, "result": out}


@app.post("/tasks/complete")
def complete_task(data: TaskComplete):
    """Mark a task complete with results — called by local laptop agent."""
    cmd = ["kanban", "complete", "--board", "default", str(data.task_id)]
    out, code = _hermes_cmd(cmd)
    if code != 0:
        raise HTTPException(status_code=500, detail=f"Complete failed: {out}")
    
    # Log the result
    result = {
        "task_id": data.task_id,
        "agent": data.agent_id,
        "result": data.result,
        "output_files": data.output_files,
        "completed_at": datetime.now(timezone.utc).isoformat(),
    }
    log = SYNC_DIR / f"task_{data.task_id}_done.json"
    log.write_text(json.dumps(result, indent=2))
    
    return {"status": "completed", "task_id": data.task_id}


@app.post("/notify")
def trigger_notification(data: NotifyRequest):
    """Queue a notification to be sent via Telegram."""
    log = SYNC_DIR / f"notify_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    log.write_text(json.dumps(data.model_dump(), indent=2))
    return {"status": "queued", "message": data.message[:50]}


# ─── Startup ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=int(os.environ.get("SYNC_API_PORT", 9120)))
    parser.add_argument("--host", default=os.environ.get("SYNC_API_HOST", "0.0.0.0"))
    args = parser.parse_args()
    print(f"🧠 Co-Founder Sync API starting on {args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port)
