"""Farm profile: the family's story, their dates, visiting, and their journal."""

import streamlit as st

from core import art, data, ui
from core.ui import L, esc, tr

f = data.farm(st.session_state.get("farm_view") or "")
if not f:
    ui.go("explore")
types = data.date_types()
left = data.spots_left(f["id"])

ui.top_bar(tr("The farm", "المزرعة"), back_to="explore")
ui.html(f'<div class="th-lead th-center">{tr("Meet the family who will look after your palm.", "تعرّف على العائلة التي سترعى نخلتك.")}</div>')

fu = data.farmer_of(f["id"]) or {}
ui.html(f"""
<img class="th-photo tall" src="{ui.farm_picture(f)}" alt="">
<p class="th-t" style="font-size:1.35rem;margin-top:.8rem">{esc(L(f, "name"))}</p>
<div class="th-note">{ui.icon("pin")}<span>{esc(L(f, "location"))}</span></div>
<span class="th-chip">{esc(L(f, "family"))}</span><span class="th-chip gold">{esc(L(f, "since"))}</span>
""")
with st.container(key="soft_story"):
    ui.html(f'<div class="th-quote">{esc(L(f, "story"))}</div>'
            f'<div class="th-sign">— {esc(L(fu, "name") or L(f, "family"))}</div>')

ui.section(tr("Dates grown here", "الرطب في هذه المزرعة"), tr("swipe →", "← اسحب"))
def tile(d):
    n = f["palms"][d]
    count = tr(f"{n} palms", f"{n} نخلة")
    return (f'<div class="th-tile date"><img src="{art.data_uri(art.date_fruit_svg(types[d]["color"]))}" alt="">'
            f'<div><b>{esc(ui.type_name(d))}</b><small>{count}</small>'
            f'<p>{tr("Harvest in", "الحصاد في")} {esc(L(types[d], "harvest"))}</p></div></div>')


tiles = "".join(tile(d) for d in f["dates"])
ui.html(f'<div class="th-scroll">{tiles}</div>')

ui.section(tr("Visit the farm", "زُر المزرعة"))
with st.container(key="card_visit"):
    ui.html(ui.bullet_list([("sun", esc(L(f, "visit"))),
                            ("users", tr("Questions? ", "أسئلة؟ ") + esc(f["farmer_contact"]))]))

tales = data.stories(f["id"])
if tales:
    ui.section(tr("Farm journal", "يوميات المزرعة"), tr("stories from the family", "قصص من العائلة"))
    ui.story_card(tales[0], "farm", show_farm=False)
    if len(tales) > 1 and ui.button(tr(f"Read all {len(tales)} stories from this farm", f"اقرأ كل القصص ({len(tales)})"),
                                    key="all_stories", icon=":material/menu_book:"):
        st.session_state.journal_farm = f["id"]
        ui.go("journal")
st.write("")
st.write("")

with ui.sticky():
    ui.html(ui.spots_bar(f))
    c1, c2 = st.columns(2)
    if c1.button(tr("Adopt here", "تبنَّ هنا"), key="adopt", type="primary", disabled=left == 0, width="stretch"):
        ui.order().clear()
        ui.order().update({"mode": "self", "farm_id": f["id"], "from_farm": True})
        ui.go("dates")
    if c2.button(tr("Gift from here", "أهدِ من هنا"), key="giftfarm", icon=":material/redeem:", disabled=left == 0,
                 width="stretch"):
        ui.order().clear()
        ui.order().update({"mode": "gift", "farm_id": f["id"], "from_farm": True})
        ui.go("dates")
