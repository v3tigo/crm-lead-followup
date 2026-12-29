"""Builds a follow-up plan from a lead list. Never sends anything.

Output per lead: the action to take, the reason, and a draft message for a
human to review. Sending is a separate step that a person triggers.
"""
import csv
from dataclasses import dataclass
from datetime import date

CLOSED = {"won", "lost"}
MAX_TOUCHES = 3


@dataclass
class Plan:
    lead_id: str
    action: str   # send_draft | wait | review | none
    reason: str
    draft: str = ""


def _days(last: str, today: date) -> int | None:
    if not last:
        return None
    return (today - date.fromisoformat(last)).days


def plan_lead(lead: dict, today: date, seen_emails: set[str]) -> Plan:
    lid = lead.get("id", "?")
    email = (lead.get("email") or "").strip().lower()
    stage = (lead.get("stage") or "").strip().lower()
    touches = int(lead.get("touches") or 0)
    if stage in CLOSED:
        return Plan(lid, "none", f"stage is {stage}")
    if not email or "@" not in email:
        return Plan(lid, "review", "missing or invalid email")
    if email in seen_emails:
        return Plan(lid, "review", "duplicate email in this list")
    seen_emails.add(email)
    if touches >= MAX_TOUCHES:
        return Plan(lid, "review", f"{touches} touches with no reply; stop or change approach")
    days = _days(lead.get("last_contact", ""), today)
    wait_days = 2 if touches == 0 else 5
    if days is not None and days < wait_days:
        return Plan(lid, "wait", f"last contact {days} days ago; wait {wait_days}")
    name = (lead.get("name") or "there").split()[0]
    company = lead.get("company") or "your team"
    if touches == 0:
        draft = (f"Hi {name}, thanks for your interest. Would a 15-minute call this week "
                 f"help {company}? Happy to share a short example first.")
    else:
        draft = (f"Hi {name}, following up on my last note. If the timing isn't right, "
                 f"just let me know and I'll stop here.")
    return Plan(lid, "send_draft", f"touch {touches + 1} due", draft)


def build_plan(rows: list[dict], today: date) -> list[Plan]:
    seen: set[str] = set()
    return [plan_lead(r, today, seen) for r in rows]


def read_leads(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summary(plans: list[Plan]) -> dict[str, int]:
    out: dict[str, int] = {}
    for p in plans:
        out[p.action] = out.get(p.action, 0) + 1
    return out
