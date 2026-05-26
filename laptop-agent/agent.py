"""
🤖 Hermes Co-Founder — Local Laptop Agent
Connects to cloud Sync API, syncs memory, claims & runs kanban tasks,
invokes Codex/OpenCode/Antigravity as needed, pushes results back.

Usage:
  python agent.py --api-url http://<vm-ip>:9120
  python agent.py --api-url http://<vm-ip>:9120 --run-once  (single pass)
  python agent.py --api-url http://<vm-ip>:9120 --watch       (continuous)
"""

import argparse
import json
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx

# ─── Config ────────────────────────────────────────────────────────────────

AGENT_ID = f"laptop-{os.getlogin() or 'user'}-{uuid.uuid4().hex[:6]}"
HERMES_HOME = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
LOCAL_MEMORY_DIR = HERMES_HOME / "memories"
LOCAL_MEMORY_DIR.mkdir(parents=True, exist_ok=True)
LOCAL_USER_PROFILE = LOCAL_MEMORY_DIR / "user_profile.md"
LOCAL_FACTS = LOCAL_MEMORY_DIR / "memory.md"
SYNC_HISTORY = HERMES_HOME / "sync-history"
SYNC_HISTORY.mkdir(parents=True, exist_ok=True)

# Agent tool paths — update these to match your Windows install
TOOLS = {
    "codex": "codex",            # or full path to codex CLI
    "opencode": "opencode",      # or full path
    "antigravity": "ag",         # or "ag-ask" --workspace
    "cursor": "",                # no CLI — use via editor
}


def log(msg: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


# ─── Sync API Client ───────────────────────────────────────────────────────

class SyncAPI:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(timeout=30)

    def health(self) -> bool:
        try:
            r = self.client.get(f"{self.base_url}/health")
            return r.status_code == 200
        except Exception:
            return False

    def pull_memory(self) -> dict:
        r = self.client.get(f"{self.base_url}/memory")
        if r.status_code == 200:
            return r.json()
        return {"user_profile": "", "facts": ""}

    def push_memory(self, content: str, source: str = AGENT_ID, tags: list = None):
        self.client.post(f"{self.base_url}/memory", json={
            "content": content,
            "source": source,
            "tags": tags or [],
        })

    def push_summary(self, session_id: str, summary: str, decisions: list = None):
        self.client.post(f"{self.base_url}/memory/summarize", json={
            "session_id": session_id,
            "summary": summary,
            "key_decisions": decisions or [],
            "date": datetime.now().strftime("%Y-%m-%d"),
        })

    def list_tasks(self) -> list:
        r = self.client.get(f"{self.base_url}/tasks")
        if r.status_code == 200:
            return r.json().get("tasks", [])
        return []

    def claim_task(self, task_id: Optional[int] = None) -> dict:
        r = self.client.post(f"{self.base_url}/tasks/claim", json={
            "agent_id": AGENT_ID,
            "task_id": task_id,
        })
        return r.json()

    def complete_task(self, task_id: int, result: str, output_files: list = None):
        self.client.post(f"{self.base_url}/tasks/complete", json={
            "agent_id": AGENT_ID,
            "task_id": task_id,
            "result": result,
            "output_files": output_files or [],
        })

    def create_task(self, title: str, desc: str = "", priority: str = "medium", tags: list = None):
        self.client.post(f"{self.base_url}/tasks/create", json={
            "title": title,
            "description": desc,
            "priority": priority,
            "tags": tags or [],
        })


# ─── Local Execution ───────────────────────────────────────────────────────

def sync_memory(api: SyncAPI):
    """Pull latest memory from cloud, merge with local."""
    log("🔄 Syncing memory from cloud brain...")
    cloud = api.pull_memory()
    
    # Write cloud memory to local files
    if cloud.get("user_profile"):
        LOCAL_USER_PROFILE.write_text(cloud["user_profile"])
        log(f"  ✓ User profile synced ({len(cloud['user_profile'])} chars)")
    if cloud.get("facts"):
        LOCAL_FACTS.write_text(cloud["facts"])
        log(f"  ✓ Facts synced ({len(cloud['facts'])} chars)")
    
    # Push any local-only memory back
    if LOCAL_USER_PROFILE.exists() and not cloud.get("user_profile"):
        api.push_memory(LOCAL_USER_PROFILE.read_text(), source=AGENT_ID, tags=["local-profile"])
    if LOCAL_FACTS.exists() and not cloud.get("facts"):
        api.push_memory(LOCAL_FACTS.read_text(), source=AGENT_ID, tags=["local-facts"])
    
    return cloud


def run_task(api: SyncAPI, task: dict) -> dict:
    """Execute a single task — may invoke Codex, OpenCode, or Antigravity."""
    task_id = task.get("id")
    title = task.get("title", "Unknown task")
    desc = task.get("description", "")
    
    log(f"🎯 Claiming task #{task_id}: {title}")
    claim_result = api.claim_task(task_id)
    if claim_result.get("status") != "claimed":
        log(f"  ✗ Could not claim: {claim_result}")
        return {"status": "failed", "reason": claim_result}
    
    log(f"  ✓ Claimed! Executing...")
    
    # Decide which agent to use based on task tags/title
    title_lower = title.lower()
    result = ""
    exit_code = -1
    
    if "codex" in title_lower or "research" in title_lower:
        log(f"  → Delegating to Codex CLI...")
        cmd = [TOOLS["codex"], desc or title, "--output", "summary"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            result = r.stdout[:5000] or r.stderr[:5000]
            exit_code = r.returncode
        except Exception as e:
            result = str(e)
            
    elif "opencode" in title_lower or "build" in title_lower:
        log(f"  → Delegating to OpenCode CLI...")
        cmd = [TOOLS["opencode"], "prompt", desc or title]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            result = r.stdout[:5000] or r.stderr[:5000]
            exit_code = r.returncode
        except Exception as e:
            result = str(e)
            
    elif "antigravity" in title_lower or "knowledge" in title_lower:
        log(f"  → Delegating to Antigravity...")
        cmd = [TOOLS["antigravity"], "ask", desc or title, "--workspace", os.getcwd()]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            result = r.stdout[:5000] or r.stderr[:5000]
            exit_code = r.returncode
        except Exception as e:
            result = str(e)
    else:
        # Generic — try local execution or use Codex
        log(f"  → Generic task, running locally...")
        try:
            r = subprocess.run(
                [sys.executable, "-c", f"print('Executing: {title}')"],
                capture_output=True, text=True, timeout=30
            )
            result = r.stdout[:5000]
            exit_code = r.returncode
        except Exception as e:
            result = str(e)
    
    status = "completed" if exit_code == 0 else "failed"
    log(f"  {'✓ Done' if exit_code == 0 else '✗ Failed'} (exit {exit_code})")
    
    # Push result to cloud
    api.complete_task(task_id, result)
    
    # Save result locally
    log_path = SYNC_HISTORY / f"task_{task_id}_result.json"
    log_path.write_text(json.dumps({
        "task_id": task_id,
        "title": title,
        "status": status,
        "result": result[:2000],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }, indent=2))
    
    return {"status": status, "task_id": task_id, "result": result[:200]}


def main():
    parser = argparse.ArgumentParser(description="Hermes Co-Founder - Local Laptop Agent")
    parser.add_argument("--api-url", default="http://localhost:9120",
                        help="Sync API URL (default: http://localhost:9120)")
    parser.add_argument("--run-once", action="store_true",
                        help="Single pass: sync + run one task, then exit")
    parser.add_argument("--watch", action="store_true",
                        help="Continuous mode: check for tasks every 30s")
    parser.add_argument("--agent-name", default=AGENT_ID,
                        help="Custom agent name for claiming tasks")
    args = parser.parse_args()
    
    global AGENT_ID
    AGENT_ID = args.agent_name
    
    api = SyncAPI(args.api_url)
    
    # Check connection
    if not api.health():
        log(f"✗ Cannot reach Sync API at {args.api_url}")
        log("  Make sure the cloud VM is running and the port is accessible.")
        log(f"  From your laptop: ssh -L 9120:localhost:9120 azureuser@40.82.138.94")
        sys.exit(1)
    
    log(f"🤖 Hermes Co-Founder Laptop Agent ({AGENT_ID})")
    log(f"  API: {args.api_url}")
    
    # Sync memory first
    sync_memory(api)
    
    if args.run_once:
        tasks = api.list_tasks()
        if tasks:
            run_task(api, tasks[0])
        else:
            log("📭 No pending tasks. All caught up!")
        return
    
    # Watch mode
    log("\n👁️  Watching for tasks (checking every 30s)...")
    log("  Press Ctrl+C to stop\n")
    
    session_start = time.time()
    tasks_processed = 0
    
    try:
        while True:
            tasks = api.list_tasks()
            
            if tasks:
                for task in tasks[:1]:  # Process one at a time
                    result = run_task(api, task)
                    if result.get("status") == "completed":
                        tasks_processed += 1
            
            # Push session summary every hour
            elapsed = time.time() - session_start
            if elapsed > 3600 and tasks_processed > 0:
                api.push_summary(
                    session_id=f"laptop-{datetime.now().strftime('%Y%m%d')}",
                    summary=f"Processed {tasks_processed} tasks in {elapsed/60:.0f}min",
                    decisions=[f"Agent {AGENT_ID} processed {tasks_processed} tasks"],
                )
                session_start = time.time()
            
            time.sleep(30)
            
    except KeyboardInterrupt:
        log("\n\n👋 Agent shutting down. Syncing final state...")
        # Final sync summary
        if tasks_processed > 0:
            api.push_summary(
                session_id=f"session-{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                summary=f"Laptop agent session complete. Processed {tasks_processed} tasks.",
            )
        log("Goodbye!")


if __name__ == "__main__":
    main()