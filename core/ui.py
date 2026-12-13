"""Shared pieces every screen uses: styling, tab bar, top bar, small HTML helpers."""

import base64
import html as _html
import os
from datetime import date
from pathlib import Path

import streamlit as st

from core import art, data

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "assets" / "images"


def app_url():
    """The address people use to open the app (works on a laptop and when it is online)."""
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


def whatsapp_gift(a, label="Send on WhatsApp"):
    """A button that opens WhatsApp with the gift link and message ready to send."""
    from urllib.parse import quote
    first = a["owner_name"].split()[0]
    msg = (f"{first}, I adopted a date palm for you in Liwa 🌴 {a.get('message') or ''}\n"
           f"Open your gift: {gift_link(a)}")
    st.link_button(label, f"https://wa.me/?text={quote(msg)}", icon=":material/share:", width="stretch")

# Every screen file, in one place, so screens can send people to each other.
PAGE = {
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
    "profile": "views/profile.py",
    "inbox": "views/inbox.py",
    "journal": "views/journal.py",
    "team": "views/team.py",
    "account": "views/account.py",
    "farmer": "views/farmer.py",
}

# Screens that show the bottom tab bar (the others are steps with a back button)
TABS = [
    ("home", "Home", ":material/home:"),
    ("explore", "Explore", ":material/explore:"),
    ("my_palms", "My palms", ":material/park:"),
    ("inbox", "Inbox", ":material/notifications:"),
    ("profile", "Profile", ":material/person:"),
]
FLOW = ["Choose a farm", "Pick your dates", "Choose a package", "Your details", "Done"]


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


def go(name):
    st.switch_page(PAGE[name])


def money(x):
    return f"AED {x:,.0f}"


def nice_date(iso):
    if not iso:
        return ""
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def user():
    return st.session_state.get("user")


def sign_in(u):
    """Log someone in, and put their token in the link so a refresh keeps them logged in."""
    st.session_state.user = u
    st.session_state.welcome = "intro"
    st.query_params["s"] = u["token"]
    st.rerun()


def sign_out():
    for k in list(st.session_state):
        if k not in ("welcome", "intro_i"):
            del st.session_state[k]
    st.query_params.clear()
    st.rerun()


def first_name(u=None):
    u = u or user()
    return u["name"].split()[0] if u else ""


def order():
    """The 'backpack': choices carried from screen to screen during an adoption."""
    if "order" not in st.session_state:
        st.session_state.order = {}
    return st.session_state.order


def button(label, key=None, primary=False, icon=None, disabled=False):
    """A full-width button."""
    return st.button(label, key=key, type="primary" if primary else "secondary", icon=icon,
                     disabled=disabled, width="stretch")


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


def update_picture(u):
    if u.get("image"):
        p = data.UPLOADS / u["image"]
        if p.exists():
            return _file_uri(p)
    return art.data_uri(art.update_svg(u.get("art", "plain")))


def journey_picture(step, a):
    """Picture for one of the season's updates (a real photo if added, otherwise the drawing)."""
    if step["kind"] == "post":
        return update_picture(step["update"])
    colour = data.date_types()[a["date_type"]]["color"]
    return picture(f"update_{step['key']}.jpg",
                   art.journey_svg(step["key"], a["owner_name"].split()[0], f"Nakhla #{a['id']}", colour))


def story_picture(s):
    """Picture for a farm story: the farmer's photo, or a drawing."""
    if s.get("image") and (data.UPLOADS / s["image"]).exists():
        return _file_uri(data.UPLOADS / s["image"])
    k = s.get("art", "sunset")
    if k in art.SCENES:
        return art.data_uri(art.farm_scene_svg(k))
    if k in ("weaving",):
        return art.data_uri(art.update_svg(k))
    return art.data_uri(art.journey_svg(k))


def story_card(s, key, show_farm=True):
    """One story from the farm journal, with a 'like' button."""
    f = data.farm(s["farm_id"])
    me = user()["contact"] if user() else ""
    liked = me in s["likes"]
    with st.container(key=f"card_story_{key}_{s['id']}"):
        farm_line = f'{esc(f["name"])} · ' if show_farm else ""
        html(f"""
        <div class="th-latest">
          <img src="{story_picture(s)}" alt="">
          <div class="meta"><span class="th-chip gold">{esc(s["kind"])}</span><span class="th-muted">{nice_date(s["date"])}</span></div>
          <h3>{esc(s["title"])}</h3>
          <p>{esc(s["text"])}</p>
          <div class="th-from"><i>{esc(s["by"][0])}</i>{farm_line}{esc(s["by"])}</div>
        </div>""")
        n = len(s["likes"])
        if liked:
            label = "You like this" if n == 1 else f"You and {n - 1} other{'s' if n > 2 else ''} like this"
        else:
            label = f"{n} {'person likes' if n == 1 else 'people like'} this" if n else "Like this story"
        if st.button(label,
                     key=f"like_{key}_{s['id']}", type="tertiary",
                     icon=":material/favorite:" if liked else ":material/favorite_border:"):
            data.toggle_like(s["id"], me)
            st.rerun()


def palm_picture():
    return picture("palm.png", art.palm_svg())


def palm_with_confetti(width=260, seed=7):
    """The palm illustration, centred (the confetti was taken out to keep the look calm)."""
    return f'<img src="{palm_picture()}" alt="" style="width:{int(width * .6)}px;display:block;margin:0 auto">'


# ---------- icons (simple line icons) ----------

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
}


def icon(name):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{_ICONS[name]}</svg>')


def bullet_list(items):
    """items = [(icon_name, text), ...]"""
    rows = "".join(f"<li>{icon(i)}<span>{t}</span></li>" for i, t in items)
    return f'<ul class="th-list">{rows}</ul>'


# ---------- app frame ----------

def tab_bar(active):
    """The bar at the bottom of the main screens, like in a phone app."""
    unread = data.unread_count(user()["contact"]) if user() else 0
    if unread:  # red number on the Inbox tab
        st.markdown(f"""<style>.st-key-tab_inbox button {{ position: relative; }}
        .st-key-tab_inbox button::after {{ content: "{unread}"; position: absolute; top: 2px; left: 54%;
        background: #D9534F; color: #fff; font-size: .62rem; font-weight: 700; min-width: 17px; height: 17px;
        border-radius: 9px; display: flex; align-items: center; justify-content: center; padding: 0 4px; }}</style>""",
                    unsafe_allow_html=True)
    with st.container(key="tabbar"):
        cols = st.columns(len(TABS))
        for col, (name, label, ic) in zip(cols, TABS):
            with col, st.container(key=f"{'on' if name == active else 'off'}_{name}"):
                if st.button(label, icon=ic, key=f"tab_{name}", width="stretch") and name != active:
                    go(name)


def top_bar(title, back=None, step=None):
    """Top of an inner screen: round back button, title, and 'Step 2 of 5' for the adoption steps."""
    with st.container(key="topbar"):
        c1, c2, c3 = st.columns([1, 4, 1], vertical_alignment="center")
        if back and c1.button("", icon=":material/arrow_back:", key="back"):
            go(back)
        dots = ""
        if step:
            dots = ('<div class="th-dots">' + "".join(
                f'<i class="{"on" if i <= step else ""}"></i>' for i in range(1, len(FLOW) + 1)) + "</div>"
                f'<div class="th-step-label">Step {step} of {len(FLOW)}</div>')
        with c2:
            html(f'<div class="th-title-bar"><b>{esc(title)}</b>{dots}</div>')


def screen_title(title, lead="", kicker=""):
    """Title of a main screen with a one-line explanation of what the screen is for."""
    k = f'<div class="th-kicker">{esc(kicker)}</div>' if kicker else ""
    html(f'{k}<p class="th-t">{esc(title)}</p>' + (f'<div class="th-lead">{lead}</div>' if lead else ""))


def explain(text, emoji=""):
    """A green box that explains how something works."""
    lead = f"<span>{emoji}</span>" if emoji else ""
    html(f'<div class="th-explain">{lead}<span>{text}</span></div>')


def section(title, note=""):
    html(f'<div class="th-sec"><b>{esc(title)}</b><span>{esc(note)}</span></div>')


def sticky():
    """A container fixed to the bottom of the screen, for the main button of a step."""
    return st.container(key="cta")


def need(*keys):
    """Stop the screen politely if someone lands here without the earlier choices."""
    o = order()
    if all(o.get(k) for k in keys):
        return o
    top_bar("Adopt a palm", back="explore")
    st.info("Let's start by choosing a farm.")
    if button("Explore farms", primary=True):
        go("explore")
    st.stop()


def spots_bar(farm):
    left = data.spots_left(farm["id"])
    taken = farm["cap"] - left
    pct = int(taken / farm["cap"] * 100)
    label = "Fully adopted" if left == 0 else f"{left} of {farm['cap']} spots left"
    return (f'<div class="th-progress"><div class="bar"><i style="width:{pct}%"></i></div>'
            f'<small>{label}</small></div>')


def palm_row(a, extra=""):
    """The 'Nakhla #12 · Khalas' row from the Canva design."""
    f = data.farm(a["farm_id"])
    dt = data.date_types()[a["date_type"]]
    thumb = svg_img(art.palm_svg(face=True, sun=False, sparkles=False))
    return (f'<div class="th-row"><div class="th-thumb">{thumb}</div><div style="flex:1;min-width:0">'
            f'<p class="th-h">Nakhla #{a["id"]} · {esc(a["date_type"])}</p>'
            f'<div class="th-muted">{esc(f["name"])} · Harvest in {dt["harvest"]}</div>{extra}'
            f'</div></div>')


def timeline(stage):
    i_now = data.TIMELINE.index(stage)
    parts = []
    for i, name in enumerate(data.TIMELINE):
        cls = "done" if i < i_now else ("now" if i == i_now else "")
        mark = "✓" if i < i_now else ""
        parts.append(f'<div class="stage {cls}"><div class="dot">{mark}</div>{name}</div>')
    return f'<div class="th-timeline">{"".join(parts)}</div>'


def update_item(u, sister_name=None):
    if u["big_sister_id"] == "all":
        who = "Whole farm"
    else:
        b = data.big_sister(u["farm_id"], u["big_sister_id"])
        who = sister_name or (b["name"] if b else "")
    return (f'<div class="th-update"><img src="{update_picture(u)}" alt=""><div>'
            f'<span class="th-chip">{esc(u["stage"])}</span>'
            f'<div style="margin-top:.35rem">{esc(u["note"])}</div>'
            f'<div class="meta">{nice_date(u["date"])} · {esc(u.get("by", ""))} · {esc(who)}</div></div></div>')


# ---------- inputs that remember their value across screens ----------

def keep(key, default=""):
    """Call before a widget with key=key, so its value comes back when you return to the screen."""
    if key not in st.session_state:
        st.session_state[key] = order().get(key, default)


def save(*keys):
    for k in keys:
        if k in st.session_state:
            order()[k] = st.session_state[k]


def choice(label, options, key, pills=False, hide_label=False):
    """Round option buttons. Returns the chosen option."""
    fn = st.pills if pills else st.segmented_control
    return fn(label, options, key=key, selection_mode="single", width="stretch" if not pills else "content",
              label_visibility="collapsed" if hide_label else "visible")
