"""Thamra data layer.

Everything the app saves lives in small JSON files in the data/ folder.
This file has no Streamlit code, so it can be tested on its own.
"""

import hashlib
import json
import os
import secrets
import threading
from datetime import date, datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
UPLOADS = DATA / "uploads"

# ---------- the season of a date palm ----------
# Each stage: when it happens, what the farmer does, and what the adopter should look out for.
TIMELINE = ["Adopted", "Pollination", "Dates growing", "Harvest", "Delivered"]
STAGE_INFO = {
    "Adopted": {
        "when": "Right away",
        "icon": "🏷️",
        "what": "The family ties a name tag on your palm and adds you to their list of adopters.",
        "look": "A welcome photo from the farm in your Inbox.",
    },
    "Pollination": {
        "when": "Feb – Mar",
        "icon": "🌼",
        "what": "The farmer climbs the palm and pollinates the flowers by hand, one strand at a time.",
        "look": "Photos of the flowers and the farmer at work.",
    },
    "Dates growing": {
        "when": "Apr – Jun",
        "icon": "🟢",
        "what": "Small green dates appear, then grow and turn yellow or red as the summer heat arrives.",
        "look": "Photos of the date bunches changing colour.",
    },
    "Harvest": {
        "when": "Jul – Aug",
        "icon": "🧺",
        "what": "The dates ripen into soft rutab. The family picks them and packs your box by hand.",
        "look": "A message when your box is packed.",
    },
    "Delivered": {
        "when": "Aug",
        "icon": "📦",
        "what": "Your box of dates is delivered, or waiting for you to collect at the farm.",
        "look": "Enjoy your dates!",
    },
}
# What a farmer can post. Some move the timeline forward, some are just news.
UPDATE_STAGES = ["Winter care", "Pollination", "Dates growing", "Harvest", "Baby palm planted", "Farm news"]
UPDATE_STAGES_AR = {
    "Winter care": "العناية الشتوية",
    "Pollination": "التلقيح",
    "Dates growing": "نمو التمر",
    "Harvest": "الحصاد",
    "Baby palm planted": "زراعة الفسيلة",
    "Farm news": "أخبار المزرعة",
}
STAGE_ART = {"Winter care": "care", "Pollination": "pollination", "Dates growing": "harvest",
             "Harvest": "harvest", "Baby palm planted": "baby", "Farm news": "plain"}

# The harvest box, step by step
STATUSES = ["Adopted", "Packed", "Shipped", "Picked up"]
STATUS_TEXT = {
    "Adopted": "Waiting for harvest",
    "Packed": "Packed at the farm",
    "Shipped": "On its way to you",
    "Picked up": "Collected from the farm",
}


# ---------- reading and writing files ----------

def _load(name):
    path = DATA / name
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


_lock = threading.Lock()   # many testers can use the app at once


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


# ---------- users ----------

def users():
    return _load("users.json")["users"]


def find_user(contact):
    """Find by email or phone."""
    contact = contact.strip().lower()
    return next((u for u in users() if u["contact"].lower() == contact), None)


def find_username(username):
    username = username.strip().lower()
    return next((u for u in users() if u.get("username", "").lower() == username), None)


def check_login(identifier, password):
    """Log in with a username, or an email / phone."""
    user = find_username(identifier) or find_user(identifier)
    if user and user["password"] == hash_password(password):
        return user
    return None


def find_token(token):
    """Keeps people logged in when they refresh the page (the token is in the link)."""
    return next((u for u in users() if token and u.get("token") == token), None)


def set_user_flag(contact, key, value):
    data = _load("users.json")
    for u in data["users"]:
        if u["contact"] == contact.lower():
            u[key] = value
    _save("users.json", data)
    return find_user(contact)


def create_user(name, username, contact, password):
    data = _load("users.json")
    user = {
        "name": name.strip(),
        "username": username.strip().lower(),
        "contact": contact.strip().lower(),
        "password": hash_password(password),
        "role": "customer",
        "joined": date.today().isoformat(),
        "token": secrets.token_urlsafe(12),
    }
    data["users"].append(user)
    _save("users.json", data)
    notify(user["contact"], "welcome", "Welcome to Thamra",
           "Adopt a palm on a Liwa family farm and the family's updates will arrive here in your Inbox.")
    # someone may have sent this person a palm before they had an account
    for a in palms_for_user(user["contact"]):
        if a["mode"] == "gift":
            notify(user["contact"], "gift", f"{a['buyer_name']} sent you a palm",
                   f"Nakhla #{a['id']} is growing for you. Open it to meet its big sister.", a["id"])
    return user


def change_password(contact, old, new):
    data = _load("users.json")
    for u in data["users"]:
        if u["contact"] == contact.lower():
            if u["password"] != hash_password(old):
                return False
            u["password"] = hash_password(new)
    _save("users.json", data)
    return True


def order_number(a):
    return f"TH-{date.fromisoformat(a['created']).strftime('%y%m')}-{a['id']:04d}"


def orders_by(contact):
    """Everything this person paid for (their own palms and the gifts they sent)."""
    contact = contact.lower()
    return sorted([a for a in adoptions() if a["buyer_contact"] == contact], key=lambda a: a["id"], reverse=True)


def update_user_name(contact, name):
    data = _load("users.json")
    for u in data["users"]:
        if u["contact"] == contact.lower():
            u["name"] = name.strip()
    _save("users.json", data)
    return find_user(contact)


def liwa():
    """The 'Discover Liwa' stories on the Home screen."""
    return _load("liwa.json")["stories"]


# ---------- farms, date types, packages ----------

def farms():
    return _load("farms.json")["farms"]


def farm(farm_id):
    return next((f for f in farms() if f["id"] == farm_id), None)


def date_types():
    return _load("farms.json")["date_types"]


def big_sister(farm_id, sister_id):
    f = farm(farm_id)
    if not f:
        return None
    return next((b for b in f["big_sisters"] if b["id"] == sister_id), None)


def packages():
    return _load("packages.json")["packages"]


def package(package_id):
    return next((p for p in packages() if p["id"] == package_id), None)


def certificate_fee(kind):
    return _load("packages.json")["certificate"].get(kind, 0)


# ---------- notifications (the Inbox) ----------

def notifications_for(contact):
    """Newest first."""
    contact = contact.lower()
    found = [n for n in _load("notifications.json").get("notifications", []) if n["to"] == contact]
    return sorted(found, key=lambda n: n["id"], reverse=True)


def unread_count(contact):
    return sum(1 for n in notifications_for(contact) if not n["read"])


# Which notification setting each kind of message belongs to (see Profile → Notifications)
NOTIFY_SETTING = {"update": "updates", "story": "stories", "status": "harvest", "gift": "gifts", "gift_sent": "gifts"}


def notify(to, kind, title, text, adoption_id=None, update_id=None):
    u = find_user(to)
    if u and u.get("prefs", {}).get(NOTIFY_SETTING.get(kind, ""), True) is False:
        return  # the person switched this kind of message off
    data = _load("notifications.json") or {"notifications": []}
    new_id = max([n["id"] for n in data["notifications"]] + [0]) + 1
    data["notifications"].append({
        "id": new_id, "to": to.lower(), "kind": kind, "title": title, "text": text,
        "adoption_id": adoption_id, "update_id": update_id,
        "date": date.today().isoformat(), "read": False,
    })
    _save("notifications.json", data)


def mark_read(contact, adoption_id=None):
    """Mark a person's notifications as read (all of them, or only those about one palm)."""
    data = _load("notifications.json") or {"notifications": []}
    changed = False
    for n in data["notifications"]:
        if n["to"] == contact.lower() and not n["read"] and (adoption_id is None or n["adoption_id"] == adoption_id):
            n["read"] = True
            changed = True
    if changed:
        _save("notifications.json", data)


# ---------- adoptions ----------

def adoptions():
    return _load("adoptions.json")["adoptions"]


def adoption(nakhla_id):
    return next((a for a in adoptions() if a["id"] == int(nakhla_id)), None)


def adoption_by_code(code):
    return next((a for a in adoptions() if a["code"] == code), None)


def adoptions_for_farm(farm_id):
    return [a for a in adoptions() if a["farm_id"] == farm_id]


def spots_left(farm_id):
    f = farm(farm_id)
    return max(0, f["cap"] - len(adoptions_for_farm(farm_id)))


def assign_big_sister(farm_id, date_type):
    """Pick the big sister of this date type with the most room left."""
    f = farm(farm_id)
    taken = {}
    for a in adoptions_for_farm(farm_id):
        taken[a["big_sister_id"]] = taken.get(a["big_sister_id"], 0) + 1
    options = [b for b in f["big_sisters"] if b["type"] == date_type]
    options.sort(key=lambda b: b["capacity"] - taken.get(b["id"], 0), reverse=True)
    return options[0] if options else f["big_sisters"][0]


def create_adoption(order):
    """Turn the choices from the backpack into a saved adoption.

    order needs: buyer_name, buyer_contact, mode ('self' or 'gift'), farm_id, date_type, package_id,
    owner_name, and for gifts: owner_contact, occasion, message, send_when.
    """
    data = _load("adoptions.json")
    sister = assign_big_sister(order["farm_id"], order["date_type"])
    new_id = max([a["id"] for a in data["adoptions"]] + [0]) + 1
    gift = order["mode"] == "gift"
    record = {
        "id": new_id,
        "code": secrets.token_urlsafe(6),
        "created": date.today().isoformat(),
        "buyer_name": order["buyer_name"],
        "buyer_contact": order["buyer_contact"].lower(),
        "owner_name": order["owner_name"],
        "owner_contact": (order["owner_contact"] if gift else order["buyer_contact"]).strip().lower(),
        "mode": order["mode"],
        "occasion": order.get("occasion", "") if gift else "",
        "message": order.get("message", "") if gift else "",
        "send_when": order.get("send_when", "Now") if gift else "",
        "farm_id": order["farm_id"],
        "big_sister_id": sister["id"],
        "date_type": order["date_type"],
        "package_id": order["package_id"],
        "certificate": order.get("certificate", "digital"),
        "address": order.get("address", ""),
        "status": "Adopted",
        "baby_planted": None,
    }
    data["adoptions"].append(record)
    _save("adoptions.json", data)

    f = farm(order["farm_id"])
    if gift:
        notify(record["buyer_contact"], "gift_sent", f"Your gift to {record['owner_name']} is on its way",
               f"Nakhla #{new_id} at {f['name']}. You'll see when they open it in My palms → Gifts I sent.", new_id)
        if find_user(record["owner_contact"]):
            notify(record["owner_contact"], "gift", f"{record['buyer_name']} sent you a palm",
                   f"Nakhla #{new_id} is growing for you at {f['name']}. Open it to meet its big sister.", new_id)
    else:
        notify(record["owner_contact"], "adopted", f"Nakhla #{new_id} is yours",
               f"Your palm's big sister is {sister['name']} at {f['name']}. The family's photos will arrive here.",
               new_id)
    return record


def palms_for_user(contact):
    """Palms this person owns: adopted for themselves or received as a gift."""
    contact = contact.lower()
    return [a for a in adoptions() if a["owner_contact"] == contact]


def gifts_sent_by(contact):
    contact = contact.lower()
    return [a for a in adoptions() if a["buyer_contact"] == contact and a["mode"] == "gift"]


def set_status(nakhla_id, status):
    data = _load("adoptions.json")
    for a in data["adoptions"]:
        if a["id"] == int(nakhla_id) and a["status"] != status:
            a["status"] = status
            notify(a["owner_contact"], "status", f"Harvest box: {STATUS_TEXT[status]}",
                   f"Your box from Nakhla #{a['id']} is now: {STATUS_TEXT[status].lower()}.", a["id"])
    _save("adoptions.json", data)


# ---------- farmer updates ----------

def updates():
    return _load("updates.json")["updates"]


def updates_for(farm_id, sister_id):
    """Updates on this big sister, plus farm-wide news. Newest first."""
    found = [
        u for u in updates()
        if u["farm_id"] == farm_id and (u["big_sister_id"] in (sister_id, "all"))
    ]
    return sorted(found, key=lambda u: (u["date"], u["id"]), reverse=True)


def add_update(farm_id, sister_id, stage, note, image_bytes=None, image_name=None, by=""):
    """A farmer posts an update. Every adopter of that palm gets it in their Inbox."""
    data = _load("updates.json")
    new_id = max([u["id"] for u in data["updates"]] + [0]) + 1
    image = None
    if image_bytes:
        suffix = Path(image_name or "photo.jpg").suffix.lower() or ".jpg"
        image = f"update_{new_id}{suffix}"
        UPLOADS.mkdir(parents=True, exist_ok=True)
        (UPLOADS / image).write_bytes(image_bytes)
    record = {
        "id": new_id,
        "farm_id": farm_id,
        "big_sister_id": sister_id,
        "stage": stage,
        "note": note.strip(),
        "date": date.today().isoformat(),
        "image": image,
        "art": STAGE_ART.get(stage, "plain"),  # drawn picture shown when there is no photo
        "by": by,
        "posted_at": datetime.now().isoformat(timespec="seconds"),
    }
    data["updates"].append(record)
    _save("updates.json", data)

    f = farm(farm_id)
    reached = []
    for a in adoptions_for_farm(farm_id):
        if sister_id in ("all", a["big_sister_id"]):
            reached.append(a)
            notify(a["owner_contact"], "update", f"{stage} · {f['name']}", note.strip(), a["id"], new_id)

    # Planting a baby palm is recorded on the Legacy adoptions of that big sister
    if stage == "Baby palm planted":
        adopt = _load("adoptions.json")
        for a in adopt["adoptions"]:
            if a["farm_id"] == farm_id and a["big_sister_id"] == sister_id and package(a["package_id"])["legacy"]:
                a["baby_planted"] = a["baby_planted"] or date.today().isoformat()
        _save("adoptions.json", adopt)
    return len(reached)


# ---------- the season's updates, as a story ----------
# For the prototype, each tap on "Check for updates" shows the next update the family
# would send during the season. Only the steps that match the person's package are used.

def journey_steps(a):
    """The updates this palm will get this season, in order, written for this person."""
    f = farm(a["farm_id"])
    b = big_sister(a["farm_id"], a["big_sister_id"])
    p = package(a["package_id"])
    t = date_types()[a["date_type"]]
    farmer = next((u["name"] for u in users() if u.get("farm_id") == f["id"]), f["family"])
    first = farmer.split()[0]
    owner = a["owner_name"].split()[0]
    colour = {"Khalas": "golden", "Barhi": "yellow", "Khenaizi": "deep red", "Lulu": "amber"}.get(a["date_type"], "golden")
    box = f'{p["kg"]} kg of {a["date_type"]} dates' + (", in a gift box" if p["gift_box"] else "")
    if a.get("certificate") == "printed":
        box += ", with your printed certificate"
    steps = [
        ("tag", "Your name is on your palm", "Day 1",
         f"{first} tied a name tag reading “{owner} · Nakhla #{a['id']}” on {b['name']}, your big sister palm. "
         f"From today, her season is yours to follow."),
        ("care", "Winter care", "December",
         f"The family cleared the old fronds from {b['name']} and gave her a deep watering. "
         f"Strong roots in winter mean sweeter dates in summer."),
        ("pollination", "Pollinated by hand", "February",
         f"{first} climbed {b['name']} and pollinated her flowers by hand, one strand at a time. "
         f"Every date in your box starts here."),
    ]
    if p["legacy"]:
        steps.append(("baby", "A new palm in your name", "March",
                      f"An offshoot of {b['name']} was planted beside her, with a tag that reads “{owner}”. "
                      f"It will keep growing on the farm for years to come."))
    steps += [
        ("forming", "Your dates are forming", "April",
         f"Small green dates have appeared on {b['name']}. Over the next weeks they will grow "
         f"and slowly change colour."),
        ("ripening", f"Turning {colour}", "June",
         f"Your {a['date_type']} dates are turning {colour}. The family has covered the bunches "
         f"with nets to protect them from birds."),
        ("harvest", "Harvest day", t["harvest"],
         f"The dates are ripe. {first} picked your share from {b['name']} this morning, at first light "
         f"before the heat."),
        ("packed", "Your box is packed", t["harvest"],
         f"{box}, packed by hand at {f['name']}."),
    ]
    if p["delivery"] == "courier":
        where = a.get("address") or "your address"
        steps.append(("delivery", "On its way to you", t["harvest"],
                      f"Your box has left Liwa and is on its way to {where}. Enjoy your dates!"))
    else:
        steps.append(("pickup", "Ready to collect", t["harvest"],
                      f"Your box is waiting for you at {f['name']}. Drop by any day this week. "
                      f"The family will have gahwa ready."))
    return [{"key": k, "title": ti, "when": w, "text": tx, "by": farmer} for k, ti, w, tx in steps]


def journey(a):
    """Updates already received (in order) and how many there are in the whole season."""
    steps = {s["key"]: s for s in journey_steps(a)}
    got = []
    for r in a.get("journey", []):
        if r["key"] in steps:
            got.append(dict(steps[r["key"]], at=r["at"], kind="story"))
    # live posts the farmer made from the farmer app after this palm was adopted
    for u in updates():
        if u.get("posted_at") and u["farm_id"] == a["farm_id"] and u["big_sister_id"] in ("all", a["big_sister_id"]) \
                and u["date"] >= a["created"]:
            got.append({"key": "post", "title": u["stage"], "when": u["date"], "text": u["note"], "by": u["by"],
                        "at": u["posted_at"], "kind": "post", "update": u})
    got.sort(key=lambda g: g["at"])
    return got, len(steps)


def reveal_next(nakhla_id):
    """Prototype: deliver the next update of the season to this palm (and to the Inbox)."""
    data = _load("adoptions.json")
    a = next(x for x in data["adoptions"] if x["id"] == int(nakhla_id))
    done = {r["key"] for r in a.get("journey", [])}
    nxt = next((s for s in journey_steps(a) if s["key"] not in done), None)
    if not nxt:
        return None
    a.setdefault("journey", []).append({"key": nxt["key"], "at": datetime.now().isoformat(timespec="seconds")})
    if nxt["key"] == "baby":
        a["baby_planted"] = date.today().isoformat()
    if nxt["key"] in ("packed", "delivery"):
        a["status"] = {"packed": "Packed", "delivery": "Shipped"}[nxt["key"]]
    _save("adoptions.json", data)
    notify(a["owner_contact"], "update", f"Nakhla #{a['id']} · {nxt['title']}", nxt["text"], a["id"])
    return nxt


def current_stage(a):
    """Where this palm is on the season timeline."""
    if a["status"] in ("Shipped", "Picked up"):
        return "Delivered"
    if a["status"] == "Packed":
        return "Harvest"
    reached = 0
    for u in updates_for(a["farm_id"], a["big_sister_id"]):
        if u["stage"] in TIMELINE:
            reached = max(reached, TIMELINE.index(u["stage"]))
    return TIMELINE[reached]


def next_palm_number():
    return max([a["id"] for a in adoptions()] + [0]) + 1


def order_total(package_id, certificate_kind):
    return package(package_id)["price"] + certificate_fee(certificate_kind)


def season_value(farm_id):
    """Money the farm receives this season (before the farm's own costs)."""
    return sum(order_total(a["package_id"], a["certificate"]) for a in adoptions_for_farm(farm_id))


# ---------- the farm journal: stories farmers share with everyone ----------

STORY_TYPES = ["What's new", "Discovery", "Tradition", "Recipe", "Behind the scenes"]


def stories(farm_id=None):
    """Newest first. All farms, or one farm."""
    found = [s for s in _load("stories.json").get("stories", []) if farm_id in (None, s["farm_id"])]
    return sorted(found, key=lambda s: (s["date"], s["id"]), reverse=True)


def add_story(farm_id, title, kind, text, image_bytes=None, image_name=None, by=""):
    data = _load("stories.json") or {"stories": []}
    new_id = max([s["id"] for s in data["stories"]] + [0]) + 1
    image = None
    if image_bytes:
        suffix = Path(image_name or "photo.jpg").suffix.lower() or ".jpg"
        image = f"story_{new_id}{suffix}"
        UPLOADS.mkdir(parents=True, exist_ok=True)
        (UPLOADS / image).write_bytes(image_bytes)
    data["stories"].append({
        "id": new_id, "farm_id": farm_id, "title": title.strip(), "kind": kind, "text": text.strip(),
        "image": image, "art": {"Recipe": "gahwa", "Tradition": "weaving", "Discovery": "drip"}.get(kind, "sunset"),
        "date": date.today().isoformat(), "by": by, "likes": [],
    })
    _save("stories.json", data)
    f = farm(farm_id)
    for contact in {a["owner_contact"] for a in adoptions_for_farm(farm_id)}:
        notify(contact, "story", f"New story from {f['name']}", title.strip())
    return new_id


def toggle_like(story_id, contact):
    data = _load("stories.json")
    for s in data["stories"]:
        if s["id"] == story_id:
            if contact in s["likes"]:
                s["likes"].remove(contact)
            else:
                s["likes"].append(contact)
    _save("stories.json", data)


# ---------- thank-you notes from adopters to the farm ----------

def thanks_for(farm_id):
    found = [t for t in _load("thanks.json").get("thanks", []) if t["farm_id"] == farm_id]
    return sorted(found, key=lambda t: t["id"], reverse=True)


def add_thanks(a, from_name, text):
    data = _load("thanks.json") or {"thanks": []}
    new_id = max([t["id"] for t in data["thanks"]] + [0]) + 1
    data["thanks"].append({"id": new_id, "farm_id": a["farm_id"], "adoption_id": a["id"],
                           "from_name": from_name, "text": text.strip(), "date": date.today().isoformat()})
    _save("thanks.json", data)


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
