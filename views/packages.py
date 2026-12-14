"""Adoption step 3: the package, the certificate (digital or printed) and its language."""

import streamlit as st

from core import data, ui
from core.ui import L, esc, tr

o = ui.need("mode", "farm_id", "date_type")
gift = ui.gifting()
o.setdefault("certificate", "digital")
o.setdefault("cert_lang", ui.lang())

ui.top_bar(tr("Choose a package", "اختر الباقة"), back_to="dates", step=3)
ui.screen_title(tr("What comes with the palm?", "ماذا يأتي مع النخلة؟"),
                tr("Every package includes the palm with a name tag and weekly updates all season. "
                   "The difference is how many dates you get at harvest and how they reach you.",
                   "كل باقة تشمل النخلة مع بطاقة الاسم وتحديثات أسبوعية طوال الموسم. "
                   "الفرق هو كمية الرطب في الحصاد وطريقة وصوله إليك."))

shown = ["gift-box", "family-box", "legacy"] if gift else ["starter-pickup", "starter-courier", "family-box", "legacy"]
if o.get("package_id") not in shown:
    o.pop("package_id", None)

for pid in shown:
    p = data.package(pid)
    chosen = o.get("package_id") == pid
    badge = ""
    if p["legacy"]:
        badge = f'<span class="th-chip brown">{tr("Plants a baby palm", "تُزرع فسيلة")}</span>'
    elif pid == "family-box":
        badge = f'<span class="th-chip gold">{tr("Best value", "الأفضل قيمة")}</span>'
    with st.container(key=f"{'picked' if chosen else 'pick'}_pkg_{pid}"):
        ui.html(f'<div class="th-between" style="align-items:flex-start"><div><p class="th-h">{esc(L(p, "name"))}</p>{badge}</div>'
                f'<div class="th-price">{ui.money(p["price"])}</div></div>' +
                ui.bullet_list([("check", esc(x)) for x in (p["includes_ar"] if ui.ar() else p["includes"])]))
        if st.button(tr("Selected ✓", "تم الاختيار ✓") if chosen else tr("Choose", "اختر"), key=f"pkg_{pid}",
                     width="stretch", type="primary" if chosen else "secondary"):
            o["package_id"] = pid
            st.rerun()

ui.section(tr("Adoption certificate", "شهادة التبنّي"),
           info=("A certificate with the owner's name, the palm number and the farm. **Digital** is free and you can "
                 "download it right away. **Printed** is a framed copy that arrives with the dates at harvest.",
                 "شهادة تحمل اسم صاحب النخلة ورقمها واسم المزرعة. **الرقمية** مجانية ويمكنك تنزيلها فورًا. "
                 "**المطبوعة** نسخة في إطار تصل مع الرطب في الحصاد."))
ui.keep("certificate", "digital")
cert = st.segmented_control("cert", ["digital", "printed"], key="certificate", label_visibility="collapsed",
                            width="stretch", format_func=lambda c: tr("Digital · free", "رقمية · مجانًا") if c == "digital"
                            else tr("Printed", "مطبوعة")) or o["certificate"]
o["certificate"] = cert
if cert == "printed":
    fee = data.certificate_fee("printed")
    ui.html(f'<div class="th-note" style="color:var(--brown)">{ui.icon("file")}<span>'
            f'{tr(f"A printed, framed certificate adds <b>{ui.money(fee)}</b>. It arrives with the dates at harvest.", f"الشهادة المطبوعة في إطار تضيف <b>{ui.money(fee)}</b>، وتصل مع الرطب في الحصاد.")}'
            f'</span></div>')
else:
    ui.html(f'<div class="th-note">{ui.icon("file")}<span>{tr("You can download it as soon as you pay.", "يمكنك تنزيلها فور الدفع.")}</span></div>')

ui.html(f'<div style="font-weight:600;font-size:.88rem;margin-top:.4rem">{tr("Certificate language", "لغة الشهادة")}</div>')
ui.keep("cert_lang", ui.lang())
cl = st.segmented_control("certlang", ["en", "ar"], key="cert_lang", label_visibility="collapsed", width="stretch",
                          format_func=lambda c: "English" if c == "en" else "العربية") or o["cert_lang"]
o["cert_lang"] = cl
st.write("")
st.write("")

with ui.sticky():
    total = data.order_total(o["package_id"], cert) if o.get("package_id") else None
    label = tr("Continue", "متابعة") + (f" · {ui.money(total)}" if total else "")
    if ui.button(label, key="next", primary=True, disabled="package_id" not in o):
        ui.go("details")
