"""My palms: the palms growing for you, and the gifts you sent."""

import streamlit as st

from core import data, ui
from core.ui import L, esc, tr

user = ui.user()
mine = sorted(data.palms_for_user(user["contact"]), key=lambda a: a["id"], reverse=True)
sent = sorted(data.gifts_sent_by(user["contact"]), key=lambda a: a["id"], reverse=True)

ui.screen_title(tr("My palms", "نخيلي"),
                tr("Every palm growing for you, and the palms you gave as gifts. Open a palm for its weekly updates, "
                   "its palm check and your harvest box.",
                   "كل نخلة تنمو من أجلك، والنخيل التي أهديتها. افتح أي نخلة لترى تحديثاتها الأسبوعية وحالتها وصندوق حصادك."))
st.session_state.setdefault("palm_tab", "mine")
tab = st.segmented_control("show", ["mine", "sent"], key="palm_tab", label_visibility="collapsed", width="stretch",
                           format_func=lambda t: tr("Growing for me", "تنمو لي") if t == "mine" else tr("Gifts I sent", "هدايا أرسلتها")) or "mine"

if tab == "mine":
    if not mine:
        ui.html(f'<div class="th-center" style="padding:1.5rem 0"><img src="{ui.palm_picture()}" style="width:150px" alt="">'
                f'<p class="th-h" style="margin-top:.6rem">{tr("No palms yet", "لا توجد نخيل بعد")}</p>'
                f'<div class="th-muted">{tr("Your first palm is a few taps away.", "نخلتك الأولى على بُعد خطوات.")}</div></div>')
        if ui.button(tr("Adopt a palm", "تبنَّ نخلة"), key="empty", primary=True):
            ui.order().clear()
            ui.order()["mode"] = "self"
            ui.go("dates")
    for a in mine:
        chk = data.palm_check(a)
        latest = (tr("Latest: ", "الأحدث: ") + esc(L(chk["last"], "title"))) if chk["last"] else tr("First update on its way", "أول تحديث في الطريق")
        gift = (f'<span class="th-chip brown">{tr("Gift from", "هدية من")} {esc(a["buyer_name"].split()[0])}</span>'
                if a["mode"] == "gift" else "")
        unread = sum(1 for n in data.notifications_for(user["contact"]) if n["adoption_id"] == a["id"] and not n["read"])
        new = f'<span class="th-chip gold">{tr(f"{unread} new", f"{unread} جديد")}</span>' if unread else ""
        wk = chk["week"]
        week = tr(f"Week {wk}", f"الأسبوع {wk}")
        with st.container(key=f"card_palm_{a['id']}"):
            ui.html(ui.palm_row(a, f'<div class="th-muted" style="margin:.15rem 0">{latest}</div>'
                                   f'<span class="th-chip">{week}</span>{new}{gift}'))
            if st.button(tr("Open palm", "افتح النخلة"), key=f"open_{a['id']}", width="stretch"):
                st.session_state.palm_id = a["id"]
                ui.go("palm")
else:
    if not sent:
        st.caption(tr("Palms you gift to other people show up here.", "النخيل التي تهديها للآخرين تظهر هنا."))
    for a in sent:
        opened = data.find_user(a["owner_contact"]) is not None
        state = tr("Opened", "تم فتحها") if opened else tr("Not opened yet", "لم تُفتح بعد")
        occ = f' · {esc(a["occasion"])}' if a.get("occasion") else ""
        with st.container(key=f"card_sent_{a['id']}"):
            ui.html(ui.palm_row(a, f'<div class="th-muted">{tr("To", "إلى")} <b style="color:var(--brown)">{esc(a["owner_name"])}</b>'
                                   f'{occ} · {esc(a["owner_contact"])}</div><span class="th-chip">{state}</span>'))
            if not opened:
                ui.whatsapp_gift(a, tr("Remind them on WhatsApp", "ذكّره عبر واتساب"))
            if st.button(tr("See their gift page", "شاهد صفحة الهدية"), key=f"prev_{a['id']}", width="stretch"):
                st.session_state.gift_preview = a["code"]
                ui.go("gift")
