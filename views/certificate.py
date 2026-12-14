"""Adoption step 5: it's official! The certificate, and for gifts, the link to send."""

import streamlit as st

from core import art, certificate, data, ui
from core.ui import L, esc, tr

ss = st.session_state
a = data.adoption(ss.get("last_adoption"))
if not a:
    ui.go("my_palms")

f = data.farm(a["farm_id"])
p = data.package(a["package_id"])
link = ui.gift_link(a)
gift = a["mode"] == "gift"
first = a["owner_name"].split()[0]
fu = data.farmer_of(f["id"]) or {}

if ss.get("celebrate") == a["id"]:      # only straight after paying
    ss.pop("celebrate")
    ui.confetti()

ui.top_bar(tr("It's official!", "أصبح رسميًا!"), step=5)
ui.html(f'<div class="th-center th-muted">{tr("Order", "الطلب")} {data.order_number(a)} · {tr("Paid", "مدفوع")}</div>')
ui.html(f"""
<div class="th-center">
  <img src="{ui.palm_picture()}" style="width:150px;margin-top:.4rem" alt="">
  <p class="th-t">{tr(f"Nakhla #{a['id']} is {'theirs' if gift else 'yours'}", f"النخلة رقم {a['id']} أصبحت {'له' if gift else 'لك'}")}</p>
  <div class="th-muted" style="margin:.3rem .5rem 0">
  {tr(f"A {esc(a['date_type'])} palm at {esc(f['name'])}. {esc(fu.get('name', 'The farmer').split()[0])} will hang a tag on it that says "
      f"<b style='color:var(--brown)'>{esc(first)} · Nakhla #{a['id']}</b>. The first update, a photo of the tag, arrives in "
      f"{'their' if gift else 'your'} Inbox this week.",
      f"نخلة {esc(ui.type_name(a['date_type']))} في {esc(f['name_ar'])}. سيعلّق {esc(fu.get('name_ar', 'المزارع').split()[0])} عليها بطاقة مكتوبًا عليها "
      f"<b style='color:var(--brown)'>{esc(first)} · نخلة رقم {a['id']}</b>. أول تحديث، صورة البطاقة، يصل إلى صندوق الرسائل هذا الأسبوع.")}
  </div>
</div>""")
if p["legacy"]:
    with st.container(key="soft_legacy"):
        owner = esc(a["owner_name"])
        legacy = tr(f"<b>Legacy:</b> in spring, a baby palm will be planted next to this palm, in {owner}'s name.",
                    f"<b>الإرث:</b> في الربيع ستُزرع فسيلة صغيرة بجانب هذه النخلة باسم {owner}.")
        ui.html(f'<div class="th-row"><img src="{art.data_uri(art.baby_palm_svg())}" style="width:62px" alt="">'
                f'<div style="font-size:.88rem">{legacy}</div></div>')

lang = a.get("cert_lang", "en")
signer = fu.get("name_ar") if lang == "ar" else fu.get("name")
png = certificate.certificate_png(a, f, p, link, lang, signer)
st.image(png)
c1, c2 = st.columns(2)
c1.download_button(tr("Save image", "حفظ الصورة"), png, file_name=f"thamra-nakhla-{a['id']}.png", mime="image/png",
                   icon=":material/download:", width="stretch")
c2.download_button("PDF", certificate.certificate_pdf(a, f, p, link, lang, signer),
                   file_name=f"thamra-nakhla-{a['id']}.pdf", mime="application/pdf",
                   icon=":material/picture_as_pdf:", width="stretch")

if gift:
    ui.section(tr("Sending the gift", "إرسال الهدية"))
    with st.container(key="card_share"):
        when = "" if a["send_when"] in ("Now", "") else tr(f" on {ui.nice_date(a['send_when'])}", f" في {ui.nice_date(a['send_when'])}")
        ui.html(ui.bullet_list([("gift", tr(f"Send {esc(first)} this gift link{when}. When they open it and sign up with "
                                            f"<b>{esc(a['owner_contact'])}</b>, their palm is waiting for them.",
                                            f"أرسل هذا الرابط إلى {esc(first)}{when}. عندما يفتحه وينشئ حسابًا بالبريد "
                                            f"<b>{esc(a['owner_contact'])}</b> ستكون نخلته بانتظاره."))]))
        st.code(link, language=None)
        ui.whatsapp_gift(a)
        if st.button(tr(f"See what {first} will see", f"شاهد ما سيراه {first}"), width="stretch"):
            ss.gift_preview = a["code"]
            ui.go("gift")

st.write("")
with ui.sticky():
    if ui.button(tr("Go to My palms", "اذهب إلى نخيلي"), key="done", primary=True):
        ui.go("my_palms")
