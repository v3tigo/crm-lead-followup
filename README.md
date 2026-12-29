# CRM Lead Follow-up Planner (prototype)

Reads a lead list and decides the next action for each lead: send a first or second follow-up draft, wait, review by hand, or do nothing. It drafts messages for a person to review. **It never sends anything.**

**Status: 8 tests pass on sample leads. Not connected to any CRM yet.**

## Rules
| Situation | Action |
|---|---|
| Deal won or lost | none |
| Missing or invalid email | review |
| Duplicate email (case-insensitive) | review |
| Three or more touches with no reply | review: stop or change approach |
| Last contact less than 2 days ago (first touch), or 5 days (second touch) | wait |
| First touch due | draft first follow-up |
| Second touch due | draft second follow-up |

## Run it
```bash
pip install -e ".[dev]"
PYTHONPATH=src pytest -v
PYTHONPATH=src python -m lead_followup.cli --input samples/leads.csv --today 2026-12-29
```
Output: `followup_plan.csv`, with the action, reason and draft for each lead.

## What is not built yet
- A CRM connection (HubSpot or other). Input is a CSV only.
- Sending. This is deliberately left to a person.
- Measuring replies. The "touches" count is typed in, not tracked automatically.

## Limits
- The draft wording is simple and generic. A person should edit each message.
- Rules are fixed (2 and 5 days, 3 touches). Real sales teams need tuning.
- Dates must be in ISO format (YYYY-MM-DD).
- No consent or unsubscribe handling yet. Don't send to real leads without it.

## Test data
`samples/leads.csv` is invented.
