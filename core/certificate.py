"""Draws the adoption certificate as a PNG image with Pillow."""

import io
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

from core import art, qr

FONTS = Path(__file__).resolve().parent.parent / "static" / "fonts"
HAS_RAQM = features.check("raqm")  # the best engine for Arabic letters


def shape_ar(text):
    """Arabic letters must join and read right to left. Pillow does this with raqm;
    without it, arabic_reshaper + python-bidi prepare the text instead."""
    if HAS_RAQM:
        return text
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def ar_kw():
    return {"direction": "rtl", "language": "ar"} if HAS_RAQM else {}

INK = (59, 42, 32)
GREEN = (61, 90, 58)
GOLD = (201, 162, 74)
SOFT = (122, 106, 90)
PAPER = (251, 246, 234)


def _font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def render_shapes(shapes, size):
    """Draw art shapes (200 x 200 box) into a smooth RGBA image of the given size."""
    k = 4
    big = size * k
    scale = big / 200
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for sh in shapes:
        kind = sh["kind"]
        if kind == "circle":
            (cx, cy), r = sh["c"], sh["r"]
            d.ellipse([(cx - r) * scale, (cy - r) * scale, (cx + r) * scale, (cy + r) * scale], fill=_hex(sh["fill"]))
        elif kind == "ellipse":
            (cx, cy), (rx, ry) = sh["c"], sh["r"]
            d.ellipse([(cx - rx) * scale, (cy - ry) * scale, (cx + rx) * scale, (cy + ry) * scale], fill=_hex(sh["fill"]))
        elif kind == "poly":
            d.polygon([(x * scale, y * scale) for x, y in sh["pts"]], fill=_hex(sh["fill"]))
        elif kind == "line":
            pts = [(x * scale, y * scale) for x, y in sh["pts"]]
            w = max(1, int(sh["width"] * scale))
            d.line(pts, fill=_hex(sh["color"]), width=w, joint="curve")
            for (x, y) in (pts[0], pts[-1]):
                d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=_hex(sh["color"]))
    return img.resize((size, size), Image.LANCZOS)


def _fit(draw, text, name, start, max_width, weight=None):
    size = start
    while size > 20:
        f = _font(name, size, weight)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 4
    return _font(name, size, weight)


MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def _frame(img, d, W, H):
    d.rounded_rectangle([40, 40, W - 40, H - 40], radius=28, outline=GOLD, width=5)
    d.rounded_rectangle([62, 62, W - 62, H - 62], radius=20, outline=GREEN, width=2)
    star = render_shapes([{"kind": "poly", "pts": art._star(100, 100, 90, 26), "fill": "#C9A24A"}], 44)
    for (x, y) in [(84, 84), (W - 128, 84), (84, H - 128), (W - 128, H - 128)]:
        img.paste(star, (x, y), star)


def _qr(img, d, link, W, caption, font):
    code = qr.make_image(link, box=6, border=2, dark=GREEN).resize((190, 190), Image.NEAREST)
    qx, qy = W - 200 - 190, 1062
    d.rounded_rectangle([qx - 12, qy - 12, qx + 202, qy + 202], radius=16, fill=(255, 255, 255), outline=(229, 220, 200), width=2)
    img.paste(code, (qx, qy))
    d.text((qx + 95, qy + 216), caption, font=font, fill=SOFT, anchor="mt")


def make_certificate(a, farm, package, link, lang="en", farmer_name=None):
    """a = adoption, farm/package = dicts, link = text for the QR code, lang = 'en' or 'ar'."""
    if lang == "ar":
        return _make_ar(a, farm, package, link, farmer_name)
    W, H = 2000, 1414
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    _frame(img, d, W, H)
    cx = W // 2
    d.text((cx, 108), "T H A M R A   ·   L I W A", font=_font("Poppins-Medium.ttf", 30), fill=GREEN, anchor="mt")
    palm = render_shapes(art.palm_shapes(), 250)
    img.paste(palm, (cx - 125, 150), palm)

    d.text((cx, 418), "Certificate of Palm Adoption", font=_font("Lora-Variable.ttf", 78, b"Bold"), fill=INK, anchor="mt")
    d.text((cx, 530), "This certifies that", font=_font("Poppins-Regular.ttf", 34), fill=SOFT, anchor="mt")
    name_font = _fit(d, a["owner_name"], "Lora-Italic-Variable.ttf", 112, 1500, b"Bold")
    d.text((cx, 585), a["owner_name"], font=name_font, fill=GREEN, anchor="mt")
    d.line([(cx - 260, 735), (cx + 260, 735)], fill=GOLD, width=3)
    d.ellipse([cx - 7, 728, cx + 7, 742], fill=GOLD)

    body = _font("Poppins-Regular.ttf", 36)
    bold = _font("Poppins-Bold.ttf", 36)
    pieces = [("is the adopter of ", body), (f"Nakhla #{a['id']}", bold), (f", a {a['date_type']} date palm", body)]
    total = sum(d.textlength(t, font=f) for t, f in pieces)
    x = cx - total / 2
    for t, f in pieces:
        d.text((x, 772), t, font=f, fill=INK)
        x += d.textlength(t, font=f)
    line2 = f"that carries their name at {farm['name']}, {farm['location']}."
    d.text((cx, 832), line2, font=_fit(d, line2, "Poppins-Regular.ttf", 36, 1600), fill=INK, anchor="mt")

    y = 905
    if package.get("legacy"):
        d.text((cx, y), "A baby palm will be planted next to this palm, in this name.",
               font=_font("Poppins-Medium.ttf", 32), fill=GREEN, anchor="mt")
        y += 54
    if a["mode"] == "gift":
        gift = f"A gift from {a['buyer_name']}" + (f"  ·  {a['occasion']}" if a.get("occasion") else "")
        d.text((cx, y), gift, font=_font("Poppins-Italic.ttf", 32), fill=(150, 112, 50), anchor="mt")

    small = _font("Poppins-Regular.ttf", 26)
    adopted = date.fromisoformat(a["created"])
    season = f"{adopted.year} – {adopted.year + 1}" if adopted.month >= 9 else f"{adopted.year - 1} – {adopted.year}"
    d.text((170, 1150), "Adopted on", font=small, fill=SOFT)
    d.text((170, 1186), adopted.strftime("%d %B %Y"), font=_font("Poppins-Bold.ttf", 32), fill=INK)
    d.text((170, 1236), f"Season {season}", font=_font("Poppins-Medium.ttf", 26), fill=GREEN)

    d.text((cx, 1150), farmer_name or farm["family"], font=_font("Lora-Italic-Variable.ttf", 50, b"Medium"), fill=GREEN,
           anchor="mt")
    d.line([(cx - 230, 1222), (cx + 230, 1222)], fill=INK, width=2)
    d.text((cx, 1236), f"{farm['name']}", font=small, fill=SOFT, anchor="mt")
    _qr(img, d, link, W, "Scan to visit your palm", _font("Poppins-Regular.ttf", 22))
    return img


def _make_ar(a, farm, package, link, farmer_name):
    W, H = 2000, 1414
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    _frame(img, d, W, H)
    cx = W // 2
    kw = ar_kw()
    # without raqm, DejaVu has the joined Arabic letter shapes that arabic_reshaper uses
    if HAS_RAQM:
        B = lambda n: _font("Tajawal-Bold.ttf", n)
        M = lambda n: _font("Tajawal-Medium.ttf", n)
    else:
        B = M = lambda n: ImageFont.truetype(str(FONTS / "DejaVuSans-Bold.ttf"), int(n * .8),
                                             layout_engine=ImageFont.Layout.BASIC)

    def say(xy, text, font, fill, anchor="mt"):
        d.text(xy, shape_ar(text), font=font, fill=fill, anchor=anchor, **kw)

    say((cx, 100), "ثمرة · ليوا", M(36), GREEN)
    palm = render_shapes(art.palm_shapes(), 250)
    img.paste(palm, (cx - 125, 150), palm)
    say((cx, 410), "شهادة تبنّي نخلة", B(92), INK)
    say((cx, 535), "نشهد بأنّ", M(38), SOFT)
    name = a["owner_name"]
    size = 112
    while size > 40 and d.textlength(shape_ar(name), font=B(size), **kw) > 1500:
        size -= 6
    say((cx, 585), name, B(size), GREEN)
    d.line([(cx - 260, 735), (cx + 260, 735)], fill=GOLD, width=3)
    d.ellipse([cx - 7, 728, cx + 7, 742], fill=GOLD)
    dt = DATE_AR.get(a["date_type"], a["date_type"])
    say((cx, 770), f"قد تبنّى النخلة رقم {a['id']} من نوع {dt}", M(42), INK)
    say((cx, 832), f"وهي تحمل اسمه في {farm['name_ar']}، {farm['location_ar']}.", M(40), INK)
    y = 905
    if package.get("legacy"):
        say((cx, y), "ستُزرع فسيلة صغيرة بجانب هذه النخلة باسمه.", M(36), GREEN)
        y += 58
    if a["mode"] == "gift":
        say((cx, y), f"هدية من {a['buyer_name']}", M(36), (150, 112, 50))

    adopted = date.fromisoformat(a["created"])
    # the right side is the start in Arabic
    say((W - 170, 1150), "تاريخ التبنّي", M(28), SOFT, "ra")
    say((W - 170, 1190), f"{adopted.day} {MONTHS_AR[adopted.month - 1]} {adopted.year}", B(36), INK, "ra")
    say((cx, 1150), farmer_name or farm["family_ar"], B(50), GREEN)
    d.line([(cx - 230, 1222), (cx + 230, 1222)], fill=INK, width=2)
    say((cx, 1236), farm["name_ar"], M(28), SOFT)
    # QR on the left for Arabic
    code = qr.make_image(link, box=6, border=2, dark=GREEN).resize((190, 190), Image.NEAREST)
    qx, qy = 200, 1062
    d.rounded_rectangle([qx - 12, qy - 12, qx + 202, qy + 202], radius=16, fill=(255, 255, 255), outline=(229, 220, 200), width=2)
    img.paste(code, (qx, qy))
    say((qx + 95, qy + 214), "امسح لزيارة نخلتك", M(26), SOFT)
    return img


DATE_AR = {"Khalas": "خلاص", "Barhi": "برحي", "Khenaizi": "خنيزي", "Lulu": "لولو"}


def certificate_png(a, farm, package, link, lang="en", farmer_name=None):
    buf = io.BytesIO()
    make_certificate(a, farm, package, link, lang, farmer_name).save(buf, format="PNG")
    return buf.getvalue()


def certificate_pdf(a, farm, package, link, lang="en", farmer_name=None):
    buf = io.BytesIO()
    make_certificate(a, farm, package, link, lang, farmer_name).save(buf, format="PDF", resolution=170)
    return buf.getvalue()
