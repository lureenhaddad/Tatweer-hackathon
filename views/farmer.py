"""Farmer app: overview of adoptions, post updates, harvest and delivery, farm profile.

The farmer has their own tab bar at the bottom. Each tab is a section of this one file.
"""

import streamlit as st

from core import art, data, seed, ui

user = ui.user()
f = data.farm(user["farm_id"])
rows = sorted(data.adoptions_for_farm(f["id"]), key=lambda a: a["id"], reverse=True)
sisters = {b["id"]: b for b in f["big_sisters"]}
counts = {b["id"]: sum(1 for a in rows if a["big_sister_id"] == b["id"]) for b in f["big_sisters"]}

FTABS = [("overview", "Overview", ":material/dashboard:"), ("post", "Share", ":material/add_a_photo:"),
         ("harvest", "Harvest", ":material/inventory_2:"), ("farm", "Farm", ":material/agriculture:")]
tab = st.session_state.setdefault("ftab", "overview")

with st.container(key="tabbar"):
    for col, (key, label, ic) in zip(st.columns(len(FTABS)), FTABS):
        with col, st.container(key=f"{'on' if key == tab else 'off'}_{key}"):
            if st.button(label, icon=ic, key=f"ftab_{key}", width="stretch"):
                st.session_state.ftab = key
                st.rerun()

if msg := st.session_state.pop("farmer_msg", None):
    st.toast(msg)

# ---------------- overview ----------------
if tab == "overview":
    value = data.season_value(f["id"])
    to_pack = sum(1 for a in rows if a["status"] == "Adopted")
    ui.html(f"""
    <div class="th-top">
      <div><div class="th-hello">Ahlan, {ui.esc(user["name"].split()[0])}</div>
      <div class="th-name">{ui.esc(f["name"])}</div></div>
      <div class="th-avatar">{ui.esc(user["name"][0])}</div>
    </div>""")
    with st.container(key="hero_farm"):
        ui.html(f"""
        <div class="th-hero-in"><div>
          <div class="th-kicker">This season</div>
          <h2>{len(rows)} of {f["cap"]} palms adopted</h2>
          <p>{ui.money(value)} season value · {ui.money(value / 2)} paid upfront</p>
        </div><img src="{ui.palm_picture()}" alt="" style="width:96px"></div>""")
    ui.html(f"""
    <div class="th-stat-row">
      <div class="th-stat"><b>{to_pack}</b><span>boxes to pack</span></div>
      <div class="th-stat"><b>{sum(1 for a in rows if a["mode"] == "gift")}</b><span>adopted as gifts</span></div>
    </div>""")

    notes = data.thanks_for(f["id"])
    if notes:
        ui.section("Messages from adopters", f"{len(notes)}")
        with st.container(key="soft_thanks"):
            ui.html("".join(f'<div style="margin-bottom:.7rem"><div class="th-quote">{ui.esc(t["text"])}</div>'
                            f'<div class="th-sign">{ui.esc(t["from_name"])} · Nakhla #{t["adoption_id"]} · '
                            f'{ui.nice_date(t["date"])}</div></div>' for t in notes[:3]))

    ui.section("Adoptions", "newest first")
    pick = st.pills("Big sister", ["All"] + [b["name"] for b in f["big_sisters"]], key="sister_filter",
                    label_visibility="collapsed") or "All"
    for a in rows:
        b = sisters[a["big_sister_id"]]
        if pick != "All" and b["name"] != pick:
            continue
        p = data.package(a["package_id"])
        gift = f'<span class="th-chip brown">Gift from {ui.esc(a["buyer_name"])}</span>' if a["mode"] == "gift" else ""
        with st.container(key=f"card_ad_{a['id']}"):
            ui.html(f'<div class="th-between"><p class="th-h">Nakhla #{a["id"]} · {ui.esc(a["owner_name"])}</p>'
                    f'<span class="th-chip gold">{a["status"]}</span></div>'
                    f'<div class="th-muted">{ui.esc(b["name"])} · {a["date_type"]} · {ui.esc(p["name"])}</div>'
                    f'<div class="th-muted">Adopted {ui.nice_date(a["created"])}</div>{gift}')

# ---------------- post an update ----------------
elif tab == "post":
    ui.screen_title("Share with your adopters", "Post an update about a palm, or a story about your farm.")
    st.session_state.setdefault("post_kind", "Palm update")
    kind = ui.choice("What do you want to share?", ["Palm update", "Farm story"], key="post_kind") or "Palm update"

    if kind == "Palm update":
        ui.explain("Goes to the people who adopted the palm you choose. They get it in their Inbox and on their palm's page.")
        options = ["all"] + [b["id"] for b in f["big_sisters"]]

        def label(sid):
            if sid == "all":
                return f"Whole farm · {len(rows)} adopters"
            return f"{sisters[sid]['name']} ({sisters[sid]['type']}) · {counts[sid]} adopters"

        with st.form("post_update", clear_on_submit=True, border=False):
            sid = st.selectbox("Which palm is this about?", options, format_func=label)
            stage = st.selectbox("What's happening?", data.UPDATE_STAGES,
                                 format_func=lambda x: f"{x} · {data.UPDATE_STAGES_AR[x]}")
            note = st.text_area("Message", placeholder="Pollination done today! The weather was perfect.", max_chars=280)
            photo = st.file_uploader("Photo (optional)", type=["jpg", "jpeg", "png"])
            if st.form_submit_button("Send update", type="primary", width="stretch", icon=":material/send:"):
                if not note.strip():
                    st.warning("Write a short message first.")
                else:
                    reach = data.add_update(f["id"], sid, stage, note, photo.getvalue() if photo else None,
                                            photo.name if photo else None, by=user["name"])
                    st.session_state.farmer_msg = f"Sent to {reach} adopter{'s' if reach != 1 else ''}."
                    st.rerun()
    else:
        ui.explain("Stories go in your <b>Farm journal</b>, which every visitor can read on your farm's page. "
                   "Share what's new, something you discovered, a tradition, or a recipe.")
        with st.form("post_story", clear_on_submit=True, border=False):
            title = st.text_input("Title", placeholder="Twelve new offshoots in the ground", max_chars=70)
            story_kind = st.selectbox("Type of story", data.STORY_TYPES)
            text = st.text_area("Your story", placeholder="Tell visitors what happened on the farm...", max_chars=600,
                                height=150)
            photo = st.file_uploader("Photo (optional)", type=["jpg", "jpeg", "png"], key="story_photo")
            if st.form_submit_button("Publish story", type="primary", width="stretch", icon=":material/menu_book:"):
                if not (title.strip() and text.strip()):
                    st.warning("Add a title and your story first.")
                else:
                    data.add_story(f["id"], title, story_kind, text, photo.getvalue() if photo else None,
                                   photo.name if photo else None, by=user["name"])
                    st.session_state.farmer_msg = "Your story is live in the Farm journal."
                    st.rerun()
        mine = data.stories(f["id"])
        if mine:
            ui.section("Your journal", f"{len(mine)} stories")
            for s_ in mine[:3]:
                ui.story_card(s_, "farmer", show_farm=False)

# ---------------- harvest & delivery ----------------
elif tab == "harvest":
    ui.html('<p class="th-t">Harvest & delivery</p><div class="th-muted">Change a box\'s status and the adopter sees it.</div>')

    def change(nid):
        new = st.session_state[f"status_{nid}"]
        data.set_status(nid, new)
        st.session_state.farmer_msg = f"Nakhla #{nid} is now {new}."

    if rows and ui.button("Mark all waiting boxes as Packed", key="all_packed", icon=":material/done_all:"):
        for a in rows:
            if a["status"] == "Adopted":
                data.set_status(a["id"], "Packed")
        for a in rows:
            st.session_state.pop(f"status_{a['id']}", None)
        st.session_state.farmer_msg = "All waiting boxes are Packed."
        st.rerun()
    for a in rows:
        p = data.package(a["package_id"])
        how = "Pick up at farm" if p["delivery"] == "pickup" else "Courier"
        with st.container(key=f"card_box_{a['id']}"):
            c1, c2 = st.columns([1.3, 1], vertical_alignment="center")
            with c1:
                ui.html(f'<p class="th-h" style="font-size:.95rem">#{a["id"]} · {ui.esc(a["owner_name"])}</p>'
                        f'<div class="th-muted">{p["kg"]} kg{" gift box" if p["gift_box"] else ""} · {how}</div>')
            st.session_state.setdefault(f"status_{a['id']}", a["status"])
            c2.selectbox("Status", data.STATUSES, key=f"status_{a['id']}", label_visibility="collapsed",
                         on_change=change, args=(a["id"],))

# ---------------- farm profile ----------------
else:
    ui.html(f'<img class="th-photo tall" src="{ui.farm_picture(f)}" alt="">'
            f'<p class="th-t" style="font-size:1.3rem;margin-top:.7rem">{ui.esc(f["name"])}</p>'
            f'<div class="th-muted">{ui.esc(f["name_ar"])} · {ui.esc(f["location"])}</div>')
    ui.section("Our big sisters")
    for b in f["big_sisters"]:
        n = counts[b["id"]]
        babies = sum(1 for a in rows if a["big_sister_id"] == b["id"] and a.get("baby_planted"))
        pct = int(min(n, b["capacity"]) / b["capacity"] * 100)
        with st.container(key=f"card_sis_{b['id']}"):
            ui.html(f'<div class="th-row"><div class="th-thumb">{ui.svg_img(art.palm_svg(sun=False, sparkles=False))}</div>'
                    f'<div style="flex:1"><div class="th-between"><p class="th-h">{ui.esc(b["name"])}</p>'
                    f'<span class="th-muted">{ui.esc(b["name_ar"])}</span></div>'
                    f'<div class="th-muted">{b["type"]} · {b["age"]} years · {babies} baby palm{"s" if babies != 1 else ""}</div>'
                    f'<div class="th-progress" style="margin-top:.3rem"><div class="bar"><i style="width:{pct}%"></i></div>'
                    f'<small>{n}/{b["capacity"]} adopters</small></div></div></div>')
    with st.container(key="soft_fstory"):
        ui.html(f'<div class="th-quote">{ui.esc(f["story"])}</div>')
    st.write("")
    if ui.button("Sign out", key="signout", icon=":material/logout:"):
        ui.sign_out()
