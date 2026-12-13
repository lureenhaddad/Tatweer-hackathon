"""Welcome: a short intro (like when you first open an app), then create an account or log in.

Visitors make their own username and password. Farmers log in with the account
the Thamra team made for their farm (see README).
"""

import streamlit as st

from core import art, data, ui

ss = st.session_state
gift = data.adoption_by_code(ss.get("gift_code", ""))
screen = ss.setdefault("welcome", "intro")   # intro -> signup / login / farmer

if gift and screen == "intro":
    screen = ss.welcome = "login" if data.find_user(gift["owner_contact"]) else "signup"

INTRO = [
    ("Adopt a palm in Liwa", "Choose a family farm in the Liwa Oasis and adopt one of their date palms for the season.",
     ui.palm_picture()),
    ("Follow it all season", "The family sends you photos and news of your palm. They arrive in your Inbox, "
     "from pollination in spring to harvest in summer.", art.data_uri(art.journey_svg("pollination"))),
    ("Taste your dates", "At harvest your palm's dates are packed by hand and sent to you. "
     "You can also gift a palm to someone you love.", art.data_uri(art.journey_svg("packed"))),
]


def go_to(name):
    ss.welcome = name
    st.rerun()


# ---------------- intro slides ----------------
if screen == "intro":
    i = ss.setdefault("intro_i", 0)
    title, text, pic = INTRO[i]
    style = "width:220px;border-radius:50%" if i == 0 else "width:100%;max-width:340px;border-radius:24px"
    dots = "".join(f'<i class="{"on" if j == i else ""}"></i>' for j in range(len(INTRO)))
    ui.html(f"""
    <div class="th-onb">
      <div class="th-logo" style="justify-content:center;font-family:Lora,serif;font-size:1.4rem">Thamra <span style="color:var(--gold);font-size:1rem">ثمرة</span></div>
      <img src="{pic}" style="{style};margin-top:1.4rem" alt="">
      <h2>{title}</h2><p>{text}</p>
      <div class="dots">{dots}</div>
    </div>""")
    if i < len(INTRO) - 1:
        if ui.button("Next", key="next", primary=True):
            ss.intro_i = i + 1
            st.rerun()
        if st.button("Skip", type="tertiary", width="stretch"):
            ss.intro_i = len(INTRO) - 1
            st.rerun()
    else:
        if ui.button("Create an account", key="to_signup", primary=True):
            go_to("signup")
        if ui.button("I already have an account", key="to_login"):
            go_to("login")
        if st.button("I'm a partner farmer", type="tertiary", icon=":material/agriculture:", width="stretch"):
            go_to("farmer")

# ---------------- create an account ----------------
elif screen == "signup":
    ui.top_bar("Create your account")
    if gift:
        ui.explain(f"<b>{ui.esc(gift['buyer_name'])}</b> sent you a palm! Use <b>{ui.esc(gift['owner_contact'])}</b> "
                   "as your email so it appears in your account.")
    else:
        ui.html('<div class="th-lead th-center">It takes a few seconds. You\'ll use your username and password to log in.</div>')
    with st.form("signup", border=False):
        name = st.text_input("Full name", value=gift["owner_name"] if gift else "", placeholder="Hala Saad")
        username = st.text_input("Username", placeholder="hala.saad")
        contact = st.text_input("Email", value=gift["owner_contact"] if gift else "", placeholder="you@example.com",
                                help="If someone gifts you a palm, it is linked to this email.")
        password = st.text_input("Password", type="password", placeholder="At least 6 characters")
        password2 = st.text_input("Confirm password", type="password")
        if st.form_submit_button("Create account", type="primary", width="stretch"):
            problem = None
            if not (name.strip() and username.strip() and contact.strip() and password):
                problem = "Please fill in every box."
            elif " " in username.strip():
                problem = "Usernames can't have spaces."
            elif data.find_username(username):
                problem = "That username is taken. Try another one."
            elif data.find_user(contact):
                problem = "There's already an account with this email. Log in instead."
            elif len(password) < 6:
                problem = "Your password needs at least 6 characters."
            elif password != password2:
                problem = "The two passwords don't match."
            if problem:
                st.error(problem)
            else:
                ui.sign_in(data.create_user(name, username, contact, password))
    if st.button("Already have an account? Log in", type="tertiary", width="stretch"):
        go_to("login")
    if st.button("Back", type="tertiary", width="stretch", key="back_s"):
        ss.pop("gift_code", None)
        go_to("intro")

# ---------------- log in (visitors and farmers) ----------------
else:
    farmer = screen == "farmer"
    ui.top_bar("Farmer log in" if farmer else "Welcome back")
    if farmer:
        ui.explain("Partner farmers don't sign up here. The Thamra team gives each farm its username and password.",
                   "")
    elif gift:
        ui.explain(f"Log in as <b>{ui.esc(gift['owner_contact'])}</b> to see the palm from "
                   f"<b>{ui.esc(gift['buyer_name'])}</b>.")
    with st.form(f"login_{screen}", border=False):
        who = st.text_input("Username or email", placeholder="mansouri" if farmer else "your username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in", type="primary", width="stretch"):
            found = data.check_login(who, password)
            if not found:
                st.error("That username or password isn't right. Please try again.")
            elif farmer and found["role"] != "farmer":
                st.error("This is a visitor account. Use the normal log in.")
            else:
                ui.sign_in(found)
    if not farmer and st.button("New here? Create an account", type="tertiary", width="stretch"):
        go_to("signup")
    if st.button("Back", type="tertiary", width="stretch", key="back_l"):
        ss.pop("gift_code", None)
        go_to("intro")
