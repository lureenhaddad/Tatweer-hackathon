"""Thamra data layer.

Everything the app saves lives in small JSON files in the data/ folder.
This file has no Streamlit code, so it can be tested on its own.

Every adopter gets their OWN palm (Nakhla #id) with their name on its tag.
Text that people read is stored in English and Arabic (fields ending in _ar).
"""

import hashlib
import json
import os
import random
import secrets
import threading
from datetime import date, datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
UPLOADS = DATA / "uploads"

STATUSES = ["Adopted", "Packed", "Shipped", "Picked up", "Donated"]
STATUS_TEXT = {"Adopted": ("Waiting for harvest", "بانتظار الحصاد"), "Packed": ("Packed at the farm", "جاهز في المزرعة"),
               "Shipped": ("On its way", "في الطريق"), "Picked up": ("Collected", "تم الاستلام"),
               "Donated": ("Donated to families in Al Dhafra", "تم التبرع به لعائلات في الظفرة")}
# What happens to the dates at harvest. Delivery is in the UAE only.
HARVEST_CHOICES = ["pickup", "courier", "send", "donate"]
STORY_TYPES = {"What's new": "جديد المزرعة", "Discovery": "اكتشاف", "Tradition": "من تراثنا",
               "Recipe": "وصفة", "Behind the scenes": "من قلب المزرعة"}
COLOURS = {"Khalas": ("golden", "الذهبي"), "Barhi": ("yellow", "الأصفر"), "Khenaizi": ("deep red", "الأحمر الداكن"),
           "Lulu": ("amber", "الكهرماني")}


def now():
    return datetime.now().isoformat(timespec="seconds")


# ---------- reading and writing files ----------

_lock = threading.Lock()   # many people can use the app at once


def _load(name):
    path = DATA / name
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _save(name, value):
    """Write to a temporary file first, then swap it in, so a file is never half-written."""
    with _lock:
        tmp = DATA / f".{name}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA / name)


def hash_password(password):
    """Passwords are never saved as plain text."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def fill(text, values):
    for k, v in values.items():
        text = text.replace("{" + k + "}", str(v))
    return text


# ---------- users ----------

def users():
    return _load("users.json")["users"]


def find_user(contact):
    contact = (contact or "").strip().lower()
    return next((u for u in users() if u["contact"].lower() == contact), None)


def find_username(username):
    username = (username or "").strip().lower()
    return next((u for u in users() if u.get("username", "").lower() == username), None)


def find_token(token):
    """Keeps people logged in when they refresh the page (the token is in the link)."""
    return next((u for u in users() if token and u.get("token") == token), None)


def check_login(identifier, password):
    """Log in with a username, or an email."""
    user = find_username(identifier) or find_user(identifier)
    if user and user["password"] == hash_password(password):
        return user
    return None


def _edit_user(contact, change):
    data = _load("users.json")
    for u in data["users"]:
        if u["contact"] == contact.lower():
            change(u)
    _save("users.json", data)
    return find_user(contact)


def set_user_flag(contact, key, value):
    return _edit_user(contact, lambda u: u.__setitem__(key, value))


def update_user_name(contact, name):
    return set_user_flag(contact, "name", name.strip())


def create_user(name, username, contact, password, lang="en"):
    data = _load("users.json")
    user = {
        "name": name.strip(), "username": username.strip().lower(), "contact": contact.strip().lower(),
        "password": hash_password(password), "role": "customer", "joined": date.today().isoformat(),
        "token": secrets.token_urlsafe(12), "lang": lang, "tour_done": False,
    }
    data["users"].append(user)
    _save("users.json", data)
    notify(user["contact"], "welcome", "Welcome to Thamra", "أهلًا بك في ثمرة",
           "Adopt a palm on a Liwa family farm. The family's updates about it will arrive here in your Inbox.",
           "تبنَّ نخلة في مزرعة عائلية في ليوا، وستصلك تحديثات العائلة عنها هنا في صندوق الرسائل.")
    for a in palms_for_user(user["contact"]):   # a palm someone sent before they had an account
        if a["mode"] == "gift":
            notify(user["contact"], "gift", f"{a['buyer_name']} sent you a palm", f"{a['buyer_name']} أهداك نخلة",
                   f"Nakhla #{a['id']} is growing for you.", f"النخلة رقم {a['id']} تنمو من أجلك.", a["id"])
    return user


def change_password(contact, old, new):
    u = find_user(contact)
    if not u or u["password"] != hash_password(old):
        return False
    set_user_flag(contact, "password", hash_password(new))
    return True


def start_reset(contact):
    """Forgot password: make a 6-digit code that works for 15 minutes."""
    u = find_user(contact)
    if not u:
        return None
    code = f"{random.randint(0, 999999):06d}"
    set_user_flag(contact, "reset", {"code": code, "until": (datetime.now() + timedelta(minutes=15)).isoformat()})
    return code


def finish_reset(contact, code, new_password):
    u = find_user(contact)
    r = (u or {}).get("reset") or {}
    if not r or r.get("code") != code.strip() or datetime.fromisoformat(r["until"]) < datetime.now():
        return False
    _edit_user(contact, lambda x: (x.__setitem__("password", hash_password(new_password)), x.pop("reset", None)))
    return True


def liwa():
    return _load("liwa.json")["stories"]


# ---------- farms, date types, packages ----------

def farms():
    return _load("farms.json")["farms"]


def farm(farm_id):
    return next((f for f in farms() if f["id"] == farm_id), None)


def date_types():
    return _load("farms.json")["date_types"]


def farms_growing(date_type):
    return [f for f in farms() if date_type in f["dates"]]


def farmer_of(farm_id):
    return next((u for u in users() if u.get("farm_id") == farm_id), None)


def packages():
    return _load("packages.json")["packages"]


def package(package_id):
    return next((p for p in packages() if p["id"] == package_id), None)


def certificate_fee(kind):
    return _load("packages.json")["certificate"].get(kind, 0)


def order_total(package_id, certificate_kind):
    return package(package_id)["price"] + certificate_fee(certificate_kind)


def shop():
    """Buying more dates from the same farm, added to the harvest box."""
    return _load("packages.json").get("shop", {"price_per_kg": 40, "options": [2, 5, 10]})


# ---------- notifications (the Inbox) ----------
NOTIFY_SETTING = {"update": "updates", "story": "stories", "status": "harvest", "gift": "gifts", "gift_sent": "gifts"}


def notifications_for(contact):
    contact = contact.lower()
    found = [n for n in _load("notifications.json").get("notifications", []) if n["to"] == contact]
    return sorted(found, key=lambda n: n["id"], reverse=True)


def unread_count(contact):
    return sum(1 for n in notifications_for(contact) if not n["read"])


def notify(to, kind, title, title_ar, text, text_ar, adoption_id=None):
    u = find_user(to)
    if u and u.get("prefs", {}).get(NOTIFY_SETTING.get(kind, ""), True) is False:
        return   # the person switched this kind of message off
    data = _load("notifications.json") or {"notifications": []}
    new_id = max([n["id"] for n in data["notifications"]] + [0]) + 1
    data["notifications"].append({"id": new_id, "to": to.lower(), "kind": kind, "title": title, "title_ar": title_ar,
                                  "text": text, "text_ar": text_ar, "adoption_id": adoption_id,
                                  "date": date.today().isoformat(), "read": False})
    _save("notifications.json", data)


def mark_read(contact, adoption_id=None):
    data = _load("notifications.json") or {"notifications": []}
    for n in data["notifications"]:
        if n["to"] == contact.lower() and (adoption_id is None or n["adoption_id"] == adoption_id):
            n["read"] = True
    _save("notifications.json", data)


# ---------- adoptions (one palm per person) ----------

def adoptions():
    return _load("adoptions.json")["adoptions"]


def adoption(nakhla_id):
    try:
        return next((a for a in adoptions() if a["id"] == int(nakhla_id)), None)
    except (TypeError, ValueError):
        return None


def adoption_by_code(code):
    return next((a for a in adoptions() if code and a["code"] == code), None)


def adoptions_for_farm(farm_id):
    return [a for a in adoptions() if a["farm_id"] == farm_id]


def spots_left(farm_id):
    return max(0, farm(farm_id)["cap"] - len(adoptions_for_farm(farm_id)))


def next_palm_number():
    return max([a["id"] for a in adoptions()] + [0]) + 1


def order_number(a):
    return f"TH-{date.fromisoformat(a['created']).strftime('%y%m')}-{a['id']:04d}"


def palms_for_user(contact):
    contact = contact.lower()
    return [a for a in adoptions() if a["owner_contact"] == contact]


def gifts_sent_by(contact):
    contact = contact.lower()
    return [a for a in adoptions() if a["buyer_contact"] == contact and a["mode"] == "gift"]


def orders_by(contact):
    contact = contact.lower()
    return sorted([a for a in adoptions() if a["buyer_contact"] == contact], key=lambda a: a["id"], reverse=True)


def create_adoption(order):
    data = _load("adoptions.json")
    new_id = max([a["id"] for a in data["adoptions"]] + [0]) + 1
    gift = order["mode"] == "gift"
    record = {
        "id": new_id, "code": secrets.token_urlsafe(6), "created": date.today().isoformat(), "created_at": now(),
        "buyer_name": order["buyer_name"], "buyer_contact": order["buyer_contact"].lower(),
        "owner_name": order["owner_name"].strip(),
        "owner_contact": (order["owner_contact"] if gift else order["buyer_contact"]).strip().lower(),
        "mode": order["mode"], "occasion": order.get("occasion", "") if gift else "",
        "message": order.get("message", "") if gift else "", "send_when": order.get("send_when", "Now") if gift else "",
        "farm_id": order["farm_id"], "date_type": order["date_type"], "package_id": order["package_id"],
        "certificate": order.get("certificate", "digital"), "cert_lang": order.get("cert_lang", "en"),
        "address": order.get("address", ""), "status": "Adopted", "baby_planted": None, "journey": [],
    }
    data["adoptions"].append(record)
    _save("adoptions.json", data)
    f = farm(order["farm_id"])
    if gift:
        notify(record["buyer_contact"], "gift_sent", f"Your gift to {record['owner_name']} is on its way",
               f"هديتك إلى {record['owner_name']} في الطريق",
               f"Nakhla #{new_id} at {f['name']}. You'll see when they open it in My palms.",
               f"النخلة رقم {new_id} في {f['name_ar']}. سترى متى يفتحها في «نخيلي».", new_id)
        if find_user(record["owner_contact"]):
            notify(record["owner_contact"], "gift", f"{record['buyer_name']} sent you a palm",
                   f"{record['buyer_name']} أهداك نخلة", f"Nakhla #{new_id} is growing for you at {f['name']}.",
                   f"النخلة رقم {new_id} تنمو من أجلك في {f['name_ar']}.", new_id)
    else:
        notify(record["owner_contact"], "adopted", f"Nakhla #{new_id} is yours", f"النخلة رقم {new_id} أصبحت لك",
               f"Your {record['date_type']} palm at {f['name']} has your name on it. The family's updates will arrive here.",
               f"نخلتك في {f['name_ar']} تحمل اسمك الآن. ستصلك تحديثات العائلة هنا.", new_id)
    return record


def set_status(nakhla_id, status):
    data = _load("adoptions.json")
    for a in data["adoptions"]:
        if a["id"] == int(nakhla_id) and a["status"] != status:
            a["status"] = status
            en, ar = STATUS_TEXT[status]
            notify(a["owner_contact"], "status", f"Harvest box: {en}", f"صندوق الحصاد: {ar}",
                   f"Your box from Nakhla #{a['id']} is now: {en.lower()}.",
                   f"صندوقك من النخلة رقم {a['id']}: {ar}.", a["id"])
    _save("adoptions.json", data)


def harvest_way(a):
    """pickup / courier / send / donate: the adopter's choice, or what the package says."""
    return a.get("harvest_choice") or package(a["package_id"])["delivery"]


def total_kg(a):
    return package(a["package_id"])["kg"] + sum(x["kg"] for x in a.get("extras", []))


def set_harvest_choice(nakhla_id, choice, send_name="", send_address=""):
    """Before the box is packed, the adopter can change what happens to their dates."""
    data = _load("adoptions.json")
    for a in data["adoptions"]:
        if a["id"] == int(nakhla_id) and a["status"] == "Adopted" and choice in HARVEST_CHOICES:
            a["harvest_choice"] = choice
            a["send_to"] = {"name": send_name.strip(), "address": send_address.strip()} if choice == "send" else None
            if choice == "courier" and send_address.strip():
                a["address"] = send_address.strip()
            en = {"pickup": "You'll pick up your dates at the farm.", "courier": "Your dates will be delivered to you.",
                  "send": f"Your dates will be sent to {send_name.strip()}.", "donate": "Your dates will be donated to families in Al Dhafra."}[choice]
            ar = {"pickup": "ستستلم رطبك من المزرعة.", "courier": "سيُوصَل رطبك إليك.",
                  "send": f"سيُرسل رطبك إلى {send_name.strip()}.", "donate": "سيُتبرَّع برطبك لعائلات في الظفرة."}[choice]
            notify(a["owner_contact"], "status", "Harvest plan saved", "تم حفظ خطة الحصاد", en, ar, a["id"])
    _save("adoptions.json", data)


def add_extra(nakhla_id, kg):
    """Buy more dates from the same farm; they go in the same harvest box."""
    price = shop()["price_per_kg"] * kg
    data = _load("adoptions.json")
    for a in data["adoptions"]:
        if a["id"] == int(nakhla_id):
            a.setdefault("extras", []).append({"kg": kg, "price": price, "date": date.today().isoformat()})
            notify(a["owner_contact"], "status", f"{kg} kg added to your harvest box", f"أُضيف {kg} كغ إلى صندوق حصادك",
                   f"They will come from {farm(a['farm_id'])['name']} with your palm's dates.",
                   f"ستأتي من {farm(a['farm_id'])['name_ar']} مع رطب نخلتك.", a["id"])
    _save("adoptions.json", data)
    return price


# ---------- the season's updates ----------
# Each palm gets about 28 weekly updates (care, farm life and big moments), written for that palm
# and matching its package. In the prototype, "Check for new updates" delivers the next one.

def _palm_values(a, lang):
    f = farm(a["farm_id"])
    p = package(a["package_id"])
    t = date_types()[a["date_type"]]
    fu = farmer_of(f["id"]) or {"name": f["family"], "name_ar": f["family_ar"]}
    ar = lang == "ar"
    farmer = (fu.get("name_ar") if ar else fu["name"]).split()[0]
    colour = COLOURS.get(a["date_type"], ("golden", "الذهبي"))[1 if ar else 0]
    kg = total_kg(a)
    way = harvest_way(a)
    send = a.get("send_to") or {}
    if ar:
        box = f"{kg} كغ من رطب {t['ar']}" + (" في صندوق هدية" if p["gift_box"] else "")
        if a.get("certificate") == "printed":
            box += " مع شهادتك المطبوعة"
    else:
        box = f"{kg} kg of {a['date_type']} dates" + (", in a gift box" if p["gift_box"] else "")
        if a.get("certificate") == "printed":
            box += ", with your printed certificate"
    return {"owner": a["owner_name"].split()[0], "farmer": farmer, "n": a["id"],
            "type": t["ar"] if ar else a["date_type"], "colour": colour, "farm": f["name_ar"] if ar else f["name"],
            "box": box,
            "address": (f"{send.get('name')}, {send.get('address')}" if way == "send" and send
                        else a.get("address") or ("عنوانك" if ar else "your address")),
            "harvest": t["harvest_ar"] if ar else t["harvest"]}


def season_steps(a):
    """The updates this palm will get this season, in order, in both languages."""
    p = package(a["package_id"])
    out = []
    for s in _load("season.json")["updates"]:
        only = s.get("only")
        if only == "legacy" and not p["legacy"]:
            continue
        way = harvest_way(a)
        if only == "courier" and way not in ("courier", "send"):
            continue
        if only in ("pickup", "donate") and way != only:
            continue
        en, ar = _palm_values(a, "en"), _palm_values(a, "ar")
        item = dict(s, title=fill(s["title"], en), title_ar=fill(s["title_ar"], ar), text=fill(s["text"], en),
                    text_ar=fill(s["text_ar"], ar), month=fill(s["month"], en), month_ar=fill(s["month_ar"], ar))
        if s["key"] == "delivery" and way == "send" and a.get("send_to"):
            who = a["send_to"]["name"].split()[0] if a["send_to"]["name"] else ""
            item["title"], item["title_ar"] = f"On its way to {who}", f"في الطريق إلى {who}"
        out.append(item)
    return out


def quick_updates():
    return _load("season.json")["quick"]


def feed(a):
    """Every update this palm has received, oldest first: the season story plus the farmer's own posts."""
    steps = {s["key"]: s for s in season_steps(a)}
    fu = farmer_of(a["farm_id"]) or {}
    got = []
    for i, r in enumerate(a.get("journey", [])):
        if r["key"] in steps:
            got.append(dict(steps[r["key"]], at=r["at"], week=i + 1, source="season",
                            by=fu.get("name", ""), by_ar=fu.get("name_ar", fu.get("name", ""))))
    since = a.get("created_at") or a["created"]
    for u in updates():
        if u["farm_id"] != a["farm_id"] or u.get("posted_at", u["date"]) < since:
            continue
        tgt = u.get("target", "all")
        if tgt == "all" or tgt == f"type:{a['date_type']}" or tgt == f"palm:{a['id']}":
            got.append(dict(u, at=u.get("posted_at", u["date"]), source="farmer", key=f"post{u['id']}",
                            month=u["date"], month_ar=u["date"]))
    got.sort(key=lambda g: g["at"])
    return got


def reveal_next(nakhla_id):
    """Prototype: deliver the next update of the season to this palm (and to the Inbox)."""
    data = _load("adoptions.json")
    a = next(x for x in data["adoptions"] if x["id"] == int(nakhla_id))
    done = {r["key"] for r in a.get("journey", [])}
    nxt = next((s for s in season_steps(a) if s["key"] not in done), None)
    if not nxt:
        return None
    a.setdefault("journey", []).append({"key": nxt["key"], "at": now()})
    if nxt["key"] == "baby":
        a["baby_planted"] = date.today().isoformat()
    if nxt.get("status"):
        a["status"] = nxt["status"]
    _save("adoptions.json", data)
    notify(a["owner_contact"], "update", f"Nakhla #{a['id']} · {nxt['title']}", f"النخلة رقم {a['id']} · {nxt['title_ar']}",
           nxt["text"], nxt["text_ar"], a["id"])
    return nxt


def palm_check(a):
    """A quick health card: last watered, week of the season, what's next, days to harvest."""
    items = feed(a)
    steps = season_steps(a)
    done = {r["key"] for r in a.get("journey", [])}
    last_water = next((g for g in reversed(items) if g.get("water")), None)
    nxt = next((s for s in steps if s["key"] not in done and s["kind"] == "milestone"), None)
    return {"week": len(a.get("journey", [])), "total_weeks": len(steps), "last_water": last_water,
            "next": nxt, "updates": len(items), "last": items[-1] if items else None}


# ---------- farmer posts ----------

def updates():
    return _load("updates.json").get("updates", [])


def add_update(farm_id, target, title, title_ar, text, text_ar, art="plain", image_bytes=None, image_name=None,
               by="", by_ar="", water=False):
    """A farmer posts an update to one palm ('palm:12'), one date type ('type:Khalas') or the whole farm ('all').
    Each matching adopter gets it in their Inbox and on their palm's page. Returns how many palms it reached."""
    data = _load("updates.json") or {"updates": []}
    new_id = max([u["id"] for u in data["updates"]] + [0]) + 1
    image = None
    if image_bytes:
        suffix = Path(image_name or "photo.jpg").suffix.lower() or ".jpg"
        image = f"update_{new_id}{suffix}"
        UPLOADS.mkdir(parents=True, exist_ok=True)
        (UPLOADS / image).write_bytes(image_bytes)
    data["updates"].append({"id": new_id, "farm_id": farm_id, "target": target, "title": title, "title_ar": title_ar,
                            "text": text.strip(), "text_ar": (text_ar or text).strip(), "art": art, "image": image,
                            "by": by, "by_ar": by_ar or by, "water": water, "date": date.today().isoformat(),
                            "posted_at": now()})
    _save("updates.json", data)
    reached = [a for a in adoptions_for_farm(farm_id)
               if target == "all" or target == f"type:{a['date_type']}" or target == f"palm:{a['id']}"]
    for a in reached:
        notify(a["owner_contact"], "update", f"Nakhla #{a['id']} · {title}", f"النخلة رقم {a['id']} · {title_ar}",
               text.strip(), (text_ar or text).strip(), a["id"])
    return len(reached)


def last_update_days(a):
    items = feed(a)
    if not items:
        return None
    last = datetime.fromisoformat(items[-1]["at"][:19] if "T" in items[-1]["at"] else items[-1]["at"] + "T00:00:00")
    return (datetime.now() - last).days


# ---------- messages from adopters to the farm ----------

def messages_for_farm(farm_id):
    found = [m for m in _load("messages.json").get("messages", []) if m["farm_id"] == farm_id]
    return sorted(found, key=lambda m: m["id"], reverse=True)


def messages_for_palm(nakhla_id):
    return [m for m in _load("messages.json").get("messages", []) if m["adoption_id"] == int(nakhla_id)]


def add_message(a, from_name, text):
    data = _load("messages.json") or {"messages": []}
    new_id = max([m["id"] for m in data["messages"]] + [0]) + 1
    data["messages"].append({"id": new_id, "farm_id": a["farm_id"], "adoption_id": a["id"], "from_name": from_name,
                             "text": text.strip(), "date": date.today().isoformat(), "read": False})
    _save("messages.json", data)


def mark_messages_read(nakhla_id):
    data = _load("messages.json") or {"messages": []}
    for m in data["messages"]:
        if m["adoption_id"] == int(nakhla_id):
            m["read"] = True
    _save("messages.json", data)


# ---------- the farm journal ----------

def stories(farm_id=None):
    found = [s for s in _load("stories.json").get("stories", []) if farm_id in (None, s["farm_id"])]
    return sorted(found, key=lambda s: (s["date"], s["id"]), reverse=True)


def add_story(farm_id, title, kind, text, image_bytes=None, image_name=None, by="", by_ar=""):
    data = _load("stories.json") or {"stories": []}
    new_id = max([s["id"] for s in data["stories"]] + [0]) + 1
    image = None
    if image_bytes:
        suffix = Path(image_name or "photo.jpg").suffix.lower() or ".jpg"
        image = f"story_{new_id}{suffix}"
        UPLOADS.mkdir(parents=True, exist_ok=True)
        (UPLOADS / image).write_bytes(image_bytes)
    data["stories"].append({"id": new_id, "farm_id": farm_id, "title": title.strip(), "title_ar": title.strip(),
                            "kind": kind, "text": text.strip(), "text_ar": text.strip(), "image": image,
                            "art": {"Recipe": "gahwa", "Tradition": "weaving", "Discovery": "drip"}.get(kind, "sunset"),
                            "date": date.today().isoformat(), "by": by, "by_ar": by_ar or by, "likes": []})
    _save("stories.json", data)
    f = farm(farm_id)
    for contact in {a["owner_contact"] for a in adoptions_for_farm(farm_id)}:
        notify(contact, "story", f"New story from {f['name']}", f"قصة جديدة من {f['name_ar']}", title, title)
    return new_id


def toggle_like(story_id, contact):
    data = _load("stories.json")
    for s in data["stories"]:
        if s["id"] == story_id:
            s["likes"].remove(contact) if contact in s["likes"] else s["likes"].append(contact)
    _save("stories.json", data)


# ---------- tester feedback (for the team) ----------

def feedback():
    return sorted(_load("feedback.json").get("feedback", []), key=lambda f: f["id"], reverse=True)


def add_feedback(user, stars, liked, confusing):
    data = _load("feedback.json") or {"feedback": []}
    new_id = max([f["id"] for f in data["feedback"]] + [0]) + 1
    data["feedback"].append({"id": new_id, "name": user["name"], "username": user.get("username", ""),
                             "stars": stars, "liked": liked.strip(), "confusing": confusing.strip(),
                             "date": date.today().isoformat()})
    _save("feedback.json", data)


def season_value(farm_id):
    return sum(order_total(a["package_id"], a["certificate"]) for a in adoptions_for_farm(farm_id))
