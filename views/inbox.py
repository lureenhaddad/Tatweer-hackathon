"""Inbox: everything the farm sends you (updates and photos), your harvest box, gifts and stories."""

import streamlit as st

from core import data, ui
from core.ui import L, esc, tr

user = ui.user()
notes = data.notifications_for(user["contact"])
unread = sum(1 for n in notes if not n["read"])

ui.screen_title(tr("Inbox", "الرسائل"),
                tr("News about your palms arrives here: the farmer's weekly updates, your harvest box, gifts and new stories.",
                   "تصل هنا أخبار نخيلك: تحديثات المزارع الأسبوعية، وصندوق حصادك، والهدايا، والقصص الجديدة."))

ICON = {"update": "camera", "status": "box", "gift": "gift", "gift_sent": "gift", "adopted": "sprout", "welcome": "heart",
        "story": "file"}

if unread:
    c1, c2 = st.columns([2, 1], vertical_alignment="center")
    with c1:
        ui.html(f'<div class="th-muted"><b style="color:var(--brown)">{tr(f"{unread} new", f"{unread} جديدة")}</b></div>')
    if c2.button(tr("Mark all read", "تعليم الكل كمقروء"), type="tertiary", width="stretch"):
        data.mark_read(user["contact"])
        st.rerun()

if not notes:
    ui.explain(tr("Nothing here yet. Once you adopt a palm, the family's updates will arrive here.",
                  "لا شيء هنا بعد. بعد تبنّي نخلة، ستصل تحديثات العائلة هنا."))

for n in notes[:40]:
    dot = '<span class="th-dot"></span>' if not n["read"] else ""
    with st.container(key=f"card_{'unread' if not n['read'] else 'note'}_{n['id']}"):
        ui.html(f'<div class="th-note-item"><div class="ic">{ui.icon(ICON.get(n["kind"], "sprout"))}</div><div style="flex:1">'
                f'<b>{esc(L(n, "title"))}{dot}</b><p>{esc(L(n, "text"))}</p><small>{ui.nice_date(n["date"])}</small></div></div>')
        a = data.adoption(n["adoption_id"]) if n["adoption_id"] else None
        if a and a["owner_contact"] == user["contact"]:
            if st.button(tr(f"Open Nakhla #{a['id']}", f"افتح النخلة رقم {a['id']}"), key=f"open_{n['id']}", width="stretch"):
                st.session_state.palm_id = a["id"]
                ui.go("palm")
        elif a and n["kind"] == "gift_sent":
            if st.button(tr("See the gift", "شاهد الهدية"), key=f"open_{n['id']}", width="stretch"):
                st.session_state.palm_tab = "sent"
                ui.go("my_palms")
        elif n["kind"] == "story":
            if st.button(tr("Read the story", "اقرأ القصة"), key=f"open_{n['id']}", width="stretch"):
                st.session_state.journal_farm = None
                ui.go("journal")
