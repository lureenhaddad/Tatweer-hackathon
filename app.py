"""Thamra — adopt a date palm on a Liwa family farm.

Run with:   streamlit run app.py

This file decides which screens a person can open:
  - not signed in  -> intro video and language, then log in / sign up (and the gift screen from a gift link)
  - visitor        -> Home, Explore, My palms, Inbox, Profile, and the adoption steps
  - farmer         -> Farmer app
"""

import streamlit as st

from core import data, seed, ui

st.set_page_config(page_title="Thamra · ثمرة", page_icon="assets/icon.png", layout="centered")

# First run on a new laptop (or data from an older version): create the demo accounts, adoptions and updates.
if seed.needs_reset():
    seed.reset()

# A gift link looks like  https://thamra.streamlit.app/?gift=CODE
if "gift" in st.query_params:
    st.session_state.gift_code = st.query_params["gift"]
    st.session_state.pop("seen_intro", None)     # people who open a gift see the intro too
    del st.query_params["gift"]

# Still logged in after a refresh? The link carries a token (?s=...).
if ui.user() is None and st.query_params.get("s"):
    found = data.find_token(st.query_params["s"])
    if found:
        st.session_state.user = found
        st.session_state.lang = found.get("lang", "en")
        st.session_state.seen_intro = True
user = ui.user()
if user:
    st.session_state.user = user = data.find_user(user["contact"]) or user   # always the latest saved version
    if not st.session_state.get("no_keep") and st.query_params.get("s") != user.get("token"):
        st.query_params["s"] = user["token"]
role = user["role"] if user else "guest"

ui.load_css()

# Which screens each kind of person may open, and where they start.
ALLOWED = {
    "guest": ["intro", "login", "gift"],
    "customer": ["home", "explore", "farm", "dates", "pick_farm", "packages", "details", "certificate", "gift",
                 "my_palms", "palm", "profile", "inbox", "journal", "account"],
    "farmer": ["farmer", "farmer_palm"],
    "team": ["team"],
}
if role == "guest":
    start = "intro" if not st.session_state.get("seen_intro") else ("gift" if st.session_state.get("gift_code") else "login")
else:
    start = {"customer": "home", "farmer": "farmer", "team": "team"}[role]

pages = {name: st.Page(path, title="Thamra", url_path=name, default=(name == start))
         for name, path in ui.PAGE.items()}
current = st.navigation(list(pages.values()), position="hidden")

# Opened a screen you can't use (for example after signing out)? Go to your start screen.
name = (next((n for n, pg in pages.items() if pg is current), None)
        or next((n for n, pg in pages.items() if pg.url_path == current.url_path), start))
if name not in ALLOWED[role] or (role == "guest" and name != "intro" and not st.session_state.get("seen_intro")):
    st.switch_page(pages[start])
# Someone who opened a gift link and just logged in: show them their gift first.
if role == "customer" and st.session_state.get("gift_code") and name != "gift":
    st.switch_page(pages["gift"])
st.session_state.page = name

if role == "customer" and name in ui.TABS:
    ui.tab_bar(name)

current.run()
