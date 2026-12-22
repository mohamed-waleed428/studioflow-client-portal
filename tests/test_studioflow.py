"""Run with: python tests/test_studioflow.py"""
import os
import sys
import tempfile
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import logic
import store

PASSED = 0


def check(name, condition):
    global PASSED
    assert condition, f"FAILED: {name}"
    PASSED += 1
    print(f"ok - {name}")


def base(**over):
    project = {
        "client": "Test Bakery", "title": "Brand identity",
        "goal": "Win shelf space", "audience": "Families", "needs": "print",
        "welcome_sent": 1, "contract_signed": 1, "deposit_paid": 1,
        "access_ready": 1, "kickoff_date": "2026-12-23",
        "phase": 1, "phase_approved": 0, "revisions_used": 0,
        "revision_limit": 2, "delivered_on": "",
    }
    project.update(over)
    return project


# Onboarding gate: no deposit or no questionnaire means no kickoff.
check("complete onboarding is ready for kickoff", logic.ready_for_kickoff(base()))
check("missing deposit blocks kickoff",
      not logic.ready_for_kickoff(base(deposit_paid=0)))
check("unanswered questionnaire blocks kickoff",
      not logic.ready_for_kickoff(base(goal="", audience="")))

# Deposit gate + sign-off before a phase can close.
ok, _ = logic.can_advance_phase(base(phase_approved=1))
check("signed-off phase can advance", ok)
ok, why = logic.can_advance_phase(base(phase_approved=0))
check("no sign-off, no advance", not ok and "sign-off" in why)
ok, why = logic.can_advance_phase(base(phase_approved=1, deposit_paid=0))
check("no deposit, no work", not ok and "deposit" in why.lower())

# Revisions are counted; past the limit becomes a paid extra round.
allowed, msg = logic.request_revision(base(revisions_used=1))
check("revision inside the limit is allowed", allowed and "2 of 2" in msg)
allowed, msg = logic.request_revision(base(revisions_used=2))
check("revision past the limit is a paid offer",
      not allowed and "extra round" in msg)

# Buffer days are built into the deadline up front.
check("phase deadline includes the buffer",
      logic.phase_deadline(date(2026, 12, 22), 5) == date(2026, 12, 29))

# Red flags score into low / watch / high, unpaid deposit counts.
check("clean client is low risk", logic.risk_level(base())[0] == "low")
check("two flags means stronger terms",
      logic.risk_level(base(price_pressure=1, unclear=1))[0] == "watch")
check("four flags means walk away",
      logic.risk_level(base(price_pressure=1, unclear=1, free_work=1,
                            deposit_paid=0))[0] == "high")

# Follow-ups land exactly 30 and 90 days after delivery.
d30, d90 = logic.follow_up_dates(date(2026, 12, 22))
check("30/90-day follow-ups", (d30, d90) == (date(2027, 1, 21), date(2027, 3, 22)))

# Upsell only after delivery and only for a documented need.
check("no add-on before delivery", logic.recommended_addons(base()) == [])
offers = logic.recommended_addons(base(delivered_on="2026-12-22"))
check("documented need gets exactly one fitting offer",
      len(offers) == 1 and offers[0][0] == "Print-ready brand pack")
check("no documented need, no pitch",
      logic.recommended_addons(base(delivered_on="2026-12-22", needs="")) == [])

# Delivery summary carries package, support and follow-up dates.
summary = "\n".join(logic.delivery_summary(base(delivered_on="2026-12-22")))
check("wrap-up summary is complete",
      "source files" in summary and "2027-01-21" in summary
      and "Referral" in summary)

# Storage round-trip on a throwaway database.
with tempfile.TemporaryDirectory() as tmp:
    db = os.path.join(tmp, "test.db")
    pid = store.create_project(base(), db_path=db)
    loaded = store.get_project(pid, db_path=db)
    check("project survives a storage round-trip",
          loaded["client"] == "Test Bakery" and loaded["revision_limit"] == 2)
    store.update_project(pid, {"revisions_used": 2}, db_path=db)
    check("updates persist",
          store.get_project(pid, db_path=db)["revisions_used"] == 2)

# Full web flow through the Flask test client.
import app as webapp  # noqa: E402

client = webapp.app.test_client()
check("dashboard loads", client.get("/").status_code == 200)
check("new-client form loads", client.get("/new").status_code == 200)
resp = client.post("/new", data={
    "client": "Flow Test Cafe", "title": "Brand identity",
    "goal": "Fill mornings", "audience": "Commuters",
    "budget": "20000", "revision_limit": "2", "needs": ["social"],
}, follow_redirects=True)
check("onboarding creates a project page",
      resp.status_code == 200 and b"Flow Test Cafe" in resp.data
      and b"Onboarding checklist" in resp.data)

print(f"\n{PASSED} tests passed")
