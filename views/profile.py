"""Profile: your account at a glance, and a menu for orders, settings and help."""

import streamlit as st

from core import data, ui

user = ui.user()
mine = data.palms_for_user(user["contact"])
sent = data.gifts_sent_by(user["contact"])
orders = data.orders_by(user["contact"])

ui.html(f"""
<div class="th-center" style="margin-top:.6rem">
  <div class="th-avatar big">{ui.esc(user["name"][0].upper())}</div>
  <p class="th-t" style="font-size:1.3rem;margin-top:.6rem">{ui.esc(user["name"])}</p>
  <div class="th-muted">@{ui.esc(user.get("username", ""))} · Member since {ui.nice_date(user.get("joined") or data.date.today().isoformat())}</div>
</div>
<div class="th-stat-row">
  <div class="th-stat"><b>{len(mine)}</b><span>palms growing for you</span></div>
  <div class="th-stat"><b>{len(sent)}</b><span>palms you gifted</span></div>
</div>
""")


def menu(group, rows):
    ui.section(group)
    with st.container(key=f"menu_{group.lower().replace(' ', '_')}"):
        for view, label, icon in rows:
            if st.button(label, key=f"row_{view}", icon=icon, width="stretch"):
                st.session_state.account_view = view
                ui.go("account")


menu("My Thamra", [
    ("orders", f"My orders ({len(orders)})", ":material/receipt_long:"),
    ("notifications", "Notifications", ":material/notifications:"),
    ("share", "Invite friends", ":material/qr_code_2:"),
])
menu("Account", [
    ("details", "Edit profile", ":material/person:"),
    ("password", "Change password", ":material/lock:"),
])
menu("Support", [
    ("help", "Help & FAQ", ":material/help:"),
    ("feedback", "Rate Thamra", ":material/star:"),
    ("terms", "Terms & privacy", ":material/description:"),
])

st.write("")
if ui.button("Log out", key="signout", icon=":material/logout:"):
    ui.sign_out()
ui.html('<div class="th-center th-muted" style="font-size:.72rem;margin-top:.4rem">Thamra · ثمرة · Version 1.0 · Made in the UAE</div>')
