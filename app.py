"""Thamra — adopt a date palm on a Liwa family farm.

Run with:   streamlit run app.py

This file decides which screens a person can open:
  - not signed in  -> Welcome, and the gift screen if they opened a gift link
  - visitor        -> Home, Explore, My palms, Inbox, Profile, and the adoption steps
  - farmer         -> Farmer app
"""

import streamlit as st

from core import data, seed, ui

st.set_page_config(page_title="Thamra · ثمرة", page_icon="assets/icon.png", layout="centered")

# First run on a new laptop: create the demo accounts, adoptions and updates.
if not (data.DATA / "users.json").exists():
    seed.reset()

ui.load_css()

# A gift link looks like  http://localhost:8501/?gift=CODE
if "gift" in st.query_params:
    st.session_state.gift_code = st.query_params["gift"]
    del st.query_params["gift"]

# Still logged in after a refresh? The link carries a token (?s=...).
if ui.user() is None and st.query_params.get("s"):
    st.session_state.user = data.find_token(st.query_params["s"])
user = ui.user()
if user and st.query_params.get("s") != user.get("token"):
    st.query_params["s"] = user["token"]
role = user["role"] if user else "guest"

# Which screens each kind of person may open, and where they start.
ALLOWED = {
    "guest": ["login", "gift"],
    "customer": ["home", "explore", "farm", "dates", "packages", "details", "certificate", "gift",
                 "my_palms", "palm", "profile", "inbox", "journal", "account"],
    "farmer": ["farmer"],
    "team": ["team"],
}
START = {"guest": "gift" if st.session_state.get("gift_code") else "login", "customer": "home", "farmer": "farmer",
         "team": "team"}

pages = {name: st.Page(path, title="Thamra", url_path=name, default=(name == START[role]))
         for name, path in ui.PAGE.items()}
current = st.navigation(list(pages.values()), position="hidden")

# Opened a screen you can't use (for example after signing out)? Go to your start screen.
name = (next((n for n, pg in pages.items() if pg is current), None)
        or next((n for n, pg in pages.items() if pg.url_path == current.url_path), START[role]))
if name not in ALLOWED[role]:
    st.switch_page(pages[START[role]])

if role == "customer" and name in [t[0] for t in ui.TABS]:
    ui.tab_bar(name)

current.run()
