#!/usr/bin/env python3
"""
Step 2: Export prompts for all team members using an e-Discovery & legal hold key (lh_).
Usage: python step2_export_prompts.py <lh_key> <start_date> <end_date> [emails...]
  start_date / end_date: ISO format, e.g. 2026-03-05
  emails: optional space-separated list; defaults to all users in team_members.json
Output: per-user JSON files in ./exports/<email>/ and a summary prompts.json
"""
import sys
import json
import time
import zipfile
import os
import requests
from pathlib import Path
from datetime import datetime, timezone

BASE = "https://api.manus.im"

def create_export(lh_key, email, start_iso, end_iso):
    r = requests.post(f"{BASE}/v2/enterprise.export.create",
                      headers={"X-API-Key": lh_key},
                      json={"user": email, "scope": "FULL",
                            "start_time": start_iso, "end_time": end_iso},
                      timeout=30)
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"export.create error for {email}: {data.get('error')}")
    return data["export_id"]

def poll_export(lh_key, export_id, max_wait=300):
    for _ in range(max_wait // 5):
        r = requests.get(f"{BASE}/v2/enterprise.export.detail",
                         headers={"X-API-Key": lh_key},
                         params={"export_id": export_id}, timeout=30)
        r.raise_for_status()
        data = r.json()
        status = data.get("status", "")
        if status == "EXPORT_STATUS_COMPLETED":
            return True
        if status in ("EXPORT_STATUS_FAILED", "EXPORT_STATUS_CANCELLED"):
            return False
        time.sleep(5)
    return False

def get_download_url(lh_key, export_id):
    r = requests.get(f"{BASE}/v2/enterprise.export.downloadUrl",
                     headers={"X-API-Key": lh_key},
                     params={"export_id": export_id}, timeout=30)
    r.raise_for_status()
    data = r.json()
    return data.get("download_url") or data.get("url")

def extract_prompts_from_zip(zip_path, out_dir):
    """Extract session_info.json files and parse user prompts from each session."""
    sessions = []
    with zipfile.ZipFile(zip_path) as zf:
        for name in zf.namelist():
            if name.endswith("session_info.json"):
                with zf.open(name) as f:
                    session = json.load(f)
                prompts = []
                for event in session.get("events", []):
                    if event.get("event_type") in ("user_message", "message") and \
                       event.get("role") == "user":
                        content = event.get("content") or event.get("text") or ""
                        if content:
                            prompts.append(content)
                sessions.append({
                    "task_id": session.get("session_id") or session.get("task_id", ""),
                    "title": session.get("title", ""),
                    "created_at": session.get("created_at", ""),
                    "prompts": prompts
                })
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(out_dir) / "sessions.json"
    with open(out_path, "w") as f:
        json.dump(sessions, f, indent=2, ensure_ascii=False)
    return sessions

def main():
    if len(sys.argv) < 4:
        print("Usage: python step2_export_prompts.py <lh_key> <start_date> <end_date> [emails...]")
        sys.exit(1)

    lh_key = sys.argv[1]
    start_iso = datetime.fromisoformat(sys.argv[2]).replace(tzinfo=timezone.utc).isoformat()
    end_iso = datetime.fromisoformat(sys.argv[3]).replace(tzinfo=timezone.utc).isoformat()

    # Determine emails
    if len(sys.argv) > 4:
        emails = sys.argv[4:]
    elif Path("team_members.json").exists():
        with open("team_members.json") as f:
            members = json.load(f)
        emails = [m["email"] for m in members if m.get("email")]
    else:
        print("No emails provided and team_members.json not found. Run step1 first.")
        sys.exit(1)

    print(f"Exporting prompts for {len(emails)} user(s) from {start_iso} to {end_iso}...\n")

    all_results = {}
    export_ids = {}

    # Kick off all exports
    for email in emails:
        try:
            eid = create_export(lh_key, email, start_iso, end_iso)
            export_ids[email] = eid
            print(f"  Created export for {email}: {eid}")
        except Exception as e:
            print(f"  SKIP {email}: {e}")

    # Poll and download
    for email, eid in export_ids.items():
        print(f"\nPolling {email} ({eid})...")
        ok = poll_export(lh_key, eid)
        if not ok:
            print(f"  Export failed or timed out for {email}")
            continue
        url = get_download_url(lh_key, eid)
        if not url:
            print(f"  No download URL for {email}")
            continue
        zip_path = f"/tmp/export_{email.replace('@','_at_')}.zip"
        r = requests.get(url, timeout=120)
        with open(zip_path, "wb") as f:
            f.write(r.content)
        out_dir = f"exports/{email.replace('@','_at_')}"
        sessions = extract_prompts_from_zip(zip_path, out_dir)
        all_results[email] = sessions
        print(f"  {len(sessions)} session(s) extracted → {out_dir}/sessions.json")

    with open("prompts.json", "w") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    print("\nAll done. Saved to prompts.json")

if __name__ == "__main__":
    main()
