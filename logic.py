"""Pure client-lifecycle rules for StudioFlow. No web or database code here,
so every rule can be unit-tested on its own.

The rules encode a professional freelance workflow:
- onboarding is a checklist that must finish before kickoff,
- work moves in phases and each phase needs client sign-off,
- revisions are a limited, counted resource,
- red-flag behaviour is scored early, while it is still cheap to act,
- delivery comes with 30/90-day follow-ups,
- an add-on is only recommended when it matches a documented client need.
"""
from datetime import date, timedelta

PHASES = ["Discovery & Concepts", "Design & Build", "Review & Delivery"]
BUFFER_DAYS = 2  # built into every phase deadline

# Add-on catalogue: only ever offered when the client's own questionnaire
# named the matching need. No need on record, no offer.
ADDONS = {
    "social": ("Social media starter kit", 4500,
               "Templates sized for the channels the client already posts on."),
    "print": ("Print-ready brand pack", 3000,
              "Business cards, signage and packaging files from the approved brand."),
    "website": ("One-page launch site", 9000,
                "A simple page that puts the new brand in front of customers."),
    "training": ("Team handover session", 2000,
                 "A recorded walkthrough so the client's team can use the files."),
}

RED_FLAG_LABELS = {
    "price_pressure": "Pushy on prices before scope is agreed",
    "unclear": "Expectations still unclear",
    "slow_replies": "Unreliable or irregular communication",
    "boundary": "Messages outside agreed hours / boundaries",
    "free_work": "Keeps asking for extra work for free",
    "no_deposit": "Has not paid the deposit",
}


def onboarding_steps(project):
    """Ordered onboarding checklist. Kickoff is locked until every step
    before it is done: welcome packet, questionnaire, contract + invoice,
    access setup, then the kickoff call."""
    return [
        ("Welcome packet sent", bool(project.get("welcome_sent"))),
        ("Questionnaire answered (goal + audience)",
         bool(project.get("goal")) and bool(project.get("audience"))),
        ("Contract signed", bool(project.get("contract_signed"))),
        ("Deposit invoice paid", bool(project.get("deposit_paid"))),
        ("Access & files received", bool(project.get("access_ready"))),
        ("Kickoff call booked", bool(project.get("kickoff_date"))),
    ]


def ready_for_kickoff(project):
    """Everything except the kickoff booking itself must be complete."""
    return all(done for _, done in onboarding_steps(project)[:-1])


def phase_deadline(start, phase_days):
    """Phase deadline with the buffer built in, stated up front so a small
    slip never becomes a missed promise."""
    return start + timedelta(days=phase_days + BUFFER_DAYS)


def can_advance_phase(project):
    """A phase only closes with written client sign-off, and work never
    starts before contract + deposit (the deposit gate)."""
    if not project.get("contract_signed") or not project.get("deposit_paid"):
        return False, "Contract and deposit come before any work starts."
    if not project.get("phase_approved"):
        return False, "Waiting for the client's sign-off on this phase."
    if project.get("phase", 1) >= len(PHASES):
        return False, "This is the final phase; deliver instead."
    return True, "Signed off. Move to the next phase."


def request_revision(project):
    """Revisions are counted against a limit agreed at the start.
    Returns (allowed, message). Past the limit the reply is a paid
    extra round, quoted before any work, never silent free work."""
    used = project.get("revisions_used", 0)
    limit = project.get("revision_limit", 2)
    if used < limit:
        return True, f"Revision {used + 1} of {limit} included in the agreement."
    return False, (f"All {limit} included revision rounds are used. "
                   "Offer one extra round at a fixed price, agreed in writing first.")


def red_flags(project):
    flags = [key for key in RED_FLAG_LABELS
             if key != "no_deposit" and project.get(key)]
    if not project.get("deposit_paid"):
        flags.append("no_deposit")
    return flags


def risk_level(project):
    """0-1 flags: proceed. 2-3: proceed only with stronger terms.
    4+: restructure the deal or walk away while it is still cheap."""
    count = len(red_flags(project))
    if count <= 1:
        return "low", "Proceed with the normal agreement."
    if count <= 3:
        return "watch", "Proceed only with a deposit, written scope and a named decision-maker."
    return "high", "Restructure the deal (smaller paid first step) or walk away."


def follow_up_dates(delivered_on):
    """Check in at 30 and 90 days instead of disappearing after delivery."""
    return delivered_on + timedelta(days=30), delivered_on + timedelta(days=90)


def recommended_addons(project):
    """Upsell properly: an add-on appears only when the client's own
    questionnaire documented that need, and only after delivery, when
    trust is highest. Otherwise the list is empty on purpose."""
    if not project.get("delivered_on"):
        return []
    needs = {n.strip() for n in (project.get("needs") or "").split(",") if n.strip()}
    return [(name, price, why) for key, (name, price, why) in ADDONS.items()
            if key in needs]


def delivery_summary(project):
    """The wrap-up message content: what was delivered, what support is
    included, and the exact follow-up dates. Sent at delivery, while the
    client is happiest, together with the testimonial questions."""
    delivered = project.get("delivered_on")
    if isinstance(delivered, str):
        delivered = date.fromisoformat(delivered)
    lines = [
        f"Project: {project.get('title')} for {project.get('client')}",
        f"Delivered: {delivered.isoformat() if delivered else 'not yet'}",
        "Package: final files, source files, a short usage guide, and this summary.",
        "Support: small fixes for 14 days after delivery are included.",
    ]
    if delivered:
        d30, d90 = follow_up_dates(delivered)
        lines.append(f"Follow-ups booked: {d30.isoformat()} and {d90.isoformat()}.")
    lines.append("Referral: share your referral link and a friend gets a free brand review.")
    return lines


TESTIMONIAL_QUESTIONS = [
    "What problem were you trying to solve when you hired the studio?",
    "What changed for your business after delivery?",
    "What was working with the studio like, day to day?",
]
