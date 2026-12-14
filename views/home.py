"""Home: greeting, adopt or gift, your palm, Discover Liwa, the farm journal, the dates, the farms."""

import streamlit as st

from core import art, data, ui
from core.ui import L, esc, tr

user = ui.user()

unread = data.unread_count(user["contact"])
c1, c2 = st.columns([5, 1], vertical_alignment="center")
with c1:
    ui.html(f'<div class="th-hello">{tr("Ahlan wa sahlan", "أهلًا وسهلًا")}</div><div class="th-name">{esc(ui.first_name())}</div>')
with c2, st.container(key="bell"):
    if st.button(str(unread) if unread else "", icon=":material/notifications:", key="bell_btn"):
        ui.go("inbox")


def start(mode):
    ui.order().clear()
    ui.order()["mode"] = mode
    ui.go("dates")


with st.container(key="hero"):
    ui.html(f"""
    <div class="th-hero-in">
      <div><div class="th-kicker">{tr("This season in Liwa", "هذا الموسم في ليوا")}</div>
      <h2>{tr("Grow a palm,<br>taste its dates", "ازرع نخلة،<br>وتذوّق رطبها")}</h2>
      <p>{tr("Adopt a palm on a Liwa family farm, or gift one. Follow it week by week until harvest.",
             "تبنَّ نخلة في مزرعة عائلية في ليوا أو أهدِها، وتابعها أسبوعًا بأسبوع حتى الحصاد.")}</p></div>
      <img src="{ui.palm_picture()}" alt="">
    </div>""")
    b1, b2 = st.columns(2)
    if b1.button(tr("Adopt a palm", "تبنَّ نخلة"), type="primary", width="stretch", key="adopt"):
        start("self")
    if b2.button(tr("Gift a palm", "أهدِ نخلة"), icon=":material/redeem:", width="stretch", key="gift"):
        start("gift")

mine = sorted(data.palms_for_user(user["contact"]), key=lambda a: a["id"], reverse=True)
if mine:
    a = mine[0]
    chk = data.palm_check(a)
    latest = esc(L(chk["last"], "title")) if chk["last"] else tr("First update on its way", "أول تحديث في الطريق")
    ui.section(tr("Your palm", "نخلتك"), tr(f"{len(mine)} palms", f"{len(mine)} نخلات") if len(mine) > 1 else "")
    with st.container(key="card_mypalm"):
        ui.html(ui.palm_row(a, f'<div class="th-muted">{tr("Latest", "الأحدث")}: <b style="color:var(--brown)">{latest}</b></div>'))
        if st.button(tr("Open my palm", "افتح نخلتي"), key="see_palm", width="stretch",
                     icon=":material/arrow_back:" if ui.ar() else ":material/arrow_forward:"):
            st.session_state.palm_id = a["id"]
            ui.go("palm")
else:
    ui.explain(tr("<b>How it works:</b> choose the dates you love and a Liwa family farm. A palm there gets a tag "
                  "with your name. The family sends you updates every week, and at harvest its dates are yours.",
                  "<b>كيف تعمل ثمرة:</b> اختر الرطب الذي تحبه ومزرعة عائلية في ليوا. تُعلَّق على نخلة هناك بطاقة باسمك، "
                  "وترسل لك العائلة تحديثات كل أسبوع، وفي الحصاد يكون رطبها لك."), "🌴")

# ---- Discover Liwa ----
tiles = []
for s in data.liwa():
    drawing = art.farm_scene_svg(s["art"]) if s["art"] in art.SCENES else art.update_svg(s["art"])
    tiles.append(f'<div class="th-tile"><img src="{ui.picture(s.get("image"), drawing)}" alt="">'
                 f'<div><b>{esc(L(s, "title"))}</b><p>{esc(L(s, "text"))}</p></div></div>')
ui.section(tr("Discover Liwa", "اكتشف ليوا"), tr("swipe →", "← اسحب"))
ui.html(f'<div class="th-lead" style="margin-top:-.4rem">{tr("A few things that make the Liwa Oasis special.", "أشياء تجعل واحة ليوا مميزة.")}</div>')
ui.html(f'<div class="th-scroll">{"".join(tiles)}</div>')

# ---- the farm journal ----
ui.section(tr("From the farm journal", "من يوميات المزارع"),
           info=("The **farm journal** is where the families share life on their farms: traditions, recipes, "
                 "what's new and how they care for the palms. Anyone can read it.",
                 "**يوميات المزارع** مكان تشارك فيه العائلات الحياة في مزارعها: التقاليد والوصفات والجديد "
                 "وكيف ترعى النخيل. يمكن للجميع قراءتها."))
ui.story_card(data.stories()[0], "home")
if ui.button(tr("Read more stories from the farms", "اقرأ المزيد من قصص المزارع"), key="journal", icon=":material/menu_book:"):
    st.session_state.journal_farm = None
    ui.go("journal")

# ---- the dates of Liwa ----
dates = "".join(
    f'<div class="th-tile date"><img src="{art.data_uri(art.date_fruit_svg(t["color"]))}" alt="">'
    f'<div><b>{esc(ui.type_name(name))}</b><small>{esc(name if ui.ar() else t["ar"])}</small><p>{esc(L(t, "taste"))}</p></div></div>'
    for name, t in data.date_types().items())
ui.section(tr("Dates of Liwa", "رطب ليوا"), tr("swipe →", "← اسحب"))
ui.html(f'<div class="th-scroll">{dates}</div>')

# ---- the farm families ----
ui.section(tr("Meet the families", "تعرّف على العائلات"), tr(f"{len(data.farms())} farms", f"{len(data.farms())} مزارع"))
for f in data.farms()[:2]:
    with st.container(key=f"card_home_{f['id']}"):
        ui.html(f'<div class="th-row"><div class="th-thumb" style="width:64px;height:64px">'
                f'<img src="{ui.farm_picture(f)}" alt=""></div><div style="flex:1;min-width:0">'
                f'<p class="th-h">{esc(L(f, "name"))}</p><div class="th-muted">{esc(L(f, "location"))}</div>'
                f'{"".join(f"<span class=th-chip>{esc(ui.type_name(d))}</span>" for d in f["dates"])}</div></div>')
        if st.button(tr("Visit farm", "زيارة المزرعة"), key=f"visit_{f['id']}", width="stretch"):
            st.session_state.farm_view = f["id"]
            ui.go("farm")
if ui.button(tr("See all farms", "كل المزارع"), key="all_farms"):
    ui.go("explore")

ui.tour("customer")
