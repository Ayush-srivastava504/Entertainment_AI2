"""
Chibi crush sticker set: 10 original blushing, lovestruck chibi girls for the
/stickers/crush collection (file prefix "crush-anime-girl-chibi-"). Uses the
shared parts in generate.py.

Usage: python scripts/chibi-stickers/crush.py <out-dir>
"""

import sys
from pathlib import Path

from generate import INK, girl, heart, sparkle, text, wrap


def envelope(cx, cy):
    return (f'<rect x="{cx - 52}" y="{cy - 34}" width="104" height="70" rx="8" fill="#fff6f8" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{cx - 52},{cy - 30} L{cx},{cy + 6} L{cx + 52},{cy - 30}" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            + heart(cx, cy + 4, 34, "#ff4d7d"))


def bouquet(cx, cy):
    out = (f'<path d="M{cx - 30},{cy - 10} L{cx},{cy + 60} L{cx + 30},{cy - 10} Z" fill="#b8f0d8" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    for dx, dy, col in ((-26, -24, "#ff8fab"), (0, -38, "#ffd84d"), (26, -24, "#ff8fab"), (-12, -8, "#c9b8ff"), (14, -8, "#ff4d7d")):
        out += (f'<circle cx="{cx + dx}" cy="{cy + dy}" r="17" fill="{col}" stroke="{INK}" stroke-width="4.5"/>'
                f'<circle cx="{cx + dx}" cy="{cy + dy}" r="6" fill="#fff6c2"/>')
    return out


def kiss_mark():
    return f'<path d="M248,306 q8,-10 16,0 q-8,12 -16,0 Z" fill="#ff4d7d" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'


HEARTS = heart(80, 110, 50, rot=-16) + heart(440, 100, 40, rot=14) + heart(458, 300, 28, rot=8)

STICKERS = {
    "crush-anime-girl-chibi-heart-wink": dict(
        hair="pink", style="long", iris="#ff5ca8", dress="#ffe6f0", accent="#ff4d7d",
        eyes="wink", mouth_kind="cat", pose="front", blush_kind="lines",
        front=heart(256, 392, 96, "#ff4d7d"), over=HEARTS),
    "crush-anime-girl-chibi-blush-hands-on-cheeks": dict(
        hair="brown", style="twintails", iris="#c0587a", dress="#ffd1e3", accent="#ff8fab",
        eyes="happy", mouth_kind="wobble", pose="cheeks", blush_kind="lines",
        over=heart(90, 120, 40, "#ffb3c7", -14) + heart(430, 110, 34, "#ffb3c7", 12) + sparkle(460, 250, 14, "#ffd1e3")),
    "crush-anime-girl-chibi-sparkle-eyes": dict(
        hair="black", style="bob", iris="#ff5ca8", dress="#c9b8ff", accent="#ff5ca8",
        eyes="big", mouth_kind="open", pose="fists", blush_kind="soft",
        over=sparkle(84, 120, 24) + sparkle(440, 110, 20) + sparkle(470, 190, 12) + sparkle(50, 220, 12) + heart(450, 300, 30)),
    "crush-anime-girl-chibi-shy-peek": dict(
        hair="lilac", style="long", iris="#8b6cff", dress="#fff4b8", accent="#ff8fab",
        eyes="look", mouth_kind="wobble", pose="front", blush_kind="lines",
        over=text(420, 110, "...", 70, "#ff8fab", 0) + heart(80, 130, 34, "#ffb3c7", -10)),
    "crush-anime-girl-chibi-love-letter": dict(
        hair="orange", style="ponytail", iris="#e07818", dress="#b6d8ff", accent="#ff4d7d",
        eyes="happy", mouth_kind="smile", pose="front", blush_kind="lines",
        front=envelope(256, 392), over=heart(86, 120, 40, rot=-12) + sparkle(440, 120, 18)),
    "crush-anime-girl-chibi-blowing-kiss": dict(
        hair="blonde", style="bun", iris="#e8ac2c", dress="#ffd1e3", accent="#ff4d7d",
        eyes="wink", mouth_kind="o", pose="wave", blush_kind="soft",
        over=heart(110, 140, 44, rot=-10) + heart(70, 230, 30, rot=-20) + heart(130, 70, 24, rot=6)),
    "crush-anime-girl-chibi-miss-you": dict(
        hair="blue", style="twintails", iris="#3d7bff", dress="#ffe6f0", accent="#3d7bff",
        eyes="big", mouth_kind="wobble", brow="sad", pose="front", blush_kind="soft",
        front=heart(256, 392, 70, "#7fb6ff"), over=text(256, 505, "Miss you", 56, "#3d7bff")),
    "crush-anime-girl-chibi-love-you": dict(
        hair="red", style="long", iris="#ff3b3b", dress="#fff6f8", accent="#ff4d7d",
        eyes="happy", mouth_kind="cat", pose="front", blush_kind="lines",
        front=heart(256, 392, 104, "#ff3b6b"), over=text(256, 70, "Love you", 62, "#ff3b6b") + sparkle(70, 220, 14) + sparkle(446, 220, 14)),
    "crush-anime-girl-chibi-flower-bouquet": dict(
        hair="mint", style="bob", iris="#20a080", dress="#ffd1a8", accent="#ff8fab",
        eyes="look", mouth_kind="smile", pose="front", blush_kind="lines",
        front=bouquet(256, 392), over=sparkle(80, 130, 18, "#ffd1e3") + heart(440, 120, 34, "#ffb3c7", 12)),
    "crush-anime-girl-chibi-heart-eyes-dreamy": dict(
        hair="silver", style="long", iris="#ff5ca8", dress="#ffd1e3", accent="#ff4d7d",
        eyes="heart", mouth_kind="cat", pose="front", blush_kind="lines",
        over=HEARTS + heart(60, 320, 26, rot=-10)),
}


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "crush-out")
    out.mkdir(parents=True, exist_ok=True)
    for name, spec in STICKERS.items():
        (out / f"{name}.svg").write_text(wrap(girl(**spec)), encoding="utf-8")
    print(f"wrote {len(STICKERS)} SVGs to {out}")


if __name__ == "__main__":
    main()
