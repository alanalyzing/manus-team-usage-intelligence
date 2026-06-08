#!/usr/bin/env python3
"""
Step 1: Fetch full team member list using a Team User Management compliance key (tum_).
Usage: python step1_team_members.py <tum_key>
Output: Prints a Markdown table and saves results to team_members.json
"""
import sys
import json
import requests

def fetch_team_members(tum_key: str) -> list:
    url = "https://api.manus.im/v2/team.user.list"
    headers = {"X-API-Key": tum_key}
    members = []
    cursor = None
    while True:
        params = {"limit": 100}
        if cursor:
            params["cursor"] = cursor
        r = requests.get(url, headers=headers, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        if not data.get("ok"):
            raise RuntimeError(f"API error: {data.get('error')}")
        members.extend(data.get("data", []))
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
    return members

def main():
    if len(sys.argv) < 2:
        print("Usage: python step1_team_members.py <tum_key>")
        sys.exit(1)
    tum_key = sys.argv[1]
    members = fetch_team_members(tum_key)

    # Save JSON
    with open("team_members.json", "w") as f:
        json.dump(members, f, indent=2)

    # Print Markdown table
    print(f"\nFound {len(members)} team member(s):\n")
    print("| # | Name | Email | Role | Status | Team User ID |")
    print("|---|------|-------|------|--------|--------------|")
    for i, m in enumerate(members, 1):
        name = m.get("name") or m.get("display_name") or "*(no name)*"
        email = m.get("email", "")
        role = m.get("role", "")
        status = m.get("status", "")
        uid = m.get("team_user_id") or m.get("user_id") or ""
        print(f"| {i} | {name} | {email} | {role} | {status} | {uid} |")

    print("\nSaved to team_members.json")

if __name__ == "__main__":
    main()
