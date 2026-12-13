"""A printable 'Scan to try Thamra' poster with a QR code, for testers and the judges."""

import io

from PIL import Image, ImageDraw

from core import art, qr
from core.certificate import GOLD, GREEN, INK, PAPER, SOFT, _font, render_shapes


def qr_png(link, size=520):
    img = qr.make_image(link, box=10, border=2, dark=GREEN).resize((size, size), Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def poster_png(link):
    W, H = 1240, 1754
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([50, 50, W - 50, H - 50], radius=40, outline=GOLD, width=5)
    cx = W // 2
    palm = render_shapes(art.palm_shapes(), 300)
    img.paste(palm, (cx - 150, 120), palm)
    d.text((cx, 450), "Thamra", font=_font("Lora-Variable.ttf", 130, b"Bold"), fill=GREEN, anchor="mt")
    d.text((cx, 610), "Adopt a date palm on a Liwa family farm", font=_font("Poppins-Medium.ttf", 44), fill=INK, anchor="mt")
    code = qr.make_image(link, box=10, border=2, dark=GREEN).resize((560, 560), Image.NEAREST)
    d.rounded_rectangle([cx - 310, 720, cx + 310, 1340], radius=30, fill=(255, 255, 255), outline=(229, 220, 200), width=3)
    img.paste(code, (cx - 280, 750))
    d.text((cx, 1385), "Scan with your phone camera to try the app", font=_font("Poppins-Bold.ttf", 40), fill=GREEN, anchor="mt")
    steps = ["1   Create an account", "2   Adopt or gift a palm", "3   Open your palm and check for updates"]
    for i, s in enumerate(steps):
        d.text((cx, 1470 + i * 62), s, font=_font("Poppins-Regular.ttf", 36), fill=INK, anchor="mt")
    d.text((cx, H - 110), link, font=_font("Poppins-Regular.ttf", 28), fill=SOFT, anchor="mt")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
