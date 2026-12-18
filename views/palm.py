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
way = data.harvest_way(a)
steps = ui.box_steps(way)
reached = steps.index(a["status"]) if a["status"] in steps else 0
bar = "".join(f'<div class="{"on" if j <= reached else ""}"><i></i>{ui.box_label(s_, way)}</div>' for j, s_ in enumerate(steps))
extra_kg = sum(x["kg"] for x in a.get("extras", []))
kg = data.total_kg(a)
box = tr(f'{kg} kg of {a["date_type"]}' + (f" ({p['kg']} kg + {extra_kg} kg extra)" if extra_kg else "")
         + (" in a gift box" if p["gift_box"] else ""),
         f'{kg} كغ من {dt["ar"]}' + (f" ({p['kg']} كغ + {extra_kg} كغ إضافية)" if extra_kg else "")
         + (" في صندوق هدية" if p["gift_box"] else ""))
send = a.get("send_to") or {}
plan = ui.way_label(way)
if way == "courier" and a.get("address"):
    plan += " · " + a["address"]
elif way == "send" and send:
    plan += f" · {send.get('name', '')}, {send.get('address', '')}"
elif way == "pickup":
    plan += " · " + L(f, "name")
rows = [(tr("Package", "الباقة"), L(p, "name")), (tr("Dates", "الرطب"), box),
        (tr("Harvest", "الحصاد"), L(dt, "harvest")), (tr("At harvest", "عند الحصاد"), plan),
        (tr("Certificate", "الشهادة"), tr("Printed, sent with your dates", "مطبوعة، تُرسل مع الرطب")
         if a.get("certificate") == "printed" else tr("Digital", "رقمية"))]
if p["legacy"]:
    rows.append((tr("Baby palm", "الفسيلة"), (tr("Planted ", "زُرعت ") + ui.nice_date(a["baby_planted"])) if a.get("baby_planted")
                 else tr("Planted next to your palm in spring", "تُزرع بجانب نخلتك في الربيع")))
table = "".join(f"<tr><td>{k}</td><td>{esc(v)}</td></tr>" for k, v in rows)
with st.container(key="card_pkg"):
    ui.html(f'<div class="th-between"><p class="th-h">{tr("Your harvest box", "صندوق حصادك")}</p>'
            f'<span class="th-chip gold">{ui.box_label(a["status"], way)}</span></div>'
            f'<div class="th-box">{bar}</div><table class="th-pkg">{table}</table>')

if a["status"] == "Adopted":
    # ---- what happens to the dates at harvest ----
    with st.expander(tr("Change what happens to your dates", "غيّر ما يحدث لرطبك")):
        ui.html(f'<div class="th-muted" style="margin-bottom:.4rem">'
                f'{tr("We deliver in the UAE only. Adopting from abroad? Pick up your dates when you visit, send the box to someone in the UAE, or donate it.", "التوصيل داخل الإمارات فقط. تتبنّى من خارج الدولة؟ استلم رطبك عند زيارتك، أو أرسل الصندوق لشخص داخل الإمارات، أو تبرّع به.")}</div>')
        ways = data.HARVEST_CHOICES
        pick = st.radio(tr("At harvest", "عند الحصاد"), ways, index=ways.index(way), format_func=ui.way_label,
                        key=f"way_{a['id']}", label_visibility="collapsed")
        name = addr = ""
        if pick == "send":
            name = st.text_input(tr("Their name", "اسمه"), value=send.get("name", ""), key="send_name")
            addr = st.text_input(tr("Their address in the UAE", "عنوانه داخل الإمارات"), value=send.get("address", ""),
                                 key="send_addr")
        elif pick == "courier":
            addr = st.text_input(tr("Your address in the UAE", "عنوانك داخل الإمارات"), value=a.get("address", ""),
                                 key="my_addr")
        if pick in ("courier", "send") and p["delivery"] == "pickup":
            st.caption(tr("Delivery adds AED 15, paid at harvest.", "يضاف 15 درهمًا للتوصيل، تُدفع عند الحصاد."))
        ok = pick not in ("send",) or (name.strip() and addr.strip())
        ok = ok and (pick != "courier" or addr.strip())
        if st.button(tr("Save", "حفظ"), key="save_way", type="primary", width="stretch", disabled=not ok):
            data.set_harvest_choice(a["id"], pick, name, addr)
            st.toast(tr("Saved", "تم الحفظ"))
            st.rerun()

    # ---- buy more dates from the same farm ----
    sh = data.shop()
    ui.section(tr("Buy more dates", "اشترِ المزيد من الرطب"),
               info=(f"Add more dates from the same family farm to your harvest box. **AED {sh['price_per_kg']} per kg.** "
                     "They come in the same box, so there's no extra delivery. Half goes to the family now.",
                     f"أضف المزيد من رطب المزرعة نفسها إلى صندوق حصادك. **{sh['price_per_kg']} درهمًا للكيلو.** "
                     "يأتي في الصندوق نفسه، فلا توصيل إضافي. ونصف المبلغ يذهب للعائلة الآن."))
    with st.container(key="card_shop"):
        added = tr(f" · already added: {extra_kg} kg", f" · أضفت حتى الآن: {extra_kg} كغ") if extra_kg else ""
        per_kg = sh["price_per_kg"]
        fname, fname_ar = esc(f["name"]), esc(f["name_ar"])
        line = tr(f"From {fname}, in your harvest box · AED {per_kg}/kg", f"من {fname_ar}، في صندوق حصادك · {per_kg} درهم/كغ")
        ui.html(f'<div class="th-muted">{line}{added}</div>')
        st.session_state.setdefault("shop_kg", sh["options"][1])
        kg_pick = st.pills("kg", sh["options"], key="shop_kg", label_visibility="collapsed",
                           format_func=lambda k: tr(f"+{k} kg", f"+{k} كغ")) or sh["options"][1]
        cost = kg_pick * sh["price_per_kg"]

        @st.dialog(tr("Checkout", "الدفع"))
        def buy():
            what = tr(f"{kg_pick} kg of {a['date_type']}", f"{kg_pick} كغ من {dt['ar']}")
            ui.html(f'<div class="th-between"><b>{what}</b>'
                    f'<b style="font-size:1.2rem;color:var(--green)">{ui.money(cost)}</b></div>'
                    f'<div class="th-muted" style="margin-bottom:.4rem">{esc(L(f, "name"))} · {tr("in your harvest box", "في صندوق حصادك")}</div>'
                    '<div class="th-testmode">TEST MODE · you won\'t be charged</div>')
            st.text_input(tr("Card number", "رقم البطاقة"), value="4242 4242 4242 4242")
            if st.button(tr(f"Pay {ui.money(cost)}", f"ادفع {ui.money(cost)}"), type="primary", width="stretch",
                         icon=":material/lock:", key="pay_extra"):
                data.add_extra(a["id"], kg_pick)
                st.session_state.extra_added = kg_pick
                st.rerun()

        if st.button(tr(f"Add {kg_pick} kg · {ui.money(cost)}", f"أضف {kg_pick} كغ · {ui.money(cost)}"), key="buy_more",
                     width="stretch", icon=":material/add_shopping_cart:"):
            buy()
    if st.session_state.pop("extra_added", None):
        st.toast(tr("Added to your harvest box", "أُضيف إلى صندوق حصادك"))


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
