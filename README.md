# pocket-calendar

Printable monthly calendars sized to fit a standard **3" × 3" Post-it note**, laid out six to a page on US Letter (8.5" × 11") paper, plus a full year-at-a-glance overview on one note.

![A month and the year overview printed on Post-it notes](docs/images/notes-on-desk.png)

## Why

A wall or desk calendar takes up space, and a phone calendar is one more app to open. A Post-it calendar sticks wherever you need it: on a monitor bezel, inside a notebook cover, on a planner page, or on the fridge. When the month ends, peel it off and stick on the next one.

This project builds a PDF that prints those calendars right onto Post-its using an ordinary home printer.

## What you get

`pocket_calendar.py` makes a 4-page PDF:

| Page | Contents |
|------|----------|
| 1 | **Placement template**: six dashed 3" × 3" squares that show where to stick the notes |
| 2 | January – June |
| 3 | July – December |
| 4 | **Year-at-a-glance**: all 12 months on a single note (top-left square) |

![The four pages of the PDF](docs/images/pages.png)

Each month has a full-week grid with room to write in the day boxes, lightly shaded weekends, and greyed-out days from the months before and after. Weeks start on Sunday (configurable).

The year overview is small (about 4pt type) but still readable at full size:

<img src="docs/images/year-overview-closeup.png" alt="Close-up of the year overview note" width="450">

## How to print onto Post-its

1. **Print page 1** (the template) on plain paper.
2. **Stick a Post-it on each dashed square**, with the sticky strip at the top edge (the edge that goes into the printer first).
3. **Put the sheet back in the printer** and print page 2, then repeat for pages 3 and 4.
4. Peel off the finished notes.

![A sheet with Post-its after printing](docs/images/sheet-with-postits.png)

Tips:

- Print at **100% / "Actual size"**. "Fit to page" will shrink the layout and the calendars won't line up with the notes.
- Find out which way your printer feeds and flips paper first, so the sticky edge enters first and the notes don't curl or peel off inside the printer. Laser printers can run hot, so inkjets are usually the safer choice.
- Do a test print on plain paper and hold it over the template against a window to check that everything lines up before using up your notes.
- You can also just print onto plain paper or cardstock, cut out the squares, and use them without Post-its.

> The images above are digital mockups made from the real PDF by `docs/make_images.py`. They aren't photos.

## Usage

A ready-to-print [`pocket-calendar-2027.pdf`](pocket-calendar-2027.pdf) is included. To make a calendar for a different year:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python pocket_calendar.py 2028                  # -> pocket-calendar-2028.pdf
.venv/bin/python pocket_calendar.py 2028 my-calendar.pdf  # custom output name
```

reportlab needs Python 3.10 or newer.

### Regenerating the README images

```bash
.venv/bin/python docs/make_images.py pocket-calendar-2027.pdf
```

This needs Pillow (in `requirements.txt`) and `pdftoppm` from poppler (`brew install poppler` on macOS).

## Customizing

The layout constants are at the top of `pocket_calendar.py`:

- `NOTE`: note size (default `3 * inch`)
- `PAD`: margin kept clear of ink inside each note
- `COLS`, `ROWS`: how many notes fit on each sheet
- `FIRST_WEEKDAY`: set to `calendar.MONDAY` for Monday-first weeks (headers and weekend shading follow automatically)

## License

[MIT](LICENSE)
