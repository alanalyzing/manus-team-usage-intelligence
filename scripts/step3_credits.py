#!/usr/bin/env python3
"""
Step 3: Fetch total credit consumption per user using a Standard Manus API key (sk-).
Uses usage.teamLog — returns one row per user with total credits and task count.
Usage: python step3_credits.py <sk_key> [start_unix_ts] [end_unix_ts]
  Timestamps are optional Unix seconds. Defaults to past 90 days.
Output: Prints a Markdown table and saves to credits.json
"""
import sys
import json
import time
import requests
from datetime import datetime, timezone, timedelta

BASE = "https://api.manus.ai"

def fetch_team_credits(sk_key, start_ts=None, end_ts=None):
    headers = {"x-manus-api-key": sk_key}
    rows = []
    cursor = None
    while True:
        params = {"limit": 100}
        if start_ts:
            params["start_date"] = int(start_ts)
        if end_ts:
            params["end_date"] = int(end_ts)
        if cursor:
            params["cursor"] = cursor
        r = requests.get(f"{BASE}/v2/usage.teamLog", headers=headers,
                         params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        if not data.get("ok"):
            raise RuntimeError(f"API error: {data.get('error')}")
        rows.extend(data.get("data", []))
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
    return rows

def main():
    if len(sys.argv) < 2:
        print("Usage: python step3_credits.py <sk_key> [start_unix_ts] [end_unix_ts]")
        sys.exit(1)

    sk_key = sys.argv[1]
    now = int(time.time())
    start_ts = int(sys.argv[2]) if len(sys.argv) > 2 else now - 90 * 86400
    end_ts   = int(sys.argv[3]) if len(sys.argv) > 3 else now

    start_dt = datetime.fromtimestamp(start_ts, tz=timezone.utc).strftime("%Y-%m-%d")
    end_dt   = datetime.fromtimestamp(end_ts,   tz=timezone.utc).strftime("%Y-%m-%d")

    print(f"Fetching team credit usage from {start_dt} to {end_dt}...\n")
    rows = fetch_team_credits(sk_key, start_ts, end_ts)

    # Save JSON
    with open("credits.json", "w") as f:
        json.dump(rows, f, indent=2)

    # Print Markdown table
    total_credits = sum(r.get("credits", 0) for r in rows)
    total_tasks   = sum(r.get("task_count", 0) for r in rows)

    print(f"| # | Name | Email | Tasks | Total Credits | Avg Credits/Task |")
    print(f"|---|------|-------|-------|---------------|------------------|")
    for i, r in enumerate(rows, 1):
        name    = r.get("user_name", "")
        email   = r.get("email", "")
        tasks   = r.get("task_count", 0)
        credits = r.get("credits", 0)
        avg     = f"~{credits // tasks}" if tasks else "—"
        print(f"| {i} | {name} | {email} | {tasks} | {credits:,} | {avg} |")

    print(f"| | **Team Total** | | **{total_tasks}** | **{total_credits:,}** | |")
    print(f"\nNote: credits data has T+1 latency on Enterprise plans (today's data visible tomorrow).")
    print("Saved to credits.json")

if __name__ == "__main__":
    main()
