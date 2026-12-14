"""Adoption step 1: which dates do you love? (Step 2 when the person started from a farm.)"""

import streamlit as st

from core import art, data, ui
from core.ui import L, esc, tr

o = ui.need("mode")
gift = ui.gifting()
farm = data.farm(o["farm_id"]) if o.get("from_farm") else None
types = data.date_types()
names = farm["dates"] if farm else list(types)

ui.top_bar(tr("Gift a palm", "أهدِ نخلة") if gift else tr("Adopt a palm", "تبنَّ نخلة"), back_to="home",
           step=2 if farm else 1)
ui.screen_title(tr("Which dates would they love?", "أي رطب سيحبّه؟") if gift else
                tr("Which dates do you love?", "أي رطب تحب؟"),
                (tr(f"<b>{esc(farm['name'])}</b> grows these. Your palm will be one of them, so its dates are the ones you'll taste at harvest.",
                    f"تزرع <b>{esc(farm['name_ar'])}</b> هذه الأنواع. ستكون نخلتك من أحدها، ورطبها هو ما ستتذوقه في الحصاد.")
                 if farm else
                 tr("Pick the dates first. Your palm will be this type, so these are the dates you'll get at harvest. "
                    "Next, we'll show you the farms that grow them.",
                    "اختر الرطب أولًا. ستكون نخلتك من هذا النوع، وهذا ما ستحصل عليه في الحصاد. "
                    "بعدها سنعرض لك المزارع التي تزرعه.")))

for name in names:
    t = types[name]
    chosen = o.get("date_type") == name
    growers = len(data.farms_growing(name))
    with st.container(key=f"{'picked' if chosen else 'pick'}_date_{name}"):
        ui.html(f"""
        <div class="th-row">
          <img src="{art.data_uri(art.date_fruit_svg(t["color"]))}" style="width:70px;height:70px" alt="">
          <div style="flex:1">
            <div class="th-between"><p class="th-h">{esc(ui.type_name(name))}</p>
              <span class="th-muted">{esc(name if ui.ar() else t["ar"])}</span></div>
            <div style="font-size:.86rem;margin:.15rem 0 .3rem">{esc(L(t, "taste"))}</div>
            <span class="th-chip">{tr("Harvest", "الحصاد")} · {esc(L(t, "harvest"))}</span>
            {"" if farm else f'<span class="th-chip gold">{tr(f"{growers} farm" + ("s" if growers != 1 else ""), f"{growers} مزرعة" if growers == 1 else f"{growers} مزارع")}</span>'}
          </div>
        </div>""")
        if st.button(tr("Selected ✓", "تم الاختيار ✓") if chosen else tr("Choose", "اختر"), key=f"date_{name}",
                     width="stretch", type="primary" if chosen else "secondary"):
            o["date_type"] = name
            if not farm:
                o.pop("farm_id", None)
            st.rerun()

if not farm:
    if st.button(tr("Not sure? Show me all the farms", "لست متأكدًا؟ اعرض كل المزارع"), type="tertiary", width="stretch"):
        o["date_type"] = None
        ui.go("pick_farm")

st.write("")
with ui.sticky():
    if ui.button(tr("Continue", "متابعة"), key="next", primary=True, disabled=not o.get("date_type")):
        ui.go("packages" if farm else "pick_farm")
