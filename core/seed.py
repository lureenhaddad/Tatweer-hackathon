"""Demo data for Thamra.

Run   python3 -m core.seed   (or log in as the team and press Reset the demo data)
to put the app back to a clean demo state before a new round of testing or the video.

Visitors make their own account in the app. The farmer accounts are made here,
because farmers don't sign up themselves.
"""

import json
import secrets
import shutil
from datetime import date, datetime, timedelta

from core.data import DATA, UPLOADS, hash_password

DATA_VERSION = "3"           # change this when the shape of the data changes, so old data is rebuilt
PASSWORD = "thamra123"            # password for every demo account below
TEAM_PASSWORD = "ctrlgreen2026"   # for the team page: tester numbers, feedback, invite QR, reset


def _ago(days):
    return (date.today() - timedelta(days=days)).isoformat()


def _ago_dt(days, hour=8):
    return (datetime.now() - timedelta(days=days)).replace(hour=hour, minute=0, second=0, microsecond=0).isoformat()


USERS = [
    {"name": "Hala Saad", "username": "hala", "contact": "hala@demo.ae", "role": "customer"},
    {"name": "Sara Ahmed", "username": "sara", "contact": "sara@demo.ae", "role": "customer"},
    {"name": "Khalid Al Mansouri", "name_ar": "خالد المنصوري", "username": "mansouri", "contact": "mansouri@thamra.ae",
     "role": "farmer", "farm_id": "mansouri"},
    {"name": "Saif Al Hameli", "name_ar": "سيف الهاملي", "username": "hameli", "contact": "hameli@thamra.ae",
     "role": "farmer", "farm_id": "hameli"},
    {"name": "Saeed Bin Saeed", "name_ar": "سعيد بن سعيد", "username": "binsaeed", "contact": "binsaeed@thamra.ae",
     "role": "farmer", "farm_id": "binsaeed"},
    {"name": "Team Ctrl + Green", "username": "team", "contact": "team@thamra.ae", "role": "team"},
]


def _adoption(i, buyer, owner, farm, dtype, pkg, mode="self", days=30, occasion="", message="", code=None):
    return {
        "id": i + 10, "code": code or f"demo{i + 10}", "created": _ago(days), "created_at": _ago_dt(days, 7),
        "buyer_name": buyer[0], "buyer_contact": buyer[1], "owner_name": owner[0], "owner_contact": owner[1],
        "mode": mode, "occasion": occasion, "message": message, "send_when": "Now" if mode == "gift" else "",
        "farm_id": farm, "date_type": dtype, "package_id": pkg, "certificate": "digital", "cert_lang": "en",
        "address": "Villa 12, Al Jimi, Al Ain" if pkg != "starter-pickup" else "", "status": "Adopted",
        "baby_planted": None, "journey": [],
    }


HALA = ("Hala Saad", "hala@demo.ae")
SARA = ("Sara Ahmed", "sara@demo.ae")
OTHERS = [("Mariam Al Ketbi", "mariam@demo.ae"), ("Omar Haddad", "omar@demo.ae"), ("Fatima Al Nuaimi", "fatima@demo.ae"),
          ("Yousef Karim", "yousef@demo.ae"), ("Noura Al Shamsi", "noura@demo.ae"), ("Ahmed Rashid", "ahmed@demo.ae"),
          ("Layla Mansour", "layla@demo.ae"), ("Rashed Al Dhaheri", "rashed@demo.ae")]

ADOPTIONS = [
    _adoption(1, HALA, HALA, "mansouri", "Khalas", "starter-pickup", days=40),
    _adoption(2, HALA, SARA, "mansouri", "Khalas", "gift-box", mode="gift", days=20, occasion="Eid",
              message="Eid Mubarak! A little piece of Liwa, growing just for you.", code="sara-eid"),
    _adoption(3, OTHERS[0], OTHERS[0], "mansouri", "Barhi", "family-box", days=35),
    _adoption(4, OTHERS[1], OTHERS[1], "mansouri", "Barhi", "legacy", days=30),
    _adoption(5, OTHERS[2], OTHERS[2], "mansouri", "Khalas", "starter-courier", days=25),
    _adoption(6, OTHERS[3], OTHERS[3], "mansouri", "Khalas", "gift-box", mode="gift", days=18, occasion="Birthday",
              message="Happy birthday!"),
    _adoption(7, OTHERS[4], OTHERS[4], "hameli", "Khenaizi", "family-box", days=33),
    _adoption(8, OTHERS[5], OTHERS[5], "hameli", "Khalas", "starter-pickup", days=26),
    _adoption(9, OTHERS[6], OTHERS[6], "hameli", "Khenaizi", "legacy", days=19),
    _adoption(10, OTHERS[7], OTHERS[7], "binsaeed", "Lulu", "starter-courier", days=15),
]
REVEALED = {11: 4, 12: 3, 13: 4, 14: 3, 15: 3, 16: 2, 17: 4, 18: 3, 19: 2, 20: 2}   # updates already received

MESSAGES = [
    {"farm_id": "mansouri", "adoption_id": 11, "from_name": "Hala Saad", "days": 3,
     "text": "The photo of my name tag made my day. Thank you for looking after my palm!"},
    {"farm_id": "mansouri", "adoption_id": 13, "from_name": "Mariam Al Ketbi", "days": 6,
     "text": "My kids check the app every week to see our palm. We will visit during the festival!"},
    {"farm_id": "mansouri", "adoption_id": 12, "from_name": "Sara Ahmed", "days": 1,
     "text": "What a beautiful gift. Is it true you pollinate every palm by hand?"},
    {"farm_id": "hameli", "adoption_id": 17, "from_name": "Noura Al Shamsi", "days": 4,
     "text": "Thank you Saif! Khenaizi is my father's favourite."},
]

STORIES = [
    {"id": 1, "farm_id": "mansouri", "kind": "Tradition", "art": "pollination", "days": 3,
     "title": "Why we still pollinate by hand", "title_ar": "لماذا ما زلنا نلقّح النخيل بأيدينا",
     "text": "Machines can spray pollen, but my father taught me to climb each palm and tie the strands in myself. "
             "You learn every tree this way: which one is thirsty, which one is tired. Our Khalas have always tasted better for it.",
     "text_ar": "يمكن للآلات أن ترشّ اللقاح، لكن والدي علّمني أن أصعد كل نخلة وأربط الشماريخ بنفسي. "
                "بهذه الطريقة تعرف كل شجرة: أيّها عطشى وأيّها متعبة. ولهذا كان طعم خلاصنا دائمًا أطيب."},
    {"id": 2, "farm_id": "mansouri", "kind": "Recipe", "art": "gahwa", "days": 12,
     "title": "Umm Khalid's gahwa and Khalas", "title_ar": "قهوة أم خالد مع الخلاص",
     "text": "Light-roasted coffee, a pinch of cardamom and saffron, and three Khalas dates on the side. "
             "This is how every guest at our farm is welcomed. Next time you visit, the first cup is on us.",
     "text_ar": "قهوة محمّصة تحميصًا خفيفًا، ورشّة هيل وزعفران، وثلاث حبات خلاص بجانبها. "
                "هكذا نستقبل كل ضيف في مزرعتنا. وفي زيارتك القادمة، الفنجان الأول علينا."},
    {"id": 3, "farm_id": "hameli", "kind": "Discovery", "art": "drip", "days": 6,
     "title": "Saving water with drip lines", "title_ar": "توفير الماء بالري بالتنقيط",
     "text": "This winter we moved half of our Khenaizi palms to drip irrigation. The water goes straight to the roots "
             "instead of soaking the sand. So far we use about a third less water, and the palms look strong.",
     "text_ar": "هذا الشتاء نقلنا نصف نخيل الخنيزي إلى الري بالتنقيط. يذهب الماء مباشرة إلى الجذور بدل أن يتشرّبه الرمل. "
                "وحتى الآن نستخدم ماءً أقل بنحو الثلث، والنخيل يبدو قويًا."},
    {"id": 4, "farm_id": "hameli", "kind": "What's new", "art": "baby", "days": 20,
     "title": "Twelve new offshoots in the ground", "title_ar": "اثنتا عشرة فسيلة جديدة",
     "text": "Our children helped plant twelve young offshoots along the eastern row. In five years they will give "
             "their first dates. Some of them carry the names of our Legacy adopters.",
     "text_ar": "ساعدنا أطفالنا في زراعة اثنتي عشرة فسيلة على طول الصف الشرقي. بعد خمس سنوات ستعطي أول رطبها، "
                "وبعضها يحمل أسماء متبنّي باقة الإرث."},
    {"id": 5, "farm_id": "binsaeed", "kind": "Tradition", "art": "weaving", "days": 9,
     "title": "Umm Saeed's baskets", "title_ar": "سلال أم سعيد",
     "text": "Every box we send is lined with a small basket woven from our own palm fronds. Umm Saeed has woven khoos "
             "since she was a girl, and this year she is teaching her granddaughters.",
     "text_ar": "كل صندوق نرسله مبطّن بسلة صغيرة منسوجة من سعف نخيلنا. تسفّ أم سعيد الخوص منذ صغرها، "
                "وهذا العام تعلّمه لحفيداتها."},
    {"id": 6, "farm_id": "binsaeed", "kind": "Behind the scenes", "art": "oasis", "days": 15,
     "title": "Morning at the oasis", "title_ar": "صباح في الواحة",
     "text": "We start at 5 am, before the heat. First we check the water, then the young palms, then gahwa under the "
             "oldest tree. It is the best hour of the day in Liwa.",
     "text_ar": "نبدأ في الخامسة صباحًا قبل الحر. نتفقّد الماء أولًا، ثم الفسائل الصغيرة، ثم القهوة تحت أقدم نخلة. "
                "إنها أجمل ساعة في اليوم في ليوا."},
]


def reset():
    farmer_names = {u["farm_id"]: u for u in USERS if u.get("farm_id")}
    users = [dict(u, password=hash_password(TEAM_PASSWORD if u["role"] == "team" else PASSWORD),
                  token=secrets.token_urlsafe(12), joined=_ago(90), lang="en",
                  tour_done=u["role"] != "farmer") for u in USERS]
    files = {
        "users.json": {"users": users},
        "adoptions.json": {"adoptions": json.loads(json.dumps(ADOPTIONS))},
        "updates.json": {"updates": []},
        "notifications.json": {"notifications": []},
        "messages.json": {"messages": [dict({k: v for k, v in m.items() if k != "days"}, id=i + 1,
                                            date=_ago(m["days"]), read=False) for i, m in enumerate(MESSAGES)]},
        "stories.json": {"stories": [dict({k: v for k, v in s.items() if k != "days"}, date=_ago(s["days"]), image=None,
                                          by=farmer_names[s["farm_id"]]["name"], by_ar=farmer_names[s["farm_id"]]["name_ar"],
                                          likes=[f"fan{i}@demo.ae" for i in range(s["id"] * 3 % 11 + 2)])
                                     for s in STORIES]},
        "feedback.json": {"feedback": []},
    }
    for name, value in files.items():
        with open(DATA / name, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)

    # the demo palms have already received the first weeks of updates, spread out in the past
    from core import data
    adopt = data._load("adoptions.json")
    for a in adopt["adoptions"]:
        steps = data.season_steps(a)[:REVEALED.get(a["id"], 0)]
        start = datetime.fromisoformat(a["created_at"])
        gap = (datetime.now() - start) / (len(steps) + 1)
        a["journey"] = [{"key": s["key"], "at": (start + gap * (k + 1)).isoformat(timespec="seconds")}
                        for k, s in enumerate(steps)]
    data._save("adoptions.json", adopt)
    notes = []
    for a in adopt["adoptions"]:
        if a["owner_contact"] not in ("hala@demo.ae", "sara@demo.ae"):
            continue
        for k, g in enumerate(data.feed(a)):
            notes.append({"id": len(notes) + 1, "to": a["owner_contact"], "kind": "update",
                          "title": f"Nakhla #{a['id']} · {g['title']}", "title_ar": f"النخلة رقم {a['id']} · {g['title_ar']}",
                          "text": g["text"], "text_ar": g["text_ar"], "adoption_id": a["id"], "date": g["at"][:10],
                          "read": k < len(a["journey"]) - 1})
    data._save("notifications.json", {"notifications": notes})

    if UPLOADS.exists():   # remove photos uploaded during testing
        for p in UPLOADS.iterdir():
            if p.name != ".gitkeep":
                p.unlink() if p.is_file() else shutil.rmtree(p)
    UPLOADS.mkdir(parents=True, exist_ok=True)
    (DATA / ".version").write_text(DATA_VERSION)


def needs_reset():
    """True on a new computer, or when the saved data is from an older version of the app."""
    v = DATA / ".version"
    return not (DATA / "users.json").exists() or not v.exists() or v.read_text().strip() != DATA_VERSION


if __name__ == "__main__":
    reset()
    print("Demo data reset. Password for every demo account:", PASSWORD)
