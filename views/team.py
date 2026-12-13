"""Team page (only the team account sees it): invite testers, see how testing is going,
read feedback, and reset the demo data."""

import csv
import io

import streamlit as st

from core import data, poster, seed, ui

DEMO = {"hala@demo.ae", "sara@demo.ae"}
users = data.users()
testers = [u for u in users if u["role"] == "customer" and u["contact"] not in DEMO]
adoptions = data.adoptions()
new_ad = [a for a in adoptions if a["buyer_contact"] not in DEMO and a["id"] > 20]
fb = data.feedback()
rated = [f["stars"] for f in fb if f.get("stars")]
seen = sum(len(a.get("journey", [])) for a in new_ad)

ui.screen_title("Team dashboard", "Only your team sees this page. Use it to invite testers and see how testing is going.",
                kicker="Ctrl + Green")

# ---- invite ----
ui.section("Invite testers")
link = ui.app_url()
with st.container(key="card_invite"):
    c1, c2 = st.columns([1, 1.3], vertical_alignment="center")
    c1.image(poster.qr_png(link), width="stretch")
    with c2:
        ui.html('<b>Scan to try Thamra</b><div class="th-muted" style="margin-top:.2rem">Show this QR code, or send the '
                'link. Testers make their own account.</div>')
    st.code(link, language=None)
    st.download_button("Download a printable poster", poster.poster_png(link), file_name="thamra-try-it-poster.png",
                       mime="image/png", icon=":material/download:", width="stretch")
    st.caption("To test the farmer side, give testers this login: tap “I'm a partner farmer”, "
               "username mansouri, password thamra123.")

# ---- numbers ----
ui.section("Testing so far")
ui.html(f"""
<div class="th-stat-row" style="margin-top:0">
  <div class="th-stat"><b>{len(testers)}</b><span>tester accounts</span></div>
  <div class="th-stat"><b>{len(new_ad)}</b><span>palms adopted by testers</span></div>
  <div class="th-stat"><b>{sum(1 for a in new_ad if a["mode"] == "gift")}</b><span>palms gifted</span></div>
  <div class="th-stat"><b>{seen}</b><span>updates opened</span></div>
  <div class="th-stat"><b>{len(data.stories())}</b><span>farm stories</span></div>
  <div class="th-stat"><b>{f"{sum(rated) / len(rated):.1f} ★" if rated else "–"}</b><span>average rating ({len(rated)})</span></div>
</div>""")

# ---- feedback ----
ui.section("Feedback", f"{len(fb)} received")
if not fb:
    ui.explain("No feedback yet. Testers can send it from their Profile tab.")
for f in fb:
    with st.container(key=f"card_fb_{f['id']}"):
        stars = "★" * (f.get("stars") or 0) + "☆" * (5 - (f.get("stars") or 0)) if f.get("stars") else "No rating"
        parts = [f'<div class="th-between"><b>{ui.esc(f["name"])}</b><span style="color:var(--gold)">{stars}</span></div>']
        if f["liked"]:
            parts.append(f'<div style="font-size:.86rem;margin-top:.3rem"><b>Liked:</b> {ui.esc(f["liked"])}</div>')
        if f["confusing"]:
            parts.append(f'<div style="font-size:.86rem;margin-top:.2rem"><b>Confusing:</b> {ui.esc(f["confusing"])}</div>')
        parts.append(f'<div class="th-muted" style="margin-top:.3rem">{ui.nice_date(f["date"])}</div>')
        ui.html("".join(parts))
if fb:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["date", "name", "username", "stars", "liked", "confusing"], extrasaction="ignore")
    w.writeheader()
    w.writerows(fb)
    st.download_button("Download feedback (CSV)", buf.getvalue(), file_name="thamra-feedback.csv", mime="text/csv",
                       icon=":material/download:", width="stretch")
    st.caption("The online app forgets its data when it restarts, so download feedback regularly.")

# ---- reset ----
ui.section("Start fresh")
with st.container(key="card_reset"):
    ui.html('<div class="th-muted">Deletes tester accounts, adoptions, feedback and new stories, and puts the demo '
            'data back. Use it before a new round of testing or before recording the video.</div>')
    sure = st.checkbox("I understand this deletes all test data")
    if st.button("Reset the demo data", disabled=not sure, width="stretch"):
        seed.reset()
        ui.sign_out()

st.write("")
if ui.button("Log out", key="signout", icon=":material/logout:"):
    ui.sign_out()
