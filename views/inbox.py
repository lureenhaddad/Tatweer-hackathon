"""Inbox: everything the farm sends you (photos and news), your harvest box, and gifts."""

import streamlit as st

from core import data, ui

user = ui.user()
notes = data.notifications_for(user["contact"])
unread = sum(1 for n in notes if not n["read"])

ui.screen_title("Inbox", "News about your palms arrives here: photos from the farmer, your harvest box, and gifts.")

ICON = {"update": "camera", "status": "box", "gift": "gift", "gift_sent": "gift", "adopted": "sprout", "welcome": "heart", "story": "file"}

if unread:
    c1, c2 = st.columns([2, 1], vertical_alignment="center")
    with c1:
        ui.html(f'<div class="th-muted"><b style="color:var(--brown)">{unread} new</b></div>')
    if c2.button("Mark all read", type="tertiary", width="stretch"):
        data.mark_read(user["contact"])
        st.rerun()

if not notes:
    ui.explain("Nothing here yet. Once you adopt a palm, the family's updates will arrive here.")

for n in notes:
    dot = '<span class="th-dot"></span>' if not n["read"] else ""
    key = f"card_{'unread' if not n['read'] else 'note'}_{n['id']}"
    with st.container(key=key):
        ui.html(f'<div class="th-note-item"><div class="ic">{ui.icon(ICON.get(n["kind"], "sprout"))}</div><div style="flex:1">'
                f'<b>{ui.esc(n["title"])}{dot}</b><p>{ui.esc(n["text"])}</p><small>{ui.nice_date(n["date"])}</small></div></div>')
        a = data.adoption(n["adoption_id"]) if n["adoption_id"] else None
        if a and a["owner_contact"] == user["contact"]:
            if st.button(f"Open Nakhla #{a['id']}", key=f"open_{n['id']}", width="stretch"):
                st.session_state.palm_id = a["id"]
                ui.go("palm")
        elif a and n["kind"] == "gift_sent":
            if st.button("See the gift", key=f"open_{n['id']}", width="stretch"):
                st.session_state.palm_tab = "Gifts I sent"
                ui.go("my_palms")
