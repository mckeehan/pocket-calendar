#!/usr/bin/env python3
"""Post-it sized calendars on US Letter paper.

Each calendar fills a 3" x 3" square (standard Post-it). Six squares fit on
an 8.5" x 11" sheet (2 across x 3 down).

Output pages:
  1. Placement template  - outlines only; stick Post-its on these squares
  2. January - June
  3. July - December
  4. Year-at-a-glance overview (top-left square)

Usage:  python pocket_calendar.py [YEAR] [OUTPUT.pdf]
"""
import calendar
import sys

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import black, HexColor
from reportlab.pdfgen import canvas

NOTE = 3 * inch            # Post-it edge length
PAD = 0.12 * inch          # keep ink off the very edge of the note
COLS, ROWS = 2, 3
PAGE_W, PAGE_H = letter

GAP_X = (PAGE_W - COLS * NOTE) / (COLS + 1)
GAP_Y = (PAGE_H - ROWS * NOTE) / (ROWS + 1)

GRAY = HexColor("#9a9a9a")
LIGHT = HexColor("#d0d0d0")
SHADE = HexColor("#f0f0f0")

FIRST_WEEKDAY = calendar.SUNDAY   # or calendar.MONDAY
_ORDER = [(FIRST_WEEKDAY + i) % 7 for i in range(7)]          # 0=Mon .. 6=Sun
DOW = ["MTWTFSS"[d] for d in _ORDER]
WEEKEND_COLS = [i for i, d in enumerate(_ORDER) if d >= 5]


def slot_origin(i):
    """Bottom-left corner of slot i (0..5), filled left-to-right, top-down."""
    col, row = i % COLS, i // COLS
    x = GAP_X + col * (NOTE + GAP_X)
    y = PAGE_H - (row + 1) * (NOTE + GAP_Y)
    return x, y


def month_weeks(year, month):
    """Always 6 rows of (day, in_month) tuples so every grid is the same size."""
    cal = calendar.Calendar(FIRST_WEEKDAY)
    days = list(cal.itermonthdates(year, month))
    while len(days) < 42:
        import datetime
        days.append(days[-1] + datetime.timedelta(days=1))
    days = days[:42]
    return [[(d.day, d.month == month) for d in days[r * 7:(r + 1) * 7]] for r in range(6)]


def draw_month(c, x0, y0, year, month):
    inner = NOTE - 2 * PAD
    left, top = x0 + PAD, y0 + NOTE - PAD

    # Title
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(left, top - 11, calendar.month_name[month].upper())
    c.setFont("Helvetica", 12)
    c.drawRightString(left + inner, top - 11, str(year))

    title_h, head_h = 17, 10
    cw = inner / 7
    grid_top = top - title_h - head_h
    rh = (grid_top - (y0 + PAD)) / 6

    # Day-of-week header
    c.setFont("Helvetica-Bold", 6.5)
    for i, d in enumerate(DOW):
        c.drawCentredString(left + cw * (i + 0.5), grid_top + 3, d)

    # Weekend shading
    c.setFillColor(SHADE)
    for col in WEEKEND_COLS:
        c.rect(left + col * cw, y0 + PAD, cw, rh * 6, stroke=0, fill=1)

    # Grid lines
    c.setStrokeColor(GRAY)
    c.setLineWidth(0.4)
    for r in range(7):
        y = grid_top - r * rh
        c.line(left, y, left + inner, y)
    for k in range(8):
        x = left + k * cw
        c.line(x, grid_top, x, y0 + PAD)

    # Day numbers (top-left of each cell, leaving room to write)
    c.setFont("Helvetica", 7)
    for r, week in enumerate(month_weeks(year, month)):
        for k, (day, inside) in enumerate(week):
            c.setFillColor(black if inside else LIGHT)
            c.drawString(left + k * cw + 2, grid_top - r * rh - 7.5, str(day))


def draw_mini_month(c, x, y_top, w, h, year, month):
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 5.5)
    c.drawCentredString(x + w / 2, y_top - 5.5, calendar.month_name[month].upper())
    cw = w / 7
    c.setFont("Helvetica-Bold", 3.8)
    hy = y_top - 10.5
    for i, d in enumerate(DOW):
        c.drawCentredString(x + cw * (i + 0.5), hy, d)
    rh = (h - 12.5) / 6
    c.setFont("Helvetica", 4.2)
    for r, week in enumerate(month_weeks(year, month)):
        for k, (day, inside) in enumerate(week):
            if not inside:
                continue
            c.setFillColor(GRAY if k in WEEKEND_COLS else black)
            c.drawCentredString(x + cw * (k + 0.5), hy - (r + 1) * rh, str(day))


def draw_year(c, x0, y0, year):
    inner = NOTE - 2 * PAD
    left, top = x0 + PAD, y0 + NOTE - PAD
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(left + inner / 2, top - 10, str(year))

    gutter = 4
    gcols, grows = 3, 4
    mw = (inner - gutter * (gcols - 1)) / gcols
    area_top = top - 14
    mh = (area_top - (y0 + PAD)) / grows
    for m in range(1, 13):
        col, row = (m - 1) % gcols, (m - 1) // gcols
        draw_mini_month(c, left + col * (mw + gutter), area_top - row * mh, mw, mh, year, m)


def draw_template(c):
    c.setDash(3, 3)
    c.setStrokeColor(GRAY)
    c.setLineWidth(0.6)
    c.setFont("Helvetica", 9)
    for i in range(COLS * ROWS):
        x, y = slot_origin(i)
        c.rect(x, y, NOTE, NOTE, stroke=1, fill=0)
        c.setFillColor(GRAY)
        c.drawCentredString(x + NOTE / 2, y + NOTE / 2, f"Post-it {i + 1}  (3\" x 3\")")
    c.setDash()
    c.setFont("Helvetica", 9)
    c.drawCentredString(PAGE_W / 2, GAP_Y / 2 - 3,
                        "Placement template: print, stick a Post-it on each square "
                        "(sticky edge at top), then feed back in to print a calendar page.")


def main():
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2027
    out = sys.argv[2] if len(sys.argv) > 2 else f"pocket-calendar-{year}.pdf"
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle(f"Pocket Calendar {year}")

    draw_template(c)
    c.showPage()
    for half in (range(1, 7), range(7, 13)):
        for i, m in enumerate(half):
            draw_month(c, *slot_origin(i), year, m)
        c.showPage()
    draw_year(c, *slot_origin(0), year)
    c.showPage()
    c.save()
    print(out)


if __name__ == "__main__":
    main()
