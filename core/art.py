"""Thamra illustrations, drawn with code.

The smiling palm is described once as simple shapes (in a 200 x 200 box).
The same shapes are turned into SVG for the web pages and into a Pillow
drawing for the certificate, so the palm looks the same everywhere.

Designers: if you export real artwork from Canva, drop the PNG into
assets/images/ and the pages will use it instead (see ui.picture()).
"""

import base64
import math
import random

# Brand colours (taken from the Canva design)
CREAM = "#F3EEE3"
CARD_CREAM = "#FAF3E3"
GREEN = "#3D5A3A"
LEAF = "#6FB25A"
LEAF_DARK = "#4E8A47"
BROWN = "#3B2A20"
TRUNK = "#B07A4A"
TRUNK_LINE = "#8A5A33"
GOLD = "#E3B44C"
SAND = "#E4D2A2"
DATE_BROWN = "#7A3B22"
BLUSH = "#F2A7A0"


# ---------- small geometry helpers ----------

def _cubic(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


def _quad(p0, p1, p2, n=20):
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t ** 2
        pts.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    return pts


def _place(points, angle_deg, origin, mirror=False, scale=1.0):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y in points:
        x, y = x * scale, y * scale
        rx, ry = x * ca - y * sa, x * sa + y * ca
        if mirror:
            rx = -rx
        out.append((origin[0] + rx, origin[1] + ry))
    return out


def _leaf(length):
    k = length / 78
    upper = _cubic((0, 0), (20 * k, -16 * k), (52 * k, -18 * k), (78 * k, 6 * k))
    lower = _cubic((78 * k, 6 * k), (50 * k, -4 * k), (22 * k, 4 * k), (0, 0))
    rib = _quad((0, 0), (40 * k, -10 * k), (74 * k, 4 * k))
    return upper + lower[1:], rib


def _star(cx, cy, r1, r2):
    pts = []
    for i in range(8):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(-90 + i * 45)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ---------- the palm, as a list of shapes ----------

def palm_shapes(face=False, backdrop=True, sun=True, sparkles=False, dates=True, ground=True):
    """Shapes for the palm illustration. Each shape is a dict with a 'kind'."""
    s = []
    if backdrop:
        s.append({"kind": "circle", "c": (100, 100), "r": 92, "fill": "#F7E9C6"})
    if sun:
        s.append({"kind": "circle", "c": (148, 58), "r": 16, "fill": "#EFC45C"})
    if ground:
        s.append({"kind": "ellipse", "c": (100, 168), "r": (58, 8), "fill": SAND})
    if sparkles:
        s.append({"kind": "poly", "pts": _star(48, 98, 8, 2.2), "fill": GOLD})
        s.append({"kind": "poly", "pts": _star(156, 108, 6, 1.8), "fill": GOLD})
    trunk = _quad((92, 78), (86, 125), (88, 166)) + _quad((108, 166), (106, 125), (108, 78))
    s.append({"kind": "poly", "pts": trunk, "fill": TRUNK})
    for y in (96, 111, 140, 155):
        s.append({"kind": "line", "pts": _quad((90, y), (99, y + 4), (107, y)), "color": TRUNK_LINE, "width": 2.4})
    crown = (100, 74)
    for angle, mirror, colour, length in [
        (-30, False, LEAF_DARK, 74), (-30, True, LEAF_DARK, 74),
        (8, False, LEAF, 78), (8, True, LEAF, 78),
        (-62, False, LEAF, 72), (-62, True, LEAF, 72),
        (-88, False, LEAF_DARK, 50),
    ]:
        outline, rib = _leaf(length)
        s.append({"kind": "poly", "pts": _place(outline, angle, crown, mirror), "fill": colour})
        s.append({"kind": "line", "pts": _place(rib, angle, crown, mirror), "color": "#3F7338", "width": 1.4})
    if dates:
        for (x, y) in [(91, 83), (97, 87), (103, 83), (94, 91), (100, 92)]:
            s.append({"kind": "circle", "c": (x, y), "r": 4.6, "fill": DATE_BROWN})
    if face:
        s.append({"kind": "ellipse", "c": (91.5, 125), "r": (3, 2), "fill": BLUSH})
        s.append({"kind": "ellipse", "c": (106, 125), "r": (3, 2), "fill": BLUSH})
        s.append({"kind": "circle", "c": (95, 119), "r": 2.2, "fill": BROWN})
        s.append({"kind": "circle", "c": (103, 119), "r": 2.2, "fill": BROWN})
        s.append({"kind": "line", "pts": _quad((95, 125), (99, 130), (103, 125)), "color": BROWN, "width": 2})
    return s


def baby_palm_shapes(face=False):
    s = [
        {"kind": "circle", "c": (100, 100), "r": 92, "fill": "#E8F0DC"},
        {"kind": "ellipse", "c": (100, 166), "r": (46, 10), "fill": "#C9A574"},
        {"kind": "ellipse", "c": (100, 162), "r": (30, 7), "fill": "#B48D5C"},
    ]
    trunk = _quad((95, 126), (93, 145), (94, 162)) + _quad((106, 162), (107, 145), (105, 126))
    s.append({"kind": "poly", "pts": trunk, "fill": TRUNK})
    crown = (100, 124)
    for angle, mirror, colour, length in [
        (-25, False, LEAF_DARK, 46), (-25, True, LEAF_DARK, 46),
        (10, False, LEAF, 44), (10, True, LEAF, 44),
        (-60, False, LEAF, 42), (-60, True, LEAF, 42), (-88, False, LEAF_DARK, 30),
    ]:
        outline, _ = _leaf(length)
        s.append({"kind": "poly", "pts": _place(outline, angle, crown, mirror), "fill": colour})
    if face:
        s.append({"kind": "circle", "c": (97, 142), "r": 1.7, "fill": BROWN})
        s.append({"kind": "circle", "c": (103, 142), "r": 1.7, "fill": BROWN})
        s.append({"kind": "line", "pts": _quad((97, 147), (100, 150), (103, 147)), "color": BROWN, "width": 1.6})
    s.append({"kind": "poly", "pts": _star(150, 96, 7, 2), "fill": GOLD})
    s.append({"kind": "poly", "pts": _star(52, 112, 5, 1.6), "fill": GOLD})
    return s


# ---------- shapes -> SVG ----------

def _fmt(pts):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def shapes_to_svg(shapes):
    out = []
    for sh in shapes:
        k = sh["kind"]
        if k == "circle":
            out.append(f'<circle cx="{sh["c"][0]}" cy="{sh["c"][1]}" r="{sh["r"]}" fill="{sh["fill"]}"/>')
        elif k == "ellipse":
            out.append(f'<ellipse cx="{sh["c"][0]}" cy="{sh["c"][1]}" rx="{sh["r"][0]}" ry="{sh["r"][1]}" fill="{sh["fill"]}"/>')
        elif k == "poly":
            out.append(f'<polygon points="{_fmt(sh["pts"])}" fill="{sh["fill"]}"/>')
        elif k == "line":
            out.append(f'<polyline points="{_fmt(sh["pts"])}" fill="none" stroke="{sh["color"]}" '
                       f'stroke-width="{sh["width"]}" stroke-linecap="round"/>')
    return "".join(out)


def svg(body, w=200, h=200):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>'


def data_uri(svg_text):
    return "data:image/svg+xml;base64," + base64.b64encode(svg_text.encode("utf-8")).decode("ascii")


def palm_svg(**kw):
    return svg(shapes_to_svg(palm_shapes(**kw)))


def baby_palm_svg():
    return svg(shapes_to_svg(baby_palm_shapes()))


def mini_palm_group(x, y, scale, colour=None):
    """A small palm (no face, no backdrop) placed inside a bigger scene."""
    shapes = palm_shapes(face=False, backdrop=False, sun=False, sparkles=False, ground=False)
    body = shapes_to_svg(shapes)
    if colour:  # silhouette
        body = (body.replace(f'fill="{TRUNK}"', f'fill="{colour}"')
                    .replace(f'fill="{LEAF}"', f'fill="{colour}"')
                    .replace(f'fill="{LEAF_DARK}"', f'fill="{colour}"')
                    .replace(f'fill="{DATE_BROWN}"', f'fill="{colour}"'))
    return f'<g transform="translate({x},{y}) scale({scale}) translate(-100,-166)">{body}</g>'


# ---------- farm scenes (used until real farm photos are added) ----------

SCENES = {
    "sunset": {"sky": ("#F4B26B", "#FBE3B8"), "sun": ("#FFE2A0", 300, 120, 46),
               "dunes": ["#E9B97F", "#D9A066"], "palms": [(70, 182, .55), (120, 190, .7), (338, 186, .6)],
               "silhouette": None},
    "dunes": {"sky": ("#CFE3E8", "#F6EBD3"), "sun": ("#FFF3C9", 90, 70, 26),
              "dunes": ["#EDCB93", "#E0B477"], "palms": [(250, 186, .62), (300, 192, .78)],
              "silhouette": None},
    "oasis": {"sky": ("#BFDCCB", "#F4EDD8"), "sun": ("#FFF0B8", 320, 64, 24),
              "dunes": ["#E3C891", "#D6B47A"], "palms": [(60, 186, .62), (105, 194, .8), (300, 190, .7), (345, 184, .55)],
              "silhouette": None, "water": True},
}


def farm_scene_svg(kind):
    sc = SCENES.get(kind, SCENES["sunset"])
    top, bottom = sc["sky"]
    sun_c, sx, sy, sr = sc["sun"]
    parts = [
        f'<defs><linearGradient id="sky{kind}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>',
        f'<rect width="400" height="220" fill="url(#sky{kind})"/>',
        f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{sun_c}"/>',
        f'<path d="M0,150 Q90,110 190,145 T400,132 L400,220 L0,220 Z" fill="{sc["dunes"][0]}"/>',
    ]
    for (x, y, s) in sc["palms"]:
        parts.append(mini_palm_group(x, y, s, sc["silhouette"]))
    parts.append(f'<path d="M0,190 Q120,160 230,188 T400,180 L400,220 L0,220 Z" fill="{sc["dunes"][1]}"/>')
    if sc.get("water"):
        parts.append('<ellipse cx="205" cy="202" rx="80" ry="9" fill="#8CC3C0"/>')
    return svg("".join(parts), 400, 220)


# ---------- little pictures for farmer updates ----------

UPDATE_ART = {
    "nametag": ("#F7E9C6", "tag"),
    "care": ("#DDEBF0", "drops"),
    "pollination": ("#FBEFD0", "pollen"),
    "baby": ("#E8F0DC", "baby"),
    "weaving": ("#F3E2CC", "basket"),
    "harvest": ("#F6E0C8", "dates"),
}


def update_svg(art):
    bg, extra = UPDATE_ART.get(art, ("#F7E9C6", ""))
    parts = [f'<rect width="300" height="200" fill="{bg}"/>',
             '<ellipse cx="150" cy="186" rx="120" ry="14" fill="#E9D8AE"/>']
    if extra == "baby":
        parts.append(f'<g transform="translate(150,190) scale(1.05) translate(-100,-166)">'
                     f'{shapes_to_svg(baby_palm_shapes(face=False)[1:])}</g>')
    else:
        parts.append(mini_palm_group(150, 188, 1.0))
    if extra == "tag":
        parts.append('<line x1="150" y1="128" x2="172" y2="140" stroke="#8A5A33" stroke-width="2"/>'
                     '<rect x="166" y="136" width="44" height="22" rx="5" fill="#fff" stroke="#C9A24A" stroke-width="2"/>'
                     '<line x1="174" y1="147" x2="202" y2="147" stroke="#3D5A3A" stroke-width="3" stroke-linecap="round"/>')
    elif extra == "drops":
        for (x, y) in [(70, 70), (90, 110), (220, 80), (240, 120), (60, 140)]:
            parts.append(f'<path d="M{x},{y} q6,10 0,14 q-6,-4 0,-14 z" fill="#5FA3C7"/>')
    elif extra == "pollen":
        for (x, y, r) in [(70, 60, 7), (230, 70, 9), (80, 130, 5), (240, 140, 6), (200, 40, 4)]:
            parts.append(f'<polygon points="{_fmt(_star(x, y, r, r / 3))}" fill="{GOLD}"/>')
    elif extra == "basket":
        parts.append('<path d="M196,150 h70 l-8,34 h-54 z" fill="#C99A5B"/>'
                     '<path d="M200,160 h62 M203,170 h56" stroke="#A87B40" stroke-width="3"/>'
                     '<path d="M206,150 q25,-30 50,0" fill="none" stroke="#A87B40" stroke-width="4"/>')
    elif extra == "dates":
        for (x, y) in [(60, 160), (72, 166), (84, 160), (66, 172), (78, 174)]:
            parts.append(f'<ellipse cx="{x}" cy="{y}" rx="6" ry="8" fill="{DATE_BROWN}"/>')
    return svg("".join(parts), 300, 200)


def date_fruit_svg(colour):
    return svg(
        f'<circle cx="60" cy="60" r="56" fill="#FBF3E1"/>'
        f'<ellipse cx="60" cy="64" rx="24" ry="34" fill="{colour}"/>'
        f'<ellipse cx="51" cy="50" rx="6" ry="13" fill="#ffffff" opacity=".28"/>'
        f'<path d="M52,32 q8,-10 16,0" fill="#7A5A2E"/>', 120, 120)


def confetti_svg(seed=7, w=400, h=260, n=40):
    """Confetti for the sides of a picture: the middle half is left clear."""
    rnd = random.Random(seed)
    colours = ["#E9A58F", "#7FB069", "#E7C75A", "#C9A24A", "#F0B6A8", "#5E9E4F"]
    parts = []
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        if w * .24 < x < w * .76:
            x = rnd.choice([rnd.uniform(0, w * .22), rnd.uniform(w * .78, w)])
        c = rnd.choice(colours)
        rot = rnd.uniform(0, 180)
        parts.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="9" height="5" rx="1.5" fill="{c}" '
                     f'transform="rotate({rot:.0f} {x:.0f} {y:.0f})"/>')
    return svg("".join(parts), w, h)


# ---------- pictures for the season's updates ----------
# Calm, flat illustrations in the brand colours. Designers can replace any of them with a
# real photo: assets/images/update_<key>.jpg (for example update_pollination.jpg).

def _x(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def _scene_bg(top="#F4E7CC", bottom="#FBF6EA", ground="#E7D3A8"):
    return (f'<defs><linearGradient id="jb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
            f'<rect width="400" height="240" fill="url(#jb)"/>'
            f'<path d="M0,176 Q110,150 220,170 T400,160 L400,240 L0,240 Z" fill="#EBDDBD"/>'
            f'<path d="M0,198 Q140,182 260,196 T400,192 L400,240 L0,240 Z" fill="{ground}"/>')


def _trunk_close(x=150, w=92):
    """A close-up of a palm trunk with its woven leaf-base pattern."""
    parts = [f'<rect x="{x}" y="0" width="{w}" height="240" fill="#A8743F"/>']
    for i, y in enumerate(range(-10, 240, 20)):
        off = 0 if i % 2 == 0 else w / 4
        for k in range(-1, 3):
            cx = x + off + k * w / 2
            parts.append(f'<path d="M{cx:.0f},{y + 20} L{cx + w / 4:.0f},{y} L{cx + w / 2:.0f},{y + 20}" '
                         f'fill="none" stroke="#8A5A33" stroke-width="3" stroke-linejoin="round"/>')
    parts.append(f'<rect x="{x - 2}" y="0" width="8" height="240" fill="#93602F" opacity=".5"/>'
                 f'<rect x="{x + w - 6}" y="0" width="8" height="240" fill="#93602F" opacity=".5"/>')
    return f'<g clip-path="url(#tc)"><clipPath id="tc"><rect x="{x}" y="0" width="{w}" height="240"/></clipPath>{"".join(parts)}</g>'


def _crown(cx=200, cy=70, scale=2.5, dates=None, flowers=False):
    """A palm crown seen from below, with optional date bunches or flower strands."""
    shapes = palm_shapes(backdrop=False, sun=False, ground=False, dates=False)
    body = shapes_to_svg(shapes)
    out = [f'<g transform="translate({cx},{cy}) scale({scale}) translate(-100,-74)">{body}</g>']
    if flowers:
        for dx in (-34, -12, 12, 34):
            x0, y0 = cx + dx * .6, cy + 24
            for j in range(7):
                out.append(f'<line x1="{x0}" y1="{y0}" x2="{x0 + dx * .5 + (j - 3) * 3:.0f}" y2="{y0 + 34 + (j % 3) * 6}" '
                           f'stroke="#F1E3B8" stroke-width="2.4" stroke-linecap="round"/>')
            out.append(f'<ellipse cx="{x0}" cy="{y0 + 4}" rx="6" ry="10" fill="#D9C07A"/>')
    if dates:
        for dx in (-40, 0, 40):
            x0, y0 = cx + dx, cy + 26
            out.append(f'<path d="M{cx},{cy + 14} Q{x0},{y0} {x0},{y0 + 10}" stroke="#C99A4B" stroke-width="3" fill="none"/>')
            for r in range(5):
                for c in range(-2 + r % 2, 3 - r % 2, 2):
                    out.append(f'<ellipse cx="{x0 + c * 5:.0f}" cy="{y0 + 14 + r * 9}" rx="4.6" ry="6" fill="{dates}"/>')
    return "".join(out)


def journey_svg(kind, name="", number="", colour="#C8923B"):
    W, H = 400, 240
    p = []
    if kind == "tag":
        p.append('<rect width="400" height="240" fill="#EFE3CA"/>')
        p.append(_trunk_close(150, 100))
        p.append('<path d="M200,64 C238,60 262,76 270,96" stroke="#6B4A2B" stroke-width="2.2" fill="none"/>')
        p.append('<g transform="rotate(8 300 120)"><rect x="246" y="92" width="118" height="64" rx="10" fill="#F6EBD3" '
                 'stroke="#C9A24A" stroke-width="2"/><circle cx="262" cy="124" r="5" fill="#EFE3CA" stroke="#C9A24A" stroke-width="2"/>'
                 f'<text x="276" y="120" font-family="Helvetica, Arial, sans-serif" font-size="17" font-weight="700" fill="#3D5A3A">{_x(name)[:12]}</text>'
                 f'<text x="276" y="141" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="#7A6A5A">{_x(number)}</text></g>')
        p.append('<path d="M196,58 C200,52 206,52 208,60" stroke="#6B4A2B" stroke-width="3" fill="none"/>')
    elif kind == "care":
        p.append(_scene_bg("#E5EEF0", "#F7F2E6"))
        p.append(mini_palm_group(150, 200, 1.05))
        p.append(mini_palm_group(318, 194, .72))
        p.append('<path d="M0,214 C90,206 160,222 250,212 S360,206 400,214 L400,226 C360,218 300,226 250,224 S90,218 0,226 Z" fill="#7FB3C4"/>')
    elif kind == "pollination":
        p.append(_scene_bg("#F3E7CC", "#FBF6EA"))
        p.append('<rect x="186" y="80" width="28" height="170" fill="#A8743F"/>')
        p.append(_crown(200, 70, 2.3, flowers=True))
        p.append('<g stroke="#6B4A2B" stroke-width="4" stroke-linecap="round"><line x1="240" y1="240" x2="214" y2="96"/>'
                 '<line x1="262" y1="240" x2="236" y2="96"/></g>')
        for y in range(110, 240, 22):
            t = (y - 96) / 144
            p.append(f'<line x1="{214 + 26 * t:.0f}" y1="{y}" x2="{236 + 26 * t:.0f}" y2="{y}" stroke="#6B4A2B" stroke-width="3"/>')
    elif kind in ("forming", "ripening", "harvest"):
        col = "#7FA650" if kind == "forming" else colour
        p.append(_scene_bg("#F4E5C6" if kind != "forming" else "#E9EEDB", "#FBF6EA"))
        p.append('<rect x="186" y="80" width="28" height="170" fill="#A8743F"/>')
        p.append(_crown(200, 70, 2.3, dates=col))
        if kind == "harvest":
            p.append('<path d="M262,170 h84 l-10,52 h-64 z" fill="#C99A5B"/>'
                     '<path d="M266,184 h76 M268,198 h72 M270,210 h68" stroke="#A87B40" stroke-width="3"/>'
                     + "".join(f'<ellipse cx="{x}" cy="{166 + (x % 3)}" rx="5" ry="6.5" fill="{colour}"/>' for x in range(276, 336, 9)))
    elif kind == "baby":
        p.append(_scene_bg("#E9EEDB", "#FBF6EA"))
        p.append(_trunk_close(58, 56))
        p.append(f'<g transform="translate(240,212) scale(1.15) translate(-100,-166)">{shapes_to_svg(baby_palm_shapes()[3:])}</g>')
        p.append('<ellipse cx="240" cy="214" rx="56" ry="9" fill="#B48D5C"/>')
        p.append('<line x1="300" y1="214" x2="300" y2="176" stroke="#6B4A2B" stroke-width="3"/>'
                 '<rect x="286" y="160" width="62" height="26" rx="6" fill="#F6EBD3" stroke="#C9A24A" stroke-width="2"/>'
                 f'<text x="317" y="178" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="12" '
                 f'font-weight="700" fill="#3D5A3A">{_x(name)[:9]}</text>')
    elif kind == "packed":
        p.append('<rect width="400" height="240" fill="#F1E6D0"/>')
        p.append('<path d="M110,96 L200,72 L290,96 L200,120 Z" fill="#E3C796"/>'
                 '<path d="M110,96 L200,120 L200,214 L110,190 Z" fill="#C99A5B"/>'
                 '<path d="M290,96 L200,120 L200,214 L290,190 Z" fill="#B5864A"/>')
        p.append('<path d="M128,103 L200,122 L272,103 L200,84 Z" fill="#7A3B22" opacity=".25"/>')
        for i, x in enumerate(range(150, 255, 11)):
            p.append(f'<ellipse cx="{x}" cy="{100 + (i % 3) * 4}" rx="5" ry="6.5" fill="{colour}"/>')
        p.append('<rect x="214" y="140" width="62" height="34" rx="4" fill="#F6EBD3" transform="skewY(-15) translate(0,58)"/>'
                 '<text x="245" y="219" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9" '
                 'font-weight="700" fill="#3D5A3A" transform="skewY(-15) translate(0,0)">THAMRA</text>')
    elif kind == "delivery":
        p.append(_scene_bg("#F3E7CC", "#FBF6EA", "#D9D2C2"))
        p.append('<rect x="0" y="200" width="400" height="40" fill="#CFC6B3"/>'
                 '<line x1="0" y1="220" x2="400" y2="220" stroke="#fff" stroke-width="3" stroke-dasharray="18 14"/>')
        p.append('<rect x="120" y="130" width="120" height="64" rx="6" fill="#3D5A3A"/>'
                 '<path d="M240,148 h40 l22,22 v24 h-62 z" fill="#4C6E47"/><path d="M248,154 h28 l14,14 h-42 z" fill="#CFE0E6"/>'
                 '<circle cx="150" cy="198" r="13" fill="#2B2420"/><circle cx="150" cy="198" r="5" fill="#CFC6B3"/>'
                 '<circle cx="270" cy="198" r="13" fill="#2B2420"/><circle cx="270" cy="198" r="5" fill="#CFC6B3"/>'
                 '<text x="180" y="168" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="14" '
                 'font-weight="700" fill="#F6EBD3">THAMRA</text>')
        p.append(mini_palm_group(60, 196, .55))
        p.append(mini_palm_group(350, 192, .45))
    elif kind == "pickup":
        p.append(_scene_bg("#F4E2C2", "#FBF6EA"))
        p.append(mini_palm_group(70, 198, .8))
        p.append(mini_palm_group(340, 196, .75))
        p.append('<rect x="150" y="110" width="12" height="96" fill="#8A5A33"/><rect x="238" y="110" width="12" height="96" fill="#8A5A33"/>'
                 '<path d="M144,110 Q200,84 256,110" stroke="#8A5A33" stroke-width="8" fill="none"/>'
                 '<path d="M178,168 h44 v34 h-44 z" fill="#C99A5B"/><path d="M178,168 l22,-10 l22,10" fill="#E3C796"/>')
    elif kind == "gahwa":
        p.append('<rect width="400" height="240" fill="#EFE3CA"/><rect y="170" width="400" height="70" fill="#C99A5B"/>'
                 '<path d="M0,170 h400" stroke="#A87B40" stroke-width="3"/>')
        # dallah (coffee pot)
        p.append('<path d="M150,168 q-6,-40 10,-62 q6,-10 0,-18 h30 q-6,8 0,18 q16,22 10,62 z" fill="#C9A24A"/>'
                 '<path d="M158,88 q17,-16 34,0" fill="#B48A33"/><circle cx="175" cy="76" r="6" fill="#B48A33"/>'
                 '<path d="M203,118 q30,-6 42,-34 l6,4 q-12,36 -46,42 z" fill="#B48A33"/>'
                 '<path d="M146,130 q-22,6 -14,30" stroke="#B48A33" stroke-width="6" fill="none"/>')
        # finjan cups and a plate of dates
        for x in (250, 282):
            p.append(f'<path d="M{x},152 h24 l-4,18 h-16 z" fill="#FBF6EA" stroke="#C9A24A" stroke-width="2"/>')
        p.append('<ellipse cx="320" cy="198" rx="58" ry="12" fill="#FBF6EA"/>')
        for i, x in enumerate(range(286, 356, 12)):
            p.append(f'<ellipse cx="{x}" cy="{193 - (i % 2) * 4}" rx="6" ry="8" fill="#9A5A2C"/>')
    elif kind == "drip":
        p.append(_scene_bg("#E5EEF0", "#F7F2E6"))
        for x, sc in ((90, .8), (200, 1.0), (310, .8)):
            p.append(mini_palm_group(x, 204, sc))
        p.append('<path d="M20,214 H380" stroke="#3B3B3B" stroke-width="4"/>')
        for x in (90, 200, 310):
            p.append(f'<circle cx="{x + 16}" cy="214" r="4" fill="#3B3B3B"/>'
                     f'<path d="M{x + 16},220 q-4,8 0,12 q4,-4 0,-12 z" fill="#5FA3C7"/>'
                     f'<ellipse cx="{x + 14}" cy="232" rx="20" ry="4" fill="#9DB9A0" opacity=".6"/>')
    else:
        p.append(_scene_bg())
        p.append(mini_palm_group(200, 200, 1.1))
    return svg("".join(p), W, H)
