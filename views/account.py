"""Account screens opened from Profile: orders, notifications, invite friends, edit profile,
password, help, rating, and terms."""

from urllib.parse import quote

import streamlit as st

from core import data, poster, ui

user = ui.user()
view = st.session_state.get("account_view", "orders")
TITLES = {"orders": "My orders", "notifications": "Notifications", "share": "Invite friends", "details": "Edit profile",
          "password": "Change password", "help": "Help & FAQ", "feedback": "Rate Thamra", "terms": "Terms & privacy"}
ui.top_bar(TITLES.get(view, "Account"), back="profile")

# ---------------- orders ----------------
if view == "orders":
    orders = data.orders_by(user["contact"])
    if not orders:
        ui.explain("You haven't placed an order yet. Adopt or gift a palm and your receipt will show here.")
    for a in orders:
        f = data.farm(a["farm_id"])
        p = data.package(a["package_id"])
        fee = data.certificate_fee(a.get("certificate", "digital"))
        total = p["price"] + fee
        who = f"Gift for {a['owner_name']}" if a["mode"] == "gift" else "For you"
        with st.container(key=f"card_order_{a['id']}"):
            ui.html(f"""
            <div class="th-between"><p class="th-h">Order {data.order_number(a)}</p><span class="th-chip">Paid</span></div>
            <div class="th-muted">{ui.nice_date(a["created"])} · {ui.esc(who)}</div>
            <table class="th-pkg" style="margin-top:.5rem">
              <tr><td>Palm</td><td>Nakhla #{a["id"]} · {ui.esc(a["date_type"])}</td></tr>
              <tr><td>Farm</td><td>{ui.esc(f["name"])}</td></tr>
              <tr><td>Package</td><td>{ui.esc(p["name"])} · {ui.money(p["price"])}</td></tr>
              <tr><td>Certificate</td><td>{a.get("certificate", "digital").title()} · {ui.money(fee) if fee else "Free"}</td></tr>
              <tr><td>Paid now</td><td>{ui.money(total / 2)} (to the family, before harvest)</td></tr>
              <tr><td>At harvest</td><td>{ui.money(total / 2)}</td></tr>
            </table>
            <div class="th-between" style="border-top:1px dashed var(--line);padding-top:.5rem;margin-top:.3rem">
              <b>Total</b><b>{ui.money(total)}</b></div>""")
            if a["owner_contact"] == user["contact"] and st.button("Open this palm", key=f"open_{a['id']}", width="stretch"):
                st.session_state.palm_id = a["id"]
                ui.go("palm")

# ---------------- notifications ----------------
elif view == "notifications":
    ui.html('<div class="th-lead">Choose what arrives in your Inbox.</div>')
    prefs = dict(user.get("prefs", {}))
    with st.container(key="card_prefs"):
        rows = [("updates", "Updates about my palms", "Photos and news from the farmer about your big sister."),
                ("harvest", "Harvest box", "When your box is packed, on its way, or ready to collect."),
                ("stories", "Farm stories", "New stories from the farms where you adopted."),
                ("gifts", "Gifts", "When someone sends you a palm, or opens one you sent.")]
        changed = False
        for k, label, help_text in rows:
            on = st.toggle(label, value=prefs.get(k, True), key=f"pref_{k}", help=help_text)
            if on != prefs.get(k, True):
                prefs[k] = on
                changed = True
        if changed:
            st.session_state.user = data.set_user_flag(user["contact"], "prefs", prefs)
            st.toast("Saved")

# ---------------- invite friends ----------------
elif view == "share":
    link = ui.app_url()
    with st.container(key="card_share"):
        ui.html('<div class="th-center"><p class="th-h">Grow Liwa together</p><div class="th-muted">Friends can scan this '
                'with their phone camera to open Thamra.</div></div>')
        c1, c2, c3 = st.columns([1, 2, 1])
        c2.image(poster.qr_png(link), width="stretch")
        st.code(link, language=None)
        msg = f"I'm growing a date palm in Liwa with Thamra 🌴 Adopt one too: {link}"
        st.link_button("Share on WhatsApp", f"https://wa.me/?text={quote(msg)}", icon=":material/share:",
                       width="stretch", type="primary")
    ui.html('<div class="th-note">' + ui.icon("sprout") + '<span><b>Tip:</b> in your phone\'s browser menu, choose '
            '<b>Add to Home Screen</b> to open Thamra like any other app.</span></div>')

# ---------------- edit profile ----------------
elif view == "details":
    with st.form("details", border=False):
        name = st.text_input("Full name", value=user["name"])
        st.text_input("Username", value=user.get("username", ""), disabled=True)
        st.text_input("Email", value=user["contact"], disabled=True,
                      help="Gifts are linked to your email, so it can't be changed here.")
        if st.form_submit_button("Save changes", type="primary", width="stretch") and name.strip():
            st.session_state.user = data.update_user_name(user["contact"], name)
            st.toast("Saved")

# ---------------- password ----------------
elif view == "password":
    with st.form("password", clear_on_submit=True, border=False):
        old = st.text_input("Current password", type="password")
        new = st.text_input("New password", type="password", placeholder="At least 6 characters")
        new2 = st.text_input("Confirm new password", type="password")
        if st.form_submit_button("Change password", type="primary", width="stretch"):
            if len(new) < 6:
                st.error("Your new password needs at least 6 characters.")
            elif new != new2:
                st.error("The two new passwords don't match.")
            elif not data.change_password(user["contact"], old, new):
                st.error("Your current password isn't right.")
            else:
                st.success("Password changed.")

# ---------------- help ----------------
elif view == "help":
    faq = [
        ("What does adopting a palm mean?",
         "You support one date palm on a Liwa family farm for a season. The family looks after it, sends you photos "
         "and news, and at harvest you receive a box of its dates."),
        ("What is a big sister palm?",
         "A grown palm that the family has cared for over many years. Your adoption is linked to her: her photos are "
         "your updates and her dates fill your box. Several people can share one big sister."),
        ("When do I get my dates?",
         "At harvest, usually July or August depending on the date type. You'll get a message in your Inbox when your "
         "box is packed and when it's on its way or ready to collect."),
        ("How does the farm get paid?",
         "Half of what you pay goes to the family straight away, before the harvest, when farms need it most. "
         "The other half is paid at harvest."),
        ("Can I visit my palm?",
         "Yes. Each farm page has visiting details, and many families welcome visitors for gahwa, especially "
         "during the Liwa Dates Festival in July."),
        ("How do I gift a palm?",
         "Tap Gift a palm on Home, choose a farm, dates and a package, then enter the person's name and email. "
         "They get a gift page with your message, and the palm appears when they sign up with that email."),
        ("What is the Legacy package?",
         "As well as the dates, the family plants a baby palm from your big sister's offshoots in your name. "
         "It keeps growing on the farm for years."),
    ]
    for q, ans in faq:
        with st.expander(q):
            st.write(ans)
    ui.explain("Still need help? Email <b>hello@thamra.ae</b> and we'll reply within a day.")

# ---------------- rating ----------------
elif view == "feedback":
    if st.session_state.pop("feedback_sent", False):
        ui.explain("Thank you! Your rating helps us make Thamra better.")
    with st.form("feedback", clear_on_submit=True, border=False):
        ui.html('<div class="th-lead">How are you finding Thamra?</div>')
        stars = st.feedback("stars", key="stars")
        liked = st.text_area("What do you like?", height=80)
        confusing = st.text_area("What could be better?", height=80)
        if st.form_submit_button("Send", type="primary", width="stretch"):
            if stars is None and not (liked.strip() or confusing.strip()):
                st.warning("Pick a star rating or write a few words first.")
            else:
                data.add_feedback(user, stars + 1 if stars is not None else None, liked, confusing)
                st.session_state.feedback_sent = True
                st.rerun()

# ---------------- terms ----------------
else:
    with st.container(key="card_terms"):
        ui.html("""
        <p class="th-h">Terms of adoption</p>
        <div style="font-size:.88rem;line-height:1.6;margin-top:.3rem">
        An adoption lasts for one date season, from adoption to harvest. Your dates come from your big sister palm;
        the amount in your box is the weight in your package. Harvest dates depend on the weather and the palm.
        If a harvest is lost to weather or disease, the family will send dates from another palm of the same farm.
        </div>
        <p class="th-h" style="margin-top:1rem">Your privacy</p>
        <div style="font-size:.88rem;line-height:1.6;margin-top:.3rem">
        We keep your name, username and email to run your account. Farmers see the name on your palm tag and your
        palm number, never your email or address; Thamra handles delivery. We never sell your data.
        </div>""")
