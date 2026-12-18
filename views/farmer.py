"""Farmer app: messages from adopters first, then every adopted palm grouped by date type.

Tabs at the bottom: Home, Share (one update to many palms, or a farm journal story),
Harvest (box status), Farm (profile, language, log out).
"""

import streamlit as st

from core import data, ui
from core.ui import L, esc, tr

user = ui.user()
f = data.farm(user["farm_id"])
rows = sorted(data.adoptions_for_farm(f["id"]), key=lambda a: a["id"], reverse=True)
types = data.date_types()

FTABS = [("home", tr("Home", "الرئيسية"), ":material/home:"), ("share", tr("Share", "شارك"), ":material/add_a_photo:"),
         ("harvest", tr("Harvest", "الحصاد"), ":material/inventory_2:"), ("farm", tr("Farm", "المزرعة"), ":material/agriculture:")]
tab = st.session_state.setdefault("ftab", "home")

with st.container(key="tabbar"):
    for col, (key, label, ic) in zip(st.columns(len(FTABS)), FTABS):
        with col, st.container(key=f"{'on' if key == tab else 'off'}_{key}"):
            if st.button(label, icon=ic, key=f"ftab_{key}", width="stretch"):
                st.session_state.ftab = key
                st.rerun()

if msg := st.session_state.pop("farmer_msg", None):
    st.toast(msg)


def open_palm(a):
    st.session_state.fpalm_id = a["id"]
    ui.go("farmer_palm")


def ago(days):
    if days is None:
        return tr("No updates yet", "لا تحديثات بعد")
    if days == 0:
        return tr("Updated today", "حُدّثت اليوم")
    if days == 1:
        return tr("Updated yesterday", "حُدّثت أمس")
    return tr(f"Updated {days} days ago", f"حُدّثت قبل {days} أيام")


# ---------------- home ----------------
if tab == "home":
    ui.html(f"""
    <div class="th-top">
      <div><div class="th-hello">{tr("Ahlan", "أهلًا")}, {esc(L(user, "name").split()[0])}</div>
      <div class="th-name">{esc(L(f, "name"))}</div></div>
      <div class="th-avatar">{esc(L(user, "name")[0])}</div>
    </div>
    <div class="th-lead" style="margin-top:-.3rem">{tr(f"{len(rows)} of {f['cap']} palms adopted this season.", f"{len(rows)} من {f['cap']} نخلة متبنّاة هذا الموسم.")}</div>""")

    # ---- messages from adopters ----
    msgs = data.messages_for_farm(f["id"])
    new = [m for m in msgs if not m["read"]]
    with st.container(key="fsec_messages"):
        ui.section(tr("Messages from adopters", "رسائل المتبنّين"),
                   tr(f"{len(new)} new", f"{len(new)} جديدة") if new else "")
        if not msgs:
            ui.html(f'<div class="th-muted">{tr("When an adopter writes to you, their message shows here.", "عندما يكتب لك أحد المتبنّين، تظهر رسالته هنا.")}</div>')
        for m in msgs[:4]:
            a = data.adoption(m["adoption_id"])
            with st.container(key=f"card_{'unread' if not m['read'] else 'msg'}_{m['id']}"):
                dot = '<span class="th-dot"></span>' if not m["read"] else ""
                ui.html(f'<div class="th-msg"><div class="av">{esc(m["from_name"][:1])}</div><div style="flex:1">'
                        f'<b>{esc(ui.palm_label(a))}</b>{dot} <small>· {ui.nice_date(m["date"])}</small>'
                        f'<p>{esc(m["text"])}</p></div></div>')
                if st.button(tr("Open palm and reply", "افتح النخلة وردّ"), key=f"msg_{m['id']}", width="stretch"):
                    open_palm(a)

    # ---- adopted palms, grouped by date type ----
    with st.container(key="fsec_palms"):
        ui.section(tr("Your adopted palms", "نخيلك المتبنّاة"), tr("by date type", "حسب النوع"))
        ui.html(f'<div class="th-muted" style="margin-top:-.4rem">{tr("Tap a palm to send its owner an update.", "اضغط على أي نخلة لترسل لصاحبها تحديثًا.")}</div>')
        if not rows:
            ui.explain(tr("No adoptions yet this season.", "لا يوجد تبنٍّ بعد هذا الموسم."))
        for dtype in f["dates"]:
            group = [a for a in rows if a["date_type"] == dtype]
            if not group:
                continue
            n = len(group)
            count = tr(f"{n} palm" if n == 1 else f"{n} palms", "نخلة واحدة" if n == 1 else f"{n} نخلات")
            ui.html(f'<div class="th-group"><i style="background:{types[dtype]["color"]}"></i>{esc(ui.type_name(dtype))}'
                    f'<span>· {count}</span></div>')
            for a in group:
                days = data.last_update_days(a)
                late = days is None or days >= 7
                unread = sum(1 for m in data.messages_for_palm(a["id"]) if not m["read"])
                line2 = ("⚠️ " if late else "") + ago(days)
                if late:
                    line2 += tr(" · time for an update", " · حان وقت تحديث")
                if unread:
                    line2 += tr(f" · ✉️ {unread} new", f" · ✉️ {unread} جديدة")
                with st.container(key=f"fpalm_{a['id']}"):
                    if st.button(f"**{ui.palm_label(a)}**  \n{line2}", key=f"fp_{a['id']}", width="stretch",
                                 icon=":material/park:"):
                        open_palm(a)

# ---------------- share with many palms ----------------
elif tab == "share":
    ui.screen_title(tr("Share with your adopters", "شارك مع المتبنّين"),
                    tr("Send one update to many palms at once, or write a story for your farm journal. "
                       "To update one person, open their palm from Home.",
                       "أرسل تحديثًا واحدًا لعدة نخلات مرة واحدة، أو اكتب قصة في يوميات مزرعتك. "
                       "لتحديث شخص واحد، افتح نخلته من الرئيسية."))
    st.session_state.setdefault("post_kind", "update")
    kind = st.segmented_control("kind", ["update", "story"], key="post_kind", label_visibility="collapsed", width="stretch",
                                format_func=lambda k: tr("Update to palms", "تحديث للنخيل") if k == "update" else tr("Journal story", "قصة في اليوميات")) or "update"

    if kind == "update":
        targets = ["all"] + [f"type:{d}" for d in f["dates"]]

        def label(t):
            if t == "all":
                return tr(f"All palms · {len(rows)}", f"كل النخيل · {len(rows)}")
            d = t.split(":")[1]
            n = sum(1 for a in rows if a["date_type"] == d)
            return tr(f"All {d} palms · {n}", f"كل نخيل {types[d]['ar']} · {n}")

        target = st.selectbox(tr("Send to", "أرسل إلى"), targets, format_func=label)
        ui.html(f'<div style="font-weight:600;font-size:.88rem">{tr("One tap", "بضغطة واحدة")}</div>')
        quick = data.quick_updates()
        with st.container(key="quick_many"):
            for i in range(0, len(quick), 2):
                for col, q in zip(st.columns(2), quick[i:i + 2]):
                    if col.button(f"{q['icon']} {L(q, 'label')}", key=f"qm_{q['key']}", width="stretch"):
                        n = data.add_update(f["id"], target, q["title"], q["title_ar"], q["text"], q["text_ar"], q["art"],
                                            by=user["name"], by_ar=user.get("name_ar", ""), water=q.get("water", False))
                        st.session_state.farmer_msg = tr(f"Sent to {n} palms.", f"أُرسل إلى {n} نخلات.")
                        st.rerun()
        ui.html(f'<div style="font-weight:600;font-size:.88rem;margin-top:.4rem">{tr("Or write your own", "أو اكتب تحديثك")}</div>')
        with st.form("post_update", clear_on_submit=True, border=False):
            title = st.text_input(tr("Title", "العنوان"), placeholder=tr("First flowers this week", "أول الأزهار هذا الأسبوع"), max_chars=60)
            note = st.text_area(tr("Message", "الرسالة"), max_chars=280,
                                placeholder=tr("The weather was perfect today...", "كان الطقس رائعًا اليوم..."))
            photo = st.file_uploader(tr("Photo (optional)", "صورة (اختياري)"), type=["jpg", "jpeg", "png"])
            if st.form_submit_button(tr("Send update", "أرسل التحديث"), type="primary", width="stretch", icon=":material/send:"):
                if not (title.strip() and note.strip()):
                    st.warning(tr("Write a title and a short message first.", "اكتب عنوانًا ورسالة قصيرة أولًا."))
                else:
                    n = data.add_update(f["id"], target, title, title, note, note, "plain",
                                        photo.getvalue() if photo else None, photo.name if photo else None,
                                        by=user["name"], by_ar=user.get("name_ar", ""))
                    st.session_state.farmer_msg = tr(f"Sent to {n} palms.", f"أُرسل إلى {n} نخلات.")
                    st.rerun()
    else:
        ui.explain(tr("Stories go in your <b>Farm journal</b>, which every visitor can read on your farm's page. "
                      "Share what's new, a discovery, a tradition, or a recipe.",
                      "تُنشر القصص في <b>يوميات مزرعتك</b>، ويقرؤها كل الزوار في صفحة مزرعتك. "
                      "شارك جديدك أو اكتشافًا أو تقليدًا أو وصفة."))
        with st.form("post_story", clear_on_submit=True, border=False):
            title = st.text_input(tr("Title", "العنوان"), max_chars=70)
            story_kind = st.selectbox(tr("Type of story", "نوع القصة"), list(data.STORY_TYPES),
                                      format_func=lambda k: tr(k, data.STORY_TYPES[k]))
            text = st.text_area(tr("Your story", "قصتك"), max_chars=600, height=150)
            photo = st.file_uploader(tr("Photo (optional)", "صورة (اختياري)"), type=["jpg", "jpeg", "png"], key="story_photo")
            if st.form_submit_button(tr("Publish story", "انشر القصة"), type="primary", width="stretch", icon=":material/menu_book:"):
                if not (title.strip() and text.strip()):
                    st.warning(tr("Add a title and your story first.", "أضف عنوانًا وقصتك أولًا."))
                else:
                    data.add_story(f["id"], title, story_kind, text, photo.getvalue() if photo else None,
                                   photo.name if photo else None, by=user["name"], by_ar=user.get("name_ar", ""))
                    st.session_state.farmer_msg = tr("Your story is live in the Farm journal.", "قصتك منشورة في اليوميات.")
                    st.rerun()
        mine = data.stories(f["id"])
        if mine:
            ui.section(tr("Your journal", "يومياتك"), tr(f"{len(mine)} stories", f"{len(mine)} قصص"))
            for s_ in mine[:3]:
                ui.story_card(s_, "farmer", show_farm=False)

# ---------------- harvest & delivery ----------------
elif tab == "harvest":
    ui.screen_title(tr("Harvest & delivery", "الحصاد والتوصيل"),
                    tr("Change a box's status and its owner gets a message straight away.",
                       "غيّر حالة أي صندوق وسيصل لصاحبه إشعار فورًا."))
    names = {"Adopted": tr("Waiting", "بالانتظار"), "Packed": tr("Packed", "جاهز"), "Shipped": tr("Shipped", "أُرسل"),
             "Picked up": tr("Collected", "استُلم"), "Donated": tr("Donated", "تم التبرع")}
    hows = {"pickup": tr("Pick up at farm", "استلام من المزرعة"), "courier": tr("Courier", "توصيل"),
            "send": tr("Courier · gift to someone", "توصيل · لشخص آخر"), "donate": tr("Donate (Thamra collects)", "تبرّع (ثمرة تستلمه)")}

    def change(nid):
        new = st.session_state[f"status_{nid}"]
        data.set_status(nid, new)
        st.session_state.farmer_msg = tr(f"Nakhla #{nid}: {names[new]}", f"النخلة رقم {nid}: {names[new]}")

    if rows and ui.button(tr("Mark all waiting boxes as Packed", "اجعل كل الصناديق المنتظرة جاهزة"), key="all_packed",
                          icon=":material/done_all:"):
        for a in rows:
            if a["status"] == "Adopted":
                data.set_status(a["id"], "Packed")
            st.session_state.pop(f"status_{a['id']}", None)
        st.session_state.farmer_msg = tr("All waiting boxes are Packed.", "كل الصناديق المنتظرة جاهزة.")
        st.rerun()
    for dtype in f["dates"]:
        group = [a for a in rows if a["date_type"] == dtype]
        if not group:
            continue
        ui.html(f'<div class="th-group"><i style="background:{types[dtype]["color"]}"></i>{esc(ui.type_name(dtype))}</div>')
        for a in group:
            p = data.package(a["package_id"])
            way = data.harvest_way(a)
            how = hows[way]
            with st.container(key=f"card_box_{a['id']}"):
                c1, c2 = st.columns([1.3, 1], vertical_alignment="center")
                with c1:
                    ui.html(f'<p class="th-h" style="font-size:.95rem">{esc(ui.palm_label(a))}</p>'
                            f'<div class="th-muted">{data.total_kg(a)} {tr("kg", "كغ")}{tr(" gift box", " صندوق هدية") if p["gift_box"] else ""} · {how}</div>')
                st.session_state.setdefault(f"status_{a['id']}", a["status"])
                opts = ui.box_steps(way)
                if st.session_state[f"status_{a['id']}"] not in opts:
                    st.session_state[f"status_{a['id']}"] = a["status"] if a["status"] in opts else "Adopted"
                c2.selectbox("status", opts, key=f"status_{a['id']}", label_visibility="collapsed",
                             on_change=change, args=(a["id"],), format_func=lambda s: names[s])

# ---------------- farm profile ----------------
else:
    value = data.season_value(f["id"])
    ui.html(f'<img class="th-photo tall" src="{ui.farm_picture(f)}" alt="">'
            f'<p class="th-t" style="font-size:1.3rem;margin-top:.7rem">{esc(L(f, "name"))}</p>'
            f'<div class="th-muted">{esc(L(f, "location"))}</div>')
    ui.html(f"""<div class="th-stat-row">
      <div class="th-stat"><b>{len(rows)}/{f["cap"]}</b><span>{tr("palms adopted", "نخلة متبنّاة")}</span></div>
      <div class="th-stat"><b>{ui.money(value / 2)}</b><span>{tr("paid to you upfront", "دُفعت لك مقدمًا")}</span></div>
    </div>""")
    ui.section(tr("Your palms", "نخيلك"))
    with st.container(key="card_fpalms"):
        lines = []
        for d in f["dates"]:
            n, total = sum(1 for a in rows if a["date_type"] == d), f["palms"][d]
            count = tr(f"{n} adopted of {total}", f"{n} من {total} متبنّاة")
            lines.append(f'<div class="th-between" style="padding:.3rem 0"><span>{esc(ui.type_name(d))}</span>'
                         f'<span class="th-muted">{count}</span></div>')
        ui.html("".join(lines))
    with st.container(key="soft_fstory"):
        ui.html(f'<div class="th-quote">{esc(L(f, "story"))}</div>')
    ui.section(tr("Settings", "الإعدادات"))
    c1, c2 = st.columns(2)
    if c1.button("English", type="primary" if not ui.ar() else "secondary", width="stretch", key="fl_en"):
        ui.set_lang("en")
        st.rerun()
    if c2.button("العربية", type="primary" if ui.ar() else "secondary", width="stretch", key="fl_ar"):
        ui.set_lang("ar")
        st.rerun()
    if ui.button(tr("Show the tour again", "اعرض الجولة مجددًا"), key="ftour", icon=":material/tour:"):
        st.session_state.user = data.set_user_flag(user["contact"], "tour_done", False)
        st.session_state.tour_i = 0
        st.session_state.ftab = "home"
        st.rerun()
    if ui.button(tr("Log out", "تسجيل الخروج"), key="signout", icon=":material/logout:"):
        ui.sign_out()

if tab == "home":
    ui.tour("farmer")
