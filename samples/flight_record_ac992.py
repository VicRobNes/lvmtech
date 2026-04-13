"""Render a sample flight-record image for Air Canada AC 992 (MEX -> YYZ).

This replaces an Expedia-style email-receipt PDF fixture with an image-based
flight-record sample that mirrors the layout shown in the reference screenshot.

Run:
    python samples/flight_record_ac992.py

Writes samples/flight_record_ac992.png next to this script.
"""

from __future__ import annotations

import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.stderr.write(
        "Pillow is required. Install it with:  pip install Pillow\n"
    )
    sys.exit(1)


# ---- Flight data (edit here to regenerate with different values) -----------

AIRLINE = "Air Canada AC 992"
UPDATED = "Updated 1 day ago"
STATUS_PILL = "Arrived"
STATUS_TEXT = "Arrived 44 min late"

ORIGIN_CODE = "MEX"
ORIGIN_ACTUAL = "1:04 a.m."
ORIGIN_SCHEDULED = "Scheduled 1:05 a.m."
ORIGIN_DATE = "Saturday, April 11"
ORIGIN_TERMINAL = "1"
ORIGIN_GATE = "-"

DEST_CODE = "YYZ"
DEST_ACTUAL = "8:39 a.m."
DEST_SCHEDULED = "Scheduled 7:55 a.m."
DEST_DATE = "Saturday, April 11"
DEST_TERMINAL = "1"
DEST_GATE = "E75"
DEST_BAGGAGE = "9"


# ---- Styling ---------------------------------------------------------------

WIDTH, HEIGHT = 720, 330
BG = (255, 255, 255)
INK = (20, 20, 20)
MUTED = (120, 120, 120)
ORANGE = (205, 78, 20)          # route / times accent
ORANGE_PILL_BG = (205, 78, 20)
MAPLE_RED = (220, 40, 40)

LEFT = 28
RIGHT = WIDTH - 28


def _font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    """Best-effort TrueType lookup; fall back to default bitmap font."""
    candidates = []
    if bold:
        candidates += [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "DejaVuSans-Bold.ttf",
            "Arial Bold.ttf",
        ]
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "DejaVuSans.ttf",
        "Arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def _text_width(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    left, _, right, _ = draw.textbbox((0, 0), text, font=font)
    return right - left


def _draw_maple_leaf(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """Simple filled circle as a maple-leaf stand-in (keeps the script
    dependency-free; an SVG leaf isn't worth a new dep for a fixture)."""
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=MAPLE_RED)


def render(out_path: str) -> None:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    f_title = _font(22, bold=True)
    f_muted = _font(13)
    f_pill = _font(13, bold=True)
    f_status = _font(14)
    f_code = _font(22, bold=True)
    f_big = _font(32, bold=True)
    f_label = _font(13)
    f_value = _font(14, bold=True)

    # Header: maple leaf + airline
    _draw_maple_leaf(draw, LEFT + 9, 28, 9)
    draw.text((LEFT + 26, 15), AIRLINE, font=f_title, fill=INK)

    # Updated line
    draw.text((LEFT, 48), UPDATED, font=f_muted, fill=MUTED)

    # Status pill + text
    pill_text = STATUS_PILL
    pill_pad_x, pill_pad_y = 10, 4
    pw = _text_width(draw, pill_text, f_pill) + 2 * pill_pad_x
    ph = 22
    pill_x, pill_y = LEFT, 76
    draw.rounded_rectangle(
        (pill_x, pill_y, pill_x + pw, pill_y + ph),
        radius=4,
        fill=ORANGE_PILL_BG,
    )
    draw.text(
        (pill_x + pill_pad_x, pill_y + pill_pad_y - 1),
        pill_text,
        font=f_pill,
        fill=(255, 255, 255),
    )
    draw.text(
        (pill_x + pw + 10, pill_y + pill_pad_y),
        STATUS_TEXT,
        font=f_status,
        fill=INK,
    )

    # Route line: MEX ---- YYZ
    route_y = 130
    origin_label_w = _text_width(draw, ORIGIN_CODE, f_code)
    dest_label_w = _text_width(draw, DEST_CODE, f_code)

    draw.text((LEFT, route_y - 22), ORIGIN_CODE, font=f_code, fill=INK)
    draw.text(
        (RIGHT - dest_label_w, route_y - 22),
        DEST_CODE,
        font=f_code,
        fill=INK,
    )

    dot_r = 6
    line_x0 = LEFT + origin_label_w // 2
    line_x1 = RIGHT - dest_label_w // 2
    draw.line((line_x0 + dot_r, route_y, line_x1 - dot_r, route_y),
              fill=ORANGE, width=3)
    draw.ellipse(
        (line_x0 - dot_r, route_y - dot_r, line_x0 + dot_r, route_y + dot_r),
        fill=ORANGE,
    )
    draw.ellipse(
        (line_x1 - dot_r, route_y - dot_r, line_x1 + dot_r, route_y + dot_r),
        fill=ORANGE,
    )

    # Actual times
    times_y = route_y + 18
    draw.text((LEFT, times_y), ORIGIN_ACTUAL, font=f_big, fill=ORANGE)
    dest_actual_w = _text_width(draw, DEST_ACTUAL, f_big)
    draw.text((RIGHT - dest_actual_w, times_y), DEST_ACTUAL, font=f_big, fill=ORANGE)

    # Scheduled subtext
    sched_y = times_y + 48
    draw.text((LEFT, sched_y), ORIGIN_SCHEDULED, font=f_status, fill=INK)
    draw.text((LEFT, sched_y + 20), ORIGIN_DATE, font=f_status, fill=INK)

    dest_sched_w = _text_width(draw, DEST_SCHEDULED, f_status)
    dest_date_w = _text_width(draw, DEST_DATE, f_status)
    draw.text((RIGHT - dest_sched_w, sched_y), DEST_SCHEDULED, font=f_status, fill=INK)
    draw.text((RIGHT - dest_date_w, sched_y + 20), DEST_DATE, font=f_status, fill=INK)

    # Divider
    divider_y = sched_y + 52
    draw.line((LEFT, divider_y, RIGHT, divider_y), fill=(230, 230, 230), width=1)

    # Footer: terminal / gate (/ baggage on dest)
    foot_label_y = divider_y + 10
    foot_value_y = foot_label_y + 16

    # Origin side
    draw.text((LEFT, foot_label_y), "Terminal", font=f_label, fill=MUTED)
    draw.text((LEFT, foot_value_y), ORIGIN_TERMINAL, font=f_value, fill=INK)
    draw.text((LEFT + 80, foot_label_y), "Gate", font=f_label, fill=MUTED)
    draw.text((LEFT + 80, foot_value_y), ORIGIN_GATE, font=f_value, fill=INK)

    # Destination side: Terminal | Gate | Baggage, right-aligned
    dest_cols = [
        ("Terminal", DEST_TERMINAL),
        ("Gate", DEST_GATE),
        ("Baggage", DEST_BAGGAGE),
    ]
    col_gap = 70
    # Compute x positions from the right edge
    col_widths = []
    for label, value in dest_cols:
        col_widths.append(
            max(_text_width(draw, label, f_label), _text_width(draw, value, f_value))
        )
    total_w = sum(col_widths) + col_gap * (len(dest_cols) - 1)
    x = RIGHT - total_w
    for (label, value), w in zip(dest_cols, col_widths):
        draw.text((x, foot_label_y), label, font=f_label, fill=MUTED)
        draw.text((x, foot_value_y), value, font=f_value, fill=INK)
        x += w + col_gap

    img.save(out_path, "PNG")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "flight_record_ac992.png")
    render(out)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
