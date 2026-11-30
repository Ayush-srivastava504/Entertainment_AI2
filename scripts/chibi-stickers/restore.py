"""
Replacement art for the 108 old stickers that exist only in the restricted
Supabase bucket (see docs/SEO.md). Each one is redrawn as a chibi sticker
under its OLD filename, so the old /stickers/<set> and /gif/original-<name>
URLs show an image again instead of redirecting. Character sets are chibi
fan art drawn from each heroine's colours (no logos or symbols).

Also writes descriptions.json: {"original-<name>": {alt, description}} for
lib/data/sticker-descriptions.json, written from what each drawing shows.

Usage: python scripts/chibi-stickers/restore.py <out-dir>
       python scripts/chibi-stickers/render.py <out-dir> <png-dir>
"""

import json
import sys
from pathlib import Path

import generate as g
from generate import INK, SKIN, drop, girl, hand, heart, limb, sparkle, text, wrap, zzz, anger_vein, boba

g.HAIR.update({
    "darkgreen": ("#4f8a68", "#2f6248", "#b6e0c6"),
    "hotpink": ("#ff7ac8", "#e04aa2", "#ffd0ec"),
    "plum": ("#5b4680", "#3b2b5c", "#b9a6dc"),
    "skyblue": ("#8fd0ff", "#58a8e6", "#e0f3ff"),
    "ginger": ("#ff8a3d", "#d8641c", "#ffd2b0"),
    "darkbrown": ("#6b4632", "#4a2e20", "#b08a74"),
})

# ---------------------------------------------------------------- extra poses

_base_arms = g.arms


def arms(pose):
    if pose == "none":
        return ""
    if pose == "peace":
        return (limb([(212, 340), (186, 404)]) + hand(184, 410)
                + limb([(302, 340), (352, 320), (378, 284)])
                + limb([(372, 266), (360, 222)], SKIN, 11) + limb([(390, 266), (404, 224)], SKIN, 11)
                + hand(382, 276, 19))
    if pose == "mouth":
        return (limb([(212, 340), (232, 318)]) + hand(238, 314, 18)
                + limb([(300, 340), (280, 318)]) + hand(274, 314, 18))
    if pose == "crossed":
        return limb([(210, 338), (288, 382)]) + hand(292, 384) + limb([(302, 338), (224, 382)]) + hand(220, 384)
    if pose == "think":
        return (limb([(212, 340), (186, 404)]) + hand(184, 410)
                + limb([(302, 342), (322, 352), (304, 330)]) + hand(300, 324, 18))
    if pose == "point":
        return (limb([(212, 340), (186, 404)]) + hand(184, 410)
                + limb([(302, 340), (368, 330)]) + limb([(386, 322), (420, 304)], SKIN, 11) + hand(376, 328, 19))
    return _base_arms(pose)


g.arms = arms

# ---------------------------------------------------------------- extra hair

_base_hair_back = g.hair_back


def hair_back(style, c, dark):
    if style == "twinbuns":
        o = f'fill="{c}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"'
        return (f'<circle cx="146" cy="84" r="46" {o}/><circle cx="366" cy="84" r="46" {o}/>'
                f'<path d="M126,70 q20,-14 40,0 M346,70 q20,-14 40,0" fill="none" stroke="{dark}" stroke-width="6" stroke-linecap="round"/>'
                f'<path d="M108,215 C84,44 428,44 404,215 L404,300 L108,300 Z" {o}/>')
    return _base_hair_back(style, c, dark)


g.hair_back = hair_back

# ---------------------------------------------------------------- accessories (worn)

S = f'stroke="{INK}" stroke-width="5" stroke-linejoin="round"'


def flower(cx, cy, r, color, centre="#fff6c2"):
    petals = "".join(f'<circle cx="{cx + r * dx:.1f}" cy="{cy + r * dy:.1f}" r="{r * .62:.1f}" fill="{color}" {S}/>'
                     for dx, dy in ((0, -1), (.95, -.31), (.59, .81), (-.59, .81), (-.95, -.31)))
    return petals + f'<circle cx="{cx}" cy="{cy}" r="{r * .5:.1f}" fill="{centre}" {S}/>'


def bow(cx, cy, s, color):
    k = s / 100
    return (f'<path d="M{cx},{cy} L{cx - 60 * k},{cy - 36 * k} Q{cx - 74 * k},{cy} {cx - 60 * k},{cy + 36 * k} Z" fill="{color}" {S}/>'
            f'<path d="M{cx},{cy} L{cx + 60 * k},{cy - 36 * k} Q{cx + 74 * k},{cy} {cx + 60 * k},{cy + 36 * k} Z" fill="{color}" {S}/>'
            f'<circle cx="{cx}" cy="{cy}" r="{14 * k:.1f}" fill="{color}" {S}/>')


def headband(cloth):
    """Cloth hairband with a plain metal plate (no symbol)."""
    d = "M112,156 Q256,92 400,156"
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{cloth}" stroke-width="20" stroke-linecap="round"/>'
            f'<rect x="206" y="100" width="100" height="40" rx="9" fill="#d4dae4" {S}/>'
            f'<circle cx="218" cy="120" r="4" fill="{INK}"/><circle cx="294" cy="120" r="4" fill="{INK}"/>'
            f'<path d="M232,110 L280,110" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"/>')


def straw_hat(cx=256, cy=96, s=1.0, crown="#f5d77a", band="#e8434f"):
    rx, ry = 196 * s, 40 * s
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{crown}" {S}/>'
            f'<path d="M{cx - 96 * s:.0f},{cy} C{cx - 96 * s:.0f},{cy - 92 * s:.0f} {cx + 96 * s:.0f},{cy - 92 * s:.0f} {cx + 96 * s:.0f},{cy} Z" fill="{crown}" {S}/>'
            f'<path d="M{cx - 94 * s:.0f},{cy - 8 * s:.0f} Q{cx},{cy - 30 * s:.0f} {cx + 94 * s:.0f},{cy - 8 * s:.0f}" fill="none" stroke="{band}" stroke-width="{16 * s:.0f}"/>'
            f'<path d="M{cx - 150 * s:.0f},{cy + 8 * s:.0f} Q{cx},{cy + 30 * s:.0f} {cx + 150 * s:.0f},{cy + 8 * s:.0f}" fill="none" stroke="#d9b54a" stroke-width="4" stroke-dasharray="10 10"/>')


def witch_hat(color, band, extra=""):
    return (f'<path d="M150,94 Q236,70 300,-4 Q324,46 366,94 Z" fill="{color}" {S}/>'
            f'<ellipse cx="256" cy="98" rx="206" ry="34" fill="{color}" {S}/>'
            f'<path d="M164,86 Q260,70 356,86" fill="none" stroke="{band}" stroke-width="14"/>' + extra)


def headphones(color):
    return (f'<path d="M96,226 C80,30 432,30 416,226" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
            f'<path d="M96,226 C80,30 432,30 416,226" fill="none" stroke="{color}" stroke-width="16" stroke-linecap="round"/>'
            f'<rect x="70" y="190" width="50" height="86" rx="22" fill="{color}" {S}/>'
            f'<rect x="392" y="190" width="50" height="86" rx="22" fill="{color}" {S}/>')


def sunglasses(color="#2b2433", hearts=False):
    if hearts:
        return heart(g.EYE_L, g.EYE_Y, 92, color) + heart(g.EYE_R, g.EYE_Y, 92, color) + \
            f'<path d="M232,240 Q256,230 280,240" fill="none" stroke="{INK}" stroke-width="6"/>'
    return (f'<rect x="150" y="226" width="96" height="58" rx="22" fill="{color}" {S}/>'
            f'<rect x="266" y="226" width="96" height="58" rx="22" fill="{color}" {S}/>'
            f'<path d="M246,240 Q256,232 266,240 M150,236 L108,224 M362,236 L404,224" fill="none" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M166,240 l22,0 M282,240 l22,0" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".7"/>')


def glasses(color=INK):
    return (f'<circle cx="{g.EYE_L}" cy="{g.EYE_Y}" r="46" fill="none" stroke="{color}" stroke-width="6"/>'
            f'<circle cx="{g.EYE_R}" cy="{g.EYE_Y}" r="46" fill="none" stroke="{color}" stroke-width="6"/>'
            f'<path d="M244,248 Q256,240 268,248" fill="none" stroke="{color}" stroke-width="6"/>')


def goggles():
    return (f'<path d="M110,150 Q256,90 402,150" fill="none" stroke="#7c4a31" stroke-width="16"/>'
            + "".join(f'<circle cx="{x}" cy="116" r="32" fill="#b6e4ff" stroke="{INK}" stroke-width="7"/>'
                      f'<circle cx="{x - 10}" cy="106" r="8" fill="#fff"/>' for x in (210, 302)))


def flower_crown():
    spots = ((132, 150), (170, 118), (212, 100), (256, 94), (300, 100), (342, 118), (380, 150))
    colors = ("#fff", "#ffd84d", "#ffb3c7", "#fff", "#ffd84d", "#ffb3c7", "#fff")
    return "".join(flower(x, y, 15, c) for (x, y), c in zip(spots, colors))


def horns(color, single=False):
    one = lambda x, s: (f'<path d="M{x - 16},{92} Q{x - 6 * s},{40} {x + 14 * s},{30} Q{x + 6 * s},{60} {x + 16},{92} Z" fill="{color}" {S}/>')
    return one(204, 1) if single else one(186, -1) + one(326, 1)


def hood(color, ears=False, inner=None):
    out = ""
    if ears:
        out += (f'<path d="M96,110 L80,10 L170,62 Z" fill="{color}" {S}/>'
                f'<path d="M416,110 L432,10 L342,62 Z" fill="{color}" {S}/>')
    out += (f'<path d="M66,250 C50,30 462,30 446,250 C452,330 428,380 392,402 L120,402 C84,380 60,330 66,250 Z" fill="{color}" {S}/>')
    if inner:
        out += f'<path d="M92,250 C80,70 432,70 420,250 L420,330 L92,330 Z" fill="{inner}"/>'
    return out


def cat_ears(color, inner="#ff8fab"):
    return (f'<path d="M110,120 L104,22 L190,70 Z" fill="{color}" {S}/><path d="M120,100 L118,50 L162,76 Z" fill="{inner}"/>'
            f'<path d="M402,120 L408,22 L322,70 Z" fill="{color}" {S}/><path d="M392,100 L394,50 L350,76 Z" fill="{inner}"/>')


def bat_wings_small(color="#3f3a52"):
    w = lambda x, s: (f'<path d="M{x},{96} L{x + s * 76},{40} Q{x + s * 66},{62} {x + s * 74},{80} Q{x + s * 54},{78} {x + s * 50},{100} '
                      f'Q{x + s * 34},{92} {x + s * 20},{108} Z" fill="{color}" {S}/>')
    return w(132, -1) + w(380, 1)


def wings(color, dark=False):
    left = (f'<path d="M180,330 C120,230 40,200 10,236 C44,256 30,290 56,312 C30,330 50,370 86,370 C84,404 130,420 180,390 Z" '
            f'fill="{color}" {S}/>')
    right = left.replace("<path ", '<path transform="translate(512,0) scale(-1,1)" ', 1)
    lines = "" if not dark else (f'<path d="M150,330 L60,262 M150,350 L72,330 M160,370 L110,380" stroke="#6b5a86" stroke-width="4" '
                                 f'stroke-linecap="round" fill="none"/>')
    return left + right + lines + (lines.replace("<path ", '<path transform="translate(512,0) scale(-1,1)" ', 1) if lines else "")


def halo(color="#ffe27a", thorns=False):
    out = f'<ellipse cx="256" cy="36" rx="96" ry="24" fill="none" stroke="{INK}" stroke-width="16"/>' \
          f'<ellipse cx="256" cy="36" rx="96" ry="24" fill="none" stroke="{color}" stroke-width="8"/>'
    if thorns:
        out += "".join(f'<path d="M{256 + 96 * c:.0f},{36 + 24 * s:.0f} l{14 * c:.0f},{14 * s - 8:.0f}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
                       for c, s in ((-1, 0), (-.7, .7), (-.3, .95), (.3, .95), (.7, .7), (1, 0), (-.5, -.86), (.5, -.86)))
    return out


def earphone_jacks():
    return "".join(f'<path d="M{x},300 C{x + d * 10},340 {x - d * 30},360 {x - d * 10},392" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
                   f'<path d="M{x},300 C{x + d * 10},340 {x - d * 30},360 {x - d * 10},392" fill="none" stroke="#e8d6c8" stroke-width="7" stroke-linecap="round"/>'
                   f'<rect x="{x - d * 10 - 7}" y="390" width="14" height="22" rx="3" fill="#c9cfd9" {S}/>'
                   for x, d in ((112, 1), (400, -1)))


def fang():
    return f'<path d="M262,308 L276,306 L268,320 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'


def tongue():
    return f'<path d="M256,312 Q256,334 268,334 Q280,334 280,312 Z" fill="#ff7d93" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'


def bubblegum():
    return (f'<circle cx="256" cy="322" r="34" fill="#ff9ec7" {S}/>'
            f'<ellipse cx="244" cy="310" rx="9" ry="6" fill="#fff" opacity=".85"/>')


def face_marks():
    return "".join(f'<path d="M{x - 14},{288} L{x + 14},{288} L{x},{312} Z" fill="#e8434f" stroke="{INK}" stroke-width="3"/>' for x in (164, 348))


def scarf(color):
    return (f'<path d="M190,326 Q256,356 322,326 L326,352 Q256,384 186,352 Z" fill="{color}" {S}/>'
            f'<path d="M290,350 L300,420 L326,414 L312,346 Z" fill="{color}" {S}/>')


def fur_collar(color):
    return "".join(f'<circle cx="{x}" cy="{y}" r="20" fill="{color}" {S}/>'
                   for x, y in ((196, 332), (222, 346), (256, 352), (290, 346), (316, 332)))


def cape(inner="#e8434f"):
    return (f'<path d="M166,320 L60,476 L452,476 L346,320 Z" fill="#2b2433" {S}/>'
            f'<path d="M180,330 L96,466 L416,466 L332,330 Z" fill="{inner}"/>'
            f'<path d="M150,330 L112,268 L210,316 Z M362,330 L400,268 L302,316 Z" fill="#2b2433" {S}/>')


# ---------------------------------------------------------------- props (held)

def ramen(cx=256, cy=412):
    return (f'<path d="M{cx - 70},{cy - 24} L{cx + 70},{cy - 24} Q{cx + 66},{cy + 46} {cx},{cy + 50} Q{cx - 66},{cy + 46} {cx - 70},{cy - 24} Z" fill="#e8434f" {S}/>'
            f'<ellipse cx="{cx}" cy="{cy - 24}" rx="70" ry="16" fill="#fff1c2" {S}/>'
            + "".join(f'<path d="M{cx + dx},{cy - 26} q6,-30 -2,-60" fill="none" stroke="#f5d77a" stroke-width="7" stroke-linecap="round"/>' for dx in (-12, 0, 12))
            + f'<circle cx="{cx - 36}" cy="{cy - 26}" r="13" fill="#fff" {S}/><circle cx="{cx - 36}" cy="{cy - 26}" r="6" fill="#ffd84d"/>'
            f'<path d="M{cx + 10},{cy - 40} L{cx + 96},{cy - 150} M{cx + 24},{cy - 34} L{cx + 112},{cy - 140}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M{cx + 10},{cy - 40} L{cx + 96},{cy - 150} M{cx + 24},{cy - 34} L{cx + 112},{cy - 140}" stroke="#c98a4b" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M{cx + 30},{cy - 160} q8,-14 0,-28 M{cx + 50},{cy - 166} q8,-14 0,-28" fill="none" stroke="#b8c4d6" stroke-width="5" stroke-linecap="round"/>')


def teacup(cx=256, cy=400, color="#fff", rim="#ff8fab"):
    return (f'<ellipse cx="{cx}" cy="{cy + 34}" rx="64" ry="14" fill="#fff" {S}/>'
            f'<path d="M{cx - 46},{cy - 16} L{cx + 46},{cy - 16} Q{cx + 44},{cy + 34} {cx},{cy + 34} Q{cx - 44},{cy + 34} {cx - 46},{cy - 16} Z" fill="{color}" {S}/>'
            f'<path d="M{cx + 44},{cy - 4} q30,0 24,22 q-6,14 -30,10" fill="none" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="{cx}" cy="{cy - 16}" rx="46" ry="10" fill="#c98a4b" {S}/>'
            f'<path d="M{cx - 44},{cy} L{cx + 44},{cy}" stroke="{rim}" stroke-width="6"/>'
            f'<path d="M{cx - 14},{cy - 34} q10,-14 0,-28 M{cx + 12},{cy - 38} q10,-14 0,-28" fill="none" stroke="#b8c4d6" stroke-width="5" stroke-linecap="round"/>')


def book(cx=256, cy=404, cover="#7c5bd6"):
    return (f'<path d="M{cx - 86},{cy - 30} Q{cx - 40},{cy - 46} {cx},{cy - 26} Q{cx + 40},{cy - 46} {cx + 86},{cy - 30} L{cx + 86},{cy + 34} '
            f'Q{cx + 40},{cy + 18} {cx},{cy + 38} Q{cx - 40},{cy + 18} {cx - 86},{cy + 34} Z" fill="{cover}" {S}/>'
            f'<path d="M{cx - 78},{cy - 30} Q{cx - 40},{cy - 42} {cx - 4},{cy - 24} L{cx - 4},{cy + 30} Q{cx - 40},{cy + 14} {cx - 78},{cy + 26} Z" fill="#fff" {S}/>'
            f'<path d="M{cx + 78},{cy - 30} Q{cx + 40},{cy - 42} {cx + 4},{cy - 24} L{cx + 4},{cy + 30} Q{cx + 40},{cy + 14} {cx + 78},{cy + 26} Z" fill="#fff" {S}/>'
            + "".join(f'<path d="M{cx + s * 18},{cy - 18 + i * 12} L{cx + s * 62},{cy - 24 + i * 12}" stroke="#c9cfd9" stroke-width="4" stroke-linecap="round"/>'
                      for s in (-1, 1) for i in range(4)))


def meat(cx=256, cy=392):
    return (f'<path d="M{cx - 70},{cy + 30} L{cx + 70},{cy - 30}" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M{cx - 70},{cy + 30} L{cx + 70},{cy - 30}" stroke="#fff6e6" stroke-width="18" stroke-linecap="round"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="#fff6e6" {S}/>' for x, y in ((cx - 82, cy + 22), (cx - 72, cy + 44), (cx + 82, cy - 22), (cx + 72, cy - 44)))
            + f'<ellipse cx="{cx}" cy="{cy}" rx="58" ry="44" fill="#b5583a" {S} transform="rotate(-22 {cx} {cy})"/>'
            f'<path d="M{cx - 30},{cy - 6} q20,-24 50,-20" fill="none" stroke="#e08a64" stroke-width="7" stroke-linecap="round"/>')


def rice_ball(cx=256, cy=396):
    return (f'<path d="M{cx},{cy - 58} Q{cx + 14},{cy - 58} {cx + 64},{cy + 30} Q{cx + 66},{cy + 46} {cx + 48},{cy + 46} L{cx - 48},{cy + 46} '
            f'Q{cx - 66},{cy + 46} {cx - 64},{cy + 30} Q{cx - 14},{cy - 58} {cx},{cy - 58} Z" fill="#fff" {S}/>'
            f'<rect x="{cx - 30}" y="{cy + 6}" width="60" height="40" fill="#2f4a3a" {S}/>'
            f'<circle cx="{cx - 14}" cy="{cy - 14}" r="4" fill="{INK}"/><circle cx="{cx + 14}" cy="{cy - 14}" r="4" fill="{INK}"/>'
            f'<path d="M{cx - 6},{cy - 4} q6,6 12,0" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')


def rose(cx=256, cy=380, color="#d6304a"):
    return (f'<path d="M{cx},{cy + 20} L{cx + 6},{cy + 90}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M{cx},{cy + 20} L{cx + 6},{cy + 90}" stroke="#3fb37a" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M{cx + 4},{cy + 54} q30,-16 40,4 q-24,14 -40,-4 Z" fill="#3fb37a" {S}/>'
            f'<circle cx="{cx}" cy="{cy}" r="32" fill="{color}" {S}/>'
            f'<path d="M{cx - 18},{cy - 4} q18,-22 36,0 q-4,22 -18,18 q-12,-4 -6,-14" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')


def straw_hat_prop(cx=256, cy=404):
    return straw_hat(cx, cy, 0.62)


def plush(kind, color, cx=256, cy=396, accent="#ff8fab"):
    """A round plush toy (or pet) held in front of the chest."""
    out = ""
    if kind == "lion":
        out += "".join(f'<circle cx="{cx + 52 * dx:.0f}" cy="{cy - 30 + 52 * dy:.0f}" r="22" fill="#e07818" {S}/>'
                       for dx, dy in ((0, -1), (.7, -.7), (1, 0), (.7, .7), (-.7, .7), (-1, 0), (-.7, -.7)))
    if kind in ("cat", "lion"):
        out += (f'<path d="M{cx - 40},{cy - 50} L{cx - 36},{cy - 92} L{cx - 8},{cy - 66} Z" fill="{color}" {S}/>'
                f'<path d="M{cx + 40},{cy - 50} L{cx + 36},{cy - 92} L{cx + 8},{cy - 66} Z" fill="{color}" {S}/>')
    if kind == "bear":
        out += f'<circle cx="{cx - 34}" cy="{cy - 64}" r="16" fill="{color}" {S}/><circle cx="{cx + 34}" cy="{cy - 64}" r="16" fill="{color}" {S}/>'
    if kind == "bunny":
        out += (f'<ellipse cx="{cx - 18}" cy="{cy - 92}" rx="13" ry="40" fill="{color}" {S}/>'
                f'<ellipse cx="{cx + 18}" cy="{cy - 92}" rx="13" ry="40" fill="{color}" {S}/>')
    out += f'<ellipse cx="{cx}" cy="{cy + 24}" rx="58" ry="40" fill="{color}" {S}/>'
    out += f'<circle cx="{cx}" cy="{cy - 30}" r="46" fill="{color}" {S}/>'
    eye = "#ffd84d" if color in ("#3f3a52", "#2b2433") else INK
    if kind == "spirit":
        out += (f'<ellipse cx="{cx}" cy="{cy - 26}" rx="28" ry="36" fill="#fff" {S}/>'
                f'<path d="M{cx - 14},{cy - 34} l8,0 M{cx + 6},{cy - 34} l8,0" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
                f'<path d="M{cx - 10},{cy - 14} q10,-6 20,0" fill="none" stroke="#e8434f" stroke-width="4"/>')
        return out
    if kind == "skull":
        return (f'<ellipse cx="{cx}" cy="{cy}" rx="54" ry="50" fill="#f4f1ea" {S}/>'
                f'<circle cx="{cx - 20}" cy="{cy - 6}" r="14" fill="{INK}"/><circle cx="{cx + 20}" cy="{cy - 6}" r="14" fill="{INK}"/>'
                f'<path d="M{cx - 4},{cy + 16} l4,-8 l4,8 Z" fill="{INK}"/>'
                f'<path d="M{cx - 18},{cy + 32} l36,0 M{cx - 8},{cy + 26} l0,12 M{cx + 8},{cy + 26} l0,12" stroke="{INK}" stroke-width="4"/>')
    if kind == "ninja":
        out += (f'<path d="M{cx - 46},{cy - 44} L{cx - 30},{cy - 92} L{cx - 12},{cy - 70} L{cx},{cy - 100} L{cx + 12},{cy - 70} '
                f'L{cx + 30},{cy - 92} L{cx + 46},{cy - 44} Z" fill="{color}" {S}/>'
                f'<path d="M{cx - 46},{cy - 50} Q{cx},{cy - 66} {cx + 46},{cy - 50}" fill="none" stroke="#3d7bff" stroke-width="14"/>'
                f'<rect x="{cx - 16}" y="{cy - 66}" width="32" height="16" rx="4" fill="#d4dae4" {S}/>'
                + "".join(f'<path d="M{cx + s * 18},{cy - 20 + i * 8} l{s * 22},-4" stroke="{INK}" stroke-width="3"/>' for s in (-1, 1) for i in range(3)))
    if kind == "bird":
        out += (f'<path d="M{cx - 8},{cy - 22} L{cx + 8},{cy - 22} L{cx},{cy - 8} Z" fill="#ffb020" {S}/>'
                f'<path d="M{cx - 52},{cy + 10} q-20,24 4,40 q10,-20 -4,-40 Z" fill="{accent}" {S}/>'
                f'<path d="M{cx - 20},{cy - 76} q10,-24 26,-10 q-14,2 -10,14 Z" fill="{accent}" {S}/>')
    if kind == "cat" and accent == "patch":
        out += f'<path d="M{cx - 4},{cy - 76} Q{cx + 46},{cy - 72} {cx + 40},{cy - 24} Q{cx + 16},{cy - 36} {cx - 4},{cy - 76} Z" fill="#3f3a52"/>'
    out += (f'<circle cx="{cx - 16}" cy="{cy - 34}" r="6" fill="{eye}"/><circle cx="{cx + 16}" cy="{cy - 34}" r="6" fill="{eye}"/>')
    if kind != "bird":
        out += f'<path d="M{cx - 8},{cy - 20} q8,8 16,0" fill="none" stroke="{eye}" stroke-width="4" stroke-linecap="round"/>'
    if kind == "bear":
        out += f'<ellipse cx="{cx}" cy="{cy - 20}" rx="14" ry="10" fill="#fff1e0" stroke="{INK}" stroke-width="3"/>'
    return out


def hug(prop):
    """Prop in front of the chest with both arms wrapped over it (use pose='none')."""
    return (prop + limb([(212, 340), (204, 392)]) + hand(208, 398) + limb([(300, 340), (308, 392)]) + hand(304, 398))


# ---------------------------------------------------------------- effects

def hearts(n=3):
    spots = [(80, 110, 46, -16), (440, 100, 38, 14), (458, 300, 28, 8), (60, 320, 26, -10)]
    return "".join(heart(x, y, s, rot=r) for x, y, s, r in spots[:n])


def petals():
    return "".join(f'<path d="M{x},{y} q12,-14 24,0 q-12,14 -24,0 Z" fill="#ffb3c7" stroke="{INK}" stroke-width="3.5" transform="rotate({r} {x + 12} {y})"/>'
                   for x, y, r in ((60, 110, 20), (430, 80, -30), (470, 220, 40), (40, 260, -20), (440, 380, 10), (90, 400, 60), (180, 30, 0)))


def notes(color="#7c5bd6"):
    out = ""
    for x, y in ((430, 120), (70, 160), (460, 260)):
        out += (f'<path d="M{x + 14},{y} L{x + 14},{y - 44} L{x + 40},{y - 52} L{x + 40},{y - 10}" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
                f'<ellipse cx="{x + 4}" cy="{y + 2}" rx="12" ry="9" fill="{color}" {S}/>'
                f'<ellipse cx="{x + 30}" cy="{y - 8}" rx="12" ry="9" fill="{color}" {S}/>')
    return out


def water():
    out = (f'<path d="M420,250 C500,200 470,110 400,120 C440,140 450,190 410,214" fill="#7cc8ff" {S}/>'
           f'<path d="M92,250 C12,200 42,110 112,120 C72,140 62,190 102,214" fill="#7cc8ff" {S}/>')
    for x, y, r in ((452, 60, 20), (60, 70, 16), (480, 330, 14), (36, 330, 18), (400, 30, 10)):
        out += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#b6e4ff" {S}/><circle cx="{x - r * .35:.0f}" cy="{y - r * .35:.0f}" r="{r * .25:.0f}" fill="#fff"/>'
    return out


def rain():
    return "".join(drop(x, y, 14) for x, y in ((40, 200), (470, 180), (60, 330), (450, 330), (110, 460), (410, 470)))


def umbrella(color="#e8434f"):
    """Canopy above the head, handle hidden behind it (goes in `behind`)."""
    return (f'<path d="M256,60 L256,300" stroke="{INK}" stroke-width="12"/>'
            f'<path d="M50,96 Q256,-90 462,96 Q428,74 394,96 Q360,70 325,96 Q290,70 256,96 Q222,70 187,96 Q152,70 118,96 Q84,74 50,96 Z" fill="{color}" {S}/>'
            f'<path d="M256,8 L256,-4" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M118,96 Q170,20 256,8 Q342,20 394,96" fill="none" stroke="{INK}" stroke-width="4"/>')


def broom():
    return (f'<path d="M110,452 L498,300" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M110,452 L498,300" stroke="#a86b4c" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M120,438 L10,420 L6,452 L30,480 L132,470 Z" fill="#e8c26a" {S}/>'
            f'<path d="M110,440 L118,470" stroke="#e8434f" stroke-width="10"/>')


def comet():
    return (f'<path d="M470,40 L330,130" stroke="#b6e4ff" stroke-width="16" stroke-linecap="round" opacity=".9"/>'
            f'<path d="M470,40 L360,100" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
            + sparkle(474, 38, 26, "#ffe27a") + sparkle(70, 90, 16, "#b6e4ff") + sparkle(100, 30, 10, "#ffe27a"))


def speech():
    return (f'<path d="M370,60 Q370,24 420,24 Q478,24 478,62 Q478,98 420,98 L404,98 L384,120 L388,96 Q370,90 370,60 Z" fill="#fff" {S}/>'
            + "".join(f'<circle cx="{x}" cy="62" r="7" fill="{INK}"/>' for x in (402, 424, 446)))


def sweat():
    return drop(420, 170, 22)


def shine():
    return sparkle(440, 110, 22) + sparkle(470, 180, 12) + sparkle(70, 150, 16)


def peace_v(cx, cy):
    """A floating glove making a V sign (for the invisible-girl sticker)."""
    return (limb([(cx - 8, cy - 10), (cx - 20, cy - 56)], "#fff", 12) + limb([(cx + 8, cy - 10), (cx + 20, cy - 56)], "#fff", 12)
            + f'<circle cx="{cx}" cy="{cy}" r="24" fill="#fff" {S}/>'
            f'<rect x="{cx - 22}" y="{cy + 16}" width="44" height="20" rx="8" fill="#ffd1e3" {S}/>')


def invisible_girl():
    return (f'<ellipse cx="256" cy="210" rx="146" ry="128" fill="none" stroke="#b8c4d6" stroke-width="5" stroke-dasharray="14 14"/>'
            f'<path d="M206,330 Q256,356 306,330 L320,350 Q256,384 192,350 Z" fill="#fff" {S}/>'
            f'<path d="M190,350 Q180,400 170,440 Q256,460 342,440 Q332,400 322,350" fill="none" stroke="#b8c4d6" stroke-width="5" stroke-dasharray="14 14"/>'
            f'<ellipse cx="216" cy="470" rx="30" ry="16" fill="#fff" {S}/><ellipse cx="296" cy="470" rx="30" ry="16" fill="#fff" {S}/>'
            + peace_v(110, 270) + peace_v(402, 270)
            + text(256, 214, "Peace!", 64, "#ff8fab") + sparkle(256, 110, 24) + sparkle(90, 120, 16) + sparkle(430, 130, 16)
            + sparkle(140, 420, 12, "#b6e4ff") + sparkle(380, 410, 12, "#b6e4ff"))


# ---------------------------------------------------------------- the sets

# Per character: look (base girl kwargs) and how the descriptions name her.
CHARS = {
    "sakura": dict(look=dict(hair="pink", style="bob", iris="#2fbf71", dress="#e8434f", accent="#ff9ec7", hat=headband("#e8434f")),
                   who="Sakura Haruno from Naruto", desc="short pink hair, green eyes, a red top and a red hairband with a metal plate"),
    "nami": dict(look=dict(hair="orange", style="long", iris="#a86b4c", dress="#7fd0ff", accent="#ffd84d"),
                 who="Nami from One Piece", desc="long orange hair, brown eyes and a sky-blue top"),
    "orihime": dict(look=dict(hair="ginger", style="long", iris="#8a6a5a", dress="#f3e6cf", accent="#e8434f",
                              hat=flower(130, 176, 14, "#5aa0ff") + flower(382, 176, 14, "#5aa0ff")),
                    who="Orihime Inoue from Bleach", desc="long ginger hair, grey-brown eyes and blue flower hairpins on both sides"),
    "noelle": dict(look=dict(hair="silver", style="twintails", iris="#c06cff", dress="#2f2f44", accent="#c06cff"),
                   who="Noelle Silva from Black Clover", desc="silver twin tails, violet eyes and a black robe"),
    "mitsuha": dict(look=dict(hair="black", style="ponytail", iris="#8a5a44", dress="#ffffff", accent="#e8434f", hat=bow(386, 122, 34, "#e8434f")),
                    who="Mitsuha Miyamizu from Your Name", desc="a black ponytail tied with a red cord, brown eyes and a white school shirt with a red ribbon"),
    "ochaco": dict(look=dict(hair="brown", style="bob", iris="#7c4a31", dress="#ffb3c7", accent="#3a3550", blush_kind="lines"),
                   who="Ochaco Uraraka from My Hero Academia", desc="a brown bob, round brown eyes, rosy cheeks and a pink and black suit"),
    "momo": dict(look=dict(hair="black", style="ponytail", iris="#3f3a52", dress="#e8434f", accent="#ffd84d"),
                 who="Momo Yaoyorozu from My Hero Academia", desc="a long black ponytail, dark eyes and a red hero costume"),
    "tsuyu": dict(look=dict(hair="darkgreen", style="long", iris="#2b2433", dress="#3f8a5c", accent="#ffd84d"),
                  who="Tsuyu Asui from My Hero Academia", desc="long dark green hair, big dark eyes and a green suit"),
    "jiro": dict(look=dict(hair="plum", style="bob", iris="#4b3a66", dress="#3f3a52", accent="#ff8fab", over=earphone_jacks()),
                 who="Kyoka Jiro from My Hero Academia", desc="a short dark purple bob, earphone-jack earlobes and a dark jacket"),
    "mina": dict(look=dict(hair="hotpink", style="bob", iris="#ffd84d", dress="#7c5bd6", accent="#2fbf71", hat=horns("#ffe27a")),
                 who="Mina Ashido from My Hero Academia", desc="fluffy pink hair, two small yellow horns and a purple suit"),
    "nejire": dict(look=dict(hair="skyblue", style="long", iris="#4f86e0", dress="#2f4a8a", accent="#ffd84d"),
                   who="Nejire Hado from My Hero Academia", desc="very long sky-blue hair, blue eyes and a navy suit"),
    "eri": dict(look=dict(hair="silver", style="long", iris="#e8434f", dress="#fff1c2", accent="#e8434f", hat=horns("#f4f1ea", single=True)),
                who="Eri from My Hero Academia", desc="long silver hair, red eyes, a small horn and a cream dress"),
    "toga": dict(look=dict(hair="blonde", style="twinbuns", iris="#e8ac2c", dress="#d9c7a6", accent="#3d5a8a"),
                 who="Himiko Toga from My Hero Academia", desc="messy blonde double buns, golden eyes and a beige cardigan"),
}

HAIR_WORD = {"pink": "pink", "blue": "blue", "red": "red", "purple": "purple", "blonde": "blonde", "brown": "brown",
             "black": "black", "mint": "mint green", "silver": "silver", "orange": "orange", "lilac": "lilac", "teal": "teal",
             "darkgreen": "dark green", "hotpink": "pink", "plum": "dark purple", "skyblue": "sky-blue", "ginger": "ginger",
             "darkbrown": "dark brown"}
STYLE_WORD = {"long": "long {} hair", "bob": "a {} bob", "twintails": "{} twin tails", "bun": "a {} hair bun",
              "ponytail": "a {} ponytail", "twinbuns": "{} double buns"}


def merge(base, **kw):
    out = dict(base)
    for k, v in kw.items():
        if k in ("hat", "over", "front", "behind") and k in out:
            out[k] = out[k] + v
        else:
            out[k] = v
    return out


# name: (character or None, girl kwargs, alt action, description detail)
# For a character sticker the alt reads "A chibi fan-art sticker of <who> <act>."
# For an original sticker it reads "A chibi <set> anime girl with <hair> <act>."
P = dict  # shorthand

STICKERS = {
    # ------------------------------------------------ Naruto: Sakura Haruno
    "naruto-sakura-haruno-blushing-hearts": ("sakura", P(eyes="happy", mouth_kind="cat", pose="cheeks", blush_kind="lines", over=hearts(3)),
        "resting her blushing cheeks on her hands with hearts around her", "Her eyes are squeezed into happy arcs and three red hearts float beside her, a sweet reply when someone says something nice."),
    "naruto-sakura-haruno-cherry-blossoms": ("sakura", P(eyes="big", mouth_kind="smile", pose="front", over=petals()),
        "smiling up at falling cherry blossom petals", "Pink sakura petals drift all around her and her big sparkly eyes look straight ahead, a calm spring-time sticker that matches her name."),
    "naruto-sakura-haruno-heart-kiss": ("sakura", P(eyes="wink", mouth_kind="o", pose="wave", behind=hood("#9c2f4c"), over=heart(110, 140, 44, rot=-10) + heart(70, 230, 30, rot=-20)),
        "in a dark red hooded cloak, winking and blowing a kiss with floating hearts", "She waves one hand while her lips pucker into a kiss and two red hearts fly away from her."),
    "naruto-sakura-haruno-laughing": ("sakura", P(eyes="laugh", mouth_kind="open", pose="fists", over=drop(440, 200, 16) + text(106, 110, "HA!", 64, "#e8434f", -12)),
        "laughing with her eyes squeezed shut and both fists raised", "A big HA! pops out beside her and a little tear of laughter flies off, a sticker for anything that made you laugh out loud."),
    "naruto-sakura-haruno-peace-sign": ("sakura", P(eyes="wink", mouth_kind="open", pose="peace", over=sparkle(460, 380, 18) + sparkle(60, 300, 14)),
        "winking and flashing a peace sign", "One arm is raised in a V sign next to her face with a couple of yellow sparkles, a cheerful hello or goodbye."),
    "naruto-sakura-haruno-pout": ("sakura", P(eyes="open", mouth_kind="pout", brow="angry", pose="crossed", over=anger_vein(420, 70)),
        "pouting with her arms crossed and an anger mark on her head", "Her brows slam down and a red anger mark throbs above her, the reply for when someone in the chat is being annoying."),
    "naruto-sakura-haruno-ramen": ("sakura", P(eyes="happy", mouth_kind="open", pose="down", front=ramen()),
        "holding a bowl of ramen with chopsticks", "A red bowl of steaming noodles with an egg sits in her hands and the chopsticks rise beside her, perfect for food plans and lunch breaks."),
    "naruto-sakura-haruno-shy-surprise": ("sakura", P(eyes="big", mouth_kind="o", pose="mouth", blush_kind="lines", over=sweat()),
        "covering her mouth with both hands in shy surprise", "Wide eyes, flushed cheeks and a nervous sweat drop show she did not expect that message."),
    "naruto-sakura-haruno-sunglasses": ("sakura", P(eyes="open", mouth_kind="smirk", pose="thumb", hat=sunglasses(), over=shine()),
        "in dark sunglasses giving a confident thumbs up", "She smirks behind black shades while sparkles flash around her, the cool way to say deal or nailed it."),
    "naruto-sakura-haruno-hugging-naruto-plush": ("sakura", P(eyes="happy", mouth_kind="cat", pose="none", front=hug(plush("ninja", "#ffd66b")), over=hearts(2)),
        "hugging a small blonde plush with a blue headband", "She squeezes a spiky blonde plush with whisker marks and a headband plate while two hearts float overhead."),

    # ------------------------------------------------ One Piece: Nami
    "one-piece-nami-headphones": ("nami", P(eyes="look", mouth_kind="smile", pose="cheeks", hat=headphones("#ff8fab"), over=notes("#ff8fab")),
        "wearing pink headphones and resting her face in her hands", "Music notes float around her as she glances to the side, a relaxed listening-to-music sticker."),
    "one-piece-nami-hoodie-wink": ("nami", P(eyes="wink", mouth_kind="smile", pose="front", dress="#ffffff", behind=hood("#ffffff"), hat=tongue(), over=sparkle(440, 110, 18)),
        "in a white hoodie, winking and sticking her tongue out", "A playful tongue-out wink with the hood up, for teasing a friend."),
    "one-piece-nami-love-hearts": ("nami", P(eyes="happy", mouth_kind="open", pose="cheeks", blush_kind="lines", over=hearts(4)),
        "holding her face in her hands surrounded by hearts", "Four red hearts circle her as she beams with closed eyes and pink cheeks."),
    "one-piece-nami-peace-sign": ("nami", P(eyes="open", mouth_kind="open", pose="peace", over=sparkle(70, 120, 18) + sparkle(450, 380, 14)),
        "smiling and flashing a peace sign", "A bright, open-mouthed grin and a raised V sign, an easy hi or bye."),
    "one-piece-nami-shy-blush": ("nami", P(eyes="look", mouth_kind="wobble", pose="mouth", blush_kind="lines", over=heart(446, 120, 30, "#ffb3c7", 12)),
        "blushing and covering her mouth with her hands", "She looks away with red striped cheeks and a small pink heart, the flustered reply to a compliment."),
    "one-piece-nami-straw-hat-hug": ("nami", P(eyes="happy", mouth_kind="cat", pose="none", front=hug(straw_hat_prop()), over=sparkle(80, 130, 18) + sparkle(440, 120, 14)),
        "hugging a straw hat with a red band", "She holds a yellow straw hat with a red band to her chest and smiles with her eyes closed, a nod to the Straw Hat crew."),
    "one-piece-nami-straw-hat-laugh": ("nami", P(eyes="laugh", mouth_kind="open", pose="fists", hat=straw_hat(), over=drop(450, 230, 16)),
        "laughing while wearing a straw hat", "A wide straw hat sits on her head as she laughs with squeezed eyes and raised fists."),
    "one-piece-nami-wink": ("nami", P(eyes="wink", mouth_kind="open", pose="thumb", over=text(110, 104, "OK!", 70, "#ff9f43", -8) + sparkle(452, 270, 18)),
        "winking and giving a thumbs up", "An orange OK! sits beside her wink and thumbs up, the quick yes for any plan."),
    "one-piece-nami-meat-snack": ("nami", P(eyes="happy", mouth_kind="open", pose="front", front=meat(), over=sparkle(440, 110, 16)),
        "holding a big piece of meat on the bone", "A cartoon drumstick with two white bone ends fills her hands, the sticker for when you are starving."),
    "one-piece-nami-pout": ("nami", P(eyes="open", mouth_kind="pout", brow="angry", pose="crossed", over=anger_vein(420, 70)),
        "pouting with crossed arms and an anger mark", "Arms folded and brows down, she is clearly not impressed."),

    # ------------------------------------------------ Bleach: Orihime Inoue
    "bleach-orihime-inoue-curious": ("orihime", P(eyes="look", mouth_kind="o", pose="think", over=text(430, 120, "?", 96, "#5aa0ff", 10)),
        "tilting her head with a curious look and a question mark", "A hand at her chin and a big blue question mark make it the reply for confusing messages."),
    "bleach-orihime-inoue-laughing": ("orihime", P(eyes="laugh", mouth_kind="open", pose="fists", over=text(106, 116, "Ehehe", 54, "#ff8a3d", -12)),
        "laughing with her eyes shut and fists raised", "An orange Ehehe pops up as she giggles, cheerful and a bit goofy like her."),
    "bleach-orihime-inoue-love-hearts": ("orihime", P(eyes="happy", mouth_kind="cat", pose="cheeks", over=hearts(3)),
        "resting her chin on her hands with a gentle smile and hearts", "Soft closed eyes, a cat smile and three hearts, a warm thank-you or love-you sticker."),
    "bleach-orihime-inoue-sakura-dream": ("orihime", P(eyes="big", mouth_kind="smile", pose="front", over=petals()),
        "gazing dreamily among falling sakura petals", "Pink petals drift past her big shining eyes, a quiet daydream sticker."),
    "bleach-orihime-inoue-shy-blush": ("orihime", P(eyes="look", mouth_kind="wobble", pose="mouth", blush_kind="lines", over=heart(80, 130, 30, "#ffb3c7", -10)),
        "blushing and covering her mouth with her hands", "She glances away with striped red cheeks, the shy reply to a sweet message."),
    "bleach-orihime-inoue-sleepy": ("orihime", P(eyes="sleepy", mouth_kind="sleep", pose="front", over=zzz()),
        "dozing off with her eyes closed and Zzz above her", "Purple Zzz letters rise from her sleepy face, good for goodnights and boring lectures."),
    "bleach-orihime-inoue-plush-hug": ("orihime", P(eyes="happy", mouth_kind="cat", pose="none", front=hug(plush("lion", "#ffd66b")), over=heart(440, 110, 34)),
        "hugging a little lion plush", "She squeezes a yellow lion plush with an orange mane and a heart floats above them."),
    "bleach-orihime-inoue-wink": ("orihime", P(eyes="wink", mouth_kind="open", pose="point", over=sparkle(80, 130, 18) + sparkle(450, 110, 14)),
        "winking and pointing forward", "A cheerful wink and a pointed finger, as if to say you!"),
    "bleach-orihime-inoue-drink": ("orihime", P(eyes="happy", mouth_kind="cat", pose="front", front=boba(256, 404)),
        "holding a bubble tea with a pink straw", "A cup of milk tea with tapioca pearls sits in her hands, the sticker for a drink break."),
    "bleach-orihime-inoue-pout": ("orihime", P(eyes="open", mouth_kind="pout", brow="angry", pose="crossed", over=anger_vein(420, 70)),
        "pouting with her arms crossed", "Puffed cheeks, crossed arms and a red anger mark, an unusually grumpy Orihime."),

    # ------------------------------------------------ Black Clover: Noelle Silva
    "black-clover-noelle-silva-cheerful": ("noelle", P(eyes="happy", mouth_kind="open", pose="fists", over=sparkle(80, 120, 20) + sparkle(440, 110, 16)),
        "smiling happily with both fists raised", "A cheerful, closed-eye grin with sparkles, for good news."),
    "black-clover-noelle-silva-lovestruck": ("noelle", P(eyes="heart", mouth_kind="cat", pose="cheeks", blush_kind="lines", over=hearts(3)),
        "with heart eyes, resting her chin on her hands", "Red heart eyes, flushed cheeks and floating hearts: her tsundere act has fully collapsed."),
    "black-clover-noelle-silva-plush-hug": ("noelle", P(eyes="happy", mouth_kind="cat", pose="none", front=hug(plush("bird", "#2b2433", accent="#e8434f")), over=heart(440, 110, 34)),
        "hugging a black and red bird plush", "A round black bird plush with red wings sits in her arms with a heart above it."),
    "black-clover-noelle-silva-surprised": ("noelle", P(eyes="big", mouth_kind="o", pose="mouth", over=text(430, 110, "!", 96, "#c06cff", 10)),
        "looking surprised with a hand over her mouth", "Wide violet eyes and a purple exclamation mark, the reply for shocking news."),
    "black-clover-noelle-silva-thoughtful": ("noelle", P(eyes="look", mouth_kind="smirk", pose="think", over=text(430, 120, "?", 96, "#c06cff", 10)),
        "thinking with a hand at her chin and a purple question mark", "She looks off to the side, weighing it up, a good hmm sticker."),
    "black-clover-noelle-silva-water-magic": ("noelle", P(eyes="open", mouth_kind="open", pose="wave", brow="angry", over=water()),
        "casting water magic with swirls and bubbles around her", "Blue water swirls curl on both sides and bubbles float up as she raises a hand to cast."),
    "black-clover-noelle-silva-bubble-tea": ("noelle", P(eyes="wink", mouth_kind="cat", pose="front", front=boba(256, 404), over=sparkle(440, 110, 18)),
        "winking while holding a bubble tea", "A cup of milk tea with a pink straw and a smug little wink."),
    "black-clover-noelle-silva-laughing": ("noelle", P(eyes="laugh", mouth_kind="open", pose="wave", over=text(110, 110, "!!", 80, "#ffb020", -10)),
        "laughing with one hand raised and yellow exclamation marks", "A big laugh with a hand thrown up and two yellow !! marks."),
    "black-clover-noelle-silva-tsundere-pout": ("noelle", P(eyes="look", mouth_kind="pout", brow="angry", pose="crossed", blush_kind="lines", over=text(430, 110, "Hmph!", 52, "#c06cff", 8)),
        "pouting with crossed arms, blushing and saying Hmph!", "Classic tsundere: arms crossed, eyes turned away, cheeks red, and a purple Hmph!"),
    "black-clover-noelle-silva-angry": ("noelle", P(eyes="open", mouth_kind="wail", brow="angry", pose="fists", over=anger_vein(420, 70) + anger_vein(90, 110)),
        "shouting angrily with two red anger marks", "Fists clenched and mouth wide open, two red anger marks show she is furious."),

    # ------------------------------------------------ Your Name: Mitsuha Miyamizu
    "your-name-mitsuha-miyamizu-angry-pout": ("mitsuha", P(eyes="open", mouth_kind="pout", brow="angry", pose="crossed", over=anger_vein(420, 70)),
        "pouting angrily with her arms crossed", "A red anger mark and folded arms, the reply for when someone forgot something important."),
    "your-name-mitsuha-miyamizu-blushing-hearts": ("mitsuha", P(eyes="happy", mouth_kind="cat", pose="cheeks", blush_kind="lines", over=hearts(3)),
        "blushing with her chin in her hands and hearts floating nearby", "Happy closed eyes, rosy cheeks and three hearts, sweet and a little shy."),
    "your-name-mitsuha-miyamizu-bubble-tea": ("mitsuha", P(eyes="happy", mouth_kind="smile", pose="front", front=boba(256, 404)),
        "holding a bubble tea with a pink straw", "A milk tea with dark pearls, the small-town girl's big-city treat."),
    "your-name-mitsuha-miyamizu-cat-cuddle": ("mitsuha", P(eyes="happy", mouth_kind="cat", pose="none", front=hug(plush("cat", "#ffffff", accent="patch")), over=heart(440, 110, 34)),
        "cuddling a black and white cat", "She hugs a white cat with a black patch on its head while a heart floats above."),
    "your-name-mitsuha-miyamizu-laughing": ("mitsuha", P(eyes="laugh", mouth_kind="open", pose="fists", over=drop(440, 200, 16) + drop(84, 230, 14)),
        "laughing with her eyes squeezed shut", "Tears of laughter fly off both sides as she laughs with raised fists."),
    "your-name-mitsuha-miyamizu-looking-skyward": ("mitsuha", P(eyes="big", mouth_kind="o", pose="front", over=comet()),
        "looking up hopefully at a shooting comet", "A pale blue comet streaks across the corner with gold sparkles, a nod to the comet in the film."),
    "your-name-mitsuha-miyamizu-peace-sign": ("mitsuha", P(eyes="happy", mouth_kind="open", pose="peace", over=sparkle(70, 120, 18)),
        "flashing a peace sign with a joyful smile", "Closed happy eyes and a raised V sign, a bright greeting."),
    "your-name-mitsuha-miyamizu-shy-giggle": ("mitsuha", P(eyes="happy", mouth_kind="cat", pose="mouth", blush_kind="lines", over=text(430, 110, "hehe", 48, "#e8434f", 8)),
        "giggling shyly behind her hands", "A small red hehe and striped blush show she is trying not to laugh."),
    "your-name-mitsuha-miyamizu-sleepy": ("mitsuha", P(eyes="sleepy", mouth_kind="sleep", pose="front",
                                                       over=text(410, 120, "Z", 54, "#5aa0ff", 12) + text(448, 78, "z", 40, "#5aa0ff", 12) + text(476, 46, "z", 30, "#5aa0ff", 12)),
        "asleep with blue Zzz letters above her", "Eyes shut and mouth slightly open, she has drifted off, a goodnight sticker."),
    "your-name-mitsuha-miyamizu-surprised": ("mitsuha", P(eyes="shocked", mouth_kind="o", pose="cheeks", blush_kind="none", over=text(430, 110, "!?", 90, "#ffb020", 12)),
        "looking shocked with her hands on her cheeks", "Blank wide eyes, an O mouth and a yellow !? for unbelievable news."),

    # ------------------------------------------------ My Hero Academia
    "my-hero-academia-eri-excited": ("eri", P(eyes="big", mouth_kind="open", pose="fists", over=shine()),
        "with big sparkling eyes and fists raised in excitement", "Sparkles burst around her as she bounces with joy."),
    "my-hero-academia-eri-hugging-plush": ("eri", P(eyes="happy", mouth_kind="cat", pose="none", front=hug(plush("bear", "#c98a4b")), over=heart(440, 110, 34)),
        "hugging a brown teddy bear plush", "She holds a round brown teddy bear tight with a heart floating above."),
    "my-hero-academia-himiko-toga-giggling": ("toga", P(eyes="happy", mouth_kind="cat", pose="cheeks", blush_kind="lines", over=heart(440, 110, 34) + heart(80, 130, 28)),
        "giggling with her hands on her cheeks", "Closed eyes, a cat smile and two hearts, sweet on the surface."),
    "my-hero-academia-himiko-toga-mischievous": ("toga", P(eyes="smug", mouth_kind="smile", brow="smug", pose="fists", hat=fang(), over=sparkle(440, 110, 18)),
        "grinning mischievously with a little fang", "A sly half-lidded smile with one pointed fang, up to no good."),
    "my-hero-academia-kyoka-jiro-cool": ("jiro", P(eyes="smug", mouth_kind="smirk", brow="smug", pose="thumb", over=sparkle(440, 110, 18)),
        "smirking coolly with a thumbs up", "Half-lidded eyes, a smirk and her long earphone-jack earlobes hanging down."),
    "my-hero-academia-kyoka-jiro-smiling": ("jiro", P(eyes="happy", mouth_kind="smile", pose="front", hat=headphones("#7c5bd6"), over=notes()),
        "smiling with her eyes closed in purple headphones", "Purple music notes float around her, the sticker for sharing a song."),
    "my-hero-academia-mina-ashido-heart-eyes": ("mina", P(eyes="open", mouth_kind="smile", pose="front", hat=sunglasses("#ff4d7d", hearts=True) + bubblegum()),
        "in heart-shaped sunglasses blowing a bubblegum bubble", "Pink heart shades and a big pink bubble, pure party energy."),
    "my-hero-academia-mina-ashido-peace-sign": ("mina", P(eyes="wink", mouth_kind="open", pose="peace", over=sparkle(70, 120, 18) + sparkle(450, 380, 14)),
        "winking and making a peace sign", "A wink, a wide grin and a V sign."),
    "my-hero-academia-momo-yaoyorozu-confident": ("momo", P(eyes="smug", mouth_kind="smirk", brow="smug", pose="think", over=sparkle(440, 110, 18)),
        "looking confident with her hand at her chin", "A composed, knowing smile, she already has a plan."),
    "my-hero-academia-momo-yaoyorozu-hero-pose": ("momo", P(eyes="open", mouth_kind="open", brow="angry", pose="fists", over=shine()),
        "in a determined hero pose with fists ready", "Focused eyes, raised fists and sparkles, ready to go."),
    "my-hero-academia-momo-yaoyorozu-speaking": ("momo", P(eyes="open", mouth_kind="open", pose="wave", over=speech()),
        "talking with one hand raised and a speech bubble", "A white speech bubble with three dots, for when you have a lot to say."),
    "my-hero-academia-momo-yaoyorozu-tea-time": ("momo", P(eyes="happy", mouth_kind="smile", pose="front", front=teacup()),
        "sipping tea from a white teacup", "A steaming cup on a saucer, calm and elegant."),
    "my-hero-academia-nejire-hado-winking": ("nejire", P(eyes="wink", mouth_kind="open", pose="point", over=sparkle(80, 130, 18) + sparkle(450, 110, 14)),
        "winking and pointing", "A bubbly wink and a pointed finger, full of curiosity."),
    "my-hero-academia-nejire-hado-smiling": ("nejire", P(eyes="big", mouth_kind="smile", pose="front", over=shine()),
        "smiling with big sparkling eyes", "Wide shiny eyes and a soft smile with sparkles."),
    "my-hero-academia-ochaco-uraraka-happy": ("ochaco", P(eyes="happy", mouth_kind="open", pose="fists", over=sparkle(80, 120, 20) + sparkle(440, 110, 16)),
        "beaming with her fists clenched in excitement", "Closed happy eyes and a big open smile, the yay sticker."),
    "my-hero-academia-ochaco-uraraka-surprised": ("ochaco", P(eyes="big", mouth_kind="o", pose="cheeks", over=text(430, 110, "!?", 90, "#ff8fab", 12)),
        "looking surprised with her hands on her cheeks", "Round eyes, an O mouth and a pink !?."),
    "my-hero-academia-toru-hagakure-invisible-costume": (None, P(raw=invisible_girl()),
        "of Toru Hagakure as an invisible girl: only white gloves making peace signs, a collar and boots", "A dashed outline marks where the rest of her would be, with Peace! written in pink."),
    "my-hero-academia-tsuyu-asui-cozy": ("tsuyu", P(eyes="big", mouth_kind="cat", pose="cheeks"),
        "resting her chin on her hands with a calm smile", "Big round eyes and a cat smile, relaxed and cozy."),
    "my-hero-academia-tsuyu-asui-playful": ("tsuyu", P(eyes="wink", mouth_kind="smile", pose="front", hat=goggles() + tongue()),
        "winking with her tongue out and goggles on her head", "Round goggles push back her hair as she pokes her tongue out."),

    # ------------------------------------------------ Ghibli style (original)
    "ghibli-style-flower-crown-smile": (None, P(hair="brown", style="long", iris="#7c4a31", dress="#fff6e6", accent="#7fb37a", eyes="happy", mouth_kind="smile", pose="front", hat=flower_crown()),
        "smiling in a white and yellow flower crown", "Daisies and pink blooms circle her head, a gentle spring sticker."),
    "ghibli-style-forest-princess": (None, P(hair="darkbrown", style="bob", iris="#7c4a31", dress="#e8d6c8", accent="#e8434f", eyes="open", mouth_kind="smile", pose="front", behind=hood("#f4f1ea", ears=True), hat=face_marks()),
        "in a white fur hood with red marks on her cheeks", "A wild forest girl with a pointed-ear fur hood and red cheek paint."),
    "ghibli-style-forest-spirit-hood": (None, P(hair="brown", style="bob", iris="#3fb37a", dress="#7fb37a", accent="#c98a4b", eyes="big", mouth_kind="cat", pose="front", behind=hood("#8fa3b8", ears=True, inner="#b8c4d6")),
        "in a grey hood with big pointed ears like a forest spirit", "A soft grey spirit hood with tall ears frames her face."),
    "ghibli-style-goggles-adventurer": (None, P(hair="brown", style="ponytail", iris="#7c4a31", dress="#c98a4b", accent="#e8434f", eyes="wink", mouth_kind="open", pose="thumb", hat=goggles()),
        "with round goggles on her head giving a thumbs up", "A brown flight jacket and goggles, ready for an adventure."),
    "ghibli-style-headphones-daydream": (None, P(hair="black", style="bob", iris="#3f3a52", dress="#b8e0f0", accent="#7fb6ff", eyes="happy", mouth_kind="smile", pose="front", hat=headphones("#f4f1ea"), over=notes("#7fb6ff")),
        "listening peacefully to white headphones", "Short dark hair, closed eyes and blue music notes."),
    "ghibli-style-reading-girl": (None, P(hair="darkbrown", style="long", iris="#7c4a31", dress="#ffd1e3", accent="#ff8fab", eyes="look", mouth_kind="smile", pose="front", front=fur_collar("#ffd1e3") + book()),
        "with a pink fluffy collar reading an open book", "A purple book open in her hands, a quiet reading sticker."),
    "ghibli-style-red-bow-witch": (None, P(hair="darkbrown", style="bob", iris="#7c4a31", dress="#2f2f44", accent="#e8434f", eyes="happy", mouth_kind="open", pose="none", hat=bow(256, 70, 90, "#e8434f"), front=hug(plush("cat", "#2b2433"))),
        "in a big red bow and dark dress hugging a black cat", "A little witch with a huge red hair bow and her yellow-eyed black cat."),
    "ghibli-style-rice-ball-snack": (None, P(hair="brown", style="bob", iris="#7c4a31", dress="#ffe08a", accent="#7fb37a", eyes="happy", mouth_kind="open", pose="front", front=rice_ball()),
        "holding a smiling rice ball snack", "A white onigiri with a strip of seaweed and a tiny face."),
    "ghibli-style-silver-haired-girl": (None, P(hair="silver", style="long", iris="#5aa0ff", dress="#b6d8ff", accent="#5aa0ff", eyes="big", mouth_kind="o", pose="front", over=shine()),
        "looking up in astonishment", "Wide blue eyes and an O mouth under falling sparkles."),
    "ghibli-style-sleepy-girl-rabbit": (None, P(hair="brown", style="long", iris="#7c4a31", dress="#fff1c2", accent="#ff8fab", eyes="sleepy", mouth_kind="sleep", pose="none", front=hug(plush("bunny", "#ffffff")), over=zzz()),
        "dozing off while hugging a white rabbit", "A soft white bunny with long ears sleeps in her arms."),
    "ghibli-style-straw-hat-smile": (None, P(hair="brown", style="long", iris="#7c4a31", dress="#ffffff", accent="#7fb6ff", eyes="happy", mouth_kind="open", pose="front", hat=straw_hat(band="#7fb6ff")),
        "smiling under a straw hat with a blue ribbon", "A summer straw hat and a white dress, sunshine in sticker form."),
    "ghibli-style-sunhat-profile": (None, P(hair="black", style="long", iris="#3f3a52", dress="#ffe6f0", accent="#ff8fab", eyes="look", mouth_kind="smile", pose="front", hat=straw_hat(crown="#fff1c2", band="#ff8fab")),
        "in a wide sun hat glancing to the side", "A cream sun hat with a pink ribbon and a quiet sideways look."),
    "ghibli-style-tea-time-girl": (None, P(hair="brown", style="ponytail", iris="#7c4a31", dress="#b8f0d8", accent="#ff8fab", eyes="happy", mouth_kind="smile", pose="front", front=teacup()),
        "with a ponytail sipping from a teacup", "A steaming cup of tea on a saucer, a calm tea break."),
    "ghibli-style-thoughtful-girl": (None, P(hair="darkbrown", style="bob", iris="#7c4a31", dress="#c9b8ff", accent="#7c5bd6", eyes="look", mouth_kind="smile", pose="cheeks", over=sparkle(440, 110, 16, "#c9b8ff")),
        "resting her chin in her hands, lost in thought", "She gazes off to the side with a small smile."),
    "ghibli-style-witch-with-black-cat": (None, P(hair="darkbrown", style="bob", iris="#7c4a31", dress="#2f2f44", accent="#e8434f", eyes="wink", mouth_kind="cat", pose="front", hat=witch_hat("#2f2f44", "#e8434f"), front=plush("cat", "#2b2433", 256, 404)),
        "in a black witch hat holding a black cat", "A pointed hat with a red band and a yellow-eyed cat in her arms."),
    "ghibli-style-broom-rider": (None, P(hair="darkbrown", style="bob", iris="#7c4a31", dress="#2f2f44", accent="#e8434f", eyes="happy", mouth_kind="open", pose="wave", behind=broom(), hat=bow(256, 70, 90, "#e8434f")),
        "with a big red bow riding a broomstick", "She waves from a straw broom, ready to fly."),
    "ghibli-style-pink-shirt-daydreamer": (None, P(hair="brown", style="bob", iris="#7c4a31", dress="#ffb3c7", accent="#ff8fab", eyes="happy", mouth_kind="smile", pose="cheeks", over=sparkle(440, 110, 16, "#ffd1e3") + sparkle(80, 140, 12, "#ffd1e3")),
        "in a pink shirt daydreaming with her chin in her hands", "Closed eyes and a dreamy smile, lost somewhere nice."),
    "ghibli-style-red-umbrella-girl": (None, P(hair="black", style="long", iris="#3f3a52", dress="#ffe08a", accent="#e8434f", eyes="big", mouth_kind="smile", pose="front", behind=umbrella(), over=rain()),
        "under a red umbrella in the rain", "Blue raindrops fall around her red umbrella, a rainy-day sticker."),
    "ghibli-style-spirit-hug": (None, P(hair="brown", style="long", iris="#7c4a31", dress="#fff1c2", accent="#7fb37a", eyes="happy", mouth_kind="cat", pose="none", front=hug(plush("spirit", "#3f3a52")), over=heart(440, 110, 30)),
        "hugging a dark spirit with a white mask", "A round shadowy spirit with a white mask snuggles in her arms."),
    "ghibli-style-pink-scarf-girl": (None, P(hair="brown", style="bob", iris="#7c4a31", dress="#b6d8ff", accent="#ff8fab", eyes="shocked", mouth_kind="o", pose="fists", blush_kind="none", front=scarf("#ff8fab"), over=text(430, 110, "!", 96, "#ff8fab", 10)),
        "in a pink scarf looking shocked", "Blank wide eyes and a pink exclamation mark."),

    # ------------------------------------------------ Gothic (original)
    "gothic-bat-headphone-girl": (None, P(hair="black", style="long", iris="#e8434f", dress="#2b2433", accent="#ff8fab", eyes="open", mouth_kind="smile", pose="front", behind=bat_wings_small(), hat=headphones("#2b2433") + bubblegum()),
        "with bat wings on her head and headphones, blowing a pink bubble", "Black bat wings, dark headphones and a big pink bubblegum bubble."),
    "gothic-black-cat-hug": (None, P(hair="black", style="twintails", iris="#c06cff", dress="#2b2433", accent="#c06cff", eyes="happy", mouth_kind="cat", pose="none", front=hug(plush("cat", "#2b2433"))),
        "with black twin tails hugging a black cat", "A yellow-eyed black cat squeezed in a happy hug."),
    "gothic-music-lover": (None, P(hair="black", style="long", iris="#7c5bd6", dress="#2b2433", accent="#7c5bd6", eyes="happy", mouth_kind="smile", pose="front", hat=headphones("#7c5bd6"), over=notes()),
        "with long dark hair listening to music on purple headphones", "Purple music notes drift around her closed eyes."),
    "gothic-red-haired-vampire": (None, P(hair="red", style="long", iris="#e8434f", dress="#2b2433", accent="#e8434f", eyes="smug", mouth_kind="smile", brow="smug", pose="fists", behind=cape(), hat=fang()),
        "as a red-haired vampire in a high-collared cape, grinning with a fang", "A black and red cape, red eyes and a playful fang."),
    "gothic-red-ribbon-smile": (None, P(hair="black", style="twintails", iris="#e8434f", dress="#2b2433", accent="#e8434f", eyes="happy", mouth_kind="open", pose="peace", hat=bow(112, 150, 40, "#e8434f") + bow(400, 150, 40, "#e8434f")),
        "with red ribbons in her black twin tails making a peace sign", "Two red bows, a big smile and a V sign."),
    "gothic-silver-witch": (None, P(hair="silver", style="long", iris="#7c5bd6", dress="#2b2433", accent="#7c5bd6", eyes="smug", mouth_kind="smirk", brow="smug", pose="front",
                                    hat=witch_hat("#2b2433", "#7c5bd6", flower(196, 82, 14, "#a78bfa") + flower(228, 74, 12, "#7c5bd6"))),
        "with silver hair in a black witch hat decorated with purple roses", "A knowing smirk under a tall hat with violet flowers."),
    "gothic-tea-time-goth": (None, P(hair="silver", style="bob", iris="#e8434f", dress="#2b2433", accent="#e8434f", eyes="happy", mouth_kind="smile", pose="front", front=teacup(color="#2b2433", rim="#e8434f")),
        "with white hair sipping from a black teacup", "A dark teacup with a red rim and a calm smile."),
    "gothic-bookworm-girl": (None, P(hair="black", style="bob", iris="#7c5bd6", dress="#2b2433", accent="#7c5bd6", eyes="open", mouth_kind="smile", pose="front", hat=glasses(), front=book(cover="#2b2433")),
        "in round glasses holding an open book", "A black-covered book and big round glasses."),
    "gothic-dark-angel-girl": (None, P(hair="black", style="long", iris="#e8434f", dress="#2b2433", accent="#e8434f", eyes="look", mouth_kind="smile", pose="front", behind=wings("#3f3a52", dark=True), over=halo("#8d87a6", thorns=True)),
        "with black wings and a thorny halo", "Dark feathered wings spread behind her under a grey thorn halo."),

    # ------------------------------------------------ Crush (original)
    "crush-anime-girl-bashful-cardigan-smile": (None, P(hair="brown", style="long", iris="#c0587a", dress="#ffe08a", accent="#ff8fab", eyes="look", mouth_kind="smile", pose="front", blush_kind="lines", over=heart(440, 120, 30, "#ffb3c7", 12)),
        "in a yellow cardigan smiling bashfully", "She glances away with red cheeks and a small pink heart."),
    "crush-anime-girl-black-hair-sparkle-crush": (None, P(hair="black", style="long", iris="#ff5ca8", dress="#ffd1e3", accent="#ff4d7d", eyes="heart", mouth_kind="open", pose="cheeks", over=sparkle(80, 120, 20) + sparkle(440, 110, 18) + heart(450, 300, 28)),
        "with heart eyes resting her chin on her hands", "Red heart eyes and sparkles, totally smitten."),
    "crush-anime-girl-flustered-blush-hearts": (None, P(hair="darkbrown", style="bob", iris="#c0587a", dress="#c9b8ff", accent="#ff4d7d", eyes="heart", mouth_kind="wobble", pose="mouth", blush_kind="lines", over=hearts(3)),
        "flustered with heart eyes and hands over her mouth", "Wobbly mouth, red cheeks and hearts everywhere."),
    "crush-anime-girl-giggling-red-ribbon-hearts": (None, P(hair="brown", style="ponytail", iris="#c0587a", dress="#fff6f8", accent="#e8434f", eyes="heart", mouth_kind="cat", pose="cheeks", hat=bow(380, 118, 40, "#e8434f"), over=hearts(2)),
        "with a red ribbon giggling with heart eyes", "A red bow in her ponytail and two hearts floating nearby."),
    "crush-anime-girl-happy-flower-clip-giggle": (None, P(hair="brown", style="long", iris="#c0587a", dress="#b8f0d8", accent="#ff8fab", eyes="happy", mouth_kind="open", pose="front", hat=flower(380, 160, 16, "#ff8fab"), over=sparkle(80, 120, 16)),
        "with a pink flower clip giggling happily", "Closed eyes, an open smile and a flower in her hair."),
    "crush-anime-girl-lovestruck-heart-wink": (None, P(hair="black", style="bob", iris="#e8434f", dress="#ffe6f0", accent="#e8434f", eyes="wink", mouth_kind="cat", pose="front", hat=bow(256, 70, 80, "#e8434f"), front=heart(256, 392, 90), over=hearts(3)),
        "with a red bow winking and holding a big heart", "A big red heart in her hands and more around her."),
    "crush-anime-girl-sitting-wink-hearts": (None, P(hair="black", style="long", iris="#ff5ca8", dress="#ffd1e3", accent="#ff4d7d", eyes="wink", mouth_kind="smile", pose="cheeks", over=hearts(4)),
        "with long dark hair winking with her chin in her hands", "A flirty wink framed by four hearts."),
    "crush-anime-girl-squatting-dreamy-smile": (None, P(hair="brown", style="long", iris="#c0587a", dress="#ffd1a8", accent="#e8434f", eyes="happy", mouth_kind="smile", pose="front", hat=bow(256, 70, 80, "#e8434f"), over=sparkle(80, 120, 18, "#ffd1e3") + heart(440, 120, 30, "#ffb3c7")),
        "with a red bow smiling dreamily", "Eyes closed, soft smile and a pink heart: daydreaming about someone."),
    "crush-anime-girl-wink-red-bow-sweater": (None, P(hair="darkbrown", style="twintails", iris="#c0587a", dress="#e8434f", accent="#fff6f8", eyes="wink", mouth_kind="cat", pose="cheeks", hat=bow(256, 70, 80, "#e8434f"), over=heart(440, 110, 34)),
        "in a red sweater and red bow winking", "A cosy red sweater, a cheeky wink and a heart."),
    "crush-anime-girl-shy-blush-hands-on-cheeks": (None, P(hair="black", style="long", iris="#ff5ca8", dress="#fff4b8", accent="#ff8fab", eyes="look", mouth_kind="wobble", pose="cheeks", blush_kind="lines", over=heart(80, 130, 30, "#ffb3c7", -10)),
        "blushing with her hands on her cheeks", "She looks away, red-faced and shy."),
}

SET_WORD = {"ghibli-style": "Ghibli-style", "gothic": "gothic", "crush": "crush"}


def describe(name, char, kw, act, detail):
    if name.startswith("my-hero-academia-toru"):
        return (f"A chibi fan-art sticker {act}.",
                f"Toru Hagakure from My Hero Academia drawn as a chibi sticker: you only see her floating white gloves, a white collar and boots. {detail}")
    if char:
        c = CHARS[char]
        return (f"A chibi fan-art sticker of {c['who']} {act}.",
                f"{c['who'].split(' from ')[0]} drawn as a chibi sticker with {c['desc']}. {detail}")
    set_key = next(k for k in SET_WORD if name.startswith(k))
    hair = STYLE_WORD[kw["style"]].format(HAIR_WORD[kw["hair"]])
    return (f"A chibi {SET_WORD[set_key]} anime girl with {hair} {act}.",
            f"An original chibi {SET_WORD[set_key]} sticker of a girl with {hair} {act}. {detail}")


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "restore-out")
    out.mkdir(parents=True, exist_ok=True)
    descs = {}
    for name, (char, kw, act, detail) in STICKERS.items():
        kw = dict(kw)
        if "raw" in kw:
            art = kw["raw"]
        else:
            spec = merge(CHARS[char]["look"], **kw) if char else kw
            art = girl(**spec)
            kw = spec
        (out / f"{name}.svg").write_text(wrap(art), encoding="utf-8")
        alt, desc = describe(name, char, kw, act, detail)
        descs[f"original-{name}"] = {"alt": alt, "description": desc}
    (out / "descriptions.json").write_text(json.dumps(descs, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(STICKERS)} SVGs to {out}")


if __name__ == "__main__":
    main()
