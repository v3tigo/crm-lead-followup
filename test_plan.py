import pathlib
from datetime import date

import pytest

from lead_followup.plan import build_plan, read_leads, summary

LEADS = pathlib.Path(__file__).parent.parent / "samples" / "leads.csv"
TODAY = date(2026, 12, 29)

@pytest.fixture
def plans():
    return {p.lead_id: p for p in build_plan(read_leads(str(LEADS)), TODAY)}

def test_new_lead_gets_first_draft(plans):
    assert plans["L1"].action == "send_draft"
    assert "Amara" in plans["L1"].draft

def test_missing_email_goes_to_review(plans):
    assert plans["L4"].action == "review"

def test_duplicate_email_is_flagged_case_insensitive(plans):
    assert plans["L6"].action == "review"
    assert plans["L6"].reason == "duplicate email in this list"

def test_closed_deal_is_skipped(plans):
    assert plans["L5"].action == "none"

def test_stalled_lead_stops_after_three_touches(plans):
    assert plans["L3"].action == "review"

def test_recent_contact_waits(plans):
    assert plans["L7"].action == "wait"

def test_old_contact_gets_second_draft(plans):
    assert plans["L2"].action == "send_draft"
    assert "following up" in plans["L2"].draft

def test_nothing_is_sent_and_summary_counts(plans):
    assert summary(list(plans.values())) == {
        "send_draft": 2, "review": 3, "none": 1, "wait": 1}
