"""One palm: the palm check, the weekly updates from the farm, the package, and a message to the farmer."""

from datetime import date

import streamlit as st

from core import certificate, data, ui
from core.ui import L, esc, tr

user = ui.user()
a = data.adoption(st.session_state.get("palm_id") or 0)
if not a or a["owner_contact"] != user["contact"]:
    ui.go("my_palms")

f = data.farm(a["farm_id"])
p = data.package(a["package_id"])
dt = data.date_types()[a["date_type"]]
fu = data.farmer_of(f["id"]) or {"name": f["family"], "name_ar": f["family_ar"]}
farmer_first = L(fu, "name").split()[0]
data.mark_read(user["contact"], a["id"])   # opening the palm reads its Inbox messages
items = data.feed(a)
chk = data.palm_check(a)

ui.top_bar(ui.palm_label(a), back_to="my_palms")

# ---- what this palm is ----
with st.container(key="hero_palm"):
    gift = (tr(" · Gift from ", " · هدية من ") + esc(a["buyer_name"])) if a["mode"] == "gift" else ""
    ui.html(f"""
    <div class="th-hero-in">
      <div><div class="th-kicker">{esc(ui.type_name(a["date_type"]))}{gift}</div>
      <h2>{tr(f"{esc(a['owner_name'].split()[0])}'s palm", f"نخلة {esc(a['owner_name'].split()[0])}")}</h2>
      <p>{esc(L(f, "name"))} · {tr("cared for by", "يرعاها")} {esc(L(fu, "name"))}</p></div>
      <img src="{ui.palm_picture()}" alt="">
    </div>""")

# ---- palm check: how is it doing this week ----
harvest_month = {"June": 6, "July": 7, "August": 8, "September": 9}.get(dt["harvest"], 8)
today = date.today()
harvest_day = date(today.year + (1 if today.month > harvest_month else 0), harvest_month, 1)
days = max(0, (harvest_day - today).days)
water = chk["last_water"]
water_txt = (tr("Recently", "مؤخرًا") if not water else
             (ui.nice_date(water["at"]) if water.get("source") == "farmer" else
              tr(f"Week {water['week']}", f"الأسبوع {water['week']}")))
nxt = chk["next"]
stage = L(chk["last"], "title") if chk["last"] else tr("Name tag on its way", "البطاقة في الطريق")
wk = chk["week"]
week_line = tr(f"Week {wk} of the season", f"الأسبوع {wk} من الموسم")
with st.container(key="card_check"):
    with st.container(horizontal=True, vertical_alignment="center", key="info_check"):
        st.markdown(f'<div class="th-weekline"><b>{tr("Palm check", "حالة النخلة")}</b>&nbsp;&nbsp;'
                    f'<span>{week_line}</span></div>',
                    unsafe_allow_html=True, width="stretch")
        with st.popover("ⓘ"):
            st.markdown(tr("A quick look at your palm this week, from the farmer's updates. "
                           "You get an update about every week, more at busy times like pollination and harvest.",
                           "نظرة سريعة على نخلتك هذا الأسبوع من تحديثات المزارع. "
                           "يصلك تحديث كل أسبوع تقريبًا، وأكثر في أوقات العمل مثل التلقيح والحصاد."))
    ui.html(f"""<div class="th-pcheck">
      <div><small>{tr("Health", "الصحة")}</small><b>💚 {tr("Strong", "قوية")}</b></div>
      <div><small>{tr("Last watered", "آخر سقاية")}</small><b>💧 {esc(water_txt)}</b></div>
      <div><small>{tr("Now", "الآن")}</small><b>{esc(stage)}</b></div>
      <div><small>{tr("Harvest", "الحصاد")}</small><b>🧺 {tr(f"in ~{days} days", f"بعد ~{days} يومًا") if a["status"] == "Adopted" else tr("Done", "تم")}</b></div>
    </div>""")
    if nxt:
        ui.html(f'<div class="th-muted" style="margin-top:.5rem">{tr("Next big moment", "اللحظة المهمة القادمة")}: '
                f'<b style="color:var(--brown)">{esc(L(nxt, "title"))}</b> · {esc(L(nxt, "month"))}</div>')

# ---- updates from the farm ----
ui.section(tr("Updates from the farm", "تحديثات من المزرعة"),
           tr(f"{len(items)} so far", f"{len(items)} حتى الآن"))
if not items:
    with st.container(key="card_waiting"):
        ui.html(f'<div class="th-waiting"><h3>{tr("Your first update is on its way", "أول تحديث في الطريق")}</h3>'
                f'<p>{tr(f"{esc(farmer_first)} will send a photo of your name tag on the palm. Every update also arrives in your Inbox.", f"سيرسل {esc(farmer_first)} صورة بطاقة اسمك على النخلة. كل تحديث يصل أيضًا إلى صندوق الرسائل.")}</p></div>')
else:
    with st.container(key="card_latest"):
        ui.html(ui.update_card(items[-1], a, latest=True))

done = chk["week"] >= chk["total_weeks"]
if not done:
    if ui.button(tr("Check for new updates", "تحقق من التحديثات الجديدة"), key="next_update", primary=True,
                 icon=":material/refresh:"):
        new = data.reveal_next(a["id"])
        if new:
            st.toast(tr(f"New: {new['title']}", f"جديد: {new['title_ar']}"))
        st.rerun()
else:
    ui.explain(tr("That's the whole season. Thank you for growing with Liwa.", "هذا هو الموسم كاملًا. شكرًا لأنك زرعت مع ليوا."), "🌴")

if len(items) > 1:
    ui.section(tr("Earlier updates", "تحديثات سابقة"))
    with st.container(key="card_earlier"):
        ui.html("".join(ui.update_card(g, a) for g in reversed(items[:-1][-10:])))
        more = len(items) - 11
    if more > 0:
        with st.expander(tr(f"{more} older updates", f"{more} تحديثات أقدم")):
            ui.html("".join(ui.update_card(g, a) for g in reversed(items[:more])))

# ---- message the farmer ----
ui.section(tr(f"Message {farmer_first}", f"راسل {farmer_first}"))
mine = data.messages_for_palm(a["id"])
with st.container(key="card_msg"):
    if mine:
        ui.html("".join(f'<div class="th-msg" style="margin-bottom:.6rem"><div class="av">{esc(m["from_name"][:1])}</div>'
                        f'<div><b>{tr("You", "أنت")}</b> <small>{ui.nice_date(m["date"])}</small><p>{esc(m["text"])}</p></div></div>'
                        for m in mine[-3:]))
    else:
        ui.html(f'<div class="th-muted">{tr(f"Say thank you, ask a question, or tell {esc(farmer_first)} you are visiting. Only the family sees it.", f"قل شكرًا، أو اسأل، أو أخبر {esc(farmer_first)} بزيارتك. العائلة فقط ترى رسالتك.")}</div>')
    with st.form("msg", clear_on_submit=True, border=False):
        note = st.text_area(tr("Your message", "رسالتك"), max_chars=300, height=80, label_visibility="collapsed",
                            placeholder=tr(f"Thank you for looking after my palm!", "شكرًا لرعايتك نخلتي!"))
        if st.form_submit_button(tr("Send", "أرسل"), type="primary", width="stretch", icon=":material/send:") and note.strip():
            data.add_message(a, user["name"], note)
            st.toast(tr(f"Sent to {farmer_first}", f"أُرسلت إلى {farmer_first}"))
            st.rerun()

# ---- exactly what is in this package ----
ui.section(tr("Your package", "باقتك"))
courier = p["delivery"] == "courier"
steps = ["Adopted", "Packed", "Shipped"] if courier else ["Adopted", "Packed", "Picked up"]
labels = {"Adopted": tr("Waiting for harvest", "بانتظار الحصاد"),
          "Packed": tr("Packed", "جاهز") if courier else tr("Ready to collect", "جاهز للاستلام"),
          "Shipped": tr("On its way", "في الطريق"), "Picked up": tr("Collected", "تم الاستلام")}
reached = steps.index(a["status"]) if a["status"] in steps else 0
bar = "".join(f'<div class="{"on" if j <= reached else ""}"><i></i>{labels[s]}</div>' for j, s in enumerate(steps))
box = tr(f'{p["kg"]} kg of {a["date_type"]}' + (" in a gift box" if p["gift_box"] else ""),
         f'{p["kg"]} كغ من {dt["ar"]}' + (" في صندوق هدية" if p["gift_box"] else ""))
rows = [(tr("Package", "الباقة"), L(p, "name")), (tr("Dates", "الرطب"), box),
        (tr("Harvest", "الحصاد"), L(dt, "harvest")),
        (tr("Delivery", "التوصيل"), (tr("To ", "إلى ") + a["address"]) if courier and a.get("address")
         else (tr("To your door", "إلى بابك") if courier else tr("Collect at ", "الاستلام من ") + L(f, "name"))),
        (tr("Certificate", "الشهادة"), tr("Printed, sent with your dates", "مطبوعة، تُرسل مع الرطب")
         if a.get("certificate") == "printed" else tr("Digital", "رقمية"))]
if p["legacy"]:
    rows.append((tr("Baby palm", "الفسيلة"), (tr("Planted ", "زُرعت ") + ui.nice_date(a["baby_planted"])) if a.get("baby_planted")
                 else tr("Planted next to your palm in spring", "تُزرع بجانب نخلتك في الربيع")))
table = "".join(f"<tr><td>{k}</td><td>{esc(v)}</td></tr>" for k, v in rows)
with st.container(key="card_pkg"):
    ui.html(f'<div class="th-between"><p class="th-h">{tr("Your harvest box", "صندوق حصادك")}</p>'
            f'<span class="th-chip gold">{labels.get(a["status"], a["status"])}</span></div>'
            f'<div class="th-box">{bar}</div><table class="th-pkg">{table}</table>')


@st.dialog(" ", width="large")
def show_certificate():
    lang = a.get("cert_lang", "en")
    png = certificate.certificate_png(a, f, p, ui.gift_link(a), lang, fu.get("name_ar") if lang == "ar" else fu.get("name"))
    st.image(png)
    st.download_button(tr("Save image", "حفظ الصورة"), png, file_name=f"thamra-nakhla-{a['id']}.png", mime="image/png",
                       type="primary", width="stretch")


c1, c2 = st.columns(2)
if c1.button(tr("Certificate", "الشهادة"), icon=":material/workspace_premium:", width="stretch"):
    show_certificate()
if c2.button(tr("Visit the farm", "زيارة المزرعة"), icon=":material/agriculture:", width="stretch"):
    st.session_state.farm_view = f["id"]
    ui.go("farm")
