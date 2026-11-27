#!/usr/bin/env python3
"""Regenerate the README images from a generated calendar PDF.

Needs Pillow and poppler's `pdftoppm` on PATH.

Usage:  python docs/make_images.py pocket-calendar-2027.pdf
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).parent / "images"
POSTIT_YELLOW = (255, 238, 120)
DPI = 150
NOTE_PX = 3 * DPI
# Must match the layout constants in pocket_calendar.py (in inches)
GAP_X = (8.5 - 2 * 3) / 3
GAP_Y = (11 - 3 * 3) / 4


def render(pdf, page, dpi=DPI):
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "p"
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page),
                        "-png", "-singlefile", pdf, str(prefix)], check=True)
        return Image.open(f"{prefix}.png").convert("RGB")


def slot_box(i):
    col, row = i % 2, i // 2
    x = (GAP_X + col * (3 + GAP_X)) * DPI
    y = (GAP_Y + row * (3 + GAP_Y)) * DPI
    return int(round(x)), int(round(y))


def on_postit(img):
    """Print `img` (white background) onto a yellow note: multiply blend."""
    return ImageChops.multiply(img, Image.new("RGB", img.size, POSTIT_YELLOW))


def with_shadow(card, angle, bg_size, pos, canvas):
    pad = 30
    layer = Image.new("RGBA", (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([pad + 6, pad + 10, pad + card.width + 6, pad + card.height + 10],
                                     fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    layer.alpha_composite(shadow)
    layer.paste(card, (pad, pad))
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(layer, pos)


def framed(page, border=2):
    out = Image.new("RGB", (page.width + 2 * border, page.height + 2 * border), (190, 190, 190))
    out.paste(page, (border, border))
    return out


def main():
    pdf = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    template, first, second, year = (render(pdf, p) for p in (1, 2, 3, 4))

    # 1. Plain page previews, side by side
    pages = [framed(p.resize((p.width // 2, p.height // 2), Image.LANCZOS))
             for p in (template, first, second, year)]
    gap = 24
    strip = Image.new("RGB", (sum(p.width for p in pages) + gap * 5, pages[0].height + gap * 2), "white")
    x = gap
    for p in pages:
        strip.paste(p, (x, gap))
        x += p.width + gap
    strip.save(OUT / "pages.png")

    # 2. A printed sheet with Post-its stuck on the template squares
    sheet = Image.new("RGB", first.size, "white")
    for i in range(6):
        x, y = slot_box(i)
        sheet.paste(Image.new("RGB", (NOTE_PX, NOTE_PX), POSTIT_YELLOW), (x, y))
    sheet = ImageChops.multiply(sheet, first)
    framed(sheet).save(OUT / "sheet-with-postits.png")

    # 3. Finished notes on a desk: one month plus the year overview
    hi = 300
    month = render(pdf, 2, hi)
    yr = render(pdf, 4, hi)
    note = 3 * hi
    x0, y0 = int(GAP_X * hi), int(GAP_Y * hi)
    month_note = on_postit(month.crop((x0, y0, x0 + note, y0 + note))).resize((600, 600), Image.LANCZOS)
    year_note = on_postit(yr.crop((x0, y0, x0 + note, y0 + note))).resize((600, 600), Image.LANCZOS)
    desk = Image.new("RGBA", (1400, 800), (92, 72, 58, 255))
    with_shadow(month_note, 3, desk.size, (70, 60), desk)
    with_shadow(year_note, -4, desk.size, (720, 70), desk)
    desk.convert("RGB").save(OUT / "notes-on-desk.png")

    # 4. Close-up of the year overview so the small text is legible
    on_postit(yr.crop((x0, y0, x0 + note, y0 + note))).save(OUT / "year-overview-closeup.png")

    print("wrote", ", ".join(sorted(p.name for p in OUT.glob("*.png"))))


if __name__ == "__main__":
    main()
