"""Explore: every partner farm, with a filter by date type."""

import streamlit as st

from core import data, ui
from core.ui import L, esc, tr

ui.screen_title(tr("Explore the farms", "استكشف المزارع"),
                tr(f"These are the Liwa family farms in Thamra. Open a farm to read its story, see its dates and "
                   f"how to visit. Each farm takes a limited number of adoptions a season, so every palm gets real care.",
                   "هذه مزارع العائلات في ليوا المشاركة في ثمرة. افتح أي مزرعة لتقرأ قصتها وترى رطبها وطريقة زيارتها. "
                   "تقبل كل مزرعة عددًا محدودًا من التبنّي في الموسم، لتحظى كل نخلة برعاية حقيقية."))

types = ["all"] + list(data.date_types())
st.session_state.setdefault("date_filter", "all")
pick = st.pills("filter", types, key="date_filter", label_visibility="collapsed",
                format_func=lambda t: tr("All dates", "كل الأنواع") if t == "all" else ui.type_name(t)) or "all"

shown = [f for f in data.farms() if pick == "all" or pick in f["dates"]]
for f in shown:
    chips = "".join(f'<span class="th-chip gold">{esc(ui.type_name(d))}</span>' for d in f["dates"])
    with st.container(key=f"card_farm_{f['id']}"):
        ui.html(f"""
        <img class="th-photo" src="{ui.farm_picture(f)}" alt="">
        <p class="th-h" style="margin-top:.6rem">{esc(L(f, "name"))}</p>
        <div class="th-note">{ui.icon("pin")}<span>{esc(L(f, "location"))} · {esc(L(f, "since"))}</span></div>
        <div style="margin:.2rem 0 .5rem">{chips}</div>
        {ui.spots_bar(f)}
        """)
        if st.button(tr("Visit farm", "زيارة المزرعة"), key=f"more_{f['id']}", width="stretch", type="primary"):
            st.session_state.farm_view = f["id"]
            ui.go("farm")
