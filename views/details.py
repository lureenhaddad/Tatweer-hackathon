"""Adoption step 4: the name on the tag (or the gift details), the address, the summary and payment."""

from datetime import date, timedelta

import streamlit as st

from core import art, data, ui
from core.ui import L, esc, tr

# The payment sheet asks this screen to move on once the adoption is saved.
if st.session_state.pop("go_certificate", False):
    for k in ("owner_name", "owner_contact", "occasion", "message", "send_when", "send_date",
              "address", "certificate", "cert_lang", "sender_name"):
        st.session_state.pop(k, None)  # start the next adoption with empty boxes
    ui.go("certificate", push=False)

o = ui.need("mode", "farm_id", "date_type", "package_id")
user = ui.user()
f = data.farm(o["farm_id"])
p = data.package(o["package_id"])
gift = ui.gifting()
cert = o.get("certificate", "digital")
total = data.order_total(p["id"], cert)

ui.top_bar(tr("Gift details", "تفاصيل الهدية") if gift else tr("Your details", "بياناتك"), back_to="packages", step=4)
ui.screen_title(tr("Who is the palm for?", "لمن النخلة؟") if gift else tr("Whose name goes on the tag?", "ما الاسم على البطاقة؟"),
                tr("After you pay, you'll get a gift link to send them. They open it, make an account with this email, and their palm is waiting for them.",
                   "بعد الدفع ستحصل على رابط الهدية لترسله لهم. يفتحونه وينشئون حسابًا بهذا البريد، وستكون نخلتهم بانتظارهم.") if gift else
                tr("The farmer writes this name on your palm's tag. It's also on your certificate.",
                   "يكتب المزارع هذا الاسم على بطاقة نخلتك، ويظهر أيضًا في شهادتك."))

if gift:
    ui.keep("owner_name")
    ui.keep("owner_contact")
    ui.keep("occasion", "Eid")
    ui.keep("message", tr("Eid Mubarak! A little piece of Liwa, growing just for you.", "عيد مبارك! قطعة من ليوا تنمو من أجلك."))
    ui.keep("send_when", "now")
    ui.keep("send_date", date.today() + timedelta(days=7))
    ui.keep("sender_name", user["name"])
    to = (st.session_state.owner_name.strip().split() or [""])[0]
    with st.container(key="soft_preview"):
        ui.html(f"""
        <div class="th-row">
          <div class="th-thumb" style="width:70px;height:70px;background:#fff">{ui.svg_img(art.palm_svg(sun=False))}</div>
          <div><div class="th-kicker" style="color:#8C6A2E">{tr("Gift preview", "معاينة الهدية")}</div>
          <p class="th-h">{tr(f"A palm is growing just for {esc(to or 'them')}", f"نخلة تنمو من أجل {esc(to or 'من تحب')}")}</p>
          <div class="th-muted">{tr("From", "من")} {esc(st.session_state.sender_name)} · {tr("Nakhla", "نخلة رقم")} #{data.next_palm_number()}</div></div>
        </div>""")
    st.text_input(tr("Their name", "اسمه"), key="owner_name", placeholder="Sara Ahmed")
    st.text_input(tr("Their email", "بريده الإلكتروني"), key="owner_contact", placeholder="sara@example.com")
    st.text_input(tr("From (your name)", "من (اسمك)"), key="sender_name")
    occ = {"Eid": "عيد", "Birthday": "عيد ميلاد", "National Day": "اليوم الوطني", "Just because": "بدون مناسبة"}
    ui.choice(tr("Occasion", "المناسبة"), list(occ), key="occasion", pills=True, format_func=lambda x: tr(x, occ[x]))
    st.text_area(tr("Your message", "رسالتك"), key="message", max_chars=150, height=96)
    ui.choice(tr("When should we send it?", "متى نرسلها؟"), ["now", "date"], key="send_when",
              format_func=lambda x: tr("Send now", "أرسلها الآن") if x == "now" else tr("Pick a date", "اختر تاريخًا"))
    if st.session_state.send_when == "date":
        st.date_input(tr("Send on", "تاريخ الإرسال"), key="send_date", min_value=date.today())
    ui.save("owner_name", "owner_contact", "occasion", "message", "send_when", "send_date", "sender_name")
    email_ok = "@" in o["owner_contact"] and "." in o["owner_contact"].split("@")[-1]
    if o["owner_contact"].strip() and not email_ok:
        st.caption(tr("Please check the email address.", "يرجى التحقق من البريد الإلكتروني."))
    ready = bool(o["owner_name"].strip() and email_ok and o["sender_name"].strip())
else:
    ui.keep("owner_name", user["name"])
    st.text_input(tr("Name on the tag", "الاسم على البطاقة"), key="owner_name")
    ui.save("owner_name")
    ready = bool(o["owner_name"].strip())

if p["delivery"] == "courier":
    ui.keep("address", "")
    st.text_input(tr("Delivery address for the dates", "عنوان توصيل الرطب"), key="address",
                  placeholder=tr("Villa 12, Al Jimi, Al Ain", "فيلا 12، الجيمي، العين"))
    st.caption(tr("We deliver in the UAE only. Not in the UAE? You can still adopt: later you can choose to pick up, "
                  "send the box to someone in the UAE, or donate it.",
                  "التوصيل داخل الإمارات فقط. لست في الإمارات؟ يمكنك التبنّي، ثم تختار لاحقًا الاستلام أو إرسال الصندوق "
                  "لشخص داخل الإمارات أو التبرع به."))
    ui.save("address")
    ready = ready and bool(o["address"].strip())
else:
    ui.html('<div class="th-note">' + ui.icon("pin") + "<span>" +
            tr(f"Collect your box at <b>{esc(f['name'])}</b> at harvest. The family will message you when it's ready.",
               f"استلم صندوقك من <b>{esc(f['name_ar'])}</b> في الحصاد، وستخبرك العائلة عندما يكون جاهزًا.") + "</span></div>")

ui.section(tr("Order summary", "ملخص الطلب"))
fee = data.certificate_fee(cert)
rows = [(tr("Farm", "المزرعة"), L(f, "name")), (tr("Dates", "الرطب"), ui.type_name(o["date_type"])),
        (tr("Package", "الباقة"), L(p, "name")), (tr("Price", "السعر"), ui.money(p["price"]))]
if cert == "printed":
    rows.append((tr("Printed certificate", "شهادة مطبوعة"), ui.money(fee)))
else:
    rows.append((tr("Digital certificate", "شهادة رقمية"), tr("Free", "مجانًا")))
table = "".join(f"<tr><td class='th-muted'>{k}</td><td>{esc(v)}</td></tr>" for k, v in rows)
table += f"<tr class='th-total'><td>{tr('Total', 'الإجمالي')}</td><td>{ui.money(total)}</td></tr>"
with st.container(key="card_summary"):
    ui.html(f'<table class="th-summary">{table}</table>')
st.write("")


@st.dialog(tr("Checkout", "الدفع"))
def pay():
    ui.html(f'<div class="th-between"><b>{tr("Total", "الإجمالي")}</b><b style="font-size:1.2rem;color:var(--green)">{ui.money(total)}</b></div>'
            f'<div class="th-muted" style="margin-bottom:.4rem">{esc(L(p, "name"))} · {esc(L(f, "name"))}</div>'
            '<div class="th-testmode">TEST MODE · you won\'t be charged</div>')
    st.text_input(tr("Name on card", "الاسم على البطاقة"), value=user["name"])
    st.text_input(tr("Card number", "رقم البطاقة"), value="4242 4242 4242 4242")
    c1, c2 = st.columns(2)
    c1.text_input(tr("Expiry", "تاريخ الانتهاء"), value="12/28")
    c2.text_input("CVC", value="123", type="password")
    ui.html('<div class="th-note">' + ui.icon("check") + "<span>" +
            tr("Half goes to the family now, the rest at harvest.", "نصف المبلغ يذهب للعائلة الآن، والباقي عند الحصاد.") +
            "</span></div>")
    if st.button(tr(f"Pay {ui.money(total)}", f"ادفع {ui.money(total)}"), type="primary", width="stretch", icon=":material/lock:",
                 key="paynow"):
        record = data.create_adoption({
            "buyer_name": (o.get("sender_name") or user["name"]).strip() if gift else user["name"],
            "buyer_contact": user["contact"], "mode": o["mode"],
            "owner_name": o["owner_name"].strip(), "owner_contact": o.get("owner_contact", user["contact"]),
            "occasion": o.get("occasion") or "", "message": o.get("message", ""),
            "send_when": "Now" if o.get("send_when", "now") == "now" else str(o.get("send_date")),
            "farm_id": f["id"], "date_type": o["date_type"], "package_id": p["id"],
            "certificate": cert, "cert_lang": o.get("cert_lang", ui.lang()), "address": o.get("address", ""),
        })
        st.session_state.last_adoption = record["id"]
        st.session_state.celebrate = record["id"]
        st.session_state.order = {}
        st.session_state.go_certificate = True
        st.rerun()


with ui.sticky():
    if ui.button(tr(f"Continue to payment · {ui.money(total)}", f"المتابعة إلى الدفع · {ui.money(total)}"), key="pay",
                 primary=True, disabled=not ready):
        pay()
