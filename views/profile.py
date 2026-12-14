"""Profile: your account at a glance, and a menu for orders, language, settings and help."""

from datetime import date

import streamlit as st

from core import data, ui
from core.ui import esc, tr

user = ui.user()
mine = data.palms_for_user(user["contact"])
sent = data.gifts_sent_by(user["contact"])
orders = data.orders_by(user["contact"])

ui.html(f"""
<div class="th-center" style="margin-top:.6rem">
  <div class="th-avatar big">{esc(user["name"][0].upper())}</div>
  <p class="th-t" style="font-size:1.3rem;margin-top:.6rem">{esc(user["name"])}</p>
  <div class="th-muted">@{esc(user.get("username", ""))} · {tr("Member since", "عضو منذ")} {ui.nice_date(user.get("joined") or date.today().isoformat())}</div>
</div>
<div class="th-stat-row">
  <div class="th-stat"><b>{len(mine)}</b><span>{tr("palms growing for you", "نخيل تنمو لك")}</span></div>
  <div class="th-stat"><b>{len(sent)}</b><span>{tr("palms you gifted", "نخيل أهديتها")}</span></div>
</div>
""")


def menu(group, key, rows):
    ui.section(group)
    with st.container(key=f"menu_{key}"):
        for view, label, icon in rows:
            if st.button(label, key=f"row_{view}", icon=icon, width="stretch"):
                st.session_state.account_view = view
                ui.go("account")


menu(tr("My Thamra", "ثمرة الخاصة بي"), "mine", [
    ("orders", tr(f"My orders ({len(orders)})", f"طلباتي ({len(orders)})"), ":material/receipt_long:"),
    ("notifications", tr("Notifications", "الإشعارات"), ":material/notifications:"),
    ("share", tr("Invite friends", "ادعُ أصدقاءك"), ":material/qr_code_2:"),
])
menu(tr("Account", "الحساب"), "account", [
    ("language", tr("Language · English", "اللغة · العربية"), ":material/language:"),
    ("details", tr("Edit profile", "تعديل الملف"), ":material/person:"),
    ("password", tr("Change password", "تغيير كلمة المرور"), ":material/lock:"),
])
menu(tr("Help", "المساعدة"), "help", [
    ("tour", tr("Show the tour again", "اعرض الجولة مجددًا"), ":material/tour:"),
    ("help", tr("Help & FAQ", "المساعدة والأسئلة"), ":material/help:"),
    ("feedback", tr("Rate Thamra", "قيّم ثمرة"), ":material/star:"),
    ("terms", tr("Terms & privacy", "الشروط والخصوصية"), ":material/description:"),
])

st.write("")
if ui.button(tr("Log out", "تسجيل الخروج"), key="signout", icon=":material/logout:"):
    ui.sign_out()
ui.html(f'<div class="th-center th-muted" style="font-size:.72rem;margin-top:.4rem">Thamra · ثمرة · {tr("Version", "الإصدار")} 1.0 · {tr("Made in the UAE", "صُنع في الإمارات")}</div>')
