#!/usr/bin/env python3
"""
Placement Application Tracker
Usage: python tracker.py add --company Google --role SDE --status Applied
       python tracker.py list
       python tracker.py stats
"""
import sys, json, os, argparse
from datetime import datetime

DB_FILE = os.path.expanduser("~/.placement_tracker.json")

def load():
    if os.path.exists(DB_FILE):
        with open(DB_FILE) as f:
            return json.load(f)
    return {"applications": [], "next_id": 1}

def save(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def add(company, role, status):
    data = load()
    app = {
        "id": data["next_id"],
        "company": company,
        "role": role,
        "status": status,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "follow_up": False
    }
    data["applications"].append(app)
    data["next_id"] += 1
    save(data)
    print(f"✅ Added: {company} - {role} ({status})")

def update(app_id, status):
    data = load()
    for app in data["applications"]:
        if app["id"] == app_id:
            app["status"] = status
            app["date"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            save(data)
            print(f"✅ Updated #{app_id} to {status}")
            return
    print(f"❌ Application #{app_id} not found")

def list_apps():
    data = load()
    if not data["applications"]:
        print("📭 No applications yet. Add one with: tracker.py add")
        return
    print(f"\n{'='*60}")
    print(f"📋 PLACEMENT TRACKER ({len(data['applications'])} total)")
    print(f"{'='*60}")
    for app in sorted(data["applications"], key=lambda x: x["date"], reverse=True):
        flag = " ⏰" if app["follow_up"] else ""
        print(f"  #{app['id']} | {app['company']:20s} | {app['role']:20s} | {app['status']:15s} | {app['date']}{flag}")
    print(f"{'='*60}")

def stats():
    data = load()
    apps = data["applications"]
    if not apps:
        print("📭 No applications to analyze")
        return
    
    statuses = {}
    companies = set()
    for app in apps:
        statuses[app["status"]] = statuses.get(app["status"], 0) + 1
        companies.add(app["company"])
    
    print(f"\n{'='*40}")
    print(f"📊 PLACEMENT STATS")
    print(f"{'='*40}")
    print(f"  Total applications: {len(apps)}")
    print(f"  Unique companies:   {len(companies)}")
    print(f"\n  By Status:")
    for s, c in sorted(statuses.items(), key=lambda x: -x[1]):
        bar = "█" * c
        print(f"    {s:15s} : {bar} {c}")
    print(f"{'='*40}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Placement Tracker')
    sub = parser.add_subparsers(dest='command')
    
    p_add = sub.add_parser('add')
    p_add.add_argument('--company', required=True)
    p_add.add_argument('--role', default='SDE')
    p_add.add_argument('--status', default='Applied')
    
    p_up = sub.add_parser('update')
    p_up.add_argument('id', type=int)
    p_up.add_argument('--status', required=True)
    
    sub.add_parser('list')
    sub.add_parser('stats')
    
    args = parser.parse_args()
    if args.command == 'add': add(args.company, args.role, args.status)
    elif args.command == 'update': update(args.id, args.status)
    elif args.command == 'list': list_apps()
    elif args.command == 'stats': stats()
    else: parser.print_help()