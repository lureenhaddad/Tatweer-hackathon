"""Pick your dates: the date types this farm grows."""

import streamlit as st

from core import art, data, ui

o = ui.need("farm_id")
f = data.farm(o["farm_id"])
types = data.date_types()

ui.top_bar("Pick your dates", back="farm", step=2)
ui.html(f'<div class="th-muted th-center">Tasted them at the Liwa Dates Festival? Pick the one you loved.<br>'
        f'<b style="color:var(--brown)">{ui.esc(f["name"])}</b> grows these:</div>')

for name in f["dates"]:
    t = types[name]
    chosen = o.get("date_type") == name
    with st.container(key=f"{'picked' if chosen else 'pick'}_date_{name}"):
        ui.html(f"""
        <div class="th-row">
          <img src="{art.data_uri(art.date_fruit_svg(t["color"]))}" style="width:70px;height:70px" alt="">
          <div style="flex:1">
            <div class="th-between"><p class="th-h">{name}</p><span class="th-muted">{t["ar"]}</span></div>
            <div style="font-size:.86rem;margin:.15rem 0 .3rem">{ui.esc(t["taste"])}</div>
            <span class="th-chip">Harvest · {t["harvest"]}</span><span class="th-chip gold">{f["palms"][name]} palms</span>
          </div>
        </div>""")
        if st.button("Selected ✓" if chosen else f"Choose {name}", key=f"date_{name}", width="stretch",
                     type="primary" if chosen else "secondary"):
            if o.get("date_type") != name:
                o.pop("package_id", None)
            o["date_type"] = name
            st.rerun()

with ui.sticky():
    if ui.button("Continue", key="next", primary=True, disabled="date_type" not in o or o["date_type"] not in f["dates"]):
        ui.go("packages")
