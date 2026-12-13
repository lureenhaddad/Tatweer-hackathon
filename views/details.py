"""Details: gift details (or your own), the order summary and the pretend payment."""

from datetime import date, timedelta

import streamlit as st

from core import art, data, ui

# The payment sheet asks this screen to move on once the adoption is saved.
if st.session_state.pop("go_certificate", False):
    for k in ("owner_name", "owner_contact", "occasion", "message", "send_when", "send_date",
              "address", "mode", "certificate", "sender_name"):
        st.session_state.pop(k, None)  # start the next adoption with empty boxes
    ui.go("certificate")

o = ui.need("farm_id", "date_type", "package_id")
user = ui.user()
f = data.farm(o["farm_id"])
p = data.package(o["package_id"])
gifting = o.get("mode") == "As a gift"
cert = o.get("certificate", "Digital")
total = data.order_total(p["id"], cert.lower())

ui.top_bar("Gift details" if gifting else "Your details", back="packages", step=4)

if gifting:
    ui.keep("owner_name")
    ui.keep("owner_contact")
    ui.keep("occasion", "Eid")
    ui.keep("message", "Eid Mubarak! A little piece of Liwa, growing just for you.")
    ui.keep("send_when", "Send now")
    ui.keep("send_date", date.today() + timedelta(days=7))

    ui.keep("sender_name", "" if user["name"] == "Guest" else user["name"])
    to = (st.session_state.owner_name.strip().split() or ["them"])[0]
    with st.container(key="soft_preview"):
        ui.html(f"""
        <div class="th-row">
          <div class="th-thumb" style="width:70px;height:70px;background:#fff">{ui.svg_img(art.palm_svg(sun=False))}</div>
          <div><div class="th-kicker" style="color:#8C6A2E">Gift preview</div>
          <p class="th-h">A palm is growing just for {ui.esc(to)}</p>
          <div class="th-muted">From {ui.esc(st.session_state.sender_name or "you")} · Nakhla #{data.next_palm_number()}</div></div>
        </div>""")

    st.text_input("Recipient's name", key="owner_name", placeholder="Sara")
    st.text_input("From (your name)", key="sender_name", placeholder="Your name")
    st.text_input("Send it to (email or phone)", key="owner_contact", placeholder="sara@example.com")
    ui.choice("Occasion", ["Eid", "Birthday", "National Day", "Just because"], key="occasion", pills=True)
    st.text_area("Personal message", key="message", max_chars=150, height=96)
    when = ui.choice("When should we send it?", ["Send now", "Pick a date"], key="send_when")
    if when == "Pick a date":
        st.date_input("Send on", key="send_date", min_value=date.today())
    who = f"{ui.esc(to)} gets" if to != "them" else "They get"
    ui.html('<div class="th-note">' + ui.icon("gift") + f'<span>{who} the certificate in their name, '
            'photos from the farm, and the dates at harvest.</span></div>')
    ui.save("owner_name", "owner_contact", "occasion", "message", "send_when", "send_date", "sender_name")
    ready = bool(o["owner_name"].strip() and o["owner_contact"].strip() and o["sender_name"].strip())
else:
    ui.keep("owner_name", "" if user["name"] == "Guest" else user["name"])
    st.text_input("Name on the palm tag and certificate", key="owner_name", placeholder="Your name")
    ui.save("owner_name")
    ready = bool(o["owner_name"].strip())

if p["delivery"] == "courier":
    ui.keep("address", "")
    st.text_input("Delivery address for the dates", key="address", placeholder="Villa 12, Al Jimi, Al Ain")
    ui.save("address")
else:
    ui.html('<div class="th-note">' + ui.icon("pin") + f'<span>Collect your box at <b>{ui.esc(f["name"])}</b> '
            'at harvest. The family will message you when it is ready.</span></div>')

ui.section("Order summary")
fee = data.certificate_fee(cert.lower())
rows = [("Farm", f["name"]), ("Dates", o["date_type"]), ("Package", p["name"]),
        ("Price", ui.money(p["price"])), (f"{cert} certificate", ui.money(fee) if fee else "Free")]
table = "".join(f"<tr><td class='th-muted'>{k}</td><td>{ui.esc(v)}</td></tr>" for k, v in rows)
table += f"<tr class='th-total'><td>Total</td><td>{ui.money(total)}</td></tr>"
with st.container(key="card_summary"):
    ui.html(f'<table class="th-summary">{table}</table>')


@st.dialog("Checkout")
def pay():
    ui.html(f'<div class="th-between"><b>Total</b><b style="font-size:1.2rem;color:var(--green)">{ui.money(total)}</b></div>'
            f'<div class="th-muted" style="margin-bottom:.4rem">{ui.esc(p["name"])} · {ui.esc(f["name"])}</div>'
            '<div class="th-testmode">TEST MODE · you won\'t be charged</div>')
    st.text_input("Name on card", value=user["name"])
    st.text_input("Card number", value="4242 4242 4242 4242")
    c1, c2 = st.columns(2)
    c1.text_input("Expiry", value="12/28")
    c2.text_input("CVC", value="123", type="password")
    ui.html('<div class="th-note">' + ui.icon("check") + '<span>Half goes to the family now, the rest at harvest. '
            'Secure checkout.</span></div>')
    if st.button(f"Pay {ui.money(total)}", type="primary", width="stretch", icon=":material/lock:"):
        send = o.get("send_when") or "Send now"
        record = data.create_adoption({
            "buyer_name": (o.get("sender_name") or user["name"]).strip() if gifting else o["owner_name"].strip(),
            "buyer_contact": user["contact"],
            "mode": "gift" if gifting else "self",
            "owner_name": o.get("owner_name", user["name"]).strip(),
            "owner_contact": o.get("owner_contact", user["contact"]),
            "occasion": o.get("occasion") or "", "message": o.get("message", ""),
            "send_when": "Now" if send == "Send now" else str(o.get("send_date")),
            "farm_id": f["id"], "date_type": o["date_type"], "package_id": p["id"],
            "certificate": cert.lower(), "address": o.get("address", ""),
        })
        st.session_state.last_adoption = record["id"]
        st.session_state.celebrate = True
        st.session_state.order = {}
        st.session_state.go_certificate = True
        st.rerun()


with ui.sticky():
    if ui.button(f"Continue to payment · {ui.money(total)}", key="pay", primary=True, disabled=not ready):
        pay()
