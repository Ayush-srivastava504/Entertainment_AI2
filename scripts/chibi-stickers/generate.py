"""
Chibi anime girl sticker set (original artwork, vector).

Draws 12 chibi girls as SVG from shared parts (hair styles, eyes, mouths,
arm poses, effects), wraps each in a white die-cut sticker border and writes
<name>.svg into the output folder. render.py turns them into 512x512
transparent PNGs.

Usage: python scripts/chibi-stickers/generate.py <out-dir>
"""

import sys
from pathlib import Path

INK = "#3d2b3d"
SKIN = "#ffe6d8"
SKIN_SHADE = "#f6c7b4"
BLUSH = "#ff8fab"
W = 512


# ---------------------------------------------------------------- helpers

def heart_path(cx, cy, s):
    """Heart centred on (cx, cy), roughly s wide."""
    k = s / 100
    p = lambda x, y: f"{cx + x * k:.1f},{cy + y * k:.1f}"
    return (f"M{p(0, 35)} C{p(-60, -5)} {p(-45, -55)} {p(0, -25)} "
            f"C{p(45, -55)} {p(60, -5)} {p(0, 35)} Z")


def heart(cx, cy, s, fill="#ff4d7d", rot=0):
    return (f'<path d="{heart_path(cx, cy, s)}" fill="{fill}" stroke="{INK}" stroke-width="5" '
            f'stroke-linejoin="round" transform="rotate({rot} {cx} {cy})"/>'
            f'<ellipse cx="{cx - s * 0.18:.1f}" cy="{cy - s * 0.12:.1f}" rx="{s * 0.08:.1f}" ry="{s * 0.05:.1f}" '
            f'fill="#fff" opacity=".8" transform="rotate({rot - 35} {cx} {cy})"/>')


def sparkle(cx, cy, r, fill="#ffd84d"):
    i = r * 0.28
    d = (f"M{cx},{cy - r} Q{cx + i},{cy - i} {cx + r},{cy} Q{cx + i},{cy + i} {cx},{cy + r} "
         f"Q{cx - i},{cy + i} {cx - r},{cy} Q{cx - i},{cy - i} {cx},{cy - r} Z")
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'


def drop(cx, cy, s, fill="#7cc8ff"):
    d = f"M{cx},{cy - s} C{cx + s * .9},{cy - s * .1} {cx + s * .7},{cy + s * .75} {cx},{cy + s * .75} " \
        f"C{cx - s * .7},{cy + s * .75} {cx - s * .9},{cy - s * .1} {cx},{cy - s} Z"
    return (f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
            f'<ellipse cx="{cx - s * .22:.1f}" cy="{cy + s * .2:.1f}" rx="{s * .12:.1f}" ry="{s * .2:.1f}" fill="#fff" opacity=".85"/>')


def text(x, y, s, size, fill, rot=0, anchor="middle"):
    style = ("font-family:'Arial Rounded MT Bold','Segoe UI Black','Arial Black',sans-serif;"
             "font-weight:900;paint-order:stroke;stroke-linejoin:round")
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'stroke="{INK}" stroke-width="{size * 0.16:.1f}" style="{style}" '
            f'transform="rotate({rot} {x} {y})">{s}</text>')


def limb(points, color=SKIN, width=22):
    """A rounded limb with an ink outline: thick ink stroke, then colour on top."""
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width + 10}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def hand(x, y, r=17):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SKIN}" stroke="{INK}" stroke-width="5"/>'


# ---------------------------------------------------------------- hair

def hair_back(style, c, dark):
    o = f'fill="{c}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"'
    if style == "long":
        return (f'<path d="M104,215 C84,44 428,44 408,215 C412,300 430,370 418,420 '
                f'Q388,440 360,410 L344,300 L168,300 L152,410 Q124,440 94,420 C82,370 100,300 104,215 Z" {o}/>')
    if style == "bob":
        return (f'<path d="M106,215 C84,44 428,44 406,215 C410,270 412,320 396,345 '
                f'Q360,352 344,320 L168,320 Q152,352 116,345 C100,320 102,270 106,215 Z" {o}/>')
    if style == "twintails":
        tails = ""
        for side in (-1, 1):
            x = 256 + side * 150
            tails += (f'<path d="M{x},150 C{x + side * 85},170 {x + side * 95},300 {x + side * 55},400 '
                      f'Q{x + side * 40},430 {x + side * 20},405 C{x + side * 45},320 {x + side * 20},240 {x - side * 10},190 Z" {o}/>')
            tails += f'<circle cx="{x + side * 4}" cy="158" r="17" fill="{dark}" stroke="{INK}" stroke-width="5"/>'
        return tails + f'<path d="M108,215 C84,44 428,44 404,215 L404,300 L108,300 Z" {o}/>'
    if style == "bun":
        return (f'<circle cx="256" cy="56" r="48" {o}/>'
                f'<path d="M236,40 Q256,26 276,40" fill="none" stroke="{dark}" stroke-width="6" stroke-linecap="round"/>'
                f'<path d="M108,215 C84,44 428,44 404,215 L404,300 L108,300 Z" {o}/>')
    if style == "ponytail":
        return (f'<path d="M360,120 C460,110 470,250 440,360 Q430,395 405,380 C430,300 420,200 350,170 Z" {o}/>'
                f'<circle cx="372" cy="128" r="16" fill="{dark}" stroke="{INK}" stroke-width="5"/>'
                f'<path d="M108,215 C84,44 428,44 404,215 L404,300 L108,300 Z" {o}/>')
    raise ValueError(style)


def hair_front(c, light):
    o = f'fill="{c}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"'
    # Soft, curved strands: each tip is reached by a curve that sweeps in
    # from the side, so the fringe reads as hair instead of a zigzag.
    tips = [(390, 236), (352, 200), (304, 192), (256, 200), (208, 192), (160, 200), (122, 236)]
    valleys = [(372, 150), (330, 140), (282, 146), (230, 146), (182, 140), (140, 150)]
    d = "M102,236 C76,28 436,28 410,236 L390,236"
    for i, (vx, vy) in enumerate(valleys):
        tx, ty = tips[i]
        nx, ny = tips[i + 1]
        d += f" Q{tx - 4},{(ty + vy) / 2:.0f} {vx},{vy} Q{nx + 6},{(ny + vy) / 2 - 6:.0f} {nx},{ny}"
    bangs = d + " Z"
    locks = ("M106,200 Q92,280 132,326 Q144,266 156,212 Z", "M406,200 Q420,280 380,326 Q368,266 356,212 Z")
    shine = (f'<path d="M168,112 Q196,92 232,86" fill="none" stroke="{light}" stroke-width="10" stroke-linecap="round"/>'
             f'<path d="M280,86 Q316,92 344,112" fill="none" stroke="{light}" stroke-width="10" stroke-linecap="round"/>'
             f'<path d="M252,84 L258,84" stroke="{light}" stroke-width="10" stroke-linecap="round"/>')
    return (f'<path d="{bangs}" {o}/>' + "".join(f'<path d="{d}" {o}/>' for d in locks) + shine)


# ---------------------------------------------------------------- face

EYE_L, EYE_R, EYE_Y = 198, 314, 252


def eye_open(x, iris, look=0, big=False):
    rx, ry = (32, 41) if big else (30, 38)
    y = EYE_Y
    gid = f"g{x}{iris[1:]}"
    lash = (f'<path d="M{x - rx - 6},{y - ry + 10} Q{x},{y - ry - 14} {x + rx + 6},{y - ry + 10}" '
            f'fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
    flick_dir = -1 if x < 256 else 1
    fx = x + flick_dir * (rx + 4)
    flick = f'<path d="M{fx},{y - ry + 12} l{flick_dir * 12},-8" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    hl = (f'<circle cx="{x - 9 + look}" cy="{y - 14}" r="{11 if big else 9}" fill="#fff"/>'
          f'<circle cx="{x + 10 + look}" cy="{y + 13}" r="{5 if big else 4}" fill="#fff"/>')
    if big:
        hl += f'<circle cx="{x + 12 + look}" cy="{y - 6}" r="4" fill="#fff"/>'
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{INK}"/><stop offset=".55" stop-color="{iris}"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient></defs>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse cx="{x + look}" cy="{y + 3}" rx="{rx - 6}" ry="{ry - 5}" fill="url(#{gid})"/>'
            f'<ellipse cx="{x + look}" cy="{y + 4}" rx="{rx * .38:.1f}" ry="{ry * .42:.1f}" fill="{INK}"/>'
            + hl + lash + flick)


def eye_closed_happy(x):
    return f'<path d="M{x - 28},{EYE_Y + 8} Q{x},{EYE_Y - 26} {x + 28},{EYE_Y + 8}" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'


def eye_laugh(x):
    s = 1 if x < 256 else -1
    return (f'<path d="M{x - 22 * s},{EYE_Y - 18} L{x + 20 * s},{EYE_Y} L{x - 22 * s},{EYE_Y + 18}" '
            f'fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')


def eye_sleepy(x):
    return (f'<path d="M{x - 28},{EYE_Y} Q{x},{EYE_Y + 16} {x + 28},{EYE_Y}" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M{x - 30},{EYE_Y + 2} l-8,6 M{x + 30},{EYE_Y + 2} l8,6" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')


def eye_shocked(x):
    return (f'<ellipse cx="{x}" cy="{EYE_Y}" rx="30" ry="38" fill="#fff" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="{x}" cy="{EYE_Y + 2}" r="8" fill="{INK}"/>')


def eye_heart(x):
    return heart(x, EYE_Y + 2, 74, "#ff3b6b")


def eye_smug(x, iris):
    y = EYE_Y
    return (eye_open(x, iris, look=6)
            + f'<path d="M{x - 40},{y - 52} L{x + 40},{y - 52} L{x + 40},{y - 6} Q{x},{y - 18} {x - 40},{y - 6} Z" fill="{SKIN}"/>'
            + f'<path d="M{x - 36},{y - 6} Q{x},{y - 20} {x + 36},{y - 6}" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')


def brows(kind):
    if kind == "angry":
        return (f'<path d="M160,206 L226,226 M352,206 L286,226" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>')
    if kind == "sad":
        return (f'<path d="M168,222 L222,204 M344,222 L290,204" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    if kind == "smug":
        return (f'<path d="M168,208 Q196,198 224,208 M290,200 Q318,186 346,196" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    return ""


def blush(lines=False, strong=False):
    op = ".85" if strong else ".6"
    out = "".join(f'<ellipse cx="{x}" cy="300" rx="26" ry="13" fill="{BLUSH}" opacity="{op}"/>' for x in (168, 344))
    if lines:
        for x in (168, 344):
            out += "".join(f'<path d="M{x + dx - 5},{306} l9,-14" stroke="#e0607f" stroke-width="4" stroke-linecap="round"/>' for dx in (-12, 0, 12))
    return out


def mouth(kind):
    if kind == "cat":
        return f'<path d="M238,302 Q247,314 256,304 Q265,314 274,302" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    if kind == "smile":
        return f'<path d="M240,304 Q256,320 272,304" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    if kind == "open":
        return (f'<path d="M230,298 Q256,300 282,298 Q280,340 256,342 Q232,340 230,298 Z" fill="#9c2f4c" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
                f'<path d="M240,330 Q256,318 272,330 Q264,340 256,340 Q248,340 240,330 Z" fill="#ff7d93"/>')
    if kind == "pout":
        return (f'<path d="M244,312 Q250,302 256,310 Q262,302 268,312" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M150,286 Q140,300 152,316 M362,286 Q372,300 360,316" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" opacity=".5"/>')
    if kind == "o":
        return f'<ellipse cx="256" cy="314" rx="14" ry="18" fill="#9c2f4c" stroke="{INK}" stroke-width="6"/>'
    if kind == "wail":
        return (f'<path d="M226,326 Q256,282 286,326 Q256,336 226,326 Z" fill="#9c2f4c" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
                f'<path d="M240,328 Q256,316 272,328" fill="#ff7d93"/>')
    if kind == "wobble":
        return f'<path d="M238,314 q6,-8 12,0 q6,8 12,0 q6,-8 12,0" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    if kind == "smirk":
        return f'<path d="M236,306 Q262,318 278,298" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    if kind == "sleep":
        return f'<ellipse cx="258" cy="310" rx="8" ry="6" fill="#9c2f4c" stroke="{INK}" stroke-width="5"/>'
    raise ValueError(kind)


# ---------------------------------------------------------------- body + arms

def body(dress, accent):
    return (
        limb([(226, 430), (224, 462)], SKIN, 22) + limb([(286, 430), (288, 462)], SKIN, 22)
        + f'<ellipse cx="220" cy="470" rx="22" ry="13" fill="{accent}" stroke="{INK}" stroke-width="5"/>'
        + f'<ellipse cx="292" cy="470" rx="22" ry="13" fill="{accent}" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M206,318 Q196,390 172,440 Q256,462 340,440 Q316,390 306,318 Z" fill="{dress}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
        + f'<path d="M186,420 Q256,440 326,420" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".7"/>'
        + f'<path d="M214,326 L256,366 L298,326 Z" fill="#fff" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<path d="M256,360 L228,346 L230,378 Z M256,360 L284,346 L282,378 Z" fill="{accent}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<circle cx="256" cy="362" r="8" fill="{accent}" stroke="{INK}" stroke-width="5"/>'
    )


def arms(pose):
    if pose == "down":
        return limb([(212, 340), (186, 404)]) + hand(184, 410) + limb([(300, 340), (326, 404)]) + hand(328, 410)
    if pose == "wave":
        return (limb([(212, 340), (186, 404)]) + hand(184, 410)
                + limb([(302, 340), (360, 316), (392, 262)]) + hand(396, 254, 20)
                + f'<path d="M424,236 q14,10 8,28 M432,212 q24,18 14,50" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    if pose == "cheeks":
        return limb([(212, 340), (176, 330)]) + hand(170, 318, 20) + limb([(300, 340), (336, 330)]) + hand(342, 318, 20)
    if pose == "front":
        return limb([(212, 340), (236, 392)]) + limb([(300, 340), (276, 392)]) + hand(240, 396) + hand(272, 396)
    if pose == "thumb":
        return (limb([(212, 340), (186, 404)]) + hand(184, 410)
                + limb([(302, 342), (356, 360)]) + hand(370, 360, 21)
                + f'<path d="M366,346 Q366,312 382,316 Q392,320 386,346" fill="{SKIN}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    if pose == "fists":
        return limb([(212, 340), (192, 380)]) + hand(190, 388) + limb([(300, 340), (320, 380)]) + hand(322, 388)
    raise ValueError(pose)


# ---------------------------------------------------------------- characters

HAIR = {
    "pink": ("#ff9ec7", "#e86ea6", "#ffd3e6"),
    "blue": ("#7fb6ff", "#4f86e0", "#cfe3ff"),
    "red": ("#ff6f61", "#d6453a", "#ffc0b8"),
    "purple": ("#a78bfa", "#7c5bd6", "#ddd2ff"),
    "blonde": ("#ffd66b", "#e8ac2c", "#fff1c2"),
    "brown": ("#a86b4c", "#7c4a31", "#dcae94"),
    "black": ("#3f3a52", "#25212f", "#8d87a6"),
    "mint": ("#6fdcbf", "#3fb397", "#c8f5e8"),
    "silver": ("#d6dbe6", "#9aa3b8", "#ffffff"),
    "orange": ("#ffa24c", "#e07818", "#ffd9b0"),
    "lilac": ("#e3a6ff", "#b46ee0", "#f6deff"),
    "teal": ("#4fc3d9", "#2a93ab", "#bff0f8"),
}


def girl(hair, style, iris, dress, accent, eyes, mouth_kind, pose="down", brow="", blush_kind="soft",
         behind="", front="", over="", hat=""):
    c, dark, light = HAIR[hair]
    if eyes == "open":
        face_eyes = eye_open(EYE_L, iris) + eye_open(EYE_R, iris)
    elif eyes == "big":
        face_eyes = eye_open(EYE_L, iris, big=True) + eye_open(EYE_R, iris, big=True)
    elif eyes == "look":
        face_eyes = eye_open(EYE_L, iris, look=-8) + eye_open(EYE_R, iris, look=-8)
    elif eyes == "wink":
        face_eyes = eye_open(EYE_L, iris) + eye_closed_happy(EYE_R)
    elif eyes == "smug":
        face_eyes = eye_smug(EYE_L, iris) + eye_smug(EYE_R, iris)
    else:
        fn = {"happy": eye_closed_happy, "laugh": eye_laugh, "sleepy": eye_sleepy,
              "shocked": eye_shocked, "heart": eye_heart}[eyes]
        face_eyes = fn(EYE_L) + fn(EYE_R)
    bl = {"soft": blush(), "lines": blush(lines=True, strong=True), "none": ""}[blush_kind]
    head = (f'<ellipse cx="256" cy="210" rx="146" ry="128" fill="{SKIN}" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M150,262 Q160,318 214,334" fill="none" stroke="{SKIN_SHADE}" stroke-width="8" stroke-linecap="round" opacity=".7"/>')
    return (behind + hair_back(style, c, dark) + body(dress, accent) + head + bl + face_eyes
            + brows(brow) + mouth(mouth_kind) + hair_front(c, light) + hat + arms(pose) + front + over)


def anger_vein(cx, cy):
    return "".join(
        f'<path d="M{cx + dx},{cy + dy} q{qx},{qy} {ex},{ey}" fill="none" stroke="#ff3355" stroke-width="9" stroke-linecap="round"/>'
        for dx, dy, qx, qy, ex, ey in ((-6, -26, 6, 14, 2, 22), (26, -6, -14, 6, -22, 2),
                                        (6, 26, -6, -14, -2, -22), (-26, 6, 14, -6, 22, -2)))


def zzz():
    return (text(410, 120, "Z", 54, "#a78bfa", 12) + text(448, 78, "z", 40, "#a78bfa", 12)
            + text(476, 46, "z", 30, "#a78bfa", 12))


def tears_stream():
    out = ""
    for x in (EYE_L, EYE_R):
        d = f"M{x - 18},{EYE_Y + 30} C{x - 22},{EYE_Y + 80} {x - 12},{EYE_Y + 110} {x - 26},{EYE_Y + 150}"
        out += (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="#8fd3ff" stroke-width="13" stroke-linecap="round"/>')
    return out


def nightcap(color):
    return (f'<path d="M140,150 Q200,20 330,60 Q400,80 430,150 Q300,110 140,150 Z" fill="{color}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M330,60 Q420,70 440,170" fill="none" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="442" cy="182" r="22" fill="#fff" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M132,152 Q290,100 436,152" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M132,152 Q290,100 436,152" fill="none" stroke="{INK}" stroke-width="4" stroke-dasharray="1 20" stroke-linecap="round"/>')


def moon(cx, cy):
    return (f'<path d="M{cx + 10},{cy - 40} A42,42 0 1,0 {cx + 22},{cy + 38} A34,34 0 1,1 {cx + 10},{cy - 40} Z" '
            f'fill="#ffe27a" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')


def boba(cx, cy):
    return (f'<path d="M{cx - 34},{cy - 40} L{cx + 34},{cy - 40} L{cx + 26},{cy + 46} Q{cx},{cy + 54} {cx - 26},{cy + 46} Z" '
            f'fill="#f3d9c0" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M{cx - 36},{cy - 40} Q{cx},{cy - 64} {cx + 36},{cy - 40} Z" fill="#fff" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{cx + 8},{cy - 52} L{cx + 22},{cy - 96}" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{cx + 8},{cy - 52} L{cx + 22},{cy - 96}" stroke="#ff8fab" stroke-width="8" stroke-linecap="round"/>'
            + "".join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="7" fill="{INK}"/>' for dx, dy in ((-14, 30), (0, 36), (14, 30), (-6, 18), (10, 16))))


STICKERS = {
    "chibi-happy-wave-hi": dict(
        g=dict(hair="pink", style="twintails", iris="#ff5ca8", dress="#8fd3ff", accent="#ff5ca8",
               eyes="happy", mouth_kind="open", pose="wave",
               over=text(110, 96, "Hi!", 78, "#ff5ca8", -10) + sparkle(462, 380, 18) + sparkle(60, 300, 14))),
    "chibi-heart-eyes-love": dict(
        g=dict(hair="lilac", style="long", iris="#c06cff", dress="#ffd1e3", accent="#ff4d7d",
               eyes="heart", mouth_kind="open", pose="cheeks", blush_kind="lines",
               over=heart(92, 110, 58, rot=-18) + heart(436, 96, 46, rot=16) + heart(452, 300, 34, rot=10) + heart(64, 330, 30, rot=-12))),
    "chibi-crying-tears": dict(
        g=dict(hair="blue", style="bob", iris="#3d7bff", dress="#fff4b8", accent="#3d7bff",
               eyes="happy", mouth_kind="wail", brow="sad", blush_kind="soft", pose="fists",
               front=tears_stream(), over=drop(96, 150, 26) + drop(420, 140, 22) + drop(446, 230, 16))),
    "chibi-angry-pout": dict(
        g=dict(hair="red", style="ponytail", iris="#ff3b3b", dress="#2f2f44", accent="#ff3b3b",
               eyes="open", mouth_kind="pout", brow="angry", blush_kind="soft", pose="fists",
               over=anger_vein(420, 70) + f'<path d="M70,160 q-18,-30 6,-50 M54,200 q-28,-20 -10,-48" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')),
    "chibi-sleepy-good-night": dict(
        g=dict(hair="purple", style="long", iris="#7c5bd6", dress="#c9b8ff", accent="#7c5bd6",
               eyes="sleepy", mouth_kind="sleep", pose="front", blush_kind="soft",
               hat=nightcap("#7c5bd6"), over=zzz() + moon(66, 96) + text(256, 505, "Good night", 52, "#7c5bd6"))),
    "chibi-shocked-surprised": dict(
        g=dict(hair="blonde", style="twintails", iris="#e8ac2c", dress="#ff9ec7", accent="#e8ac2c",
               eyes="shocked", mouth_kind="o", pose="cheeks", blush_kind="none",
               over=text(420, 110, "!?", 96, "#ffb020", 12) + drop(96, 196, 24) + drop(70, 260, 16)
               + f'<path d="M150,64 l-14,-28 M190,46 l-4,-30 M232,40 l4,-30" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')),
    "chibi-laughing-lol": dict(
        g=dict(hair="brown", style="bun", iris="#7c4a31", dress="#b8f0d8", accent="#ff7a59",
               eyes="laugh", mouth_kind="open", pose="fists", blush_kind="soft",
               over=text(106, 120, "LOL", 70, "#ff7a59", -12) + drop(440, 200, 16, "#8fd3ff") + drop(84, 230, 14, "#8fd3ff")
               + f'<path d="M420,120 q20,-6 30,10 M432,90 q28,-10 42,14" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')),
    "chibi-shy-blush": dict(
        g=dict(hair="black", style="long", iris="#8b6cff", dress="#ffffff", accent="#ff8fab",
               eyes="look", mouth_kind="wobble", pose="front", blush_kind="lines",
               over=f'<path d="M418,120 q16,-8 26,6 q10,14 -6,26" fill="none" stroke="#ff8fab" stroke-width="6" stroke-linecap="round"/>'
               + heart(446, 210, 30, "#ffb3c7", 12) + sparkle(78, 120, 14, "#ffd1e3"))),
    "chibi-thumbs-up-ok": dict(
        g=dict(hair="mint", style="ponytail", iris="#20a080", dress="#ffe08a", accent="#20a080",
               eyes="wink", mouth_kind="open", pose="thumb", blush_kind="soft",
               over=text(110, 104, "OK!", 76, "#20a080", -8) + sparkle(452, 270, 20) + sparkle(470, 200, 12))),
    "chibi-thank-you-heart": dict(
        g=dict(hair="orange", style="bob", iris="#e07818", dress="#ffe6f0", accent="#ff4d7d",
               eyes="happy", mouth_kind="cat", pose="front", blush_kind="soft",
               front=heart(256, 392, 104, "#ff4d7d"),
               over=text(256, 70, "Thank you", 60, "#ff4d7d") + sparkle(74, 210, 14) + sparkle(444, 214, 14))),
    "chibi-sorry-puppy-eyes": dict(
        g=dict(hair="silver", style="twintails", iris="#5aa0ff", dress="#b6d8ff", accent="#5aa0ff",
               eyes="big", mouth_kind="wobble", brow="sad", pose="front", blush_kind="soft",
               over=text(256, 505, "Sorry...", 56, "#5aa0ff") + drop(430, 170, 20) + drop(84, 190, 14))),
    "chibi-smug-boba": dict(
        g=dict(hair="teal", style="bun", iris="#2a93ab", dress="#ffd1a8", accent="#2a93ab",
               eyes="smug", mouth_kind="smirk", brow="smug", pose="front", blush_kind="soft",
               front=boba(256, 404), over=sparkle(440, 110, 22) + sparkle(470, 170, 12) + sparkle(70, 150, 16))),
}


def wrap(art):
    """Die-cut sticker: white border around the art's silhouette plus a soft shadow."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="-10 -10 532 532">
<defs>
  <filter id="diecut" x="-10%" y="-10%" width="120%" height="120%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="11" result="grow"/>
    <feFlood flood-color="#ffffff"/>
    <feComposite in2="grow" operator="in" result="border"/>
    <feGaussianBlur in="grow" stdDeviation="5" result="blur"/>
    <feOffset in="blur" dy="4" result="off"/>
    <feFlood flood-color="#3d2b3d" flood-opacity=".28"/>
    <feComposite in2="off" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="border"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<g filter="url(#diecut)">{art}</g>
</svg>'''


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "chibi-out")
    out.mkdir(parents=True, exist_ok=True)
    for name, spec in STICKERS.items():
        (out / f"{name}.svg").write_text(wrap(girl(**spec["g"])), encoding="utf-8")
    print(f"wrote {len(STICKERS)} SVGs to {out}")


if __name__ == "__main__":
    main()
