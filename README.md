# StudioFlow — Client Project Lifecycle Manager

A client portal for Willow & Ink Studio, a branding and graphic design
agency, built with Python, Flask, and SQLite. It runs the whole client
relationship in one place, from the welcome packet to the 90-day follow-up,
so no project depends on memory, scattered messages, or goodwill.

![StudioFlow project dashboard](screenshot.png)

## What the client gets

- **A clear start.** A welcome packet and a short questionnaire (goal,
  audience, known needs) go out as soon as the client says yes. Kickoff
  stays locked until the contract is signed, the deposit is paid, and
  access and files are received. No deposit, no work. That protects both
  sides.
- **Work in phases, with sign-off.** Discovery & Concepts, Design & Build,
  Review & Delivery. A phase only closes with the client's written
  approval, and every deadline carries a 2-day buffer stated up front.
- **Revisions with a limit, agreed before starting.** Each project shows
  "revision 1 of 2 included". Past the limit, the portal prompts a fixed
  price for one extra round, agreed in writing first. No endless rounds,
  no surprise bills.
- **Early warning on difficult projects.** Price pressure, unclear
  expectations, irregular replies, boundary pushing, repeated free-work
  requests, and an unpaid deposit are scored as low, watch, or high risk,
  with the next move spelled out while walking away is still cheap.
- **A delivery package, not scattered files.** Final files, source files,
  a short usage guide, and a wrap-up summary of what was delivered and
  what support is included (small fixes for 14 days). Testimonial
  questions and a referral link go out at delivery, while the client is
  happiest, and follow-ups are booked at 30 and 90 days.
- **Add-ons only when they fit.** An extra service is recommended only
  after delivery, and only if the client's own questionnaire named that
  need. Nothing documented, nothing pitched.

## What's included / not included

Included: onboarding checklist, phased dashboard, approval history,
revision counter, risk check, delivery summary, testimonial collection,
referral and follow-up tracking, need-based add-on suggestions.

Not included: online payments, email sending, and user accounts. Those
plug in per client when the studio is ready for them.

## Run it

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000. Demo projects are created on first run:
one healthy project mid-flight, one high-risk client spotted before work
starts, and one delivered project with its follow-ups and fitting add-on.

## Tests

```bash
python tests/test_studioflow.py
```

22 tests cover the onboarding gate, the deposit gate, phase sign-off,
the revision limit, buffer days, red-flag scoring, 30/90-day follow-ups,
need-based add-ons, storage round-trips, and the full web flow.

## Project layout

- `logic.py` — the client-handling rules as pure, testable functions.
- `store.py` — SQLite storage and demo data.
- `app.py` — Flask routes and pages (dashboard, onboarding, project).
- `tests/test_studioflow.py` — the test suite above.

Built by Mohamed Waleed as a portfolio project for small-business web
work: Python backends, client portals, dashboards, and workflow logic.
Want something like this for your business? The next step is one short
message describing your process, and you get a fixed price and start date
in writing before anything begins.
