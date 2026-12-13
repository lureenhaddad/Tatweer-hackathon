"""Packages: for me or as a gift, the box size, and a digital or printed certificate."""

import streamlit as st

from core import data, ui

o = ui.need("farm_id", "date_type")
o.setdefault("mode", "For me")
o.setdefault("certificate", "Digital")

ui.top_bar("Choose a package", back="dates", step=3)

ui.keep("mode", "For me")
mode = ui.choice("Who is this palm for?", ["For me", "As a gift"], key="mode") or o["mode"]
o["mode"] = mode
gifting = mode == "As a gift"

shown = ["gift-box", "family-box", "legacy"] if gifting else ["starter-pickup", "starter-courier", "family-box", "legacy"]
if o.get("package_id") not in shown:
    o.pop("package_id", None)

for pid in shown:
    p = data.package(pid)
    chosen = o.get("package_id") == pid
    badge = ""
    if p["legacy"]:
        badge = '<span class="th-chip brown">Plants a new palm</span>'
    elif pid == "family-box":
        badge = '<span class="th-chip gold">Best value</span>'
    with st.container(key=f"{'picked' if chosen else 'pick'}_pkg_{pid}"):
        ui.html(f'<div class="th-between" style="align-items:flex-start"><div><p class="th-h">{ui.esc(p["name"])}</p>{badge}</div>'
                f'<div class="th-price">{ui.money(p["price"])}</div></div>' +
                ui.bullet_list([("check", ui.esc(x)) for x in p["includes"]]))
        if st.button("Selected ✓" if chosen else "Choose", key=f"pkg_{pid}", width="stretch",
                     type="primary" if chosen else "secondary"):
            o["package_id"] = pid
            st.rerun()

ui.keep("certificate", "Digital")
cert = ui.choice("Adoption certificate", ["Digital", "Printed"], key="certificate") or o["certificate"]
o["certificate"] = cert
st.caption("Digital is free and arrives right away. Printed (+AED 20) comes with the dates.")

with ui.sticky():
    if ui.button("Continue", key="next", primary=True, disabled="package_id" not in o):
        ui.go("details")
