"""One palm: what it is, the updates from the farm (as a story through the season),
and exactly what is in this person's package."""

import streamlit as st

from core import certificate, data, ui

user = ui.user()
a = data.adoption(st.session_state.get("palm_id") or 0)
if not a:
    ui.go("my_palms")

f = data.farm(a["farm_id"])
sister = data.big_sister(f["id"], a["big_sister_id"])
p = data.package(a["package_id"])
dt = data.date_types()[a["date_type"]]
data.mark_read(user["contact"], a["id"])   # opening the palm reads its Inbox messages
got, total = data.journey(a)
story = [g for g in got if g["kind"] == "story"]

ui.top_bar(f"Nakhla #{a['id']}", back="my_palms")

# ---- what this palm is ----
with st.container(key="hero_palm"):
    gift = f' · Gift from {ui.esc(a["buyer_name"])}' if a["mode"] == "gift" else ""
    ui.html(f"""
    <div class="th-hero-in">
      <div><div class="th-kicker">{ui.esc(a["date_type"])} dates{gift}</div>
      <h2>{ui.esc(a["owner_name"].split()[0])}'s palm</h2>
      <p>{ui.esc(f["name"])} · {ui.esc(f["location"])}</p></div>
      <img src="{ui.palm_picture()}" alt="">
    </div>""")
ui.explain(f"Your palm is linked to <b>{ui.esc(sister['name'])}</b>, a {sister['age']}-year-old {a['date_type']} palm "
           f"the family looks after. We call her your <b>big sister</b>: the family's photos of her are your updates, "
           f"and her dates fill your box.", "")

# ---- updates from the farm ----
ui.section("Updates from the farm", f"{len(story)} of {total} this season")
pct = int(len(story) / total * 100)
ui.html(f'<div class="th-progress" style="margin-top:-.2rem"><div class="bar"><i style="width:{pct}%"></i></div></div>')

if not got:
    with st.container(key="card_waiting"):
        first = data.journey_steps(a)[0]
        ui.html(f'<div class="th-waiting"><img src="{ui.journey_picture(dict(first, kind="story"), a)}" alt="">'
                f'<h3>Your first update is on its way</h3>'
                f'<p>{ui.esc(f["family"])} will send a photo of your name tag on {ui.esc(sister["name"])}. '
                f'Every update also arrives in your Inbox.</p></div>')
else:
    latest = got[-1]
    n = story.index(latest) + 1 if latest in story else None
    label = f"Update {n} of {total}" if n else "Message from the farm"
    with st.container(key="card_latest"):
        ui.html(f"""
        <div class="th-latest">
          <img src="{ui.journey_picture(latest, a)}" alt="">
          <div class="meta"><span class="th-chip gold">Latest · {label}</span><span class="th-muted">{ui.esc(latest["when"])}</span></div>
          <h3>{ui.esc(latest["title"])}</h3>
          <p>{ui.esc(latest["text"])}</p>
          <div class="th-from"><i>{ui.esc(latest["by"][0])}</i>From {ui.esc(latest["by"])}, {ui.esc(f["name"])}</div>
        </div>""")

if len(story) < total:
    if ui.button("Check for new updates", key="next_update", primary=True, icon=":material/refresh:"):
        data.reveal_next(a["id"])
        st.rerun()
else:
    ui.explain("That's the whole season. Thank you for growing with Liwa. Your palm will be ready to adopt "
               "again next season.", "")

if len(got) > 1:
    ui.section("Earlier updates")
    rows = []
    for g in reversed(got[:-1]):
        rows.append(f'<div class="th-earlier"><img src="{ui.journey_picture(g, a)}" alt=""><div>'
                    f'<b>{ui.esc(g["title"])}</b><small>{ui.esc(g["when"])} · {ui.esc(g["by"])}</small>'
                    f'<p>{ui.esc(g["text"])}</p></div></div>')
    with st.container(key="card_earlier"):
        ui.html("".join(rows))

# ---- exactly what is in this package ----
ui.section("Your package")
steps = ["Adopted", "Packed", "Shipped"] if p["delivery"] == "courier" else ["Adopted", "Packed", "Picked up"]
labels = {"Adopted": "Waiting for harvest", "Packed": "Packed" if p["delivery"] == "courier" else "Ready to collect",
          "Shipped": "On its way", "Picked up": "Collected"}
reached = steps.index(a["status"]) if a["status"] in steps else 0
bar = "".join(f'<div class="{"on" if j <= reached else ""}"><i></i>{labels[s]}</div>' for j, s in enumerate(steps))
rows = [("Package", p["name"]), ("Dates", f'{p["kg"]} kg of {a["date_type"]}' + (" in a gift box" if p["gift_box"] else "")),
        ("Harvest", f'{dt["harvest"]}'),
        ("Delivery", f'To {a["address"]}' if p["delivery"] == "courier" and a.get("address")
         else ("To your door" if p["delivery"] == "courier" else f'Collect at {f["name"]}')),
        ("Certificate", "Printed, sent with your dates" if a.get("certificate") == "printed" else "Digital")]
if p["legacy"]:
    rows.append(("Baby palm", f'Planted {ui.nice_date(a["baby_planted"])}' if a.get("baby_planted")
                 else "Will be planted in March"))
table = "".join(f"<tr><td>{k}</td><td>{ui.esc(v)}</td></tr>" for k, v in rows)
with st.container(key="card_pkg"):
    ui.html(f'<div class="th-between"><p class="th-h">Your box</p>'
            f'<span class="th-chip gold">{labels[a["status"]] if a["status"] in labels else a["status"]}</span></div>'
            f'<div class="th-box">{bar}</div><table class="th-pkg">{table}</table>')


@st.dialog("Certificate", width="large")
def show_certificate():
    png = certificate.certificate_png(a, f, sister, p, ui.gift_link(a))
    st.image(png)
    st.download_button("Save image", png, file_name=f"thamra-nakhla-{a['id']}.png", mime="image/png",
                       type="primary", width="stretch")


@st.dialog("Say thank you")
def say_thanks():
    st.caption(f"Your note goes to {f['family']} at {f['name']}.")
    note = st.text_area("Your message", value=f"Thank you for looking after {sister['name']}!", max_chars=200)
    if st.button("Send", type="primary", width="stretch") and note.strip():
        data.add_thanks(a, user["name"], note)
        st.session_state.thanked = True
        st.rerun()


if st.session_state.pop("thanked", False):
    st.toast(f"Sent! {f['family']} will see your note.")
if ui.button(f"Say thank you to {f['family'].replace('The ', 'the ')}", key="thanks", icon=":material/favorite:"):
    say_thanks()
c1, c2 = st.columns(2)
if c1.button("Certificate", icon=":material/workspace_premium:", width="stretch"):
    show_certificate()
if c2.button("Visit the farm", icon=":material/agriculture:", width="stretch"):
    ui.order().clear()
    ui.order().update({"mode": "For me", "farm_id": f["id"]})
    ui.go("farm")
