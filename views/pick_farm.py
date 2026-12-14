"""Adoption step 2: choose the farm (only farms that grow the chosen dates)."""

import streamlit as st

from core import art, data, ui
from core.ui import L, esc, tr

o = ui.need("mode")
dtype = o.get("date_type")
shown = data.farms_growing(dtype) if dtype else data.farms()
types = data.date_types()

ui.top_bar(tr("Choose a farm", "اختر المزرعة"), back_to="dates", step=2)
ui.screen_title(tr("Which family farm?", "أي مزرعة عائلية؟"),
                tr(f"These farms grow <b>{esc(dtype)}</b>. The family you choose looks after the palm and sends the weekly updates."
                   if dtype else "All partner farms. Choose one, then pick one of the dates it grows.",
                   f"هذه المزارع تزرع <b>{esc(types[dtype]['ar'])}</b>. العائلة التي تختارها ترعى النخلة وترسل التحديثات الأسبوعية."
                   if dtype else "كل المزارع الشريكة. اختر واحدة، ثم اختر أحد أنواع الرطب فيها."))

for f in shown:
    left = data.spots_left(f["id"])
    chosen = o.get("farm_id") == f["id"]
    with st.container(key=f"{'picked' if chosen else 'pick'}_farm_{f['id']}"):
        ui.html(f"""
        <div class="th-row">
          <div class="th-thumb" style="width:82px;height:82px"><img src="{ui.farm_picture(f)}" alt=""></div>
          <div style="flex:1;min-width:0">
            <p class="th-h">{esc(L(f, "name"))}</p>
            <div class="th-muted">{esc(L(f, "location"))} · {esc(L(f, "since"))}</div>
            {"".join(f'<span class="th-chip gold">{esc(ui.type_name(d))}</span>' for d in f["dates"])}
          </div>
        </div>{ui.spots_bar(f)}""")
        c1, c2 = st.columns(2)
        if c1.button(tr("About the farm", "عن المزرعة"), key=f"about_{f['id']}", width="stretch"):
            st.session_state.farm_view = f["id"]
            ui.go("farm")
        if c2.button(tr("Selected ✓", "تم الاختيار ✓") if chosen else tr("Choose", "اختر"), key=f"farm_{f['id']}",
                     width="stretch", type="primary" if chosen else "secondary", disabled=left == 0):
            o["farm_id"] = f["id"]
            st.rerun()

if o.get("farm_id") and not dtype:
    f = data.farm(o["farm_id"])
    ui.section(tr("Which of its dates?", "أي نوع من رطبها؟"))
    pick = st.segmented_control("dates", f["dates"], key="pf_dtype", label_visibility="collapsed",
                                format_func=ui.type_name, width="stretch")
    if pick:
        o["date_type_pending"] = pick

st.write("")
with ui.sticky():
    ready = o.get("farm_id") and (dtype or o.get("date_type_pending"))
    if ui.button(tr("Continue", "متابعة"), key="next", primary=True, disabled=not ready):
        if not dtype:
            o["date_type"] = o.pop("date_type_pending")
        ui.go("packages")
