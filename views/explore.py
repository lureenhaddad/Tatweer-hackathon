"""Explore: all partner farms, with a filter by date type."""

import streamlit as st

from core import data, ui

o = ui.order()
gifting = o.get("mode") == "As a gift"

ui.screen_title("Choose a farm",
                f"These are the Liwa family farms you can adopt from. Each one takes only {data.farms()[0]['cap']} "
                "adoptions a season, so every palm gets real care. Tap <b>Adopt here</b> to start.",
                kicker="Step 1 · Gift a palm" if gifting else "Step 1 · Adopt a palm")

types = ["All dates"] + list(data.date_types())
st.session_state.setdefault("date_filter", "All dates")
pick = st.pills("Filter", types, key="date_filter", label_visibility="collapsed") or "All dates"


def start(farm_id, next_page):
    """Begin (or restart) an adoption at this farm, keeping 'for me' or 'gift'."""
    mode = ui.order().get("mode", "For me")
    ui.order().clear()
    ui.order().update({"mode": mode, "farm_id": farm_id})
    if pick != "All dates":
        ui.order()["date_type"] = pick
    ui.go(next_page)


shown = [f for f in data.farms() if pick == "All dates" or pick in f["dates"]]
if not shown:
    st.caption("No farm grows this date yet.")
for f in shown:
    left = data.spots_left(f["id"])
    chips = "".join(f'<span class="th-chip gold">{d}</span>' for d in f["dates"])
    with st.container(key=f"card_farm_{f['id']}"):
        ui.html(f"""
        <img class="th-photo" src="{ui.farm_picture(f)}" alt="">
        <p class="th-h" style="margin-top:.6rem">{ui.esc(f["name"])}</p>
        <div class="th-muted">{ui.esc(f["name_ar"])}</div>
        <div class="th-note">{ui.icon("pin")}<span>{ui.esc(f["location"])} · {ui.esc(f["since"])}</span></div>
        <div style="margin:.2rem 0 .5rem">{chips}</div>
        {ui.spots_bar(f)}
        """)
        c1, c2 = st.columns(2)
        if c1.button("About the farm", key=f"more_{f['id']}", width="stretch"):
            start(f["id"], "farm")
        if c2.button("Adopt here" if left else "Full", key=f"adopt_{f['id']}", type="primary",
                     disabled=left == 0, width="stretch"):
            start(f["id"], "dates")
