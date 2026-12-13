"""Demo data for Thamra.

Run   python3 -m core.seed   (or Profile -> Reset the demo data)
to put the app back to a clean demo state before a new tester or the video.

Visitors make their own account in the app. The farmer accounts are made here,
because farmers don't sign up themselves.
"""

import json
import secrets
import shutil
from datetime import date, timedelta

from core.data import DATA, UPLOADS, farm, hash_password

PASSWORD = "thamra123"   # password for every demo account below


def _ago(days):
    return (date.today() - timedelta(days=days)).isoformat()


USERS = [
    {"name": "Hala Saad", "username": "hala", "contact": "hala@demo.ae", "role": "customer"},
    {"name": "Sara Ahmed", "username": "sara", "contact": "sara@demo.ae", "role": "customer"},
    {"name": "Khalid Al Mansouri", "username": "mansouri", "contact": "mansouri@thamra.ae", "role": "farmer", "farm_id": "mansouri"},
    {"name": "Saif Al Hameli", "username": "hameli", "contact": "hameli@thamra.ae", "role": "farmer", "farm_id": "hameli"},
    {"name": "Saeed Bin Saeed", "username": "binsaeed", "contact": "binsaeed@thamra.ae", "role": "farmer", "farm_id": "binsaeed"},
    {"name": "Team Ctrl + Green", "username": "team", "contact": "team@thamra.ae", "role": "team"},
]
TEAM_PASSWORD = "ctrlgreen2026"   # for the team page: tester numbers, feedback, invite QR, reset


def _adoption(i, buyer, owner, farm, sister, dtype, pkg, mode="self", days=30, status="Adopted",
              occasion="", message="", code=None, baby=None):
    return {
        "id": i + 10,  # palm numbers start at Nakhla #11, so Sara's gift is Nakhla #12
        "code": code or f"demo{i + 10}",
        "created": _ago(days),
        "buyer_name": buyer[0], "buyer_contact": buyer[1],
        "owner_name": owner[0], "owner_contact": owner[1],
        "mode": mode, "occasion": occasion, "message": message,
        "send_when": "Now" if mode == "gift" else "",
        "farm_id": farm, "big_sister_id": sister, "date_type": dtype,
        "package_id": pkg, "certificate": "digital", "address": "",
        "status": status, "baby_planted": baby,
    }


HALA = ("Hala Saad", "hala@demo.ae")
SARA = ("Sara Ahmed", "sara@demo.ae")
OTHERS = [
    ("Mariam Al Ketbi", "mariam@demo.ae"), ("Omar Haddad", "omar@demo.ae"),
    ("Fatima Al Nuaimi", "fatima@demo.ae"), ("Yousef Karim", "yousef@demo.ae"),
    ("Noura Al Shamsi", "noura@demo.ae"), ("Ahmed Rashid", "ahmed@demo.ae"),
    ("Layla Mansour", "layla@demo.ae"), ("Rashed Al Dhaheri", "rashed@demo.ae"),
]

ADOPTIONS = [
    # Hala adopted one for herself and sent one to Sara as a gift
    _adoption(1, HALA, HALA, "mansouri", "umm-al-khair", "Khalas", "starter-pickup", days=60),
    _adoption(2, HALA, SARA, "mansouri", "umm-al-khair", "Khalas", "gift-box", mode="gift", days=20,
              occasion="Eid", message="Eid Mubarak! A little piece of Liwa, growing just for you.",
              code="sara-eid"),
    _adoption(3, OTHERS[0], OTHERS[0], "mansouri", "noor", "Barhi", "family-box", days=50),
    _adoption(4, OTHERS[1], OTHERS[1], "mansouri", "noor", "Barhi", "legacy", days=45, baby=_ago(10)),
    _adoption(5, OTHERS[2], OTHERS[2], "mansouri", "umm-al-khair", "Khalas", "starter-courier", days=40),
    _adoption(6, OTHERS[3], OTHERS[3], "mansouri", "umm-al-khair", "Khalas", "gift-box", mode="gift", days=33,
              occasion="Birthday", message="Happy birthday!"),
    _adoption(7, OTHERS[4], OTHERS[4], "hameli", "al-ghaf", "Khenaizi", "family-box", days=50),
    _adoption(8, OTHERS[5], OTHERS[5], "hameli", "salama", "Khalas", "starter-pickup", days=26),
    _adoption(9, OTHERS[6], OTHERS[6], "hameli", "al-ghaf", "Khenaizi", "legacy", days=19),
    _adoption(10, OTHERS[7], OTHERS[7], "binsaeed", "hessa", "Lulu", "starter-courier", days=15),
]

UPDATES = [
    {"id": 1, "farm_id": "mansouri", "big_sister_id": "all", "stage": "Farm news",
     "note": "Welcome to the family! We've tied a name tag with your name on your palm.", "date": _ago(55),
     "image": None, "art": "nametag", "by": "Khalid Al Mansouri"},
    {"id": 2, "farm_id": "mansouri", "big_sister_id": "umm-al-khair", "stage": "Winter care",
     "note": "We cleaned the old fronds and gave Umm Al Khair a deep watering before the cold nights.",
     "date": _ago(25), "image": None, "art": "care", "by": "Khalid Al Mansouri"},
    {"id": 3, "farm_id": "mansouri", "big_sister_id": "umm-al-khair", "stage": "Pollination",
     "note": "Pollination done by hand this morning. My son climbed up and tied the pollen strands in.",
     "date": _ago(6), "image": None, "art": "pollination", "by": "Khalid Al Mansouri"},
    {"id": 4, "farm_id": "mansouri", "big_sister_id": "noor", "stage": "Baby palm planted",
     "note": "A new offshoot from Noor was planted today for our Legacy family. Welcome, little one!",
     "date": _ago(10), "image": None, "art": "baby", "by": "Khalid Al Mansouri"},
    {"id": 5, "farm_id": "hameli", "big_sister_id": "al-ghaf", "stage": "Winter care",
     "note": "Al Ghaf is resting for winter. We added fresh compost around her base.", "date": _ago(14),
     "image": None, "art": "care", "by": "Saif Al Hameli"},
    {"id": 6, "farm_id": "binsaeed", "big_sister_id": "all", "stage": "Farm news",
     "note": "Umm Saeed has started weaving the baskets for this season's boxes.", "date": _ago(8),
     "image": None, "art": "weaving", "by": "Saeed Bin Saeed"},
]


STORIES = [
    {"id": 1, "farm_id": "mansouri", "kind": "Tradition", "art": "pollination", "days": 3,
     "title": "Why we still pollinate by hand",
     "text": "Machines can spray pollen, but my father taught me to climb each palm and tie the strands in myself. "
             "You learn every tree this way: which one is thirsty, which one is tired. Our Khalas have always "
             "tasted better for it."},
    {"id": 2, "farm_id": "mansouri", "kind": "Recipe", "art": "gahwa", "days": 12,
     "title": "Umm Khalid's gahwa and Khalas",
     "text": "Light-roasted coffee, a pinch of cardamom and saffron, and three Khalas dates on the side. "
             "This is how every guest at our farm is welcomed. Next time you visit, the first cup is on us."},
    {"id": 3, "farm_id": "hameli", "kind": "Discovery", "art": "drip", "days": 6,
     "title": "Saving water with drip lines",
     "text": "This winter we moved half of our Khenaizi palms to drip irrigation. The water goes straight to the "
             "roots instead of soaking the sand. So far we use about a third less water, and the palms look strong."},
    {"id": 4, "farm_id": "hameli", "kind": "What's new", "art": "baby", "days": 20,
     "title": "Twelve new offshoots in the ground",
     "text": "Our children helped plant twelve young offshoots along the eastern row. In five years they will "
             "give their first dates. Some of them carry the names of our Legacy adopters."},
    {"id": 5, "farm_id": "binsaeed", "kind": "Tradition", "art": "weaving", "days": 9,
     "title": "Umm Saeed's baskets",
     "text": "Every box we send is lined with a small basket woven from our own palm fronds. Umm Saeed has woven "
             "khoos since she was a girl, and this year she is teaching her granddaughters."},
    {"id": 6, "farm_id": "binsaeed", "kind": "Behind the scenes", "art": "oasis", "days": 15,
     "title": "Morning at the oasis",
     "text": "We start at 5 am, before the heat. First we check the water, then the young palms, then gahwa "
             "under the oldest tree. It is the best hour of the day in Liwa."},
]
THANKS = [
    {"id": 1, "farm_id": "mansouri", "adoption_id": 11, "from_name": "Hala Saad",
     "text": "The photo of my name tag made my day. Thank you for looking after Umm Al Khair!", "days": 4},
    {"id": 2, "farm_id": "mansouri", "adoption_id": 13, "from_name": "Mariam Al Ketbi",
     "text": "My kids check the app every week to see the palm. We will visit during the festival!", "days": 11},
]


def reset():
    users = [dict(u, password=hash_password(TEAM_PASSWORD if u["role"] == "team" else PASSWORD),
                  token=secrets.token_urlsafe(12), joined=_ago(90)) for u in USERS]
    with open(DATA / "users.json", "w", encoding="utf-8") as f:
        json.dump({"users": users}, f, ensure_ascii=False, indent=2)
    with open(DATA / "adoptions.json", "w", encoding="utf-8") as f:
        json.dump({"adoptions": ADOPTIONS}, f, ensure_ascii=False, indent=2)
    with open(DATA / "updates.json", "w", encoding="utf-8") as f:
        json.dump({"updates": UPDATES}, f, ensure_ascii=False, indent=2)
    with open(DATA / "stories.json", "w", encoding="utf-8") as f:
        json.dump({"stories": [dict({k: v for k, v in st.items() if k != "days"}, date=_ago(st["days"]), image=None,
                                    by=next(u["name"] for u in USERS if u.get("farm_id") == st["farm_id"]),
                                    likes=[f"fan{i}@demo.ae" for i in range(st["id"] * 3 % 11 + 2)])
                               for st in STORIES]}, f, ensure_ascii=False, indent=2)
    with open(DATA / "feedback.json", "w", encoding="utf-8") as f:
        json.dump({"feedback": []}, f)
    with open(DATA / "thanks.json", "w", encoding="utf-8") as f:
        json.dump({"thanks": [dict({k: v for k, v in t.items() if k != "days"}, date=_ago(t["days"])) for t in THANKS]},
                  f, ensure_ascii=False, indent=2)
    # the demo accounts have already received the first updates of the season
    with open(DATA / "notifications.json", "w", encoding="utf-8") as f:
        json.dump({"notifications": []}, f)
    from core import data
    for nakhla, count in ((11, 3), (12, 2)):
        for _ in range(count):
            data.reveal_next(nakhla)
    for contact in ("hala@demo.ae", "sara@demo.ae"):
        notes = data.notifications_for(contact)
        data.mark_read(contact)
        if notes:  # leave the newest one unread so the Inbox shows a red number
            all_notes = json.loads((DATA / "notifications.json").read_text(encoding="utf-8"))
            for n in all_notes["notifications"]:
                if n["id"] == notes[0]["id"]:
                    n["read"] = False
            (DATA / "notifications.json").write_text(json.dumps(all_notes, ensure_ascii=False, indent=2), encoding="utf-8")
    # remove photos uploaded during testing
    if UPLOADS.exists():
        for p in UPLOADS.iterdir():
            if p.name != ".gitkeep":
                p.unlink() if p.is_file() else shutil.rmtree(p)
    UPLOADS.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    reset()
    print("Demo data reset. Password for every demo account:", PASSWORD)
