# Manus Compliance API — Known Quirks & Limitations

## Base URLs (critical — do not mix up)

| API family | Base URL |
|---|---|
| Enterprise / Compliance APIs (`tum_`, `lh_` keys) | `https://api.manus.im` |
| Standard Manus API (`sk-` keys) | `https://api.manus.ai` |

Mixing these up returns `invalid api key` or `not_found` errors.

## Authentication Headers

| Key prefix | Header name | Example |
|---|---|---|
| `tum_` (Team user management) | `X-API-Key` | `X-API-Key: tum_xxx` |
| `lh_` (e-Discovery & legal hold) | `X-API-Key` | `X-API-Key: lh_xxx` |
| `sk-` (Standard API) | `x-manus-api-key` | `x-manus-api-key: sk-xxx` |

Note the case difference: Enterprise uses `X-API-Key`; Standard uses `x-manus-api-key`.

## Step 1 — Team User List

- Endpoint: `GET https://api.manus.im/v2/team.user.list`
- Supports cursor pagination (`limit` max 100)
- Returns `team_user_id`, `email`, `name`, `role`, `status`
- Users with `natalie@`-style accounts may return `ENTERPRISE_USER_NOT_FOUND` in export step if not fully provisioned

## Step 2 — Prompt Export

- Endpoint flow: `enterprise.export.create` → poll `enterprise.export.detail` → `enterprise.export.downloadUrl` → download ZIP
- Export scope `FULL` includes all session data; `TASKS_WITH_ATTACHMENTS` adds file attachments
- Poll interval: 5 seconds; typical completion: 30–120 seconds per user
- ZIP contains one folder per task, each with a `session_info.json`
- User prompts are events with `role: "user"` and `event_type: "user_message"`
- Users not found in the enterprise system return error code `ENTERPRISE_USER_NOT_FOUND` — skip gracefully

## Step 3 — Credits

- Endpoint: `GET https://api.manus.ai/v2/usage.teamLog`
- Returns **total credits per user** for the date range — NOT per-task breakdown
- **T+1 latency on Enterprise plans**: today's usage is visible the next day
- `sort_by` options: `task_count` (default) or `credits`
- Per-task credits are only available via `task.list` / `usage.list` for the **key owner's own tasks**
- No admin-level per-task credit endpoint exists for other users' tasks as of June 2026

## Key Prefixes Quick Reference

| Purpose | Prefix | Where to create |
|---|---|---|
| Team user management | `tum_` | Settings → Compliance API → Team user management |
| e-Discovery & legal hold | `lh_` | Settings → Compliance API → e-Discovery & legal hold |
| Standard API (credits) | `sk-` | Settings → Integrations → Build with Manus API |
