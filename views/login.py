"""Log in, create an account, forgot password, and the separate farmer log in.

Visitors make their own username and password. Farmers log in with the account
the Thamra team made for their farm (see README).
"""

import re
import time

import streamlit as st

from core import data, ui
from core.ui import tr

ss = st.session_state
gift = data.adoption_by_code(ss.get("gift_code", ""))
if "welcome" not in ss:
    ss.welcome = ("login" if data.find_user(gift["owner_contact"]) else "signup") if gift else "login"
screen = ss.welcome
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def go_to(name):
    ss.welcome = name
    st.rerun()


def logo():
    ui.html(f'<div class="th-center" style="margin-top:2vh"><div class="th-logo" style="justify-content:center;'
            f'font-family:Lora,serif;font-size:1.6rem">Thamra <span style="color:var(--gold);font-size:1.1rem">ثمرة</span></div>'
            f'</div>')


def hint(text, kind=""):
    ui.html(f'<div class="th-hint {kind}">{text}</div>')


def strength(pw):
    score = sum([len(pw) >= 8, bool(re.search(r"[A-Z]", pw)) and bool(re.search(r"[a-z]", pw)),
                 bool(re.search(r"\d", pw)), bool(re.search(r"[^A-Za-z0-9]", pw))])
    return max(1, score) if pw else 0


def lang_switch():
    c1, c2 = st.columns([3, 2])
    with c2:
        if st.button("English" if ui.ar() else "العربية", key="lang_sw", type="tertiary", icon=":material/language:",
                     width="stretch"):
            ui.set_lang("en" if ui.ar() else "ar")
            st.rerun()


@st.dialog(" ")
def terms():
    st.markdown(tr("""**Terms & Privacy**

- Thamra connects you with a partner family farm in Liwa. Your palm stays on the farm and is cared for by the family.
- Your harvest box depends on the season. If the harvest is poor, the farm sends dates from its best palms of the same type.
- We use your name and email only to run your account, send your updates and deliver your gifts. We never sell your data.
- You can delete your account at any time from Profile → Account.""",
                   """**الشروط والخصوصية**

- تربطك ثمرة بمزرعة عائلية شريكة في ليوا. تبقى نخلتك في المزرعة وترعاها العائلة.
- يعتمد صندوق حصادك على الموسم. إذا كان المحصول ضعيفًا، ترسل المزرعة رطبًا من أفضل نخيلها من النوع نفسه.
- نستخدم اسمك وبريدك فقط لإدارة حسابك وإرسال التحديثات والهدايا. لا نبيع بياناتك أبدًا.
- يمكنك حذف حسابك في أي وقت من حسابي ← الحساب."""))


lang_switch()

# ---------------- create an account ----------------
if screen == "signup":
    logo()
    ui.screen_title(tr("Create your account", "أنشئ حسابك"),
                    tr("You'll use your username or email and password to log in.",
                       "ستستخدم اسم المستخدم أو البريد الإلكتروني وكلمة المرور لتسجيل الدخول."))
    if gift:
        ui.explain(tr(f"<b>{ui.esc(gift['buyer_name'])}</b> sent you a palm! Create your account to open it.",
                      f"<b>{ui.esc(gift['buyer_name'])}</b> أهداك نخلة! أنشئ حسابك لتفتح هديتك."), "🎁")
    name = st.text_input(tr("Full name", "الاسم الكامل"), value=gift["owner_name"] if gift else "", key="su_name",
                         placeholder=tr("Hala Saad", "هلا سعد"))
    username = st.text_input(tr("Username", "اسم المستخدم"), key="su_user", placeholder="hala.saad")
    u = username.strip()
    if u:
        if " " in u:
            hint(tr("Usernames can't have spaces.", "لا يمكن أن يحتوي اسم المستخدم على مسافات."), "bad")
        elif data.find_username(u):
            hint(tr("That username is taken. Try another one.", "اسم المستخدم مستخدم. جرّب اسمًا آخر."), "bad")
        else:
            hint(tr("✓ Available", "✓ متاح"), "ok")
    contact = st.text_input(tr("Email", "البريد الإلكتروني"), value=gift["owner_contact"] if gift else "", key="su_email",
                            placeholder="you@example.com")
    if contact.strip() and not EMAIL.match(contact.strip()):
        hint(tr("This doesn't look like an email address.", "هذا لا يبدو بريدًا إلكترونيًا صحيحًا."), "bad")
    password = st.text_input(tr("Password", "كلمة المرور"), type="password", key="su_pw",
                             placeholder=tr("At least 8 characters", "8 أحرف على الأقل"))
    if password:
        s = strength(password)
        words = [tr("Weak", "ضعيفة"), tr("Okay", "مقبولة"), tr("Good", "جيدة"), tr("Strong", "قوية")]
        ui.html(f'<div class="th-strength s{s}"><i></i><i></i><i></i><i></i></div>')
        hint(tr(f"{words[s - 1]} · use 8+ characters with a number or symbol",
                f"{words[s - 1]} · استخدم 8 أحرف أو أكثر مع رقم أو رمز"))
    password2 = st.text_input(tr("Confirm password", "تأكيد كلمة المرور"), type="password", key="su_pw2")
    if password2 and password2 != password:
        hint(tr("The two passwords don't match.", "كلمتا المرور غير متطابقتين."), "bad")
    agree = st.checkbox(tr("I agree to the Terms & Privacy", "أوافق على الشروط والخصوصية"), key="su_agree")
    if st.button(tr("Read the Terms & Privacy", "اقرأ الشروط والخصوصية"), type="tertiary", key="read_terms"):
        terms()
    if ui.button(tr("Create account", "إنشاء الحساب"), key="create", primary=True):
        problem = None
        if not (name.strip() and u and contact.strip() and password):
            problem = tr("Please fill in every box.", "يرجى تعبئة جميع الحقول.")
        elif " " in u or data.find_username(u):
            problem = tr("Please choose another username.", "يرجى اختيار اسم مستخدم آخر.")
        elif not EMAIL.match(contact.strip()):
            problem = tr("Please check your email address.", "يرجى التحقق من بريدك الإلكتروني.")
        elif data.find_user(contact):
            problem = tr("There's already an account with this email. Log in instead.",
                         "يوجد حساب بهذا البريد. سجّل الدخول بدلًا من ذلك.")
        elif len(password) < 8:
            problem = tr("Your password needs at least 8 characters.", "تحتاج كلمة المرور إلى 8 أحرف على الأقل.")
        elif password != password2:
            problem = tr("The two passwords don't match.", "كلمتا المرور غير متطابقتين.")
        elif not agree:
            problem = tr("Please agree to the Terms & Privacy.", "يرجى الموافقة على الشروط والخصوصية.")
        if problem:
            st.error(problem)
        else:
            ss.pop("welcome", None)
            ui.sign_in(data.create_user(name, u, contact, password, ui.lang()))
    if st.button(tr("Already have an account? Log in", "لديك حساب؟ سجّل الدخول"), type="tertiary", width="stretch"):
        go_to("login")

# ---------------- forgot password ----------------
elif screen == "forgot":
    ui.top_bar(tr("Reset your password", "إعادة تعيين كلمة المرور"))
    stage = ss.setdefault("fp_stage", "email")
    if stage == "email":
        ui.html(f'<div class="th-lead">{tr("Enter the email of your account to get a 6-digit code.", "أدخل البريد الإلكتروني لحسابك لتحصل على رمز من 6 أرقام.")}</div>')
        email = st.text_input(tr("Email", "البريد الإلكتروني"), key="fp_email")
        if ui.button(tr("Send code", "أرسل الرمز"), key="fp_send", primary=True):
            code = data.start_reset(email)
            if not code:
                st.error(tr("We couldn't find an account with this email.", "لم نجد حسابًا بهذا البريد."))
            else:
                ss.fp_contact = email.strip().lower()
                ss.fp_code_shown = code
                ss.fp_stage = "code"
                st.rerun()
    elif stage == "code":
        if ss.get("fp_code_shown"):
            ui.html(f'<span class="th-testmode">TEST MODE</span><div class="th-muted">'
                    f'{tr("Your code is:", "رمزك هو:")} '
                    f'<b style="letter-spacing:3px">{ss.fp_code_shown}</b></div>')
        code = st.text_input(tr("6-digit code", "الرمز المكوّن من 6 أرقام"), key="fp_code", max_chars=6)
        new = st.text_input(tr("New password", "كلمة المرور الجديدة"), type="password", key="fp_new")
        new2 = st.text_input(tr("Confirm new password", "تأكيد كلمة المرور الجديدة"), type="password", key="fp_new2")
        if ui.button(tr("Save new password", "احفظ كلمة المرور"), key="fp_save", primary=True):
            if len(new) < 8:
                st.error(tr("Your password needs at least 8 characters.", "تحتاج كلمة المرور إلى 8 أحرف على الأقل."))
            elif new != new2:
                st.error(tr("The two passwords don't match.", "كلمتا المرور غير متطابقتين."))
            elif not data.finish_reset(ss.fp_contact, code, new):
                st.error(tr("That code isn't right, or it has expired.", "الرمز غير صحيح أو انتهت صلاحيته."))
            else:
                for k in ("fp_stage", "fp_contact", "fp_code_shown"):
                    ss.pop(k, None)
                ss.login_msg = tr("Your password was changed. Log in with your new password.",
                                  "تم تغيير كلمة المرور. سجّل الدخول بكلمة المرور الجديدة.")
                go_to("login")
        if st.button(tr("Send a new code", "أرسل رمزًا جديدًا"), type="tertiary"):
            ss.fp_stage = "email"
            st.rerun()
    if st.button(tr("Back to log in", "العودة لتسجيل الدخول"), type="tertiary", width="stretch", key="fp_back"):
        ss.pop("fp_stage", None)
        go_to("login")

# ---------------- log in (visitors and farmers) ----------------
else:
    farmer = screen == "farmer"
    logo()
    ui.screen_title(tr("Partner farmer log in", "دخول المزارع الشريك") if farmer else tr("Welcome back", "أهلًا بعودتك"),
                    tr("The Thamra team gives each partner farm its username and password.",
                       "يقدّم فريق ثمرة لكل مزرعة شريكة اسم المستخدم وكلمة المرور.") if farmer else
                    tr("Log in to follow your palm and its season in Liwa.", "سجّل دخولك لتتابع نخلتك وموسمها في ليوا."))
    if gift and not farmer:
        ui.explain(tr(f"Log in as <b>{ui.esc(gift['owner_contact'])}</b> to open the palm from "
                      f"<b>{ui.esc(gift['buyer_name'])}</b>.",
                      f"سجّل الدخول بـ <b>{ui.esc(gift['owner_contact'])}</b> لتفتح النخلة المهداة من "
                      f"<b>{ui.esc(gift['buyer_name'])}</b>."), "🎁")
    if ss.get("login_msg"):
        st.success(ss.pop("login_msg"))
    fails = ss.setdefault("fails", 0)
    locked = ss.get("locked_until", 0) - time.time()
    with st.form(f"login_{screen}", border=False):
        who = st.text_input(tr("Username or email", "اسم المستخدم أو البريد الإلكتروني"),
                            placeholder="mansouri" if farmer else tr("your username", "اسم المستخدم"))
        password = st.text_input(tr("Password", "كلمة المرور"), type="password")
        keep_in = st.checkbox(tr("Keep me logged in", "تذكرني"), value=True)
        if st.form_submit_button(tr("Log in", "تسجيل الدخول"), type="primary", width="stretch"):
            if locked > 0:
                st.error(tr(f"Too many tries. Please wait {int(locked) + 1} seconds.",
                            f"محاولات كثيرة. يرجى الانتظار {int(locked) + 1} ثانية."))
            elif not who.strip() or not password:
                st.error(tr("Please enter your username or email and your password.",
                            "يرجى إدخال اسم المستخدم أو البريد وكلمة المرور."))
            else:
                found = data.check_login(who, password)
                if not found:
                    ss.fails = fails + 1
                    if ss.fails >= 5:
                        ss.locked_until = time.time() + 60
                        ss.fails = 0
                        st.error(tr("Too many wrong tries. Please wait a minute and try again.",
                                    "محاولات خاطئة كثيرة. يرجى الانتظار دقيقة ثم المحاولة مجددًا."))
                    else:
                        st.error(tr(f"That username or password isn't right. {5 - ss.fails} tries left.",
                                    f"اسم المستخدم أو كلمة المرور غير صحيحة. متبقٍّ {5 - ss.fails} محاولات."))
                elif farmer and found["role"] != "farmer":
                    st.error(tr("This is a visitor account. Use the normal log in.",
                                "هذا حساب زائر. استخدم تسجيل الدخول العادي."))
                elif not farmer and found["role"] == "farmer":
                    st.error(tr("This is a farmer account. Use the partner farmer log in below.",
                                "هذا حساب مزارع. استخدم دخول المزارع الشريك في الأسفل."))
                else:
                    ss.fails = 0
                    ss.pop("welcome", None)
                    if not keep_in:
                        ss.no_keep = True
                    ui.sign_in(data.set_user_flag(found["contact"], "lang", ui.lang()))
    if not farmer:
        if st.button(tr("Forgot password?", "نسيت كلمة المرور؟"), type="tertiary", width="stretch"):
            go_to("forgot")
        if ui.button(tr("Create an account", "إنشاء حساب"), key="to_signup"):
            go_to("signup")
        st.divider()
        if st.button(tr("I'm a partner farmer", "أنا مزارع شريك"), type="tertiary", icon=":material/agriculture:",
                     width="stretch"):
            go_to("farmer")
    else:
        if st.button(tr("Back to visitor log in", "العودة لدخول الزوار"), type="tertiary", width="stretch"):
            go_to("login")
