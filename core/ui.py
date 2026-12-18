"""Shared pieces every screen uses: language, styling, navigation, tab bar, tour, small HTML helpers.

Language: every piece of text is written as tr("English", "العربية"). The app shows the one the
person picked. Data files keep Arabic in fields ending in _ar; L(obj, "name") picks the right one.
"""

import base64
import html as _html
import os
from datetime import date
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from core import art, data

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "assets" / "images"

# Every screen file, in one place, so screens can send people to each other.
PAGE = {
    "intro": "views/intro.py",
    "login": "views/login.py",
    "home": "views/home.py",
    "explore": "views/explore.py",
    "farm": "views/farm_profile.py",
    "dates": "views/dates.py",
    "packages": "views/packages.py",
    "details": "views/details.py",
    "certificate": "views/certificate.py",
    "gift": "views/gift.py",
    "my_palms": "views/my_palms.py",
    "palm": "views/palm.py",
    "inbox": "views/inbox.py",
    "journal": "views/journal.py",
    "profile": "views/profile.py",
    "account": "views/account.py",
    "team": "views/team.py",
    "farmer": "views/farmer.py",
    "farmer_palm": "views/farmer_palm.py",
    "pick_farm": "views/pick_farm.py",
}
TABS = ["home", "explore", "my_palms", "inbox", "profile"]
FARMER_TABS = ["farmer"]


# ---------- language ----------

def lang():
    return st.session_state.get("lang", "en")


def ar():
    return lang() == "ar"


def tr(en, ar_text):
    """Pick the English or Arabic version of a piece of text."""
    return ar_text if ar() else en


def L(obj, field):
    """A field from the data files in the chosen language (falls back to English)."""
    if ar() and obj.get(f"{field}_ar"):
        return obj[f"{field}_ar"]
    return obj.get(field, "")


def set_lang(code):
    st.session_state.lang = code
    u = user()
    if u:
        st.session_state.user = data.set_user_flag(u["contact"], "lang", code)


def type_name(dtype):
    return data.date_types()[dtype]["ar"] if ar() else dtype


def palm_label(a):
    """'Sara · Nakhla #12' — every palm has its own number and its owner's name."""
    return f"{a['owner_name'].split()[0]} · " + tr(f"Nakhla #{a['id']}", f"نخلة رقم {a['id']}")


# ---------- basics ----------

def esc(text):
    return _html.escape(str(text or ""))


def html(markup):
    """Show a piece of HTML. Lines are joined so Markdown never touches it."""
    one_line = " ".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(one_line, unsafe_allow_html=True)


def load_css():
    css = (ROOT / "assets" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    if ar():
        st.markdown("""<style>
        .stApp, [data-testid="stMainBlockContainer"] { direction: rtl; }
        html, body, .stApp, button, input, textarea, [data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] {
          font-family: "Tajawal", "Poppins", sans-serif !important; }
        [data-testid="stMarkdownContainer"] { text-align: right; }
        .th-center, .th-center * { text-align: center; }
        input, textarea { text-align: right; }
        .th-tile p, .th-lead, .th-muted { line-height: 1.7; }
        </style>""", unsafe_allow_html=True)


def money(x):
    return tr(f"AED {x:,.0f}", f"{x:,.0f} درهم")


def nice_date(iso):
    if not iso:
        return ""
    d = date.fromisoformat(iso[:10])
    months_ar = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    return f"{d.day} {months_ar[d.month - 1]} {d.year}" if ar() else f"{d.day} {d.strftime('%b %Y')}"


def user():
    return st.session_state.get("user")


def first_name(u=None):
    u = u or user()
    return u["name"].split()[0] if u else ""


def order():
    """The 'backpack': choices carried from screen to screen during an adoption."""
    if "order" not in st.session_state:
        st.session_state.order = {}
    return st.session_state.order


def button(label, key=None, primary=False, icon=None, disabled=False):
    return st.button(label, key=key, type="primary" if primary else "secondary", icon=icon,
                     disabled=disabled, width="stretch")


def need(*keys):
    """Adoption screens need earlier choices. If they're missing (for example after a refresh), start again."""
    o = order()
    if any(k not in o for k in keys):
        go("home")
    return o


def gifting():
    return order().get("mode") == "gift"


# ---------- signing in and out ----------

def sign_in(u):
    """Log someone in, and put their token in the link so a refresh keeps them logged in."""
    st.session_state.user = u
    st.session_state.lang = u.get("lang") or lang()
    st.session_state.history = []
    if not st.session_state.get("no_keep"):
        st.query_params["s"] = u["token"]
    st.rerun()


def sign_out():
    keep = {"lang": lang(), "seen_intro": True}
    for k in list(st.session_state):
        del st.session_state[k]
    st.session_state.update(keep)
    st.query_params.clear()
    st.rerun()


# ---------- moving between screens (back always returns to where you came from) ----------

def go(name, push=True):
    hist = st.session_state.setdefault("history", [])
    here = st.session_state.get("page")
    if name in TABS + FARMER_TABS:
        hist.clear()                      # tabs start a fresh path
    elif push and here and here != name:
        hist.append(here)
    st.switch_page(PAGE[name])


def back(default):
    hist = st.session_state.get("history") or []
    target = hist.pop() if hist else default
    go(target, push=False)


# ---------- links ----------

def app_url():
    if os.environ.get("THAMRA_URL"):
        return os.environ["THAMRA_URL"].rstrip("/")
    try:
        from urllib.parse import urlsplit
        u = urlsplit(st.context.url)
        if u.netloc:
            return f"{u.scheme}://{u.netloc}"
    except Exception:
        pass
    host = st.context.headers.get("Host", "localhost:8501")
    local = host.startswith(("localhost", "127.", "192.168.", "10."))
    return f"{'http' if local else 'https'}://{host}"


def gift_link(a):
    return f"{app_url()}/?gift={a['code']}"


def whatsapp_gift(a, label=None):
    first = a["owner_name"].split()[0]
    msg = tr(f"{first}, I adopted a date palm for you in Liwa 🌴 {a.get('message') or ''}\nOpen your gift: {gift_link(a)}",
             f"{first}، تبنّيت لك نخلة في ليوا 🌴 {a.get('message') or ''}\nافتح هديتك: {gift_link(a)}")
    st.link_button(label or tr("Send on WhatsApp", "أرسلها عبر واتساب"), f"https://wa.me/?text={quote(msg)}",
                   icon=":material/share:", width="stretch")


# ---------- pictures ----------

def svg_img(svg_text, cls="", style=""):
    return f'<img class="{cls}" style="{style}" src="{art.data_uri(svg_text)}" alt="">'


def _file_uri(path):
    ext = path.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    return f"data:image/{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def picture(file_name, fallback_svg):
    """A real photo from assets/images/ if the designers added one, otherwise the drawing."""
    if file_name and (IMAGES / file_name).exists():
        return _file_uri(IMAGES / file_name)
    return art.data_uri(fallback_svg)


def farm_picture(farm):
    return picture(farm.get("image"), art.farm_scene_svg(farm.get("art", "sunset")))


def drawing(kind, a=None):
    if kind in art.SCENES:
        return art.farm_scene_svg(kind)
    if kind == "weaving":
        return art.update_svg(kind)
    name = a["owner_name"].split()[0] if a else ""
    num = tr(f"Nakhla #{a['id']}", f"نخلة {a['id']}") if a else ""
    colour = data.date_types()[a["date_type"]]["color"] if a else "#C8923B"
    return art.journey_svg(kind, name, num, colour)


def update_picture(u, a=None):
    """Picture for an update: the farmer's photo if they added one, otherwise a drawing."""
    if u.get("image") and (data.UPLOADS / u["image"]).exists():
        return _file_uri(data.UPLOADS / u["image"])
    key = u.get("key", "")
    return picture(f"update_{key}.jpg", drawing(u.get("art", "plain"), a))


def story_picture(s):
    if s.get("image") and (data.UPLOADS / s["image"]).exists():
        return _file_uri(data.UPLOADS / s["image"])
    return art.data_uri(drawing(s.get("art", "sunset")))


def palm_picture():
    return picture("palm.png", art.palm_svg())


# ---------- icons ----------

_ICONS = {
    "camera": '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
    "file": '<path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
    "box": '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.29 7 12 12 20.71 7"/><line x1="12" y1="22" x2="12" y2="12"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "gift": '<polyline points="20 12 20 22 4 22 4 12"/><rect x="2" y="7" width="20" height="5"/><line x1="12" y1="22" x2="12" y2="7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "sprout": '<path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/><path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2z"/>',
    "truck": '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
    "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "drop": '<path d="M12 2.7s6 6.6 6 11.3a6 6 0 0 1-12 0c0-4.7 6-11.3 6-11.3z"/>',
    "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
}


def icon(name):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{_ICONS[name]}</svg>')


def bullet_list(items):
    rows = "".join(f"<li>{icon(i)}<span>{t}</span></li>" for i, t in items)
    return f'<ul class="th-list">{rows}</ul>'


# ---------- app frame ----------

def tab_bar(active):
    """The bar at the bottom of the main screens, like in a phone app."""
    tabs = [("home", tr("Home", "الرئيسية"), ":material/home:"),
            ("explore", tr("Explore", "استكشف"), ":material/explore:"),
            ("my_palms", tr("My palms", "نخيلي"), ":material/park:"),
            ("inbox", tr("Inbox", "الرسائل"), ":material/notifications:"),
            ("profile", tr("Profile", "حسابي"), ":material/person:")]
    unread = data.unread_count(user()["contact"]) if user() else 0
    if unread:  # red number on the Inbox tab
        st.markdown(f"""<style>.st-key-tab_inbox button {{ position: relative; }}
        .st-key-tab_inbox button::after {{ content: "{unread}"; position: absolute; top: 2px; left: 54%;
        background: #D9534F; color: #fff; font-size: .62rem; font-weight: 700; min-width: 17px; height: 17px;
        border-radius: 9px; display: flex; align-items: center; justify-content: center; padding: 0 4px; }}</style>""",
                    unsafe_allow_html=True)
    with st.container(key="tabbar"):
        cols = st.columns(len(tabs))
        for col, (name, label, ic) in zip(cols, tabs):
            with col, st.container(key=f"{'on' if name == active else 'off'}_{name}"):
                if st.button(label, icon=ic, key=f"tab_{name}", width="stretch") and name != active:
                    go(name)


def top_bar(title, back_to=None, step=None, total=5):
    """Top of an inner screen: back button (returns to where you came from), title, and step bar."""
    with st.container(key="topbar"):
        c1, c2, c3 = st.columns([1, 4, 1], vertical_alignment="center")
        if back_to and c1.button("", icon=":material/arrow_forward:" if ar() else ":material/arrow_back:", key="back"):
            back(back_to)
        dots = ""
        if step:
            dots = ('<div class="th-dots">' + "".join(
                f'<i class="{"on" if i <= step else ""}"></i>' for i in range(1, total + 1)) + "</div>"
                f'<div class="th-step-label">{tr(f"Step {step} of {total}", f"الخطوة {step} من {total}")}</div>')
        with c2:
            html(f'<div class="th-title-bar"><b>{esc(title)}</b>{dots}</div>')


def screen_title(title, lead="", kicker=""):
    """Title of a screen with a short explanation of what it is for."""
    k = f'<div class="th-kicker">{esc(kicker)}</div>' if kicker else ""
    html(f'<div class="th-screen">{k}<p class="th-t">{esc(title)}</p>' + (f'<div class="th-lead">{lead}</div>' if lead else "") + "</div>")


def explain(text, emoji=""):
    lead = f"<span>{emoji}</span>" if emoji else ""
    html(f'<div class="th-explain">{lead}<span>{text}</span></div>')


def section(title, note="", info=None):
    """A section heading. info=(english, arabic) adds an ⓘ that explains it."""
    if info:
        with st.container(horizontal=True, vertical_alignment="center", gap="small",
                          key=f"info_{abs(hash(title)) % 10**6}"):
            st.markdown(f'<div class="th-sec" style="margin:0"><b>{esc(title)}</b></div>', unsafe_allow_html=True,
                        width="content")
            with st.popover("ⓘ"):
                st.markdown(tr(*info))
    else:
        html(f'<div class="th-sec"><b>{esc(title)}</b><span>{esc(note)}</span></div>')


def sticky():
    return st.container(key="cta")


def spots_bar(farm):
    left = data.spots_left(farm["id"])
    pct = int((farm["cap"] - left) / farm["cap"] * 100)
    label = tr("Fully adopted", "اكتمل التبني") if left == 0 else tr(f"{left} of {farm['cap']} palms left this season",
                                                                       f"متبقٍّ {left} من {farm['cap']} نخلة هذا الموسم")
    return (f'<div class="th-progress"><div class="bar"><i style="width:{pct}%"></i></div>'
            f'<small>{label}</small></div>')


def palm_row(a, extra=""):
    f = data.farm(a["farm_id"])
    dt = data.date_types()[a["date_type"]]
    thumb = svg_img(art.palm_svg(sun=False))
    return (f'<div class="th-row"><div class="th-thumb">{thumb}</div><div style="flex:1;min-width:0">'
            f'<p class="th-h">{esc(palm_label(a))}</p>'
            f'<div class="th-muted">{esc(type_name(a["date_type"]))} · {esc(L(f, "name"))} · '
            f'{tr("Harvest in", "الحصاد في")} {esc(L(dt, "harvest"))}</div>{extra}</div></div>')


def story_card(s, key, show_farm=True):
    f = data.farm(s["farm_id"])
    me = user()["contact"] if user() else ""
    liked = me in s["likes"]
    kind = data.STORY_TYPES.get(s["kind"], s["kind"]) if ar() else s["kind"]
    with st.container(key=f"card_story_{key}_{s['id']}"):
        farm_line = f'{esc(L(f, "name"))} · ' if show_farm else ""
        html(f"""
        <div class="th-latest">
          <img src="{story_picture(s)}" alt="">
          <div class="meta"><span class="th-chip gold">{esc(kind)}</span><span class="th-muted">{nice_date(s["date"])}</span></div>
          <h3>{esc(L(s, "title"))}</h3>
          <p>{esc(L(s, "text"))}</p>
          <div class="th-from"><i>{esc(L(s, "by")[:1])}</i>{farm_line}{esc(L(s, "by"))}</div>
        </div>""")
        n = len(s["likes"])
        if liked:
            label = tr("You like this" if n == 1 else f"You and {n - 1} others like this",
                       "أعجبتك" if n == 1 else f"أعجبتك أنت و{n - 1} آخرين")
        else:
            label = tr(f"{n} people like this" if n else "Like this story", f"أعجب {n} شخصًا" if n else "أعجبني")
        if st.button(label, key=f"like_{key}_{s['id']}", type="tertiary",
                     icon=":material/favorite:" if liked else ":material/favorite_border:"):
            data.toggle_like(s["id"], me)
            st.rerun()


def update_card(g, a, latest=False):
    """One update in a palm's feed (season story or the farmer's own post)."""
    who = L(g, "by") or g.get("by", "")
    when = g.get("month_ar" if ar() else "month", "")
    if g.get("source") == "farmer":
        when = nice_date(g["date"])
    week = tr(f"Week {g['week']}", f"الأسبوع {g['week']}") if g.get("week") else tr("From the farmer", "من المزارع")
    chip = {"milestone": ("gold", tr("Big moment", "لحظة مهمة")), "care": ("", tr("Care", "رعاية")),
            "life": ("brown", tr("Farm life", "حياة المزرعة"))}.get(g.get("kind"), ("", tr("Update", "تحديث")))
    if latest:
        return f"""
        <div class="th-latest">
          <img src="{update_picture(g, a)}" alt="">
          <div class="meta"><span class="th-chip gold">{tr("Latest", "الأحدث")} · {esc(week)}</span>
            <span class="th-muted">{esc(when)}</span></div>
          <h3>{esc(L(g, "title"))}</h3><p>{esc(L(g, "text"))}</p>
          <div class="th-from"><i>{esc(who[:1])}</i>{esc(who)}</div>
        </div>"""
    return (f'<div class="th-earlier"><img src="{update_picture(g, a)}" alt=""><div>'
            f'<span class="th-chip {chip[0]}">{chip[1]}</span><b>{esc(L(g, "title"))}</b>'
            f'<small>{esc(week)} · {esc(when)}</small><p>{esc(L(g, "text"))}</p></div></div>')


# ---------- the harvest box ----------

def box_steps(way):
    """The steps a harvest box goes through, depending on what happens to the dates."""
    return ["Adopted", "Packed", {"courier": "Shipped", "send": "Shipped", "pickup": "Picked up", "donate": "Donated"}[way]]


def box_label(status, way):
    return {"Adopted": tr("Waiting for harvest", "بانتظار الحصاد"),
            "Packed": tr("Ready to collect", "جاهز للاستلام") if way == "pickup" else tr("Packed", "جاهز"),
            "Shipped": tr("On its way", "في الطريق"), "Picked up": tr("Collected", "تم الاستلام"),
            "Donated": tr("Donated", "تم التبرع")}.get(status, status)


def way_label(way):
    return {"pickup": tr("Pick up at the farm", "الاستلام من المزرعة"),
            "courier": tr("Delivered to me (UAE)", "التوصيل إليّ (داخل الإمارات)"),
            "send": tr("Send to someone in the UAE", "الإرسال لشخص داخل الإمارات"),
            "donate": tr("Donate to families in Al Dhafra", "التبرع لعائلات في الظفرة")}[way]


# ---------- the welcome tour (shown once to new people) ----------

TOURS = {
    "customer": [
        ("hero", ("Start here", "ابدأ من هنا"),
         ("Adopt a palm for yourself, or gift one to someone you love.", "تبنَّ نخلة لنفسك، أو أهدِها لمن تحب.")),
        ("tab_explore", ("Explore", "استكشف"),
         ("Meet the Liwa family farms, read their stories, and see which dates they grow.",
          "تعرّف على مزارع العائلات في ليوا، واقرأ قصصها، واعرف أنواع الرطب التي تزرعها.")),
        ("tab_my_palms", ("My palms", "نخيلي"),
         ("Your palm lives here: weekly updates from the farmer, its season, and your harvest box.",
          "هنا نخلتك: تحديثات أسبوعية من المزارع، وموسمها، وصندوق حصادك.")),
        ("tab_inbox", ("Inbox", "الرسائل"),
         ("Every new update, photo and message from the farm arrives here. A red number means something new.",
          "كل تحديث أو صورة أو رسالة جديدة من المزرعة تصل هنا. الرقم الأحمر يعني أن هناك جديدًا.")),
        ("tab_profile", ("Profile", "حسابي"),
         ("Your orders, language, notifications and help.", "طلباتك واللغة والإشعارات والمساعدة.")),
        (None, ("You're all set", "كل شيء جاهز"),
         ("Enjoy your season in Liwa. You can replay this tour from Profile → Help.",
          "استمتع بموسمك في ليوا. يمكنك مشاهدة هذه الجولة مجددًا من حسابي ← المساعدة.")),
    ],
    "farmer": [
        ("fsec_messages", ("Messages from adopters", "رسائل المتبنّين"),
         ("When an adopter writes to you, it shows here first.", "عندما يكتب لك أحد المتبنّين، تظهر رسالته هنا أولًا.")),
        ("fsec_palms", ("Your adopted palms", "نخيلك المتبنّاة"),
         ("Every adopted palm, grouped by date type. Each shows the owner's name and palm number. Tap one to send them an update.",
          "كل نخلة متبنّاة مرتّبة حسب نوع الرطب، مع اسم صاحبها ورقم النخلة. اضغط على أي نخلة لترسل له تحديثًا.")),
        ("ftab_share", ("Share", "شارك"),
         ("Send one update to many palms at once, or write a story for your farm journal.",
          "أرسل تحديثًا واحدًا لعدة نخلات مرة واحدة، أو اكتب قصة في يوميات مزرعتك.")),
        ("ftab_harvest", ("Harvest", "الحصاد"),
         ("At harvest, mark each box as packed, shipped or collected.", "في الحصاد، حدّد حالة كل صندوق: جاهز أو مُرسل أو مُستلم.")),
        (None, ("You're all set", "كل شيء جاهز"),
         ("Short, regular updates keep your adopters close to your farm.", "التحديثات القصيرة والمنتظمة تقرّب المتبنّين من مزرعتك.")),
    ],
}


def tour(role):
    """Dim the screen, light up one part at a time, and explain it. Shown once."""
    u = user()
    if not u or u.get("tour_done", True):
        return
    steps = TOURS[role]
    i = st.session_state.get("tour_i", 0)
    if i >= len(steps):
        return
    target, title, text = steps[i]
    if target:
        st.markdown(f"""<style>.st-key-{target} {{ position: relative; z-index: 1001 !important; border-radius: 18px;
            box-shadow: 0 0 0 4px #E3B44C, 0 0 0 9999px rgba(20,15,10,.62) !important; }}</style>""",
                    unsafe_allow_html=True)
    else:
        st.markdown('<style>.st-key-tourcard { box-shadow: 0 0 0 9999px rgba(20,15,10,.62) !important; '
                    'top: 35%; bottom: auto !important; }</style>', unsafe_allow_html=True)
    with st.container(key="tourcard"):
        html(f'<div class="th-muted">{tr(f"{i + 1} of {len(steps)}", f"{i + 1} من {len(steps)}")}</div>'
             f'<p class="th-h" style="margin:.2rem 0 .3rem">{esc(tr(*title))}</p>'
             f'<div style="font-size:.9rem">{esc(tr(*text))}</div>')
        c1, c2 = st.columns(2)
        last = i == len(steps) - 1
        if not last and c1.button(tr("Skip", "تخطَّ"), key="tour_skip", type="tertiary", width="stretch"):
            finish_tour()
        if c2.button(tr("Let's go", "لنبدأ") if last else tr("Next", "التالي"), key="tour_next", type="primary",
                     width="stretch"):
            if last:
                finish_tour()
            st.session_state.tour_i = i + 1
            st.rerun()


def finish_tour():
    st.session_state.user = data.set_user_flag(user()["contact"], "tour_done", True)
    st.session_state.pop("tour_i", None)
    st.rerun()


# ---------- a little celebration ----------

def confetti():
    """Confetti in the app's colours that falls once and disappears (pure CSS)."""
    import random
    rnd = random.Random(7)
    colours = ["#E3B44C", "#3D5A3A", "#7FB069", "#C9A24A", "#E9A58F", "#F1D795"]
    bits = []
    for i in range(70):
        left = rnd.uniform(0, 100)
        delay = rnd.uniform(0, .9)
        dur = rnd.uniform(2.2, 3.4)
        size = rnd.uniform(7, 12)
        rot = rnd.uniform(0, 360)
        shape = "border-radius:50%;" if i % 3 == 0 else ""
        bits.append(f'<i style="left:{left:.1f}%;width:{size:.0f}px;height:{size * .55:.0f}px;background:{rnd.choice(colours)};'
                    f'{shape}animation-delay:{delay:.2f}s;animation-duration:{dur:.2f}s;transform:rotate({rot:.0f}deg)"></i>')
    html('<style>.th-confetti-rain{position:fixed;inset:0;pointer-events:none;z-index:2000;overflow:hidden}'
         '.th-confetti-rain i{position:absolute;top:-20px;opacity:0;animation-name:thfall;animation-timing-function:ease-in;'
         'animation-fill-mode:forwards}'
         '@keyframes thfall{0%{opacity:1;transform:translateY(0) rotate(0)}85%{opacity:1}'
         '100%{opacity:0;transform:translateY(105vh) rotate(540deg)}}</style>'
         f'<div class="th-confetti-rain">{"".join(bits)}</div>')


# ---------- inputs that remember their value across screens ----------

def keep(key, default=""):
    if key not in st.session_state:
        st.session_state[key] = order().get(key, default)


def save(*keys):
    for k in keys:
        if k in st.session_state:
            order()[k] = st.session_state[k]


def choice(label, options, key, pills=False, hide_label=False, format_func=str):
    fn = st.pills if pills else st.segmented_control
    return fn(label, options, key=key, selection_mode="single", width="stretch" if not pills else "content",
              label_visibility="collapsed" if hide_label else "visible", format_func=format_func)
