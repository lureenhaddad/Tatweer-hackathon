"""Screens opened from Profile: orders, notifications, invite friends, language, edit profile,
password, the tour, help, rating, and terms."""

from urllib.parse import quote

import streamlit as st

from core import data, poster, ui
from core.ui import L, esc, tr

user = ui.user()
view = st.session_state.get("account_view", "orders")

# replay the welcome tour: go Home and start it
if view == "tour":
    st.session_state.account_view = "orders"
    st.session_state.user = data.set_user_flag(user["contact"], "tour_done", False)
    st.session_state.tour_i = 0
    ui.go("home")

TITLES = {"orders": tr("My orders", "طلباتي"), "notifications": tr("Notifications", "الإشعارات"),
          "share": tr("Invite friends", "ادعُ أصدقاءك"), "details": tr("Edit profile", "تعديل الملف"),
          "password": tr("Change password", "تغيير كلمة المرور"), "help": tr("Help & FAQ", "المساعدة والأسئلة"),
          "feedback": tr("Rate Thamra", "قيّم ثمرة"), "terms": tr("Terms & privacy", "الشروط والخصوصية"),
          "language": tr("Language", "اللغة")}
ui.top_bar(TITLES.get(view, ""), back_to="profile")

# ---------------- orders ----------------
if view == "orders":
    ui.html(f'<div class="th-lead">{tr("Your receipts. Half of each payment goes to the family straight away.", "إيصالاتك. نصف كل دفعة يذهب للعائلة فورًا.")}</div>')
    orders = data.orders_by(user["contact"])
    if not orders:
        ui.explain(tr("You haven't placed an order yet.", "لم تقم بأي طلب بعد."))
    for a in orders:
        f = data.farm(a["farm_id"])
        p = data.package(a["package_id"])
        fee = data.certificate_fee(a.get("certificate", "digital"))
        total = p["price"] + fee
        who = tr(f"Gift for {a['owner_name']}", f"هدية إلى {a['owner_name']}") if a["mode"] == "gift" else tr("For you", "لك")
        cert = tr("Printed", "مطبوعة") if a.get("certificate") == "printed" else tr("Digital", "رقمية")
        with st.container(key=f"card_order_{a['id']}"):
            ui.html(f"""
            <div class="th-between"><p class="th-h">{tr("Order", "الطلب")} {data.order_number(a)}</p><span class="th-chip">{tr("Paid", "مدفوع")}</span></div>
            <div class="th-muted">{ui.nice_date(a["created"])} · {esc(who)}</div>
            <table class="th-pkg" style="margin-top:.5rem">
              <tr><td>{tr("Palm", "النخلة")}</td><td>{esc(ui.palm_label(a))} · {esc(ui.type_name(a["date_type"]))}</td></tr>
              <tr><td>{tr("Farm", "المزرعة")}</td><td>{esc(L(f, "name"))}</td></tr>
              <tr><td>{tr("Package", "الباقة")}</td><td>{esc(L(p, "name"))} · {ui.money(p["price"])}</td></tr>
              <tr><td>{tr("Certificate", "الشهادة")}</td><td>{cert} · {ui.money(fee) if fee else tr("Free", "مجانًا")}</td></tr>
            </table>
            <div class="th-between" style="border-top:1px dashed var(--line);padding-top:.5rem;margin-top:.3rem">
              <b>{tr("Total", "الإجمالي")}</b><b>{ui.money(total)}</b></div>""")
            if a["owner_contact"] == user["contact"] and st.button(tr("Open this palm", "افتح هذه النخلة"), key=f"open_{a['id']}", width="stretch"):
                st.session_state.palm_id = a["id"]
                ui.go("palm")

# ---------------- language ----------------
elif view == "language":
    ui.html(f'<div class="th-lead">{tr("The whole app, your updates and new messages will be in this language.", "سيظهر التطبيق كله وتحديثاتك والرسائل الجديدة بهذه اللغة.")}</div>')
    c1, c2 = st.columns(2)
    if c1.button("English", type="primary" if not ui.ar() else "secondary", width="stretch", key="l_en"):
        ui.set_lang("en")
        st.rerun()
    if c2.button("العربية", type="primary" if ui.ar() else "secondary", width="stretch", key="l_ar"):
        ui.set_lang("ar")
        st.rerun()

# ---------------- notifications ----------------
elif view == "notifications":
    ui.html(f'<div class="th-lead">{tr("Choose what arrives in your Inbox.", "اختر ما يصل إلى صندوق رسائلك.")}</div>')
    prefs = dict(user.get("prefs", {}))
    with st.container(key="card_prefs"):
        rows = [("updates", tr("Updates about my palms", "تحديثات نخيلي"), tr("The farmer's weekly updates and photos.", "تحديثات المزارع الأسبوعية وصوره.")),
                ("harvest", tr("Harvest box", "صندوق الحصاد"), tr("When your box is packed, on its way, or ready to collect.", "عندما يُجهَّز صندوقك أو يُرسل أو يصبح جاهزًا.")),
                ("stories", tr("Farm stories", "قصص المزارع"), tr("New stories from the farms where you adopted.", "قصص جديدة من المزارع التي تبنّيت فيها.")),
                ("gifts", tr("Gifts", "الهدايا"), tr("When someone sends you a palm.", "عندما يهديك أحدهم نخلة."))]
        changed = False
        for k, label, help_text in rows:
            on = st.toggle(label, value=prefs.get(k, True), key=f"pref_{k}", help=help_text)
            if on != prefs.get(k, True):
                prefs[k] = on
                changed = True
        if changed:
            st.session_state.user = data.set_user_flag(user["contact"], "prefs", prefs)
            st.toast(tr("Saved", "تم الحفظ"))

# ---------------- invite friends ----------------
elif view == "share":
    link = ui.app_url()
    with st.container(key="card_share"):
        ui.html(f'<div class="th-center"><p class="th-h">{tr("Grow Liwa together", "لنزرع ليوا معًا")}</p><div class="th-muted">'
                f'{tr("Friends can scan this with their phone camera to open Thamra.", "يمكن لأصدقائك مسح هذا الرمز بكاميرا الهاتف لفتح ثمرة.")}</div></div>')
        c1, c2, c3 = st.columns([1, 2, 1])
        c2.image(poster.qr_png(link), width="stretch")
        st.code(link, language=None)
        msg = tr(f"I'm growing a date palm in Liwa with Thamra 🌴 Adopt one too: {link}",
                 f"أزرع نخلة في ليوا مع ثمرة 🌴 تبنَّ نخلتك أيضًا: {link}")
        st.link_button(tr("Share on WhatsApp", "شارك عبر واتساب"), f"https://wa.me/?text={quote(msg)}",
                       icon=":material/share:", width="stretch", type="primary")
    ui.html('<div class="th-note">' + ui.icon("sprout") + "<span>" +
            tr("<b>Tip:</b> in your phone's browser menu, choose <b>Add to Home Screen</b> to open Thamra like any other app.",
               "<b>نصيحة:</b> من قائمة متصفح هاتفك اختر <b>إضافة إلى الشاشة الرئيسية</b> لتفتح ثمرة مثل أي تطبيق.") + "</span></div>")

# ---------------- edit profile ----------------
elif view == "details":
    with st.form("details", border=False):
        name = st.text_input(tr("Full name", "الاسم الكامل"), value=user["name"])
        st.text_input(tr("Username", "اسم المستخدم"), value=user.get("username", ""), disabled=True)
        st.text_input(tr("Email", "البريد الإلكتروني"), value=user["contact"], disabled=True,
                      help=tr("Gifts are linked to your email, so it can't be changed here.", "الهدايا مرتبطة ببريدك، لذا لا يمكن تغييره هنا."))
        if st.form_submit_button(tr("Save changes", "حفظ التغييرات"), type="primary", width="stretch") and name.strip():
            st.session_state.user = data.update_user_name(user["contact"], name)
            st.toast(tr("Saved", "تم الحفظ"))

# ---------------- password ----------------
elif view == "password":
    with st.form("password", clear_on_submit=True, border=False):
        old = st.text_input(tr("Current password", "كلمة المرور الحالية"), type="password")
        new = st.text_input(tr("New password", "كلمة المرور الجديدة"), type="password", placeholder=tr("At least 8 characters", "8 أحرف على الأقل"))
        new2 = st.text_input(tr("Confirm new password", "تأكيد كلمة المرور الجديدة"), type="password")
        if st.form_submit_button(tr("Change password", "تغيير كلمة المرور"), type="primary", width="stretch"):
            if len(new) < 8:
                st.error(tr("Your new password needs at least 8 characters.", "تحتاج كلمة المرور الجديدة إلى 8 أحرف على الأقل."))
            elif new != new2:
                st.error(tr("The two new passwords don't match.", "كلمتا المرور غير متطابقتين."))
            elif not data.change_password(user["contact"], old, new):
                st.error(tr("Your current password isn't right.", "كلمة المرور الحالية غير صحيحة."))
            else:
                st.success(tr("Password changed.", "تم تغيير كلمة المرور."))

# ---------------- help ----------------
elif view == "help":
    faq = [
        (("What does adopting a palm mean?", "ماذا يعني تبنّي نخلة؟"),
         ("One date palm on a Liwa family farm gets a tag with your name for the season. The family looks after it and "
          "sends you an update about every week. At harvest you receive a box of its dates.",
          "تُعلَّق على نخلة في مزرعة عائلية بليوا بطاقة باسمك طوال الموسم. ترعاها العائلة وترسل لك تحديثًا كل أسبوع تقريبًا، "
          "وفي الحصاد يصلك صندوق من رطبها.")),
        (("Is the palm only mine?", "هل النخلة لي وحدي؟"),
         ("Yes. Every adopter has their own palm with its own number, like 'Sara · Nakhla #12'.",
          "نعم. لكل متبنٍّ نخلته الخاصة برقمها، مثل «سارة · نخلة رقم 12».")),
        (("How often do I get updates?", "كم مرة تصلني التحديثات؟"),
         ("About every week, all season: watering, trimming, pollination, the dates forming and ripening, and harvest. "
          "The farmer also sends photos and news whenever something happens.",
          "كل أسبوع تقريبًا طوال الموسم: السقاية والتقليم والتلقيح وتكوّن الرطب ونضجه والحصاد. "
          "ويرسل المزارع أيضًا صورًا وأخبارًا كلما حدث شيء.")),
        (("When do I get my dates?", "متى يصلني الرطب؟"),
         ("At harvest, usually July or August depending on the date type. Your Inbox tells you when the box is packed "
          "and when it's on its way or ready to collect.",
          "في الحصاد، غالبًا في يوليو أو أغسطس حسب النوع. يخبرك صندوق الرسائل عندما يُجهَّز صندوقك ويُرسل أو يصبح جاهزًا للاستلام.")),
        (("Do you deliver outside the UAE?", "هل توصلون خارج الإمارات؟"),
         ("No, delivery is in the UAE only, because fresh dates don't travel well across borders. You can still adopt from "
          "anywhere and follow your palm online. At harvest, choose to pick up your dates when you visit, send the box to "
          "someone in the UAE, or donate it to families in Al Dhafra. You can change this on your palm's page.",
          "لا، التوصيل داخل الإمارات فقط، لأن الرطب الطازج لا يتحمّل السفر بين الدول. يمكنك التبنّي من أي مكان ومتابعة نخلتك "
          "عبر التطبيق. وفي الحصاد اختر استلام رطبك عند زيارتك، أو إرسال الصندوق لشخص داخل الإمارات، أو التبرع به لعائلات "
          "في الظفرة. يمكنك تغيير ذلك من صفحة نخلتك.")),
        (("Can I buy more dates from my farm?", "هل يمكنني شراء المزيد من رطب مزرعتي؟"),
         ("Yes. On your palm's page, add 2, 5 or 10 kg from the same family farm. They come in the same harvest box.",
          "نعم. من صفحة نخلتك أضف 2 أو 5 أو 10 كغ من المزرعة نفسها، وتصلك في صندوق الحصاد نفسه.")),
        (("How does the farm get paid?", "كيف تحصل المزرعة على المال؟"),
         ("Half of what you pay goes to the family straight away, before the harvest, when farms need it most. "
          "The other half is paid at harvest.",
          "يذهب نصف ما تدفعه للعائلة فورًا قبل الحصاد، حين تحتاجه المزارع أكثر. والنصف الآخر عند الحصاد.")),
        (("Can I visit my palm?", "هل يمكنني زيارة نخلتي؟"),
         ("Yes. Each farm page has visiting details, and many families welcome visitors for gahwa, especially during "
          "the Liwa Dates Festival.", "نعم. في صفحة كل مزرعة تفاصيل الزيارة، وترحب عائلات كثيرة بالزوار على القهوة، خاصة في مهرجان ليوا للرطب.")),
        (("How do I gift a palm?", "كيف أهدي نخلة؟"),
         ("Tap Gift a palm on Home, choose the dates, the farm and a package, then enter their name and email. "
          "You get a gift link to send them (WhatsApp works well). When they open it and make an account, their palm is waiting for them.",
          "اضغط «أهدِ نخلة» في الرئيسية، واختر الرطب والمزرعة والباقة، ثم أدخل اسمه وبريده. "
          "تحصل على رابط الهدية لترسله له (عبر واتساب مثلًا)، وعندما يفتحه وينشئ حسابًا تكون نخلته بانتظاره.")),
        (("What is the Legacy package?", "ما هي باقة الإرث؟"),
         ("As well as the dates, the family plants a baby palm next to your palm, in your name. It keeps growing on the farm for years.",
          "إضافة إلى الرطب، تزرع العائلة فسيلة صغيرة بجانب نخلتك باسمك، وتبقى تنمو في المزرعة لسنوات.")),
    ]
    for q, ans in faq:
        with st.expander(tr(*q)):
            st.write(tr(*ans))
    ui.explain(tr("Still need help? Email <b>hello@thamra.ae</b> and we'll reply within a day.",
                  "تحتاج مساعدة؟ راسلنا على <b>hello@thamra.ae</b> وسنرد خلال يوم."))

# ---------------- rating ----------------
elif view == "feedback":
    if st.session_state.pop("feedback_sent", False):
        ui.explain(tr("Thank you! Your rating helps us make Thamra better.", "شكرًا لك! تقييمك يساعدنا على تحسين ثمرة."))
    with st.form("feedback", clear_on_submit=True, border=False):
        ui.html(f'<div class="th-lead">{tr("How are you finding Thamra?", "ما رأيك في ثمرة؟")}</div>')
        stars = st.feedback("stars", key="stars")
        liked = st.text_area(tr("What do you like?", "ما الذي أعجبك؟"), height=80)
        confusing = st.text_area(tr("What could be better?", "ما الذي يمكن تحسينه؟"), height=80)
        if st.form_submit_button(tr("Send", "أرسل"), type="primary", width="stretch"):
            if stars is None and not (liked.strip() or confusing.strip()):
                st.warning(tr("Pick a star rating or write a few words first.", "اختر تقييمًا أو اكتب بضع كلمات أولًا."))
            else:
                data.add_feedback(user, stars + 1 if stars is not None else None, liked, confusing)
                st.session_state.feedback_sent = True
                st.rerun()

# ---------------- terms ----------------
else:
    with st.container(key="card_terms"):
        ui.html(tr("""
        <p class="th-h">Terms of adoption</p>
        <div style="font-size:.88rem;line-height:1.6;margin-top:.3rem">
        An adoption lasts for one date season, from adoption to harvest. Your palm stays on the farm and is cared for
        by the family. The amount in your box is the weight in your package. Harvest dates depend on the weather and
        the palm. If a harvest is lost to weather or disease, the family will send dates from another palm of the same type.
        </div>
        <p class="th-h" style="margin-top:1rem">Your privacy</p>
        <div style="font-size:.88rem;line-height:1.6;margin-top:.3rem">
        We keep your name, username and email to run your account. Farmers see the name on your palm tag, your palm
        number and the messages you send them, never your email or address; Thamra handles delivery. We never sell your data.
        </div>""", """
        <p class="th-h">شروط التبنّي</p>
        <div style="font-size:.88rem;line-height:1.8;margin-top:.3rem">
        يستمر التبنّي موسمًا واحدًا، من التبنّي حتى الحصاد. تبقى نخلتك في المزرعة وترعاها العائلة. كمية الرطب في صندوقك هي
        الوزن المذكور في باقتك. يعتمد موعد الحصاد على الطقس والنخلة. وإذا تضرر المحصول بسبب الطقس أو المرض، ترسل العائلة رطبًا
        من نخلة أخرى من النوع نفسه.
        </div>
        <p class="th-h" style="margin-top:1rem">خصوصيتك</p>
        <div style="font-size:.88rem;line-height:1.8;margin-top:.3rem">
        نحتفظ باسمك واسم المستخدم وبريدك لإدارة حسابك. يرى المزارعون الاسم على بطاقة نخلتك ورقمها والرسائل التي ترسلها لهم،
        ولا يرون بريدك أو عنوانك أبدًا؛ فثمرة تتولى التوصيل. لا نبيع بياناتك أبدًا.
        </div>"""))
