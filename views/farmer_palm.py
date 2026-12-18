"""Farmer: one adopted palm. Who owns it, their messages, one-tap updates to them, and their box."""

import streamlit as st

from core import data, ui
from core.ui import L, esc, tr

user = ui.user()
a = data.adoption(st.session_state.get("fpalm_id") or 0)
if not a or a["farm_id"] != user["farm_id"]:
    ui.go("farmer")
f = data.farm(a["farm_id"])
p = data.package(a["package_id"])
msgs = data.messages_for_palm(a["id"])
if any(not m["read"] for m in msgs):
    data.mark_messages_read(a["id"])

if msg := st.session_state.pop("farmer_msg", None):
    st.toast(msg)

ui.top_bar(ui.palm_label(a), back_to="farmer")
days = data.last_update_days(a)
gift = tr(f"Gift from {a['buyer_name']}", f"هدية من {a['buyer_name']}") if a["mode"] == "gift" else tr("Adopted for themselves", "تبنّاها لنفسه")
with st.container(key="card_owner"):
    ui.html(f"""
    <div class="th-msg"><div class="av">{esc(a["owner_name"][:1])}</div><div style="flex:1">
      <p class="th-h">{esc(a["owner_name"])}</p>
      <div class="th-muted">{esc(ui.type_name(a["date_type"]))} · {esc(L(p, "name"))}</div>
      <span class="th-chip">{esc(gift)}</span><span class="th-chip gold">{tr("Since", "منذ")} {ui.nice_date(a["created"])}</span>
    </div></div>
    <div class="th-muted" style="margin-top:.4rem">{"⚠️ " if days is None or days >= 7 else ""}{
        tr("No updates yet" if days is None else f"Last update {days} days ago" if days else "Updated today",
           "لا تحديثات بعد" if days is None else f"آخر تحديث قبل {days} أيام" if days else "حُدّثت اليوم")}</div>""")

# ---- their messages ----
ui.section(tr(f"Messages from {a['owner_name'].split()[0]}", f"رسائل {a['owner_name'].split()[0]}"))
if not msgs:
    ui.html(f'<div class="th-muted">{tr("No messages yet.", "لا رسائل بعد.")}</div>')
with st.container(key="card_pmsgs") if msgs else st.container():
    ui.html("".join(f'<div class="th-msg" style="margin-bottom:.6rem"><div class="av">{esc(m["from_name"][:1])}</div><div>'
                    f'<small>{ui.nice_date(m["date"])}</small><p>{esc(m["text"])}</p></div></div>' for m in msgs))

# ---- one-tap updates to this person ----
ui.section(tr("Send an update", "أرسل تحديثًا"),
           info=("One tap sends a short update to this person, in English and Arabic. It shows on their palm's page "
                 "and in their Inbox. You can add a photo and your own words below.",
                 "ضغطة واحدة ترسل تحديثًا قصيرًا لهذا الشخص بالعربية والإنجليزية، ويظهر في صفحة نخلته وفي صندوق رسائله. "
                 "يمكنك إضافة صورة وكلماتك في الأسفل."))
quick = data.quick_updates()
with st.container(key="quick_one"):
    for i in range(0, len(quick), 2):
        for col, q in zip(st.columns(2), quick[i:i + 2]):
            if col.button(f"{q['icon']} {L(q, 'label')}", key=f"q1_{q['key']}", width="stretch"):
                data.add_update(f["id"], f"palm:{a['id']}", q["title"], q["title_ar"], q["text"], q["text_ar"], q["art"],
                                by=user["name"], by_ar=user.get("name_ar", ""), water=q.get("water", False))
                st.session_state.farmer_msg = tr(f"Sent to {a['owner_name'].split()[0]}", f"أُرسل إلى {a['owner_name'].split()[0]}")
                st.rerun()

with st.form("own_update", clear_on_submit=True, border=False):
    note = st.text_area(tr("Photo and message", "صورة ورسالة"), max_chars=280, height=80,
                        placeholder=tr("Your palm looks strong this week...", "نخلتك قوية هذا الأسبوع..."))
    photo = st.file_uploader(tr("Photo (optional)", "صورة (اختياري)"), type=["jpg", "jpeg", "png"])
    if st.form_submit_button(tr("Send", "أرسل"), type="primary", width="stretch", icon=":material/send:"):
        if not note.strip() and not photo:
            st.warning(tr("Write a message or add a photo first.", "اكتب رسالة أو أضف صورة أولًا."))
        else:
            data.add_update(f["id"], f"palm:{a['id']}", "A message from the farm", "رسالة من المزرعة",
                            note or "A new photo of your palm.", note or "صورة جديدة لنخلتك.", "plain",
                            photo.getvalue() if photo else None, photo.name if photo else None,
                            by=user["name"], by_ar=user.get("name_ar", ""))
            st.session_state.farmer_msg = tr(f"Sent to {a['owner_name'].split()[0]}", f"أُرسل إلى {a['owner_name'].split()[0]}")
            st.rerun()

# ---- their harvest box ----
ui.section(tr("Harvest box", "صندوق الحصاد"))
way = data.harvest_way(a)
steps = ui.box_steps(way)
names = {"Adopted": tr("Waiting", "بالانتظار"), "Packed": tr("Packed", "جاهز"), "Shipped": tr("Shipped", "أُرسل"),
         "Picked up": tr("Collected", "استُلم"), "Donated": tr("Donated", "تم التبرع")}
extra = sum(x["kg"] for x in a.get("extras", []))
box = f'{data.total_kg(a)} {tr("kg", "كغ")}' + (tr(f" (incl. {extra} kg extra bought)", f" (منها {extra} كغ إضافية)") if extra else "") + \
      (tr(" · gift box", " · صندوق هدية") if p["gift_box"] else "") + \
      (tr(" · printed certificate", " · شهادة مطبوعة") if a.get("certificate") == "printed" else "")
how = {"pickup": tr("Pick up at your farm", "استلام من مزرعتك"),
       "courier": tr("Courier (Thamra handles the address)", "توصيل (ثمرة تتولى العنوان)"),
       "send": tr("Courier to someone they chose (Thamra handles the address)", "توصيل لشخص اختاره (ثمرة تتولى العنوان)"),
       "donate": tr("Donated: Thamra collects it for families in Al Dhafra", "تبرّع: تستلمه ثمرة لعائلات في الظفرة")}[way]
with st.container(key="card_fbox"):
    ui.html(f'<div class="th-muted">{box} · {how}</div>')
    pick = st.segmented_control("box", steps, default=a["status"] if a["status"] in steps else "Adopted",
                                key=f"fbox_{a['id']}", label_visibility="collapsed", width="stretch",
                                format_func=lambda s: names[s])
    if pick and pick != a["status"]:
        data.set_status(a["id"], pick)
        st.session_state.farmer_msg = tr(f"Box: {names[pick]}", f"الصندوق: {names[pick]}")
        st.rerun()
