"""Certificate: the big sister reveal, the certificate to download, and the gift link to share."""

import streamlit as st

from core import art, certificate, data, ui

nid = st.session_state.get("last_adoption")
a = data.adoption(nid) if nid else None
if not a:
    ui.go("my_palms")

f = data.farm(a["farm_id"])
sister = data.big_sister(a["farm_id"], a["big_sister_id"])
p = data.package(a["package_id"])
link = ui.gift_link(a)
gift = a["mode"] == "gift"

st.session_state.pop("celebrate", None)

ui.top_bar("It's official!", step=5)
ui.html(f'<div class="th-center th-muted">Order {data.order_number(a)} · Paid</div>')
ui.html(f"""
<div class="th-center">
  {ui.palm_with_confetti(230, seed=a['id'])}
  <div class="th-kicker" style="margin-top:.3rem">Meet the big sister</div>
  <p class="th-t">{ui.esc(sister["name"])} <span style="color:var(--gold);font-size:1.1rem">{ui.esc(sister["name_ar"])}</span></p>
  <div class="th-muted" style="margin:.3rem .5rem 0">A {sister["age"]}-year-old {ui.esc(sister["type"])} palm at {ui.esc(f["name"])}.
  {"The gift" if gift else "Your palm"} is <b style="color:var(--brown)">Nakhla #{a["id"]}</b>. The family's updates
  about her will arrive in {"their" if gift else "your"} Inbox, starting with a photo of the name tag.</div>
</div>
""")
if p["legacy"]:
    with st.container(key="soft_legacy"):
        ui.html(f'<div class="th-row"><img src="{art.data_uri(art.baby_palm_svg())}" style="width:62px" alt="">'
                f'<div style="font-size:.88rem"><b>Legacy:</b> a baby palm from {ui.esc(sister["name"])}\'s offshoots will be '
                f'planted in {ui.esc(a["owner_name"])}\'s name.</div></div>')

png = certificate.certificate_png(a, f, sister, p, link)
st.image(png)
c1, c2 = st.columns(2)
c1.download_button("Save image", png, file_name=f"thamra-nakhla-{a['id']}.png", mime="image/png",
                   icon=":material/download:", width="stretch")
c2.download_button("Save PDF", certificate.certificate_pdf(a, f, sister, p, link),
                   file_name=f"thamra-nakhla-{a['id']}.pdf", mime="application/pdf",
                   icon=":material/picture_as_pdf:", width="stretch")

if gift:
    when = "right away" if a["send_when"] in ("Now", "") else f"on {ui.nice_date(a['send_when'])}"
    ui.section("Share the gift")
    with st.container(key="card_share"):
        ui.html(ui.bullet_list([
            ("gift", f"We'll send it to <b>{ui.esc(a['owner_contact'])}</b> {when}."),
            ("heart", "Or send the link yourself:"),
        ]))
        st.code(link, language=None)
        ui.whatsapp_gift(a)
        if st.button(f"See what {a['owner_name'].split()[0]} will see", width="stretch"):
            st.session_state.gift_code = a["code"]
            ui.go("gift")

with ui.sticky():
    if ui.button("Go to My palms", key="done", primary=True):
        ui.go("my_palms")
