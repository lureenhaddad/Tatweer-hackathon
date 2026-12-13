"""Home: greeting, adopt or gift, your palm, Discover Liwa, the dates, the farms, how it works."""

import streamlit as st

from core import art, data, ui

user = ui.user()

# Coming from a gift link? Take them straight to their new palm.
code = st.session_state.pop("gift_code", None)
if code:
    g = data.adoption_by_code(code)
    if g and g["owner_contact"] == user["contact"]:
        st.session_state.palm_id = g["id"]
        ui.go("palm")

unread = data.unread_count(user["contact"])
c1, c2 = st.columns([5, 1], vertical_alignment="center")
with c1:
    ui.html(f'<div class="th-hello">Ahlan wa sahlan</div><div class="th-name">{ui.esc(ui.first_name())}</div>')
with c2, st.container(key="bell"):
    if st.button(str(unread) if unread else "", icon=":material/notifications:", key="bell_btn",
                 help="Your Inbox: news from the farm"):
        ui.go("inbox")


def start(mode):
    ui.order().clear()
    ui.order()["mode"] = mode
    ui.go("explore")


with st.container(key="hero"):
    ui.html(f"""
    <div class="th-hero-in">
      <div><div class="th-kicker">This season in Liwa</div>
      <h2>Grow a palm,<br>taste its dates</h2>
      <p>Adopt a palm on a Liwa family farm and follow it to harvest.</p></div>
      <img src="{ui.palm_picture()}" alt="">
    </div>""")
    b1, b2 = st.columns(2)
    if b1.button("Adopt a palm", type="primary", width="stretch"):
        start("For me")
    if b2.button("Gift a palm", icon=":material/redeem:", width="stretch"):
        start("As a gift")

mine = sorted(data.palms_for_user(user["contact"]), key=lambda a: a["id"], reverse=True)

# ---- a short checklist so first-time testers know what to try ----
if not user.get("guide_hidden"):
    my_ids = {a["id"] for a in mine}
    todo = [
        ("Adopt or gift a palm", bool(mine or data.gifts_sent_by(user["contact"]))),
        ("Open your palm and check for updates", any(a.get("journey") for a in mine)),
        ("Read a story in the farm journal", bool(user.get("read_journal"))),
        ("Say thank you to a farm family", any(t["adoption_id"] in my_ids for f in data.farms() for t in data.thanks_for(f["id"]))),
        ("Rate Thamra in your Profile", any(f["username"] == user.get("username") for f in data.feedback())),
    ]
    done = sum(d for _, d in todo)
    rows = "".join(f'<div class="th-check {"ok" if d else ""}"><i>{"✓" if d else ""}</i>{t}</div>' for t, d in todo)
    with st.container(key="card_guide"):
        ui.html(f'<div class="th-between"><p class="th-h">Get started with Thamra</p><span class="th-chip gold">{done} of {len(todo)}</span></div>'
                f'<div class="th-muted" style="margin:.1rem 0 .4rem">A few things to do in your first week.</div>{rows}')
        if st.button("Hide this list", key="hide_guide", type="tertiary"):
            st.session_state.user = data.set_user_flag(user["contact"], "guide_hidden", True)
            st.rerun()
if mine:
    a = mine[0]
    got, _ = data.journey(a)
    latest = ui.esc(got[-1]["title"]) if got else "First update on its way"
    ui.section("Your palm", f"{len(mine)} growing" if len(mine) > 1 else "")
    with st.container(key="card_mypalm"):
        ui.html(ui.palm_row(a, f'<div class="th-muted">Latest: <b style="color:var(--brown)">{latest}</b></div>'))
        if st.button("Open my palm", key="see_palm", width="stretch", icon=":material/arrow_forward:"):
            st.session_state.palm_id = a["id"]
            ui.go("palm")
elif user.get("guide_hidden"):
    ui.explain("<b>How it works:</b> pick a farm, choose your dates, and we match you with a grown "
               "<b>big sister</b> palm. The family sends you photos all season, and her dates are yours at harvest.",
               "")

# ---- Discover Liwa: a few things to love about the place ----
tiles = []
for s in data.liwa():
    drawing = art.farm_scene_svg(s["art"]) if s["art"] in art.SCENES else art.update_svg(s["art"])
    tiles.append(f'<div class="th-tile"><img src="{ui.picture(s.get("image"), drawing)}" alt="">'
                 f'<div><small>{ui.esc(s["ar"])}</small><b>{ui.esc(s["title"])}</b><p>{ui.esc(s["text"])}</p></div></div>')
ui.section("Discover Liwa", "swipe →")
ui.html(f'<div class="th-scroll">{"".join(tiles)}</div>')

# ---- the farm journal ----
ui.section("From the farm journal", "new stories")
ui.story_card(data.stories()[0], "home")
if ui.button("Read more stories from the farms", key="journal", icon=":material/menu_book:"):
    st.session_state.journal_farm = "All farms"
    st.session_state.journal_back = "home"
    ui.go("journal")

# ---- the dates of Liwa ----
dates = "".join(
    f'<div class="th-tile date"><img src="{art.data_uri(art.date_fruit_svg(t["color"]))}" alt="">'
    f'<div><b>{name}</b><small>{t["ar"]}</small><p>{ui.esc(t["taste"])}</p></div></div>'
    for name, t in data.date_types().items())
ui.section("Dates of Liwa", "swipe →")
ui.html(f'<div class="th-scroll">{dates}</div>')

# ---- the farm families ----
ui.section("Meet the families", f"{len(data.farms())} farms")
for f in data.farms()[:2]:
    with st.container(key=f"card_home_{f['id']}"):
        ui.html(f'<div class="th-row"><div class="th-thumb" style="width:64px;height:64px">'
                f'<img src="{ui.farm_picture(f)}" alt=""></div><div style="flex:1;min-width:0">'
                f'<p class="th-h">{ui.esc(f["name"])}</p><div class="th-muted">{ui.esc(f["location"])}</div>'
                f'{"".join(f"<span class=th-chip>{d}</span>" for d in f["dates"])}</div></div>')
        if st.button("Visit farm", key=f"visit_{f['id']}", width="stretch"):
            ui.order().clear()
            ui.order().update({"mode": "For me", "farm_id": f["id"]})
            ui.go("farm")
if ui.button("See all farms", key="all_farms", icon=":material/arrow_forward:"):
    ui.go("explore")
