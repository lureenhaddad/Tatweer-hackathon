"""Farm profile: the family's story, their palms, the season, visiting and news."""

import streamlit as st

from core import art, data, ui

o = ui.need("farm_id")
f = data.farm(o["farm_id"])
types = data.date_types()
left = data.spots_left(f["id"])

ui.top_bar("The farm", back="explore", step=1)

ui.html(f"""
<img class="th-photo tall" src="{ui.farm_picture(f)}" alt="">
<div class="th-between" style="margin-top:.8rem">
  <p class="th-t" style="font-size:1.35rem">{ui.esc(f["name"])}</p>
</div>
<div class="th-muted" style="margin:.1rem 0 .3rem">{ui.esc(f["name_ar"])}</div>
<div class="th-note">{ui.icon("pin")}<span>{ui.esc(f["location"])}</span></div>
<span class="th-chip">{ui.esc(f["family"])}</span><span class="th-chip gold">{ui.esc(f["since"])}</span>
""")

with st.container(key="soft_story"):
    ui.html(f'<div class="th-quote">{ui.esc(f["story"])}</div><div class="th-sign">— {ui.esc(f["family"])}</div>')

ui.section("Our palms", "a big sister is picked for you")
tiles = "".join(
    f'<div class="th-tile date"><img src="{art.data_uri(art.date_fruit_svg(types[d]["color"]))}" alt="">'
    f'<div><b>{d}</b><small>{f["palms"][d]} palms</small><p>Harvest in {types[d]["harvest"]}</p></div></div>'
    for d in f["dates"])
ui.html(f'<div class="th-scroll">{tiles}</div>')

ui.section("Visit the farm")
with st.container(key="card_visit"):
    ui.html(ui.bullet_list([("sun", ui.esc(f["visit"])), ("users", f"Questions? {ui.esc(f['farmer_contact'])}")]))

tales = data.stories(f["id"])
if tales:
    ui.section("Farm journal", "stories from the family")
    ui.story_card(tales[0], "farm", show_farm=False)
    if len(tales) > 1 and ui.button(f"Read all {len(tales)} stories from this farm", key="all_stories",
                                    icon=":material/menu_book:"):
        st.session_state.journal_farm = f["name"]
        st.session_state.journal_back = "farm"
        ui.go("journal")
    st.write("")
    st.write("")

with ui.sticky():
    ui.html(ui.spots_bar(f))
    if ui.button("Adopt a palm here" if left else "Fully adopted this season", key="adopt", primary=True,
                 disabled=left == 0):
        ui.go("dates")
