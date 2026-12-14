"""Gift: what someone who received a palm sees when they open their gift link.

Not signed in  -> a short teaser, then "Create your account" (their email is filled in).
Signed in      -> confetti, "You got a palm!", their message and certificate, then the app.
The person who sent it can also preview this screen from the certificate page.
"""

import streamlit as st

from core import certificate, data, ui
from core.ui import L, esc, tr

ss = st.session_state
user = ui.user()
preview = ss.get("gift_preview") if user else None
a = data.adoption_by_code(preview or ss.get("gift_code") or "")
if not a:
    st.warning(tr("We couldn't find this gift. Please check the link.", "لم نجد هذه الهدية. يرجى التحقق من الرابط."))
    if user and ui.button(tr("Go to Home", "إلى الرئيسية"), key="home"):
        ss.pop("gift_code", None)
        ui.go("home")
    st.stop()

f = data.farm(a["farm_id"])
p = data.package(a["package_id"])
first = a["owner_name"].split()[0]
fu = data.farmer_of(f["id"]) or {}

if preview:
    ui.top_bar(tr("Gift preview", "معاينة الهدية"), back_to="my_palms")
    st.caption(tr(f"This is what {first} sees after opening the link and making an account.",
                  f"هذا ما يراه {first} بعد فتح الرابط وإنشاء حساب."))
elif user and user["contact"] != a["owner_contact"]:
    st.info(tr(f"This gift was sent to {a['owner_contact']}. Log in with that email to open it.",
               f"أُرسلت هذه الهدية إلى {a['owner_contact']}. سجّل الدخول بهذا البريد لفتحها."))
    if ui.button(tr("Log out", "تسجيل الخروج"), key="out"):
        ui.sign_out()
    st.stop()
elif user and not ss.get(f"gift_seen_{a['id']}"):
    ss[f"gift_seen_{a['id']}"] = True
    ui.confetti()

ui.html(f"""
<div class="th-center">
  <div class="th-logo" style="justify-content:center">Thamra · ثمرة</div>
  <img src="{ui.palm_picture()}" style="width:170px;margin-top:.6rem" alt="">
  <div class="th-kicker" style="margin-top:.4rem">{tr("You got a palm!", "وصلتك نخلة!")}</div>
  <p class="th-t" style="font-size:1.6rem">{tr(f"{esc(first)}, a palm is growing just for you",
                                                f"{esc(first)}، نخلة تنمو من أجلك")}</p>
  <div class="th-muted" style="margin:.3rem .4rem">{tr(
      f"{esc(a['buyer_name'])} adopted <b>Nakhla #{a['id']}</b> for you, a {esc(a['date_type'])} palm at {esc(f['name'])} in the Liwa Oasis. It has your name on its tag.",
      f"تبنّى {esc(a['buyer_name'])} لك <b>النخلة رقم {a['id']}</b>، نخلة {esc(ui.type_name(a['date_type']))} في {esc(f['name_ar'])} بواحة ليوا، وتحمل اسمك على بطاقتها.")}</div>
</div>""")
with st.container(key="soft_message"):
    if a.get("message"):
        ui.html(f'<div class="th-quote">{esc(a["message"])}</div>'
                f'<div class="th-sign">{tr("With love,", "مع الحب،")} {esc(a["buyer_name"])}</div>')
    else:
        ui.html(f'<div class="th-sign">{tr("A gift from", "هدية من")} {esc(a["buyer_name"])}</div>')

coming = [("camera", tr("Weekly updates and photos from the farm", "تحديثات أسبوعية وصور من المزرعة")),
          ("file", tr("Your adoption certificate", "شهادة التبنّي")),
          ("box", tr("A box of your palm's dates at harvest", "صندوق من رطب نخلتك في الحصاد"))]
if p["legacy"]:
    coming.append(("sprout", tr("A baby palm planted in your name", "فسيلة تُزرع باسمك")))
ui.section(tr("What's coming your way", "ما الذي ينتظرك"))
ui.html(ui.bullet_list(coming))

if user is None:
    st.write("")
    with ui.sticky():
        ui.html(f'<div class="th-muted th-center">{tr("Create your account to open your palm. Your email is already filled in.", "أنشئ حسابك لتفتح نخلتك. بريدك مكتوب مسبقًا.")}</div>')
        if ui.button(tr("Create my account", "أنشئ حسابي"), key="signup", primary=True):
            ss.welcome = "login" if data.find_user(a["owner_contact"]) else "signup"
            ui.go("login")
    st.stop()

lang = ui.lang()
png = certificate.certificate_png(a, f, p, ui.gift_link(a), lang, fu.get("name_ar") if lang == "ar" else fu.get("name"))
ui.section(tr("Your certificate", "شهادتك"))
st.image(png)
st.download_button(tr("Save certificate", "حفظ الشهادة"), png, file_name=f"thamra-nakhla-{a['id']}.png",
                   mime="image/png", icon=":material/download:", width="stretch")
st.write("")
with ui.sticky():
    if ui.button(tr("Open the app", "افتح التطبيق") if not preview else tr("Back", "رجوع"), key="open", primary=True):
        ss.pop("gift_code", None)
        ss.pop("gift_preview", None)
        if preview:
            ui.back("my_palms")
        ui.go("home")
