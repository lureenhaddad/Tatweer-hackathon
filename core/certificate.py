"""Draws the adoption certificate as a PNG image with Pillow."""

import io
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

from core import art, qr

FONTS = Path(__file__).resolve().parent.parent / "static" / "fonts"
HAS_ARABIC = features.check("raqm")  # Arabic letters need the raqm text engine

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


def make_certificate(a, farm, sister, package, link):
    """a = adoption record, farm/sister/package = dicts, link = text for the QR code."""
    W, H = 2000, 1414
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # frame
    d.rounded_rectangle([40, 40, W - 40, H - 40], radius=28, outline=GOLD, width=5)
    d.rounded_rectangle([62, 62, W - 62, H - 62], radius=20, outline=GREEN, width=2)
    star = render_shapes([{"kind": "poly", "pts": art._star(100, 100, 90, 26), "fill": "#C9A24A"}], 44)
    for (x, y) in [(84, 84), (W - 128, 84), (84, H - 128), (W - 128, H - 128)]:
        img.paste(star, (x, y), star)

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
    # line 1 mixes bold and regular text, so it is measured and drawn in pieces
    pieces = [("has adopted ", body), (f"Nakhla #{a['id']}", bold), (f", a {a['date_type']} date palm,", body)]
    total = sum(d.textlength(t, font=f) for t, f in pieces)
    x = cx - total / 2
    for t, f in pieces:
        d.text((x, 772), t, font=f, fill=INK)
        x += d.textlength(t, font=f)
    line2 = f"with big sister {sister['name']}, at {farm['name']}, {farm['location']}."
    d.text((cx, 832), line2, font=_fit(d, line2, "Poppins-Regular.ttf", 36, 1600), fill=INK, anchor="mt")

    y = 900
    if HAS_ARABIC:
        ar = _font("DejaVuSans-Bold.ttf", 30)
        d.text((cx, y), farm["name_ar"], font=ar, fill=SOFT, anchor="mt", direction="rtl", language="ar")
        y += 56
    if package.get("legacy"):
        d.text((cx, y), "A baby palm from her offshoots will be planted in this name.",
               font=_font("Poppins-Medium.ttf", 32), fill=GREEN, anchor="mt")
        y += 54
    if a["mode"] == "gift":
        gift = f"A gift from {a['buyer_name']}" + (f"  ·  {a['occasion']}" if a.get("occasion") else "")
        d.text((cx, y), gift, font=_font("Poppins-Italic.ttf", 32), fill=(150, 112, 50), anchor="mt")

    # bottom row: date | farmer signature | QR
    small = _font("Poppins-Regular.ttf", 26)
    label = _font("Poppins-Medium.ttf", 26)
    adopted = date.fromisoformat(a["created"])
    season = f"{adopted.year} – {adopted.year + 1}" if adopted.month >= 9 else f"{adopted.year - 1} – {adopted.year}"
    d.text((170, 1150), "Adopted on", font=small, fill=SOFT)
    d.text((170, 1186), adopted.strftime("%d %B %Y"), font=_font("Poppins-Bold.ttf", 32), fill=INK)
    d.text((170, 1236), f"Season {season}", font=label, fill=GREEN)

    d.text((cx, 1150), farm["family"].replace("The ", "").replace(" family", " Family"),
           font=_font("Lora-Italic-Variable.ttf", 50, b"Medium"), fill=GREEN, anchor="mt")
    d.line([(cx - 230, 1222), (cx + 230, 1222)], fill=INK, width=2)
    d.text((cx, 1236), f"Farmers of {farm['name']}", font=small, fill=SOFT, anchor="mt")

    code = qr.make_image(link, box=6, border=2, dark=GREEN)
    code = code.resize((190, 190), Image.NEAREST)
    qx, qy = W - 200 - 190, 1062
    d.rounded_rectangle([qx - 12, qy - 12, qx + 202, qy + 202], radius=16, fill=(255, 255, 255), outline=(229, 220, 200), width=2)
    img.paste(code, (qx, qy))
    d.text((qx + 95, qy + 216), "Scan to visit your palm", font=_font("Poppins-Regular.ttf", 22), fill=SOFT, anchor="mt")
    return img


def certificate_png(a, farm, sister, package, link):
    buf = io.BytesIO()
    make_certificate(a, farm, sister, package, link).save(buf, format="PNG")
    return buf.getvalue()


def certificate_pdf(a, farm, sister, package, link):
    buf = io.BytesIO()
    make_certificate(a, farm, sister, package, link).save(buf, format="PDF", resolution=170)
    return buf.getvalue()
