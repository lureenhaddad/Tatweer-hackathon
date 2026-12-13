"""Gift reveal: what the person who received a palm sees when they open their link."""

import streamlit as st

from core import certificate, data, ui

user = ui.user()
a = data.adoption_by_code(st.session_state.get("gift_code") or "")
if not a:
    st.warning("We couldn't find this gift. Please check the link.")
    st.stop()

f = data.farm(a["farm_id"])
sister = data.big_sister(a["farm_id"], a["big_sister_id"])
p = data.package(a["package_id"])
first = a["owner_name"].split()[0]
is_owner = user is not None and user["contact"] == a["owner_contact"]

if user is not None and not is_owner:
    ui.top_bar("Gift preview", back="my_palms")
    st.caption(f"This is what {first} sees when they open the link.")

ui.html(f"""
<div class="th-center">
  <div class="th-logo" style="justify-content:center">Thamra · Liwa</div>
  {ui.palm_with_confetti(280, seed=11)}
  <div style="font-weight:700;margin-top:.4rem">You got a palm!</div>
  <p class="th-t" style="font-size:1.7rem">{ui.esc(first)}, a palm is<br>growing just for you</p>
</div>
""")
with st.container(key="soft_message"):
    if a.get("message"):
        ui.html(f'<div class="th-quote">{ui.esc(a["message"])}</div><div class="th-sign">With love, {ui.esc(a["buyer_name"])}</div>')
    else:
        ui.html(f'<div class="th-sign">A gift from {ui.esc(a["buyer_name"])}</div>')
with st.container(key="card_giftpalm"):
    ui.html(ui.palm_row(a))

coming = [("camera", "Photo updates from the farm all year"), ("file", "Your adoption certificate"),
          ("box", "A box of your palm's dates at harvest")]
if p["legacy"]:
    coming.append(("sprout", "A baby palm planted in your name"))
ui.section("What's coming your way")
ui.html(ui.bullet_list(coming))


@st.dialog("Your certificate", width="large")
def show_certificate():
    png = certificate.certificate_png(a, f, sister, p, ui.gift_link(a))
    st.image(png)
    st.download_button("Save image", png, file_name=f"thamra-nakhla-{a['id']}.png", mime="image/png",
                       type="primary", width="stretch")


if ui.button("Meet your palm", key="meet", primary=True):
    if user is None:
        ui.go("login")  # create an account with the email or phone the gift was sent to
    else:
        st.session_state.pop("gift_code", None)
        if is_owner:
            st.session_state.palm_id = a["id"]
            ui.go("palm")
        ui.go("my_palms")
if ui.button("View certificate", key="cert"):
    show_certificate()
