# Manus Team Usage Intelligence

A [Manus Skill](https://manus.im) that helps team admins understand how their team is using Manus — who is active, what type of work they are doing, how many credits they consume, and whether usage is aligned with work purposes.

## What it does

- **Step 1** — Fetches the full team member list and lets you confirm the scope (all users or a subset) before proceeding
- **Step 2** — Exports each user's conversation history and presents it as a per-user table with AI-generated work type, summary, and category columns alongside every prompt
- **Step 3** — Fetches total credit consumption per user and flags heavy consumers, inactive members, and usage efficiency patterns

## Prerequisites

Three API keys are required, each from a different settings page in Manus:

| Step | Key prefix | Where to create |
|---|---|---|
| 1 | `tum_` | Settings → Compliance API → Team user management |
| 2 | `lh_` | Settings → Compliance API → e-Discovery & legal hold |
| 3 | `sk-` | Settings → Integrations → Build with Manus API |

Steps 1 and 2 require an **Enterprise plan**. Step 3 works on any **Team plan**.

## Installation

1. Download or clone this repository
2. Place the folder in your Manus skills directory (`~/skills/manus-team-usage-intelligence/`)
3. The skill will automatically trigger when you ask Manus to review team usage, check what your team is working on, or analyse credit consumption

## Files

```
manus-team-usage-intelligence/
├── SKILL.md                        # Core skill instructions (read by Manus)
├── references/
│   └── api_notes.md                # API quirks, base URLs, auth headers, known limitations
└── scripts/
    ├── step1_team_members.py       # Fetch full team member list with pagination
    ├── step2_export_prompts.py     # Full async export pipeline (create → poll → download → parse)
    └── step3_credits.py            # Fetch total credit consumption per user via usage.teamLog
```

## Example prompts

- *"Show me what my team has been working on in the past 3 months"*
- *"Who is consuming the most credits and what are they using Manus for?"*
- *"Run the team usage review for just alice@company.com and bob@company.com"*
- *"Are my team members using Manus for work or personal tasks?"*
