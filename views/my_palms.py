"""My palms: the palms you own or received, and the gifts you sent."""

import streamlit as st

from core import data, ui

user = ui.user()
mine = sorted(data.palms_for_user(user["contact"]), key=lambda a: a["id"], reverse=True)
sent = sorted(data.gifts_sent_by(user["contact"]), key=lambda a: a["id"], reverse=True)

ui.screen_title("My palms", "Every palm growing for you, and the palms you gave as gifts. Open a palm to see "
                "its season, the farmer's photos and your harvest box.")
st.session_state.setdefault("palm_tab", "Growing for me")
tab = ui.choice("Show", ["Growing for me", "Gifts I sent"], key="palm_tab", hide_label=True) or "Growing for me"


def open_palm(a):
    st.session_state.palm_id = a["id"]
    ui.go("palm")


if tab == "Growing for me":
    if not mine:
        ui.html(f'<div class="th-center" style="padding:1.5rem 0">{ui.palm_with_confetti(200, seed=5)}'
                '<p class="th-h" style="margin-top:.6rem">No palms yet</p>'
                '<div class="th-muted">Your first palm is a few taps away.</div></div>')
        if ui.button("Explore farms", key="empty", primary=True):
            ui.go("explore")
    for a in mine:
        got, total = data.journey(a)
        latest = f'Latest: {ui.esc(got[-1]["title"])}' if got else "First update on its way"
        gift = f'<span class="th-chip brown">Gift from {ui.esc(a["buyer_name"].split()[0])}</span>' if a["mode"] == "gift" else ""
        with st.container(key=f"card_palm_{a['id']}"):
            ui.html(ui.palm_row(a, f'<div class="th-muted" style="margin:.15rem 0">{latest}</div>'
                                   f'<span class="th-chip">{sum(1 for g in got if g["kind"] == "story")} of {total} updates</span>{gift}'))
            if st.button("Open palm", key=f"open_{a['id']}", width="stretch", icon=":material/arrow_forward:"):
                open_palm(a)
else:
    if not sent:
        st.caption("Palms you gift to other people show up here.")
    for a in sent:
        opened = data.find_user(a["owner_contact"]) is not None
        state = "Opened" if opened else "Not opened yet"
        with st.container(key=f"card_sent_{a['id']}"):
            ui.html(ui.palm_row(a, f'<div class="th-muted">To <b style="color:var(--brown)">{ui.esc(a["owner_name"])}</b>'
                                   f'{" · " + ui.esc(a["occasion"]) if a.get("occasion") else ""}</div>'
                                   f'<span class="th-chip">{state}</span>'))
            if not opened:
                ui.whatsapp_gift(a, "Remind them on WhatsApp")
            if st.button("See their gift page", key=f"prev_{a['id']}", width="stretch"):
                st.session_state.gift_code = a["code"]
                ui.go("gift")
