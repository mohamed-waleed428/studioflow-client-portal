"""StudioFlow — client project lifecycle manager for Willow & Ink Studio.

One portal that runs the whole client relationship the professional way:
onboarding checklist before kickoff, phased work with sign-off, counted
revisions, red-flag scoring, an organised delivery package with
testimonial + referral + 30/90-day follow-ups, and add-on offers that
only appear when the client's own questionnaire asked for that need.
"""
from datetime import date

from flask import Flask, abort, redirect, render_template_string, request, url_for

import logic
import store

app = Flask(__name__)

BASE = """
<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} · StudioFlow</title>
<style>
:root{--ink:#23201c;--paper:#faf6ef;--accent:#8a4b2a;--line:#e3d8c8;--ok:#2e7d4f;--warn:#b07d10;--bad:#b23a2e}
*{box-sizing:border-box}body{margin:0;font-family:Georgia,serif;background:var(--paper);color:var(--ink)}
header{background:var(--ink);color:#f5ead9;padding:18px 28px;display:flex;justify-content:space-between;align-items:center}
header a{color:#f5ead9;text-decoration:none}header .brand{font-size:22px;letter-spacing:.5px}
header nav a{margin-left:18px;font-size:15px;opacity:.9}
main{max-width:980px;margin:28px auto;padding:0 20px 60px}
a{color:var(--accent)}h1{font-size:30px;margin:6px 0 4px}h2{font-size:20px;margin:26px 0 10px}
.sub{color:#6b6257;margin:0 0 20px}
.card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:14px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.badge{display:inline-block;padding:2px 10px;border-radius:20px;font-size:13px;border:1px solid var(--line)}
.low{color:var(--ok);border-color:var(--ok)}.watch{color:var(--warn);border-color:var(--warn)}.high{color:var(--bad);border-color:var(--bad)}
ul.check{list-style:none;padding:0;margin:0}ul.check li{padding:6px 0;border-bottom:1px dashed var(--line)}
.done{color:var(--ok)}.todo{color:#9a8f7d}
button,.btn{background:var(--accent);color:#fff;border:0;border-radius:8px;padding:9px 16px;font-size:15px;cursor:pointer;text-decoration:none;display:inline-block}
button.ghost{background:#fff;color:var(--accent);border:1px solid var(--accent)}
input,textarea,select{width:100%;padding:9px;border:1px solid var(--line);border-radius:8px;margin:4px 0 14px;font:inherit}
label{font-size:14px;color:#554c40}.flash{background:#f3e8d8;border:1px solid var(--line);border-radius:8px;padding:12px 16px}
small{color:#6b6257}table{width:100%;border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid var(--line);text-align:left}
</style></head><body>
<header><a class="brand" href="/">Willow &amp; Ink Studio · StudioFlow</a>
<nav><a href="/">Projects</a><a href="/new">New client</a></nav></header>
<main>{% if msg %}<p class="flash">{{ msg }}</p>{% endif %}{{ body|safe }}</main>
</body></html>
"""


def page(title, body, msg=""):
    return render_template_string(BASE, title=title, body=body, msg=msg)


def esc(text):
    return (str(text or "").replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


@app.route("/")
def dashboard():
    projects = store.list_projects()
    cards = []
    for p in projects:
        level, advice = logic.risk_level(p)
        steps = logic.onboarding_steps(p)
        done = sum(1 for _, d in steps if d)
        status = ("Delivered " + p["delivered_on"]) if p["delivered_on"] else \
            f"Phase {p['phase']} of {len(logic.PHASES)}: {logic.PHASES[p['phase']-1]}"
        cards.append(f"""
        <div class="card"><h2 style="margin-top:0"><a href="/project/{p['id']}">
        {esc(p['client'])}</a></h2>
        <p>{esc(p['title'])}<br><small>{status} · onboarding {done}/{len(steps)} ·
        revisions {p['revisions_used']}/{p['revision_limit']}</small></p>
        <span class="badge {level}">client risk: {level}</span>
        <p><small>{esc(advice)}</small></p></div>""")
    body = f"""<h1>Client projects</h1>
    <p class="sub">Every project runs the same way: onboarding first, phased
    work with sign-off, counted revisions, and a delivery package that
    brings clients back.</p><div class="grid">{''.join(cards)}</div>"""
    return page("Projects", body, request.args.get("msg", ""))


@app.route("/new", methods=["GET", "POST"])
def new_project():
    if request.method == "POST":
        form = request.form
        pid = store.create_project({
            "client": form["client"].strip(), "title": form["title"].strip(),
            "email": form.get("email", "").strip(),
            "goal": form.get("goal", "").strip(),
            "audience": form.get("audience", "").strip(),
            "needs": ",".join(form.getlist("needs")),
            "budget": int(form.get("budget") or 0),
            "welcome_sent": 1,
            "revision_limit": int(form.get("revision_limit") or 2),
        })
        return redirect(url_for("project", pid=pid,
                                msg="Welcome packet sent. Finish onboarding before kickoff."))
    needs = "".join(
        f'<label><input type="checkbox" name="needs" value="{k}" style="width:auto"> '
        f'{esc(v[0])}</label><br>' for k, v in logic.ADDONS.items())
    body = f"""<h1>New client onboarding</h1>
    <p class="sub">The questionnaire goes out with the welcome packet. The
    answers set the scope, and they are the only reason an add-on is ever
    offered later.</p>
    <form method="post" class="card">
    <label>Client business</label><input name="client" required>
    <label>Project title</label><input name="title" required>
    <label>Email</label><input name="email" type="email">
    <label>In your own words, what are we creating and why? (goal)</label>
    <textarea name="goal" rows="2"></textarea>
    <label>Who is it for? (audience)</label><input name="audience">
    <label>Budget (EGP)</label><input name="budget" type="number" min="0">
    <label>Included revision rounds</label>
    <input name="revision_limit" type="number" min="0" value="2">
    <label>Needs you already know about (only these can become add-ons)</label><br>
    {needs}<br><button type="submit">Send welcome packet &amp; start onboarding</button>
    </form>"""
    return page("New client", body)


@app.route("/project/<int:pid>")
def project(pid):
    p = store.get_project(pid)
    if not p:
        abort(404)
    steps = "".join(
        f'<li class="{"done" if d else "todo"}">{"✓" if d else "○"} {esc(name)}</li>'
        for name, d in logic.onboarding_steps(p))
    flags = logic.red_flags(p)
    level, advice = logic.risk_level(p)
    flag_list = "".join(f"<li>{esc(logic.RED_FLAG_LABELS[f])}</li>" for f in flags) \
        or "<li>None spotted.</li>"
    can, why = logic.can_advance_phase(p)
    rev_ok, rev_msg = logic.request_revision(p)
    addons = logic.recommended_addons(p)
    addon_html = "".join(
        f"<li><strong>{esc(n)}</strong> — {price:,} EGP. {esc(w)}</li>"
        for n, price, w in addons) or \
        "<li>No add-on offered: nothing in the questionnaire asks for one.</li>"
    delivery = ""
    if p["delivered_on"]:
        summary = "<br>".join(esc(line) for line in logic.delivery_summary(p))
        questions = "".join(f"<li>{esc(q)}</li>" for q in logic.TESTIMONIAL_QUESTIONS)
        delivery = f"""<div class="card"><h2>Delivery package &amp; wrap-up</h2>
        <p>{summary}</p>
        <p><strong>Testimonial</strong> (asked at delivery, while it is fresh):</p>
        <ul>{questions}</ul>
        <p>{esc(p['testimonial']) or 'No testimonial yet.'}</p>
        <form method="post" action="/project/{pid}/testimonial">
        <textarea name="testimonial" rows="2" placeholder="Client's words"></textarea>
        <button class="ghost">Save testimonial</button></form></div>"""
    body = f"""
    <h1>{esc(p['client'])}</h1>
    <p class="sub">{esc(p['title'])} · budget {p['budget']:,} EGP ·
    phase {p['phase']} of {len(logic.PHASES)}: {logic.PHASES[p['phase']-1]}</p>

    <div class="card"><h2>Onboarding checklist</h2><ul class="check">{steps}</ul>
    <p><small>{'Ready for kickoff.' if logic.ready_for_kickoff(p) else
    'Kickoff stays locked until contract, deposit and access are done.'}</small></p>
    <form method="post" action="/project/{pid}/onboarding">
    <label><input type="checkbox" name="contract_signed" style="width:auto"
      {'checked' if p['contract_signed'] else ''}> Contract signed</label><br>
    <label><input type="checkbox" name="deposit_paid" style="width:auto"
      {'checked' if p['deposit_paid'] else ''}> Deposit paid</label><br>
    <label><input type="checkbox" name="access_ready" style="width:auto"
      {'checked' if p['access_ready'] else ''}> Access &amp; files received</label><br>
    <label>Kickoff date</label><input name="kickoff_date" type="date"
      value="{esc(p['kickoff_date'])}">
    <button class="ghost">Save onboarding</button></form></div>

    <div class="card"><h2>Phases, sign-off &amp; revisions</h2>
    <p>Phase sign-off: {'received ✓' if p['phase_approved'] else 'waiting'} ·
    revisions used {p['revisions_used']} of {p['revision_limit']} included.</p>
    <p><small>{esc(why)} {esc(rev_msg)}</small></p>
    <form method="post" action="/project/{pid}/approve" style="display:inline">
    <button class="ghost">Record client sign-off</button></form>
    <form method="post" action="/project/{pid}/advance" style="display:inline">
    <button {'disabled' if not can else ''}>Close phase &amp; move on</button></form>
    <form method="post" action="/project/{pid}/revision" style="display:inline">
    <button class="ghost">Log a revision round</button></form>
    <form method="post" action="/project/{pid}/deliver" style="display:inline">
    <button class="ghost">Deliver project</button></form></div>

    <div class="card"><h2>Client risk check</h2>
    <span class="badge {level}">{level}</span> <small>{esc(advice)}</small>
    <ul>{flag_list}</ul></div>

    {delivery}

    <div class="card"><h2>Add-ons that actually fit</h2>
    <p><small>Offered only after delivery, and only for needs the client
    named in the questionnaire. No match, no pitch.</small></p>
    <ul>{addon_html}</ul></div>
    """
    return page(p["client"], body, request.args.get("msg", ""))


@app.route("/project/<int:pid>/onboarding", methods=["POST"])
def onboarding(pid):
    form = request.form
    store.update_project(pid, {
        "contract_signed": 1 if form.get("contract_signed") else 0,
        "deposit_paid": 1 if form.get("deposit_paid") else 0,
        "access_ready": 1 if form.get("access_ready") else 0,
        "kickoff_date": form.get("kickoff_date", ""),
    })
    return redirect(url_for("project", pid=pid, msg="Onboarding updated."))


@app.route("/project/<int:pid>/approve", methods=["POST"])
def approve(pid):
    store.update_project(pid, {"phase_approved": 1})
    return redirect(url_for("project", pid=pid, msg="Sign-off recorded in writing."))


@app.route("/project/<int:pid>/advance", methods=["POST"])
def advance(pid):
    p = store.get_project(pid) or abort(404)
    can, why = logic.can_advance_phase(p)
    if not can:
        return redirect(url_for("project", pid=pid, msg=why))
    store.update_project(pid, {"phase": p["phase"] + 1, "phase_approved": 0})
    return redirect(url_for("project", pid=pid,
                            msg=f"Moved to {logic.PHASES[p['phase']]}."))


@app.route("/project/<int:pid>/revision", methods=["POST"])
def revision(pid):
    p = store.get_project(pid) or abort(404)
    allowed, msg = logic.request_revision(p)
    if allowed:
        store.update_project(pid, {"revisions_used": p["revisions_used"] + 1})
    return redirect(url_for("project", pid=pid, msg=msg))


@app.route("/project/<int:pid>/deliver", methods=["POST"])
def deliver(pid):
    store.update_project(pid, {"delivered_on": date.today().isoformat()})
    return redirect(url_for("project", pid=pid,
                            msg="Delivered. Wrap-up, testimonial questions and "
                                "30/90-day follow-ups are ready below."))


@app.route("/project/<int:pid>/testimonial", methods=["POST"])
def testimonial(pid):
    store.update_project(pid, {"testimonial": request.form.get("testimonial", "").strip()})
    return redirect(url_for("project", pid=pid, msg="Testimonial saved."))


store.init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
