"""
Render every SVG in a folder to a 512x512 transparent PNG with resvg (no
browser needed), then optimise it with Pillow (palette PNG keeps each
sticker well under WhatsApp's 100 KB limit). Also writes a contact sheet.

Setup: pip install resvg-py pillow
Usage: python render.py <svg-dir> <png-dir>
"""

import io
import os
import sys
from pathlib import Path

import resvg_py
from PIL import Image

FONT_DIRS = [d for d in (r"C:\Windows\Fonts", "/usr/share/fonts", "/Library/Fonts") if os.path.isdir(d)]


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    rendered = []
    for svg in sorted(src.glob("*.svg")):
        png = resvg_py.svg_to_bytes(svg_string=svg.read_text(encoding="utf-8"), width=512, height=512,
                                    font_dirs=FONT_DIRS, skip_system_fonts=True)
        im = Image.open(io.BytesIO(bytes(png))).convert("RGBA")
        out = dst / f"{svg.stem}.png"
        im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(out, optimize=True)
        rendered.append(out)
        print(f"{out.name}: {out.stat().st_size / 1024:.1f} KB")

    cols, size = 4, 256
    sheet = Image.new("RGBA", (cols * size, ((len(rendered) + cols - 1) // cols) * size), (225, 228, 235, 255))
    for i, f in enumerate(rendered):
        im = Image.open(f).convert("RGBA").resize((size, size), Image.LANCZOS)
        sheet.alpha_composite(im, ((i % cols) * size, (i // cols) * size))
    sheet.save(dst.parent / "sheet.png")


if __name__ == "__main__":
    main()
