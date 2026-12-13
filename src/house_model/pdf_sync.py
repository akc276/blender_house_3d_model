"""Synchronize digitalized_floor_plan_LABELED.pdf with latest 3D dimensions, vector elevation, and Cycles renders."""

from __future__ import annotations

from pathlib import Path
import math
import shutil
import tempfile

import pymupdf

NAVY = (15 / 255, 41 / 255, 66 / 255)
BLUE_HDR = (30 / 255, 58 / 255, 138 / 255)
CARD_BG = (248 / 255, 250 / 255, 252 / 255)
CARD_BORDER = (203 / 255, 213 / 255, 225 / 255)
SLATE_TEXT = (30 / 255, 41 / 255, 59 / 255)
SLATE_SUB = (203 / 255, 213 / 255, 225 / 255)
DARK_SLATE = (51 / 255, 65 / 255, 85 / 255)
RED_DARK = (153 / 255, 27 / 255, 27 / 255)
GREEN_DARK = (20 / 255, 83 / 255, 45 / 255)
SKY_BG = (240 / 255, 249 / 255, 255 / 255)
WALL_STROKE = (30 / 255, 41 / 255, 59 / 255)
TEAK_FILL = (161 / 255, 98 / 255, 7 / 255)
TEAK_LIGHT = (217 / 255, 179 / 255, 130 / 255)
MS_CHARCOAL = (55 / 255, 65 / 255, 81 / 255)
SOLAR_BLUE = (29 / 255, 78 / 255, 216 / 255)
OHT_BLUE = (191 / 255, 219 / 255, 254 / 255)
SWH_AMBER = (254 / 255, 215 / 255, 170 / 255)
ASPHALT = (148 / 255, 255 * 0 + 163 / 255, 184 / 255)
WHITE = (1.0, 1.0, 1.0)
ROW_ALT = (241 / 255, 245 / 255, 249 / 255)


def _redact_text_rect(page: pymupdf.Page, rect: pymupdf.Rect) -> None:
    page.add_redact_annot(rect, fill=False)
    page.apply_redactions(images=0, graphics=0, text=0)


DOOR_AMBER = (180 / 255, 83 / 255, 9 / 255)
DOOR_CREAM = (1.0, 0.984, 0.922)
WINDOW_BLUE = (3 / 255, 105 / 255, 161 / 255)
WINDOW_FILL = (224 / 255, 242 / 255, 254 / 255)


def _draw_swing_door(
    page: pymupdf.Page,
    cutout_rect: pymupdf.Rect,
    hinge_x: float,
    hinge_y: float,
    radius: float,
    angle_start_deg: float,
    angle_end_deg: float,
    dashed: bool = True,
    cutout_fill: tuple[float, float, float] = DOOR_CREAM,
    stroke_col: tuple[float, float, float] = DOOR_AMBER,
    leaf_width: float = 1.5,
) -> None:
    """Draw a G0-identical CAD swing door: jamb cutout + leaf + 90-deg quarter arc."""
    page.draw_rect(cutout_rect, color=None, fill=cutout_fill)
    a0 = math.radians(angle_start_deg)
    a1 = math.radians(angle_end_deg)
    tip = pymupdf.Point(hinge_x + radius * math.cos(a0), hinge_y + radius * math.sin(a0))
    page.draw_line(pymupdf.Point(hinge_x, hinge_y), tip, color=stroke_col, width=leaf_width)
    pts = [
        pymupdf.Point(
            hinge_x + radius * math.cos(a0 + (a1 - a0) * k / 18.0),
            hinge_y + radius * math.sin(a0 + (a1 - a0) * k / 18.0),
        )
        for k in range(19)
    ]
    dash_spec = "[3 2] 0" if dashed else None
    page.draw_polyline(pts, color=stroke_col, width=0.95, dashes=dash_spec)


def _draw_sliding_door(page: pymupdf.Page, rect: pymupdf.Rect) -> None:
    """Draw a 2-track overlapping glass sliding door matching architectural CAD convention."""
    page.draw_rect(rect, color=WINDOW_BLUE, fill=WINDOW_FILL, width=0.8)
    mid_x = 0.5 * (rect.x0 + rect.x1)
    h = rect.height
    page.draw_rect(pymupdf.Rect(rect.x0 + 1.0, rect.y0 + 1.2, mid_x + 4.0, rect.y0 + 0.45 * h), color=WINDOW_BLUE, fill=WHITE, width=0.8)
    page.draw_rect(pymupdf.Rect(mid_x - 4.0, rect.y0 + 0.55 * h, rect.x1 - 1.0, rect.y1 - 1.2), color=WINDOW_BLUE, fill=WHITE, width=0.8)


def _draw_pill(
    page: pymupdf.Page,
    rect: pymupdf.Rect,
    label: str,
    border_col: tuple[float, float, float],
    text_col: tuple[float, float, float],
    fill_col: tuple[float, float, float] = WHITE,
    fontsize: float = 5.8,
) -> None:
    """Draw a bordered badge and center single-line text using insert_text (never clipped by short rects)."""
    page.draw_rect(rect, color=border_col, fill=fill_col, width=0.8)
    fs = fontsize
    tw = pymupdf.get_text_length(label, fontname="hebo", fontsize=fs)
    while tw > rect.width - 3.0 and fs > 4.2:
        fs -= 0.2
        tw = pymupdf.get_text_length(label, fontname="hebo", fontsize=fs)
    tx = rect.x0 + 0.5 * (rect.width - tw)
    ty = rect.y0 + 0.5 * rect.height + fs * 0.35
    page.insert_text(pymupdf.Point(tx, ty), label, fontname="hebo", fontsize=fs, color=text_col)


def _draw_bed_2d(page: pymupdf.Page, rect: pymupdf.Rect, orient: str = "W") -> None:
    """Draw FUT-R4 architectural bed symbol (frame, mattress, duvet fold, two pillows, side tables)."""
    edge = (168 / 255, 148 / 255, 120 / 255)
    fill = (242 / 255, 236 / 255, 226 / 255)
    duvet = (232 / 255, 223 / 255, 209 / 255)
    page.draw_rect(rect, color=edge, fill=fill, width=0.7)
    if orient in ("W", "E"):
        pad = 2.0
        pw = min(14.0, rect.width * 0.24)
        ph = (rect.height - 3.0 * pad) * 0.5
        if orient == "W":
            page.draw_rect(pymupdf.Rect(rect.x0 + rect.width * 0.34, rect.y0 + 1.0, rect.x1 - 1.0, rect.y1 - 1.0), color=edge, fill=duvet, width=0.5)
            px0, px1 = rect.x0 + 2.0, rect.x0 + 2.0 + pw
        else:
            page.draw_rect(pymupdf.Rect(rect.x0 + 1.0, rect.y0 + 1.0, rect.x1 - rect.width * 0.34, rect.y1 - 1.0), color=edge, fill=duvet, width=0.5)
            px0, px1 = rect.x1 - 2.0 - pw, rect.x1 - 2.0
        page.draw_rect(pymupdf.Rect(px0, rect.y0 + pad, px1, rect.y0 + pad + ph), color=edge, fill=WHITE, width=0.5)
        page.draw_rect(pymupdf.Rect(px0, rect.y1 - pad - ph, px1, rect.y1 - pad), color=edge, fill=WHITE, width=0.5)
        st_x0, st_x1 = (rect.x0, rect.x0 + 14.0) if orient == "W" else (rect.x1 - 14.0, rect.x1)
        page.draw_rect(pymupdf.Rect(st_x0, rect.y0 - 12.0, st_x1, rect.y0 - 1.5), color=edge, fill=fill, width=0.5)
        page.draw_rect(pymupdf.Rect(st_x0, rect.y1 + 1.5, st_x1, rect.y1 + 12.0), color=edge, fill=fill, width=0.5)


def _draw_tv_2d(page: pymupdf.Page, rect: pymupdf.Rect, screen_side: str = "E", label: str = "TV") -> None:
    """Draw a compact TV console + crisp dark screen bar + TV tag opposite a bed or sofa."""
    edge = (168 / 255, 148 / 255, 120 / 255)
    fill = (242 / 255, 236 / 255, 226 / 255)
    page.draw_rect(rect, color=edge, fill=fill, width=0.7)
    if screen_side == "W":
        scr = pymupdf.Rect(rect.x0 + 1.0, rect.y0 + 3.0, rect.x0 + 3.8, rect.y1 - 3.0)
    elif screen_side == "E":
        scr = pymupdf.Rect(rect.x1 - 3.8, rect.y0 + 3.0, rect.x1 - 1.0, rect.y1 - 3.0)
    elif screen_side == "S":
        scr = pymupdf.Rect(rect.x0 + 3.0, rect.y1 - 3.8, rect.x1 - 3.0, rect.y1 - 1.0)
    else:
        scr = pymupdf.Rect(rect.x0 + 3.0, rect.y0 + 1.0, rect.x1 - 3.0, rect.y0 + 3.8)
    page.draw_rect(scr, color=MS_CHARCOAL, fill=MS_CHARCOAL, width=0.4)
    fs = 4.6
    tw = pymupdf.get_text_length(label, fontname="hebo", fontsize=fs)
    tx = rect.x0 + 0.5 * (rect.width - tw)
    ty = rect.y0 + 0.5 * rect.height + fs * 0.35
    if screen_side in ("W", "E"):
        cx = rect.x0 + 0.5 * (rect.width + (3.2 if screen_side == "W" else -3.2)) + fs * 0.35
        cy = rect.y0 + 0.5 * (rect.height + tw)
        page.insert_text(pymupdf.Point(cx, cy), label, fontname="hebo", fontsize=fs, color=RED_DARK, rotate=90)
    else:
        page.insert_text(pymupdf.Point(tx, ty + (1.2 if screen_side == "N" else -1.2)), label, fontname="hebo", fontsize=fs, color=RED_DARK)


def _draw_sofa_2d(page: pymupdf.Page, rect: pymupdf.Rect, back_side: str = "S") -> None:
    """Draw a 3-seat/2-seat sofa symbol with backrest & seat cushions."""
    edge = (168 / 255, 148 / 255, 120 / 255)
    fill = (242 / 255, 236 / 255, 226 / 255)
    back_fill = (224 / 255, 212 / 255, 195 / 255)
    page.draw_rect(rect, color=edge, fill=fill, width=0.7)
    if back_side == "E":
        page.draw_rect(pymupdf.Rect(rect.x1 - 7.0, rect.y0, rect.x1, rect.y1), color=edge, fill=back_fill, width=0.5)
    elif back_side == "W":
        page.draw_rect(pymupdf.Rect(rect.x0, rect.y0, rect.x0 + 7.0, rect.y1), color=edge, fill=back_fill, width=0.5)
    elif back_side == "S":
        page.draw_rect(pymupdf.Rect(rect.x0, rect.y0, rect.x1, rect.y0 + 7.0), color=edge, fill=back_fill, width=0.5)
    else:
        page.draw_rect(pymupdf.Rect(rect.x0, rect.y1 - 7.0, rect.x1, rect.y1), color=edge, fill=back_fill, width=0.5)


def _clear_page_full(page: pymupdf.Page) -> None:
    page.add_redact_annot(pymupdf.Rect(0, 0, page.rect.width, page.rect.height), fill=WHITE)
    page.apply_redactions(images=2, graphics=1, text=0)
    page.draw_rect(pymupdf.Rect(0, 0, page.rect.width, page.rect.height), color=None, fill=WHITE)


def _draw_header(page: pymupdf.Page, title: str, subtitle: str) -> None:
    w = page.rect.width
    page.draw_rect(pymupdf.Rect(21.04, 14.98, w - 21.04, 80.87), color=None, fill=NAVY)
    page.insert_textbox(
        pymupdf.Rect(28.0, 23.0, w - 28.0, 48.0),
        title,
        fontname="hebo",
        fontsize=12.2,
        color=WHITE,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(28.0, 51.0, w - 28.0, 74.0),
        subtitle,
        fontname="helv",
        fontsize=8.4,
        color=SLATE_SUB,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )


def _fix_page1(page: pymupdf.Page) -> None:
    """Sync Page 1 GF plan: R9 3-Turn Stair @ W4 (17'-8\" car parking), D13 removed, R5 open to R8 + wide D5 (4'-0\"), unblocked R6 Almirah."""
    def px(inx: float) -> float:
        return 194.52 + inx * 1.07008

    def py(iny: float) -> float:
        return 922.08 - iny * 1.07020

    # 1. Open R5 completely into R8 Middle Hall (no walls & remove leftover O1 green pill box at y=436.9..445.7!)
    _redact_text_rect(page, pymupdf.Rect(372.0, 250.0, 444.0, 452.0))
    page.draw_rect(pymupdf.Rect(373.2, 266.0, 442.8, 452.0), color=None, fill=(0.980, 0.961, 1.0))
    page.draw_line(pymupdf.Point(373.2, 266.0), pymupdf.Point(373.2, 429.8), color=SLATE_TEXT, width=1.2)
    page.draw_line(pymupdf.Point(442.8, 266.0), pymupdf.Point(442.8, 429.8), color=SLATE_TEXT, width=1.2)
    page.insert_textbox(
        pymupdf.Rect(374.0, 326.0, 442.0, 392.0),
        "[R5]\nOPEN ALCOVE\n(5'-5\"×12'-0\"\nOpen to R8)",
        fontname="hebo",
        fontsize=6.4,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # 2. Widen D5 (4'-0") in place of R5 into R2 Back Lobby — erase all orphaned pill/window/leaf vectors & restore D2 (2'-6") + clean OTS-R2 & WM-R2 overlay
    _redact_text_rect(page, pymupdf.Rect(349.5, 167.2, 466.5, 256.4))
    _redact_text_rect(page, pymupdf.Rect(295.0, 205.0, 376.0, 224.5))
    _redact_text_rect(page, pymupdf.Rect(466.5, 167.2, 489.0, 183.8))
    _redact_text_rect(page, pymupdf.Rect(466.5, 194.2, 489.0, 206.0))
    _redact_text_rect(page, pymupdf.Rect(311.5, 226.5, 358.5, 238.0))
    # Clear legacy stale OTS/WM vector borders (graphics=1) inside non-pill interior bands only (preserve D1 & D2 leaves/arcs!)
    for clr_rect in (
        pymupdf.Rect(349.5, 167.2, 466.5, 226.0),
        pymupdf.Rect(466.5, 166.1, 489.0, 183.8),
        pymupdf.Rect(466.5, 194.2, 489.0, 206.0),
        pymupdf.Rect(374.0, 205.0, 442.0, 256.4),
    ):
        page.add_redact_annot(clr_rect, fill=ROW_ALT)
    page.apply_redactions(images=0, graphics=1, text=0)
    for fill_rect in (
        pymupdf.Rect(349.5, 167.2, 466.5, 226.0),
        pymupdf.Rect(466.5, 166.1, 489.0, 183.8),
        pymupdf.Rect(466.5, 194.2, 489.0, 206.0),
        pymupdf.Rect(374.0, 205.0, 442.0, 256.4),
    ):
        page.draw_rect(fill_rect, color=None, fill=ROW_ALT)

    # Room title & dimension above OTS-R2 dashed sky-well (clear of D1/D2/D3/D5/WM-R2)
    page.insert_textbox(
        pymupdf.Rect(340.0, 168.5, 438.0, 182.5),
        "[R2] Back Lobby (18'-2\"×7'-0\")",
        fontname="hebo",
        fontsize=6.0,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    # Mark OTS-R2 Ceiling Skylight Opening (X=98..170", Y=634..678" = 6'-0" x 3'-8", clear West of 3-turn MS-STAIR!)
    page.draw_rect(pymupdf.Rect(px(98.0), py(678.0), px(170.0), py(634.0)), color=WINDOW_BLUE, fill=None, width=0.9, dashes="[3 2]")
    page.insert_textbox(
        pymupdf.Rect(px(100.0), py(677.0), px(168.0), py(654.0)),
        "OTS-R2 (6'-0\"×3'-8\")\nSariya+Slider",
        fontname="hebo",
        fontsize=4.6,
        color=WINDOW_BLUE,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    # Protected WM-R2 Niche & Chhajja in R2 NE Corner (clear of D3 pill at x>=467, y=184..194)
    page.draw_rect(pymupdf.Rect(px(228.0), py(706.0), px(264.0), py(670.0)), color=DOOR_AMBER, fill=TEAK_LIGHT, width=0.8)
    page.insert_textbox(
        pymupdf.Rect(px(228.0), 167.5, 466.5, 183.2),
        "WM-R2 +",
        fontname="hebo",
        fontsize=4.6,
        color=(154 / 255, 52 / 255, 18 / 255),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px(228.0), 194.5, 466.5, 204.5),
        "Chhajja",
        fontname="hebo",
        fontsize=4.6,
        color=(154 / 255, 52 / 255, 18 / 255),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    # Wall Cleat + Storm Latch Stop on GF_IW1 beside [D2] (locks 15'-0" E-W slider shut in storms!)
    page.draw_rect(pymupdf.Rect(px(148.0), 247.0, px(164.0), 255.8), color=WINDOW_BLUE, fill=WHITE, width=0.7)
    page.insert_textbox(
        pymupdf.Rect(px(148.0), 247.5, px(164.0), 255.5),
        "Cleat",
        fontname="hebo",
        fontsize=4.2,
        color=WINDOW_BLUE,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    # Keep D3 (2'-6") & D2 (2'-6") badges crisp on top
    _redact_text_rect(page, pymupdf.Rect(466.5, 182.0, 510.5, 195.0))
    _draw_pill(
        page,
        pymupdf.Rect(467.0, 184.0, 509.7, 193.9),
        "D3 (2'-6\")",
        DOOR_AMBER,
        DOOR_AMBER,
        fill_col=(1.0, 0.984, 0.922),
        fontsize=5.8,
    )
    _draw_pill(
        page,
        pymupdf.Rect(311.5, 226.5, 358.5, 238.0),
        "D2 (2'-6\")",
        DOOR_AMBER,
        DOOR_AMBER,
        fill_col=WHITE,
        fontsize=5.8,
    )
    d5_x0, d5_x1 = px(175.0), px(223.0)
    _draw_swing_door(
        page,
        pymupdf.Rect(d5_x0, 256.4, d5_x1, 266.0),
        d5_x0,
        266.0,
        d5_x1 - d5_x0,
        90.0,
        0.0,
        cutout_fill=(0.980, 0.961, 1.0),
    )
    _draw_pill(
        page,
        pymupdf.Rect(d5_x0, 232.0, d5_x1, 244.0),
        "D5 (4'-0\" WIDE)",
        DOOR_AMBER,
        DOOR_AMBER,
        fill_col=WHITE,
        fontsize=5.8,
    )

    # 3. Draw R9 Driveway 3-Turn Staircase at rear (X=14..98", Y=226..324") + remove D13 (ONLY D9 in R9!)
    _redact_text_rect(page, pymupdf.Rect(210.0, 565.0, 333.5, 860.0))
    # Remove any sliced LPG fragment sticking left of OW4 & old clipped W4/W5/W6/R10/R12 text fragments
    _redact_text_rect(page, pymupdf.Rect(190.0, 575.0, 212.0, 602.0))
    _redact_text_rect(page, pymupdf.Rect(344.0, 685.0, 440.0, 735.0))
    _redact_text_rect(page, pymupdf.Rect(344.0, 810.0, 430.0, 860.0))
    _redact_text_rect(page, pymupdf.Rect(355.0, 576.0, 404.0, 591.0))

    page.draw_rect(pymupdf.Rect(209.5, 564.6, 331.5, 855.0), color=None, fill=(0.925, 0.992, 0.961))
    # Heal OW4 left wall where old LPG label box pierced it + IW10 bottom corner notch near W6
    page.draw_rect(pymupdf.Rect(191.5, 581.0, 194.5, 596.0), color=None, fill=WHITE)
    page.draw_rect(pymupdf.Rect(194.5, 581.0, 209.5, 596.0), color=None, fill=(30 / 255, 41 / 255, 59 / 255))
    page.draw_rect(pymupdf.Rect(331.5, 795.0, 341.1, 822.0), color=None, fill=(30 / 255, 41 / 255, 59 / 255))
    # Restore clean D9 (3'-6") pill on IW10, W5 on IW10, W6 on IW5, W4 & LPG Bay in R7, and clean R10/R12 labels
    _draw_pill(
        page,
        pymupdf.Rect(357.9, 579.0, 400.7, 588.8),
        "D9 (3'-6\")",
        (180 / 255, 83 / 255, 9 / 255),
        (180 / 255, 83 / 255, 9 / 255),
        fill_col=WHITE,
        fontsize=6.0,
    )
    _draw_pill(
        page,
        pymupdf.Rect(295.5, 704.2, 341.1, 714.0),
        "W5 (4'-0\")",
        (3 / 255, 105 / 255, 161 / 255),
        (3 / 255, 105 / 255, 161 / 255),
        fill_col=WHITE,
        fontsize=5.8,
    )
    _draw_pill(
        page,
        pymupdf.Rect(348.5, 813.0, 394.1, 822.9),
        "W6 (3'-6\")",
        (3 / 255, 105 / 255, 161 / 255),
        (3 / 255, 105 / 255, 161 / 255),
        fill_col=WHITE,
        fontsize=5.8,
    )
    _draw_pill(
        page,
        pymupdf.Rect(267.6, 538.0, 313.2, 548.5),
        "W4 (4'-0\")",
        (3 / 255, 105 / 255, 161 / 255),
        (3 / 255, 105 / 255, 161 / 255),
        fill_col=WHITE,
        fontsize=5.8,
    )
    _draw_pill(
        page,
        pymupdf.Rect(202.0, 538.0, 263.0, 548.5),
        "LPG Bay (3'×2')",
        (194 / 255, 65 / 255, 12 / 255),
        (194 / 255, 65 / 255, 12 / 255),
        fill_col=(1.0, 247 / 255, 237 / 255),
        fontsize=5.4,
    )
    page.draw_rect(pymupdf.Rect(341.1, 609.6, 405.0, 619.2), color=None, fill=(30 / 255, 41 / 255, 59 / 255))
    page.draw_rect(pymupdf.Rect(331.5, 620.0, 341.1, 685.0), color=None, fill=(30 / 255, 41 / 255, 59 / 255))
    page.draw_rect(pymupdf.Rect(341.2, 619.5, 442.5, 738.0), color=None, fill=(0.941, 0.992, 0.957))
    page.insert_textbox(
        pymupdf.Rect(343.0, 686.0, 441.0, 728.0),
        "[R10] Front Room / Study\n7'-11\" × 14'-0\"",
        fontname="hebo",
        fontsize=7.2,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.draw_rect(pymupdf.Rect(341.5, 834.0, 425.0, 858.0), color=None, fill=(0.941, 0.992, 0.957))
    page.insert_textbox(
        pymupdf.Rect(336.0, 838.0, 422.0, 856.0),
        "[R12] Front Porch",
        fontname="hebo",
        fontsize=7.6,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    # Remove stale "under stair" tag cleanly from D6 pill inside R4 Back Bedroom (preserving upper swing arc!)
    _redact_text_rect(page, pymupdf.Rect(297.0, 385.5, 347.0, 399.0))
    page.draw_rect(pymupdf.Rect(297.0, 377.0, 347.0, 399.0), color=None, fill=(0.937, 0.965, 1.0))
    _draw_pill(
        page,
        pymupdf.Rect(299.0, 381.0, 344.0, 391.5),
        "D6 (3'-0\")",
        DOOR_AMBER,
        DOOR_AMBER,
        fill_col=WHITE,
        fontsize=5.8,
    )

    # Compact 2-Turn Stair box (X=14..98", Y=256..324") — Faces D9 East, Parallel to W4 Window, LPG/Utility Below!
    st_x0, st_x_w1, st_x1 = px(14.0), px(44.0), px(98.0)
    st_y_s0, st_y_mid, st_y_n1 = py(256.0), py(290.0), py(324.0)
    page.draw_rect(pymupdf.Rect(st_x0, st_y_n1, st_x1, st_y_s0), color=SLATE_TEXT, fill=(241 / 255, 245 / 255, 249 / 255), width=0.9)
    # Landing West (over LPG Bay / Utility)
    page.draw_rect(pymupdf.Rect(st_x0, st_y_n1, st_x_w1, st_y_s0), color=SLATE_TEXT, fill=(226 / 255, 232 / 255, 240 / 255), width=0.8)
    # Divider between North leg (UP West from D9) and South leg (UP East to F-T1)
    page.draw_line(pymupdf.Point(st_x_w1, st_y_mid), pymupdf.Point(st_x1, st_y_mid), color=SLATE_TEXT, width=0.9)
    # Step lines parallel to Y (so flights climb East-West, PARALLEL to W4 window!)
    for k in range(1, 8):
        xk = st_x_w1 + k * (st_x1 - st_x_w1) / 8.0
        page.draw_line(pymupdf.Point(xk, st_y_n1), pymupdf.Point(xk, st_y_mid), color=DARK_SLATE, width=0.5)
        page.draw_line(pymupdf.Point(xk, st_y_mid), pymupdf.Point(xk, st_y_s0), color=DARK_SLATE, width=0.5)
    # Direction arrow on Flight 1 (enters facing D9 East, climbs West parallel to W4)
    page.draw_line(pymupdf.Point(st_x1 - 3.0, 0.5 * (st_y_n1 + st_y_mid)), pymupdf.Point(st_x_w1 + 4.0, 0.5 * (st_y_n1 + st_y_mid)), color=RED_DARK, width=0.9)
    page.insert_textbox(
        pymupdf.Rect(st_x0, st_y_s0 + 2.5, st_x1 + 10.0, st_y_s0 + 18.0),
        "<- UP (2-TURN @ D9)\nLPG / UTILITY BELOW",
        fontname="hebo",
        fontsize=4.9,
        color=RED_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(214.0, 745.0, 328.0, 815.0),
        "[R9] Driveway\n(20'-0\"×9'-6\" Clear\nCar Parking +\n2-Turn Stair @ D9)",
        fontname="hebo",
        fontsize=6.5,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # 4. Revert D7 to original X=248..284" & Alm_R6 to original IW2 South wall + Private Beds & Opposite TVs across G0 Rooms!
    # Also repaint R4 interior cleanly so Bed_R4 (private W-facing @ OW4) + R4_TV (@ IW8) render crisp!
    _redact_text_rect(page, pymupdf.Rect(212.0, 266.0, 368.0, 422.0))
    page.draw_rect(pymupdf.Rect(210.5, 266.0, 368.0, 420.1), color=None, fill=(0.937, 0.965, 1.0))
    _draw_bed_2d(page, pymupdf.Rect(px(14.5), py(575.0), px(92.0), py(509.0)), orient="W")
    _draw_tv_2d(page, pymupdf.Rect(px(147.0), py(570.0), px(157.5), py(514.0)), screen_side="W", label="TV")
    d6_x0, d6_x1 = px(104.0), px(140.0)
    page.draw_rect(pymupdf.Rect(209.5, 420.1, 368.0, 429.8), color=None, fill=(30 / 255, 41 / 255, 59 / 255))
    _draw_swing_door(page, pymupdf.Rect(d6_x0, 420.1, d6_x1, 429.8), d6_x1, 420.1, d6_x1 - d6_x0, 180.0, 90.0)
    _draw_pill(page, pymupdf.Rect(d6_x0 - 2.0, 389.5, d6_x1 + 2.0, 400.0), "D6 (3'-0\")", DOOR_AMBER, DOOR_AMBER, fill_col=WHITE, fontsize=5.8)
    alm4_x0, alm4_x1 = px(16.0), px(96.0)
    page.draw_rect(pymupdf.Rect(alm4_x0, py(491.0), alm4_x1, py(469.0)), color=TEAK_FILL, fill=TEAK_LIGHT, width=0.9)
    page.insert_textbox(pymupdf.Rect(alm4_x0 + 1.0, py(489.0), alm4_x1 - 1.0, py(471.0)), "Flush Almirah\n6'-6\"×2'×10'H", fontname="hebo", fontsize=5.0, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)
    page.insert_textbox(pymupdf.Rect(px(96.0), py(606.0), px(154.0), py(576.0)), "[R4] Back Bed (L)\n12'-0\" × 12'-0\"", fontname="hebo", fontsize=6.4, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)

    _redact_text_rect(page, pymupdf.Rect(451.0, 265.0, 606.5, 422.0))
    page.draw_rect(pymupdf.Rect(451.8, 265.4, 606.5, 420.1), color=None, fill=(0.937, 0.965, 1.0))
    # Bed_R6 (headboard on OW2 East facing West -> no full bed view from D7!) + R6_TV opposite on IW11
    _draw_bed_2d(page, pymupdf.Rect(px(307.0), py(581.0), px(384.5), py(515.0)), orient="E")
    _draw_tv_2d(page, pymupdf.Rect(px(241.5), py(576.0), px(252.0), py(520.0)), screen_side="E", label="TV")
    page.draw_rect(pymupdf.Rect(442.8, 420.1, 606.5, 429.8), color=None, fill=(30 / 255, 41 / 255, 59 / 255))
    d7_x0, d7_x1 = px(248.0), px(284.0)
    _draw_swing_door(
        page,
        pymupdf.Rect(d7_x0, 420.1, d7_x1, 429.8),
        d7_x0,
        420.1,
        d7_x1 - d7_x0,
        -90.0,
        0.0,
    )
    _draw_pill(
        page,
        pymupdf.Rect(d7_x0 - 2.0, 389.5, d7_x1 + 2.0, 400.0),
        "D7 (3'-0\")",
        DOOR_AMBER,
        DOOR_AMBER,
        fill_col=WHITE,
        fontsize=6.0,
    )
    alm_x0, alm_x1 = px(305.0), px(383.0)
    alm_y0, alm_y1 = py(493.0), py(469.0)
    page.draw_rect(pymupdf.Rect(alm_x0, alm_y0, alm_x1, alm_y1), color=TEAK_FILL, fill=TEAK_LIGHT, width=0.9)
    page.insert_textbox(
        pymupdf.Rect(alm_x0 + 2.0, alm_y0 + 3.0, alm_x1 - 2.0, alm_y1 - 2.0),
        "Flush Almirah\n6'-6\"×2'×10'H",
        fontname="hebo",
        fontsize=5.2,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px(244.0), py(606.0), px(306.0), py(576.0)),
        "[R6] Back Bed (R)\n12'-0\" × 12'-0\"",
        fontname="hebo",
        fontsize=6.4,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # Show 2D furniture & TVs in [R8] Middle Hall, [R10] Study & [R11] Drawing Room (preserve D8 & D10 pills!)
    _redact_text_rect(page, pymupdf.Rect(px(220.0), py(415.0), px(336.0), py(325.0)))
    f_edge = (168 / 255, 148 / 255, 120 / 255)
    f_fill = (242 / 255, 236 / 255, 226 / 255)
    # R8 Dining (West of open alcove) + Sofa + Coffee Table + TV facing Sofa on IW4
    page.draw_rect(pymupdf.Rect(px(164.0), py(394.0), px(236.0), py(356.0)), color=f_edge, fill=f_fill, width=0.7)
    for cx in (176.0, 200.0, 224.0):
        page.draw_rect(pymupdf.Rect(px(cx - 8.0), py(410.0), px(cx + 8.0), py(396.0)), color=f_edge, fill=WHITE, width=0.5)
        page.draw_rect(pymupdf.Rect(px(cx - 8.0), py(354.0), px(cx + 8.0), py(340.0)), color=f_edge, fill=WHITE, width=0.5)
    _draw_sofa_2d(page, pymupdf.Rect(px(272.0), py(424.0), px(352.0), py(390.0)), back_side="S")
    page.draw_rect(pymupdf.Rect(px(292.0), py(376.0), px(334.0), py(352.0)), color=f_edge, fill=f_fill, width=0.6)
    _draw_tv_2d(page, pymupdf.Rect(px(252.0), py(310.0), px(324.0), py(294.0)), screen_side="N", label="TV (Infront of Sofa)")
    page.insert_textbox(pymupdf.Rect(px(242.0), py(454.0), px(368.0), py(426.0)), "[R8] Middle Hall / Living (20'-8\"×14'-0\")", fontname="hebo", fontsize=7.0, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)
    _redact_text_rect(page, pymupdf.Rect(555.0, 505.0, 608.0, 545.0))
    _draw_pill(page, pymupdf.Rect(px(336.0), py(384.0), px(384.0), py(356.0)), "D8 (3'-0\" Garden)", DOOR_AMBER, DOOR_AMBER, fontsize=5.0)

    # R10 Study: Desk + Chair + Monitor/TV on IW11 (keep D10 intact!)
    _redact_text_rect(page, pymupdf.Rect(px(140.0), py(260.0), px(228.0), py(148.0)))
    page.draw_rect(pymupdf.Rect(px(160.0), py(178.0), px(214.0), py(152.0)), color=f_edge, fill=f_fill, width=0.7)
    page.draw_circle(pymupdf.Point(px(187.0), py(193.0)), 8.0, color=f_edge, fill=WHITE, width=0.6)
    _draw_tv_2d(page, pymupdf.Rect(px(221.0), py(198.0), px(231.5), py(154.0)), screen_side="E", label="TV")
    page.insert_textbox(pymupdf.Rect(px(140.0), py(268.0), px(216.0), py(212.0)), "[R10] Front Room / Study\n7'-11\" × 14'-0\"", fontname="hebo", fontsize=6.6, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)
    _redact_text_rect(page, pymupdf.Rect(382.0, 768.0, 444.0, 796.0))
    _draw_pill(page, pymupdf.Rect(px(178.0), py(142.0), px(231.0), py(127.0)), "D10 (3'-0\")", DOOR_AMBER, DOOR_AMBER, fontsize=5.6)

    # R11 Drawing Room: Sofa on OW2 + Coffee Table + TV facing Sofa on IW11 (clear of O3 Curtained!)
    # R11 Drawing Room: Sofa on OW2 + Coffee Table + TV facing Sofa on IW11 (clear of O3 Curtained!)
    _redact_text_rect(page, pymupdf.Rect(485.0, 626.0, 572.0, 650.0))
    _redact_text_rect(page, pymupdf.Rect(px(268.0), py(254.0), px(382.0), py(145.0)))
    _draw_pill(
        page,
        pymupdf.Rect(480.566, 624.8, 570.666, 636.8),
        "O3: Curtained (5'-0\")",
        border_col=(0.486, 0.227, 0.929),
        text_col=(0.427, 0.157, 0.851),
        fill_col=(0.961, 0.953, 1.0),
        fontsize=6.4,
    )
    _draw_sofa_2d(page, pymupdf.Rect(px(348.0), py(246.0), px(384.0), py(158.0)), back_side="E")
    page.draw_rect(pymupdf.Rect(px(298.0), py(224.0), px(328.0), py(178.0)), color=f_edge, fill=f_fill, width=0.6)
    _draw_tv_2d(page, pymupdf.Rect(px(264.0), py(224.0), px(275.0), py(172.0)), screen_side="E", label="TV")
    page.insert_textbox(pymupdf.Rect(px(264.0), py(155.0), px(362.0), py(132.0)), "[R11] Drawing Room (12'×14')", fontname="hebo", fontsize=6.4, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)

    # 5. Update legend rows & bottom green note
    _redact_text_rect(page, pymupdf.Rect(76.0, 1136.0, 245.0, 1153.0))
    page.insert_text(pymupdf.Point(78.6, 1148.0), "R5  Open Alcove -> Wide D5 (4')", fontname="hebo", fontsize=7.6, color=SLATE_TEXT)
    _redact_text_rect(page, pymupdf.Rect(250.0, 1136.0, 315.0, 1153.0))
    page.insert_text(pymupdf.Point(254.0, 1148.0), "5'-5\" × 12'-0\"", fontname="hebo", fontsize=7.6, color=SLATE_TEXT)

    _redact_text_rect(page, pymupdf.Rect(76.0, 1221.0, 250.0, 1238.0))
    page.insert_text(pymupdf.Point(78.6, 1233.0), "R9  Driveway (2-Turn Stair @ D9)", fontname="hebo", fontsize=7.6, color=SLATE_TEXT)

    _redact_text_rect(page, pymupdf.Rect(464.0, 1108.0, 800.0, 1124.0))
    page.insert_text(pymupdf.Point(465.8, 1120.0), "Walled Almirah - R6 Back Bedroom (R)", fontname="hebo", fontsize=7.5, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(700.7, 1120.0), "6'-6\" × 2'-0\" × 10'-0\" H", fontname="hebo", fontsize=7.3, color=DARK_SLATE)

    _redact_text_rect(page, pymupdf.Rect(464.0, 1250.0, 625.0, 1267.0))
    page.insert_text(pymupdf.Point(465.8, 1262.0), "Doors D1-D12, D14 (Swing Arcs Shown)", fontname="hebo", fontsize=7.5, color=SLATE_TEXT)

    _redact_text_rect(page, pymupdf.Rect(46.0, 1423.0, 790.0, 1441.0))
    page.insert_text(
        pymupdf.Point(49.0, 1435.5),
        "Overall Grid: 33'-3\" (399\") W × 60'-0\" (720\") D exact. R9 2-Turn Stair @ D9; R5 Open Alcove -> D5 (4'-0\"); Municipal Street Water & Sewer Shown.",
        fontname="helv",
        fontsize=7.2,
        color=GREEN_DARK,
    )

    # 6. G0 Street Water Inlet + Sewage Outlet + Exterior Kitchen Sullage Route (erase old x=213 vertical line through G1 label first!)
    _redact_text_rect(page, pymupdf.Rect(160.0, 976.0, 635.0, 1018.0))
    _redact_text_rect(page, pymupdf.Rect(184.0, 949.0, 405.0, 966.0))
    page.draw_rect(pymupdf.Rect(209.0, 924.0, 228.0, 978.0), color=None, fill=WHITE)
    # Restore G1 bottom border & fill over x=208..230 in case an earlier white box touched y=916..924
    page.draw_rect(pymupdf.Rect(209.0, 907.5, 228.0, 922.2), color=None, fill=(226 / 255, 232 / 255, 252 / 255))
    page.draw_line(pymupdf.Point(208.0, 922.2), pymupdf.Point(229.0, 922.2), color=SOLAR_BLUE, width=1.6)
    page.insert_textbox(
        pymupdf.Rect(184.0, 949.5, 405.0, 965.0),
        "G1: 13'-0\" Pillar-Free Gate (Bi-Fold / Telescopic)",
        fontname="hebo",
        fontsize=8.2,
        color=SOLAR_BLUE,
        align=pymupdf.TEXT_ALIGN_LEFT,
    )
    page.draw_rect(pymupdf.Rect(172.0, 978.0, 628.0, 1015.0), color=CARD_BORDER, fill=(241 / 255, 245 / 255, 249 / 255), width=0.7)
    # Blue Municipal Water Inlet from Left (-X) with WN-1 Street Water Supply Nozzle & Isolation Valve feeding UGWT-1
    page.draw_line(pymupdf.Point(174.0, 985.5), pymupdf.Point(460.0, 985.5), color=SOLAR_BLUE, width=1.4)
    page.draw_rect(pymupdf.Rect(388.0, 981.0, 404.0, 990.0), color=SOLAR_BLUE, fill=(219 / 255, 234 / 255, 254 / 255), width=0.9)
    page.draw_circle(pymupdf.Point(396.0, 985.5), 3.0, color=SOLAR_BLUE, fill=SOLAR_BLUE)
    page.draw_line(pymupdf.Point(460.0, 985.5), pymupdf.Point(460.0, 900.0), color=SOLAR_BLUE, width=1.2, dashes="[3 2]")
    page.insert_text(pymupdf.Point(214.0, 984.0), "<- MUNICIPAL WATER INLET (1\" Main)  |  WN-1 NOZZLE -> UGWT-1", fontname="hebo", fontsize=5.0, color=SOLAR_BLUE)
    # Main 6" Street Sewer Outlet + MH-1 Cast-Iron Circular Manhole + Exterior Kitchen Grease/Gully Trap
    page.draw_line(pymupdf.Point(174.0, 999.0), pymupdf.Point(604.0, 999.0), color=RED_DARK, width=1.6)
    page.draw_rect(pymupdf.Rect(194.0, 994.0, 204.5, 1004.0), color=RED_DARK, fill=TEAK_LIGHT, width=0.8)
    page.draw_circle(pymupdf.Point(199.25, 999.0), 4.0, color=RED_DARK, fill=TEAK_FILL)
    page.insert_text(pymupdf.Point(214.0, 997.5), "MH-1 (6\" SEWER MANHOLE, Flows W to Main)  <-  R13/OW2 IC Stack", fontname="hebo", fontsize=5.0, color=RED_DARK)
    page.draw_line(pymupdf.Point(598.0, 999.0), pymupdf.Point(598.0, 912.0), color=RED_DARK, width=1.1, dashes="[3 2]")
    page.draw_polyline(
        [
            pymupdf.Point(213.0, 560.0),
            pymupdf.Point(213.0, 932.0),
            pymupdf.Point(178.0, 932.0),
            pymupdf.Point(178.0, 999.0),
            pymupdf.Point(194.0, 999.0),
        ],
        color=DOOR_AMBER,
        width=1.0,
        dashes="[4 2] 0",
    )
    page.draw_rect(pymupdf.Rect(208.0, 568.0, 218.0, 578.0), color=DOOR_AMBER, fill=WHITE, width=0.7)
    page.insert_text(pymupdf.Point(214.0, 1011.2), "R7/F-R7 Sullage: Dedicated Exterior Line -> Grease & Water-Seal Gully Trap -> MH-1 (Odor/Pest Isolated)", fontname="hebo", fontsize=4.8, color=(154 / 255, 52 / 255, 18 / 255))


def _fix_page2(page: pymupdf.Page) -> None:
    """Fix F-P3 railing/note overlaps and update F-R5 + F-T1 R9 stairwell cutout."""
    _redact_text_rect(page, pymupdf.Rect(110.0, 928.0, 730.0, 954.0))
    page.insert_textbox(
        pymupdf.Rect(120.0, 934.0, 720.0, 952.0),
        "F-P3: 3'-6\" TEAK/WPC & CHARCOAL MS RAILING  |  OPEN SUNNY TERRACE (SOLAR IS ON G+1 CHHAT ABOVE)",
        fontname="hebo",
        fontsize=7.2,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    _redact_text_rect(page, pymupdf.Rect(40.0, 1378.0, 780.0, 1446.0))
    page.insert_text(
        pymupdf.Point(44.5, 1394.0),
        "FIRST FLOOR STRUCTURAL, ARCHITECTURAL & MEP ENGINEERING NOTES:",
        fontname="hebo",
        fontsize=7.6,
        color=GREEN_DARK,
    )
    page.insert_text(
        pymupdf.Point(44.5, 1416.0),
        "1. Structural Frame: Primary 9\" walls stack over GF gridlines (G-3/G-4/G-5/G-C/OW2/OW4); light 4.5\" AAC partitions rest on slab-flush bands (Page 7).",
        fontname="helv",
        fontsize=7.2,
        color=GREEN_DARK,
    )
    page.insert_text(
        pymupdf.Point(44.5, 1438.0),
        "2. Aligned Front Envelope: Flush [F-R7] + [F-R9] + [F-R9S] front wing paired with F-D7 (6'-0\") sliding glass portal opening onto sunny F-T1 terrace.",
        fontname="helv",
        fontsize=7.2,
        color=GREEN_DARK,
    )

    if "Enclosed MS-STAIR" not in page.get_text() or True:
        def px2(inx: float) -> float:
            return 192.81 + inx * 1.07817

        def py2(iny: float) -> float:
            return 928.20 - iny * 1.07818

        # --- COMPLETE 1F RESTRUCTURING: NO F-R1/F-V1, NO F-R4+F-R5; Master Suite + Big Master Washroom + [F-R7] + [F-L1] + [F-ST] ---
        _redact_text_rect(page, pymupdf.Rect(195.0, 145.0, 625.0, 922.0))

        # =========================================================================
        # STRICT CAD Z-ORDER LAYERING (SECTION 1E):
        # 1) Room/Terrace Fills -> 2) Walls -> 3) Furniture/Equipment -> 4) Doors/Windows/Arcs -> 5) Labels & Pills
        # =========================================================================
        wr_x0, wr_x1 = px2(241.0), px2(385.0)
        wr_xw0 = px2(232.0)
        wr_yn, wr_ys = py2(535.0), py2(469.0)
        ba_yn_div = py2(539.5)
        ba_yn_mid, ba_yn_r3 = py2(613.0), py2(706.0)
        r3_x0 = px2(317.5)
        iw2_y0, iw2_y1 = py2(469.0), py2(460.0)
        mb_x0, mb_x1 = px2(241.0), px2(385.0)
        mb_yn, mb_ys, mb_ys_in = py2(460.0), py2(283.0), py2(292.0)
        fl_x0, fl_x1, fl_ex = px2(14.0), px2(128.0), px2(241.0)
        fl_y_n, fl_y_c9, fl_y_m, fl_y_s, fl_y_so = py2(325.0), py2(283.0), py2(228.0), py2(202.0), py2(193.0)
        st_y_in, st_y_out = py2(115.0), py2(106.0)
        st_ex = px2(137.0)

        # --- LAYER 1: ALL ACTIVE ROOM FILLS + FADED PHASE-2 TERRACE ROOM FILLS ---
        page.draw_rect(pymupdf.Rect(px2(14.0), py2(706.0), px2(385.0), py2(14.0)), color=None, fill=(0.955, 0.969, 0.980))

        # Faded Phase-2 Blueprint Palette (distinguished cleanly from bold Phase-1 solid built!)
        fut_wall_fill = (182 / 255, 194 / 255, 209 / 255)
        fut_wall_edge = (148 / 255, 163 / 255, 184 / 255)
        fut_room_fill = (245 / 255, 248 / 255, 253 / 255)
        fut_wash_fill = (241 / 255, 248 / 255, 254 / 255)
        fut_bal_fill = (244 / 255, 251 / 255, 246 / 255)
        fut_furn_fill = (244 / 255, 239 / 255, 230 / 255)
        fut_furn_edge = (203 / 255, 190 / 255, 174 / 255)
        fut_door_col = (214 / 255, 174 / 255, 134 / 255)
        fut_door_cream = (252 / 255, 249 / 255, 244 / 255)
        fut_win_col = (135 / 255, 182 / 255, 212 / 255)
        fut_win_fill = (240 / 255, 248 / 255, 254 / 255)
        fut_text = (112 / 255, 128 / 255, 148 / 255)

        # Faded Phase-2 Future Room Fills (Rear FUT-R1/R2/R4/R5 + Front FUT-R10/R11/BAL)
        page.draw_rect(pymupdf.Rect(px2(14.0), py2(706.0), px2(81.5), py2(622.0)), color=None, fill=fut_wash_fill)
        page.draw_rect(pymupdf.Rect(px2(90.5), py2(706.0), px2(308.5), py2(622.0)), color=None, fill=fut_room_fill)
        page.draw_rect(pymupdf.Rect(px2(14.0), py2(613.0), px2(158.0), py2(469.0)), color=None, fill=fut_room_fill)
        page.draw_rect(pymupdf.Rect(px2(167.0), py2(613.0), px2(232.0), py2(469.0)), color=None, fill=fut_room_fill)
        page.draw_rect(pymupdf.Rect(px2(137.0), py2(283.0), px2(232.0), py2(115.0)), color=None, fill=fut_room_fill)
        page.draw_rect(pymupdf.Rect(px2(241.0), py2(283.0), px2(385.0), py2(115.0)), color=None, fill=fut_room_fill)
        page.draw_rect(pymupdf.Rect(px2(14.0), py2(106.0), px2(385.0), py2(14.0)), color=None, fill=fut_bal_fill)

        # Active Phase-1 Room Fills
        page.draw_rect(pymupdf.Rect(wr_x0, wr_yn, wr_x1, wr_ys), color=None, fill=(254 / 255, 243 / 255, 199 / 255))
        page.draw_rect(pymupdf.Rect(wr_x0, ba_yn_mid, wr_x1, ba_yn_div), color=None, fill=(224 / 255, 242 / 255, 254 / 255))
        page.draw_rect(pymupdf.Rect(r3_x0, ba_yn_r3, wr_x1, ba_yn_mid), color=None, fill=(224 / 255, 242 / 255, 254 / 255))
        page.draw_rect(pymupdf.Rect(px2(14.0), py2(460.0), px2(128.0), py2(334.0)), color=None, fill=(0.996, 0.976, 0.765))
        page.draw_rect(pymupdf.Rect(px2(137.0), py2(460.0), px2(232.0), py2(283.0)), color=None, fill=(240 / 255, 253 / 255, 244 / 255))
        page.draw_rect(pymupdf.Rect(mb_x0, mb_yn, mb_x1, mb_ys_in), color=None, fill=(239 / 255, 246 / 255, 255 / 255))
        page.draw_rect(pymupdf.Rect(fl_x0, fl_y_n, fl_x1, fl_y_s), color=None, fill=(240 / 255, 253 / 255, 244 / 255))
        page.draw_rect(pymupdf.Rect(fl_x1, py2(325.0), px2(137.0), fl_y_c9), color=None, fill=(240 / 255, 253 / 255, 244 / 255))
        page.draw_rect(pymupdf.Rect(fl_x1, fl_y_c9, fl_ex, fl_y_m), color=None, fill=(240 / 255, 253 / 255, 244 / 255))
        page.draw_rect(pymupdf.Rect(fl_x0, fl_y_so, fl_x1, st_y_in), color=None, fill=(237 / 255, 233 / 255, 254 / 255))

        # --- LAYER 2: FADED PHASE-2 WALLS + ACTIVE PHASE-1 STRUCTURAL & PARTITION WALLS ---
        # Faded Phase-2 9"/4.5" walls stacked strictly over G0 IW1/IW5/IW8/IW10/IW11 (drawn before Phase-1 solid walls!)
        for fwall in (
            pymupdf.Rect(px2(81.5), py2(706.0), px2(90.5), py2(622.0)),    # FUT-R1/R2 divider (G0)
            pymupdf.Rect(px2(14.0), py2(622.0), px2(167.0), py2(613.0)),   # FUT-R4 North IW1
            pymupdf.Rect(px2(158.0), py2(613.0), px2(167.0), py2(469.0)),  # FUT-R4 East IW8 (FUT-R5 stays open!)
            pymupdf.Rect(px2(137.0), py2(115.0), px2(385.0), py2(106.0)),  # FUT-R10/R11 Front South IW5
            pymupdf.Rect(px2(232.0), py2(283.0), px2(241.0), py2(115.0)),  # FUT-R10/R11 Divider IW11
            pymupdf.Rect(px2(137.0), py2(228.0), px2(142.0), py2(106.0)),  # FUT-R10 West IW10 tie along F-ST/L1
        ):
            page.draw_rect(fwall, color=fut_wall_edge, fill=fut_wall_fill, width=0.6, dashes="[3 2]")
        # Faded outer rear/side wall reinforcement hints for FUT-BAL front railing line (G0 OW3 line Y=0..14)
        page.draw_rect(pymupdf.Rect(px2(14.0), py2(14.0), px2(385.0), py2(6.0)), color=fut_wall_edge, fill=fut_wall_fill, width=0.6, dashes="[3 2]")
        page.draw_rect(pymupdf.Rect(px2(0.0), py2(720.0), px2(14.0), py2(6.0)), color=None, fill=WALL_STROKE)
        page.draw_rect(pymupdf.Rect(px2(0.0), py2(720.0), px2(399.0), py2(706.0)), color=None, fill=WALL_STROKE)
        page.draw_rect(pymupdf.Rect(px2(385.0), py2(720.0), px2(399.0), py2(6.0)), color=None, fill=WALL_STROKE)
        page.draw_rect(pymupdf.Rect(wr_xw0, py2(622.0), wr_x0, wr_ys), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(wr_x0, ba_yn_div, px2(399.0), wr_yn), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(232.0), py2(622.0), px2(317.5), ba_yn_mid), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(308.5), ba_yn_r3, r3_x0, ba_yn_mid), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(14.0), iw2_y0, px2(399.0), iw2_y1), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(128.0), py2(460.0), px2(137.0), py2(325.0)), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(14.0), py2(334.0), px2(137.0), py2(325.0)), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(232.0), py2(460.0), px2(241.0), py2(283.0)), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(137.0), mb_ys_in, px2(399.0), mb_ys), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(142.0), mb_ys_in, px2(226.0), mb_ys), color=None, fill=(240 / 255, 253 / 255, 244 / 255))
        page.draw_rect(pymupdf.Rect(fl_x0, fl_y_s, st_ex, fl_y_so), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(fl_x1, fl_y_m - 4.0, fl_ex, fl_y_m + 3.0), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(px2(232.0), fl_y_c9, fl_ex, fl_y_m + 3.0), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(fl_x1, fl_y_m, st_ex, st_y_out), color=None, fill=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(fl_x0, st_y_in, st_ex, st_y_out), color=None, fill=DARK_SLATE)

        # --- LAYER 3: FADED PHASE-2 FURNITURE/FIXTURES + ACTIVE FURNITURE, STAIR SHAFT & EQUIPMENT ---
        # Faded Phase-2 Interior Furniture & Fixtures (matching Page 1/2 architectural detailing, softly muted)
        # 1) FUT-R1 Wash L fixtures (WC over G0 OW1 edge, Basin, Shower drain) + Overhead Vent Duct
        page.draw_rect(pymupdf.Rect(px2(18.0), py2(702.0), px2(42.0), py2(676.0)), color=fut_win_col, fill=WHITE, width=0.6, dashes="[2 2]")
        page.draw_circle(pymupdf.Point(px2(62.0), py2(688.0)), 6.0, color=fut_win_col, fill=fut_win_fill, width=0.6)
        page.draw_rect(pymupdf.Rect(px2(20.0), py2(640.0), px2(50.0), py2(624.0)), color=fut_win_col, fill=WHITE, width=0.6, dashes="[2 2]")
        # 2) FUT-R2 Rear Lobby Vanity Counter + Roof Skylight Shaft (FUT-LT, neighbor OW1 stays solid!)
        page.draw_rect(pymupdf.Rect(px2(180.0), py2(642.0), px2(236.0), py2(624.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.6, dashes="[2 2]")
        page.draw_rect(pymupdf.Rect(px2(138.0), py2(700.0), px2(196.0), py2(674.0)), color=fut_win_col, fill=fut_win_fill, width=0.6, dashes="[2 2]")
        # 3) FUT-R4 Rear Bedroom Double Bed + Side Tables + Almirah on IW8
        page.draw_rect(pymupdf.Rect(px2(20.0), py2(582.0), px2(98.0), py2(510.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.7, dashes="[3 2]")
        page.draw_rect(pymupdf.Rect(px2(22.0), py2(576.0), px2(40.0), py2(516.0)), color=fut_furn_edge, fill=WHITE, width=0.5)
        page.draw_rect(pymupdf.Rect(px2(138.0), py2(610.0), px2(158.0), py2(536.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.7, dashes="[2 2]")
        # 4) FUT-R10 Study Desk + Shelf (placed in South-West corner clear of [F-R9] & INV-BAT-1F at F-IW4!)
        page.draw_rect(pymupdf.Rect(px2(142.0), py2(158.0), px2(206.0), py2(120.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.7, dashes="[3 2]")
        # 5) FUT-R11 Front Lounge Daybed/Sofa + Table + Wardrobe Niche on IW11
        page.draw_rect(pymupdf.Rect(px2(242.0), py2(226.0), px2(262.0), py2(154.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.7, dashes="[2 2]")
        page.draw_rect(pymupdf.Rect(px2(304.0), py2(198.0), px2(378.0), py2(132.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.7, dashes="[3 2]")
        page.draw_circle(pymupdf.Point(px2(335.0), py2(214.0)), 11.0, color=fut_furn_edge, fill=fut_furn_fill, width=0.6)
        # 6) FUT-BAL Sit-out Table & Chairs (East) + Relocated [FUT] INV-BAT-1F Bay on F-T1 West (outdoors!)
        page.draw_circle(pymupdf.Point(px2(315.0), py2(60.0)), 13.0, color=fut_furn_edge, fill=fut_furn_fill, width=0.6)
        page.draw_rect(pymupdf.Rect(px2(18.0), py2(46.0), px2(78.0), py2(20.0)), color=fut_door_col, fill=fut_door_cream, width=0.8, dashes="[3 2]")

        # Faded Phase-2 Doors (Swing Arcs) & Windows (Drawn BEFORE Active Phase-1 Overlay!)
        _draw_swing_door(page, pymupdf.Rect(px2(81.5), py2(672.0), px2(90.5), py2(642.0)), px2(81.5), py2(672.0), py2(642.0) - py2(672.0), 180.0, 90.0, cutout_fill=fut_door_cream, stroke_col=fut_door_col, leaf_width=1.1)
        _draw_swing_door(page, pymupdf.Rect(px2(158.0), py2(516.0), px2(167.0), py2(480.0)), px2(158.0), py2(516.0), py2(480.0) - py2(516.0), 180.0, 90.0, cutout_fill=fut_door_cream, stroke_col=fut_door_col, leaf_width=1.1)
        _draw_swing_door(page, pymupdf.Rect(px2(232.0), py2(204.0), px2(241.0), py2(170.0)), px2(232.0), py2(204.0), py2(170.0) - py2(204.0), 180.0, 90.0, cutout_fill=fut_door_cream, stroke_col=fut_door_col, leaf_width=1.1)
        _draw_swing_door(page, pymupdf.Rect(px2(252.0), py2(115.0), px2(288.0), py2(106.0)), px2(252.0), py2(106.0), px2(288.0) - px2(252.0), 90.0, 0.0, cutout_fill=fut_door_cream, stroke_col=fut_door_col, leaf_width=1.1)
        # Faded Windows & Lights (FUT-W1 -> Shaft, FUT-W5 -> N, FUT-W6 -> N, FUT-W7 -> E Garden)
        page.draw_rect(pymupdf.Rect(px2(54.0), py2(622.0), px2(102.0), py2(613.0)), color=fut_win_col, fill=fut_win_fill, width=0.7, dashes="[2 2]")
        page.draw_rect(pymupdf.Rect(px2(168.0), py2(115.0), px2(216.0), py2(106.0)), color=fut_win_col, fill=fut_win_fill, width=0.7, dashes="[2 2]")
        page.draw_rect(pymupdf.Rect(px2(306.0), py2(115.0), px2(366.0), py2(106.0)), color=fut_win_col, fill=fut_win_fill, width=0.7, dashes="[2 2]")
        page.draw_rect(pymupdf.Rect(px2(385.0), py2(223.0), px2(399.0), py2(175.0)), color=fut_win_col, fill=fut_win_fill, width=0.7, dashes="[2 2]")

        # Active Phase-1 Wardrobe, Furniture/TVs, Stair Shaft & Outdoor Mechanical Units (Crisp Solid ON TOP!)
        page.draw_rect(pymupdf.Rect(px2(241.0), py2(458.0), px2(263.0), py2(380.0)), color=TEAK_FILL, fill=TEAK_LIGHT, width=0.8)
        # [F-R8] Private Side-Axis Bed on OW2 East (avoids full bed view from F-D5 & clears F-D6!) + TV directly opposite bed
        _draw_bed_2d(page, pymupdf.Rect(px2(307.0), py2(449.0), px2(384.5), py2(383.0)), orient="E")
        _draw_tv_2d(page, pymupdf.Rect(px2(256.0), py2(442.0), px2(266.0), py2(390.0)), screen_side="E", label="TV")
        # [F-L1] Gallery Cozy 2-Seater Sofa + Coffee Table + Opposite TV + [F-R6D] Wardrobe Cabinets + [F-R9S] Store Racks
        _draw_sofa_2d(page, pymupdf.Rect(px2(138.5), py2(364.0), px2(168.0), py2(304.0)), back_side="W")
        page.draw_rect(pymupdf.Rect(px2(174.0), py2(348.0), px2(192.0), py2(320.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.6)
        _draw_tv_2d(page, pymupdf.Rect(px2(223.0), py2(414.0), px2(231.5), py2(372.0)), screen_side="W", label="TV")
        page.draw_rect(pymupdf.Rect(px2(244.0), py2(534.0), px2(360.0), py2(514.0)), color=TEAK_FILL, fill=TEAK_LIGHT, width=0.7)
        page.draw_rect(pymupdf.Rect(px2(15.0), py2(190.0), px2(35.0), py2(120.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.6)
        page.draw_rect(pymupdf.Rect(px2(38.0), py2(134.0), px2(118.0), py2(116.0)), color=fut_furn_edge, fill=fut_furn_fill, width=0.6)
        # OTS-R2 Cutout (X=98..170", Y=634..678") w/ Sariya Mesh & E-W Horizontal Slider (parked West over X=24..96")
        page.draw_rect(pymupdf.Rect(px2(24.0), py2(680.0), px2(172.0), py2(632.0)), color=ASPHALT, fill=None, width=0.7, dashes="[2 2]")
        page.draw_rect(pymupdf.Rect(px2(98.0), py2(678.0), px2(170.0), py2(634.0)), color=WINDOW_BLUE, fill=WHITE, width=1.1)
        for mx in range(106, 170, 12):
            page.draw_line(pymupdf.Point(px2(mx), py2(678.0)), pymupdf.Point(px2(mx), py2(634.0)), color=MS_CHARCOAL, width=0.45)
        for my in (645.0, 656.0, 667.0):
            page.draw_line(pymupdf.Point(px2(98.0), py2(my)), pymupdf.Point(px2(170.0), py2(my)), color=MS_CHARCOAL, width=0.45)
        page.draw_rect(pymupdf.Rect(px2(26.0), py2(679.0), px2(98.0), py2(633.0)), color=WINDOW_BLUE, fill=(224 / 255, 242 / 255, 254 / 255), width=0.9)

        # Active R9 Driveway Arrival Cutout ONLY (X=14..98", Y=256..324" -- stops cleanly at 1F!)
        st_x0, st_xw, st_x1 = px2(14.0), px2(44.0), px2(98.0)
        st_yn, st_ym, st_ys = py2(324.0), py2(290.0), py2(256.0)
        page.draw_rect(pymupdf.Rect(st_x0, st_yn, st_x1, st_ys), color=RED_DARK, fill=OHT_BLUE, width=1.1)
        page.draw_line(pymupdf.Point(st_xw, st_ym), pymupdf.Point(st_x1, st_ym), color=RED_DARK, width=0.8)
        for k in range(1, 8):
            xk = st_xw + k * (st_x1 - st_xw) / 8.0
            page.draw_line(pymupdf.Point(xk, st_yn), pymupdf.Point(xk, st_ym), color=DARK_SLATE, width=0.45)
            page.draw_line(pymupdf.Point(xk, st_ym), pymupdf.Point(xk, st_ys), color=DARK_SLATE, width=0.45)
        page.draw_rect(pymupdf.Rect(px2(18.0), st_y_in, px2(54.0), st_y_out), color=(194 / 255, 65 / 255, 12 / 255), fill=(254 / 255, 215 / 255, 170 / 255), width=0.8)

        # Open 3-Turn (4-Flight) MS-STAIR (X=208..308.5", Y=622..706"): Step 1 OPEN @ NW/W -> S -> E -> N -> Top Flight 4 West // F-IW1!
        page.draw_rect(pymupdf.Rect(px2(208.0), py2(706.0), px2(308.5), py2(622.0)), color=RED_DARK, fill=OHT_BLUE, width=1.0)
        page.draw_rect(pymupdf.Rect(px2(238.0), py2(676.0), px2(276.5), py2(650.0)), color=RED_DARK, fill=(241 / 255, 245 / 255, 249 / 255), width=0.7)  # center core
        # Treads: Flight 1 (West Y=626..676), Flight 2 (South X=238..276.5), Flight 3 (East Y=650..676), Flight 4 Top // F-IW1 (X=232..276.5)
        for ty in (638.5, 651.0, 663.5, 676.0):
            page.draw_line(pymupdf.Point(px2(208.0), py2(ty)), pymupdf.Point(px2(238.0), py2(ty)), color=DARK_SLATE, width=0.5)
        for tx in (238.0, 247.6, 257.2, 266.8, 276.5):
            page.draw_line(pymupdf.Point(px2(tx), py2(706.0)), pymupdf.Point(px2(tx), py2(676.0)), color=DARK_SLATE, width=0.5)
        for ty in (650.0, 658.7, 667.3, 676.0):
            page.draw_line(pymupdf.Point(px2(276.5), py2(ty)), pymupdf.Point(px2(308.5), py2(ty)), color=DARK_SLATE, width=0.5)
        for tx in (232.0, 240.9, 249.8, 258.7, 267.6, 276.5):
            page.draw_line(pymupdf.Point(px2(tx), py2(650.0)), pymupdf.Point(px2(tx), py2(622.0)), color=DARK_SLATE, width=0.55)
        # Wide-open bottom entry threshold at X=208, Y=622..656 (green line) + 3-turn directional arrow!
        page.draw_line(pymupdf.Point(px2(208.0), py2(674.0)), pymupdf.Point(px2(208.0), py2(624.0)), color=GREEN_DARK, width=1.6)
        page.draw_polyline([
            pymupdf.Point(px2(195.0), py2(640.0)), pymupdf.Point(px2(223.0), py2(640.0)),
            pymupdf.Point(px2(223.0), py2(691.0)), pymupdf.Point(px2(292.0), py2(691.0)),
            pymupdf.Point(px2(292.0), py2(636.0)), pymupdf.Point(px2(223.0), py2(636.0)),
            pymupdf.Point(px2(223.0), py2(612.0)),
        ], color=RED_DARK, width=1.15)
        page.draw_line(pymupdf.Point(px2(219.5), py2(619.0)), pymupdf.Point(px2(223.0), py2(612.0)), color=RED_DARK, width=1.15)
        page.draw_line(pymupdf.Point(px2(226.5), py2(619.0)), pymupdf.Point(px2(223.0), py2(612.0)), color=RED_DARK, width=1.15)
        # INV-BAT-1F recessed beneath SE Landing 2 & Flight 3 along F-IW13 (X=280.5..308.5", Y=650..706")
        page.draw_rect(pymupdf.Rect(px2(280.5), py2(706.0), px2(308.5), py2(650.0)), color=DOOR_AMBER, fill=(1.0, 237 / 255, 213 / 255), width=0.8, dashes="[3 2]")

        # --- LAYER 4: ALL DOORS (WITH 90-DEG DASHED ARCS), SLIDERS & WINDOWS ON TOP ---
        _draw_swing_door(page, pymupdf.Rect(px2(325.0), ba_yn_div, px2(355.0), wr_yn), px2(325.0), ba_yn_div, px2(355.0) - px2(325.0), -90.0, 0.0)
        _draw_swing_door(page, pymupdf.Rect(px2(196.0), iw2_y0, px2(232.0), iw2_y1), px2(196.0), iw2_y0, px2(232.0) - px2(196.0), -90.0, 0.0)
        _draw_swing_door(page, pymupdf.Rect(px2(292.0), iw2_y0, px2(328.0), iw2_y1), px2(292.0), iw2_y0, px2(328.0) - px2(292.0), -90.0, 0.0)
        _draw_swing_door(page, pymupdf.Rect(px2(128.0), py2(426.0), px2(137.0), py2(390.0)), px2(128.0), py2(426.0), py2(390.0) - py2(426.0), 180.0, 90.0)
        _draw_swing_door(page, pymupdf.Rect(px2(232.0), py2(360.0), px2(241.0), py2(324.0)), px2(241.0), py2(324.0), py2(324.0) - py2(360.0), 0.0, -90.0)
        _draw_swing_door(page, pymupdf.Rect(px2(82.0), fl_y_s, px2(112.0), fl_y_so), px2(112.0), fl_y_so, px2(112.0) - px2(82.0), 90.0, 180.0)
        # Active F-D11 (3'-0") Exterior Door on [F-R9] Pocket North-South Wall opening directly outside to North F-T1 / FUT-R10!
        _draw_swing_door(page, pymupdf.Rect(px2(140.0), fl_y_m - 4.0, px2(176.0), fl_y_m + 3.0), px2(140.0), fl_y_m - 4.0, px2(176.0) - px2(140.0), -90.0, 0.0)
        # Centered F-D7 6'-0" Slider (X=262..334") on 12'-0" [F-R8] North Wall F-IW4!
        _draw_sliding_door(page, pymupdf.Rect(px2(262.0), mb_ys_in, px2(334.0), mb_ys))

        page.draw_rect(pymupdf.Rect(px2(260.0), py2(622.0), px2(296.0), ba_yn_mid), color=WINDOW_BLUE, fill=WHITE, width=0.8)
        page.draw_rect(pymupdf.Rect(px2(385.0), py2(676.0), px2(399.0), py2(652.0)), color=WINDOW_BLUE, fill=WHITE, width=0.8)
        page.draw_rect(pymupdf.Rect(px2(46.0), iw2_y0, px2(94.0), iw2_y1), color=WINDOW_BLUE, fill=WINDOW_FILL, width=0.8)
        page.draw_rect(pymupdf.Rect(px2(54.0), py2(334.0), px2(102.0), py2(325.0)), color=WINDOW_BLUE, fill=WINDOW_FILL, width=0.8)
        page.draw_rect(pymupdf.Rect(px2(385.0), py2(376.0), px2(399.0), py2(328.0)), color=WINDOW_BLUE, fill=WINDOW_FILL, width=0.8)
        page.draw_rect(pymupdf.Rect(fl_x1, py2(226.0), st_ex, py2(204.0)), color=WINDOW_BLUE, fill=WINDOW_FILL, width=0.8)
        page.draw_rect(pymupdf.Rect(px2(68.0), st_y_in, px2(102.0), st_y_out), color=WINDOW_BLUE, fill=WINDOW_FILL, width=0.8)

        # --- LAYER 5: ALL WALL ID LABELS, PILLS & DIMENSION CALLOUTS ON TOP ---
        for wx, wy, wtag in (
            (px2(185.0), py2(716.0), "OW1 (Rear Boundary)"),
            (px2(236.0), py2(616.0), "F-IW1"),
            (px2(272.0), py2(536.0), "F-IW9"),
            (px2(215.0), iw2_y1 - 2.2, "F-IW2 (Over G0 IW2)"),
            (px2(345.0), mb_ys - 2.2, "F-IW4"),
            (px2(24.0), py2(328.0), "F-IW7"),
            (px2(30.0), fl_y_so - 2.2, "F-IW12"),
            (px2(103.5), st_y_out - 2.2, "F-C4C5"),
        ):
            page.insert_text(pymupdf.Point(wx, wy), wtag, fontname="hebo", fontsize=4.4, color=WHITE)
        # Vertical 9"/14" walls use crisp rotated vertical labels so text stays 100% inside wall thickness!
        for wx, wy, wtag in (
            (px2(9.0), py2(385.0), "OW4"),
            (px2(394.0), py2(385.0), "OW2"),
            (px2(134.0), py2(358.0), "F-IW10"),
            (px2(238.5), py2(408.0), "F-IW6"),
            (px2(238.5), py2(568.0), "F-IW11"),
            (px2(315.0), py2(656.0), "F-IW13"),
        ):
            page.insert_text(pymupdf.Point(wx, wy), wtag, fontname="hebo", fontsize=4.5, color=WHITE, rotate=90)
        # Faded Phase-2 Wall ID Tags
        page.insert_text(pymupdf.Point(px2(114.0), py2(616.0)), "F-IW1 (Fut)", fontname="hebo", fontsize=4.2, color=fut_text)
        page.insert_text(pymupdf.Point(px2(142.0), py2(552.0)), "F-IW8", fontname="hebo", fontsize=4.2, color=fut_text)
        page.insert_text(pymupdf.Point(px2(238.5), py2(150.0)), "F-IW11", fontname="hebo", fontsize=4.2, color=fut_text, rotate=90)
        page.insert_text(pymupdf.Point(px2(218.0), py2(109.0)), "F-IW5 (Fut)", fontname="hebo", fontsize=4.2, color=fut_text)

        _draw_pill(page, pymupdf.Rect(px2(316.0), wr_yn + 3.5, px2(360.0), wr_yn + 13.5), "F-D9 (2'-6\")", DOOR_AMBER, DOOR_AMBER, fontsize=5.0)
        _draw_pill(page, pymupdf.Rect(px2(256.0), py2(608.0), px2(300.0), py2(597.0)), "F-V2 (3'-0\")", WINDOW_BLUE, WINDOW_BLUE, fontsize=5.2)
        _draw_pill(page, pymupdf.Rect(px2(44.0), iw2_y0 - 13.0, px2(96.0), iw2_y0 - 2.0), "F-W2 (4'-0\")", WINDOW_BLUE, WINDOW_BLUE, fontsize=5.4)
        _draw_pill(page, pymupdf.Rect(px2(194.0), iw2_y1 + 2.5, px2(234.0), iw2_y1 + 12.5), "F-D8 (3')", DOOR_AMBER, DOOR_AMBER, fontsize=5.0)
        _draw_pill(page, pymupdf.Rect(px2(288.0), iw2_y1 + 2.5, px2(336.0), iw2_y1 + 12.5), "F-D6 (3'-0\")", DOOR_AMBER, DOOR_AMBER, fontsize=5.2)
        _draw_pill(page, pymupdf.Rect(px2(139.0), py2(414.0), px2(178.0), py2(404.0)), "F-D4 (3')", DOOR_AMBER, DOOR_AMBER, fontsize=5.0)
        _draw_pill(page, pymupdf.Rect(px2(52.0), py2(352.0), px2(104.0), py2(342.0)), "F-W3 (4'-0\" Int)", WINDOW_BLUE, WINDOW_BLUE, fontsize=5.2)
        _draw_pill(page, pymupdf.Rect(px2(243.0), py2(322.0), px2(282.0), py2(312.0)), "F-D5 (3')", DOOR_AMBER, DOOR_AMBER, fontsize=5.0)
        _draw_pill(page, pymupdf.Rect(px2(260.0), mb_ys + 3.0, px2(348.0), mb_ys + 14.0), "F-D7: 6'-0\" Slider <-> F-T1", WINDOW_BLUE, WINDOW_BLUE, fontsize=5.2)
        _draw_pill(page, pymupdf.Rect(px2(342.0), py2(357.0), px2(383.0), py2(347.0)), "F-W4 (4')", WINDOW_BLUE, WINDOW_BLUE, fontsize=5.0)
        _draw_pill(page, pymupdf.Rect(px2(74.0), fl_y_s - 12.0, px2(116.0), fl_y_s - 2.0), "F-D10 (2'-6\")", DOOR_AMBER, DOOR_AMBER, fontsize=4.8)
        _draw_pill(page, pymupdf.Rect(px2(138.0), py2(223.0), px2(182.0), py2(213.0)), "F-D11 (3')", DOOR_AMBER, DOOR_AMBER, fontsize=4.8)
        _draw_pill(page, pymupdf.Rect(st_ex + 2.0, py2(221.0), st_ex + 44.0, py2(209.0)), "F-W1B (3')", WINDOW_BLUE, WINDOW_BLUE, fontsize=4.8)
        _draw_pill(page, pymupdf.Rect(px2(64.0), st_y_out + 2.5, px2(106.0), st_y_out + 12.5), "F-V3 (2'-10\")", WINDOW_BLUE, WINDOW_BLUE, fontsize=4.8)
        _draw_pill(page, pymupdf.Rect(px2(15.0), st_y_out + 2.5, px2(60.0), st_y_out + 12.5), "LPG-1F (Out)", (194 / 255, 65 / 255, 12 / 255), (194 / 255, 65 / 255, 12 / 255), fill_col=(1.0, 247 / 255, 237 / 255), fontsize=4.8)

        page.draw_line(pymupdf.Point(wr_x0 + 3.0, ba_yn_div - 4.0), pymupdf.Point(wr_x1 - 3.0, ba_yn_div - 4.0), color=BLUE_HDR, width=0.7)
        page.insert_text(pymupdf.Point(wr_x0 + 18.0, ba_yn_div - 6.0), "<-- 12'-0\" W -->", fontname="hebo", fontsize=4.9, color=BLUE_HDR)
        page.insert_text(pymupdf.Point(wr_x0 + 3.0, ba_yn_mid + 16.0), "6'-1\" D", fontname="hebo", fontsize=4.8, color=BLUE_HDR)
        page.insert_text(pymupdf.Point(wr_x1 - 32.0, ba_yn_r3 + 10.0), "13'-10\" Total", fontname="hebo", fontsize=4.6, color=RED_DARK)
        page.insert_textbox(pymupdf.Rect(wr_x0 + 4.0, ba_yn_mid + 29.0, px2(322.0), ba_yn_div - 8.0), "[F-R6] BIG MASTER WASHROOM (~112 sf)\nLower Bay: 12'-0\"×6'-1\" (73 sf) | OW2 Outer\nDouble Vanity + Shower | Aligns R6 Walls", fontname="hebo", fontsize=4.9, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(r3_x0 + 2.0, ba_yn_r3 + 14.0, wr_x1 - 2.0, ba_yn_mid - 2.0), "WC WET CORE\n5'-7½\" × 7'-0\"\n(39.4 sf)\n100% SYNCED\nOVER G0 R3\n-> OW2 Stack", fontname="hebo", fontsize=5.1, color=BLUE_HDR, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(wr_x0 + 6.0, wr_yn + 14.0, wr_x1 - 6.0, wr_ys - 4.0), "[F-R6D] WALK-IN WARDROBE\n<-- 12'-0\" W  x  5'-6\" D --> (66.0 sq. ft.)\nBuffer Between [F-R8] Master & [F-R6] Bath", fontname="hebo", fontsize=5.8, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(16.0), py2(420.0), px2(106.0), py2(365.0)), "[F-R7] 1F Kitchen\n9'-6\" × 9'-9\"\n(92.6 sq. ft.)", fontname="hebo", fontsize=6.6, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_text(pymupdf.Point(px2(16.0), py2(354.0)), "Greywater -> Ext. Grease Trap (OW4)", fontname="hebo", fontsize=4.6, color=(154 / 255, 52 / 255, 18 / 255))
        page.insert_text(pymupdf.Point(px2(18.0), py2(365.0)), "6\" Chimney Duct -> Roof Cowl", fontname="hebo", fontsize=4.8, color=RED_DARK)
        page.insert_textbox(pymupdf.Rect(px2(142.0), py2(442.0), px2(216.0), py2(405.0)), "[F-L1] 7'-11\"×14'\nGallery (110.8 sf)\n-> F-D8 -> [FUT-R5]", fontname="hebo", fontsize=4.5, color=GREEN_DARK, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(252.0), py2(362.0), px2(340.0), py2(304.0)), "[F-R8] MASTER SUITE\n12'-0\"×14'-0\" (168 sf)\nPrivate Bed + TV", fontname="hebo", fontsize=6.0, color=SLATE_TEXT, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(st_x0 + 2.0, st_yn + 14.0, st_x1 - 2.0, st_ys - 4.0), "R9 ARRIVAL SHAFT\nG0->1F SUNROOF\n(Sariya + Glass)", fontname="hebo", fontsize=5.0, color=WINDOW_BLUE, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(30.0), py2(252.0), px2(182.0), py2(204.0)), "[F-R9] Stair Lobby\n(F-D11 Out -> F-T1/FUT-R10)", fontname="hebo", fontsize=5.2, color=GREEN_DARK, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(fl_x0 + 3.0, fl_y_so + 34.0, fl_x1 - 3.0, st_y_in - 2.0), "[F-R9S] STORE ROOM\n9'-6\" W × 6'-6\" D (61.8 sf)\n4.5\" AAC on TB-C4C5 (0\" Flush)", fontname="hebo", fontsize=5.2, color=(91 / 255, 33 / 255, 182 / 255), align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(166.0), py2(612.0), px2(216.0), py2(578.0)), "OPEN ENTRY ->\n3-TURN STAIR\n(Top // F-IW1)", fontname="hebo", fontsize=4.4, color=GREEN_DARK, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(280.5), py2(704.0), px2(308.0), py2(652.0)), "INV-\nBAT-1F\n(Under\nStair)", fontname="hebo", fontsize=4.1, color=RED_DARK, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(100.0), py2(653.0), px2(168.0), py2(634.0)), "OTS-R2 (6'-0\"×3'-8\")", fontname="hebo", fontsize=4.2, color=WINDOW_BLUE, align=pymupdf.TEXT_ALIGN_CENTER)
        # Faded Phase-2 Pill Callouts & Room Labels (Drawn below Phase-1 bold labels so Phase-1 stays prominent!)
        _draw_pill(page, pymupdf.Rect(px2(92.0), py2(666.0), px2(132.0), py2(656.0)), "FUT-D2 (2'-6\")", fut_door_col, fut_text, fill_col=WHITE, fontsize=4.6)
        _draw_pill(page, pymupdf.Rect(px2(54.0), py2(635.0), px2(102.0), py2(625.0)), "FUT-W1 (4')", fut_win_col, fut_text, fill_col=WHITE, fontsize=4.7)
        _draw_pill(page, pymupdf.Rect(px2(114.0), py2(506.0), px2(156.0), py2(496.0)), "FUT-D1 (3')", fut_door_col, fut_text, fill_col=WHITE, fontsize=4.7)
        _draw_pill(page, pymupdf.Rect(px2(190.0), py2(196.0), px2(230.0), py2(186.0)), "FUT-D12", fut_door_col, fut_text, fill_col=WHITE, fontsize=4.6)
        _draw_pill(page, pymupdf.Rect(px2(168.0), py2(104.0), px2(216.0), py2(94.0)), "FUT-W5 (4')", fut_win_col, fut_text, fill_col=WHITE, fontsize=4.7)
        _draw_pill(page, pymupdf.Rect(px2(250.0), py2(104.0), px2(292.0), py2(94.0)), "FUT-D14 (3')", fut_door_col, fut_text, fill_col=WHITE, fontsize=4.6)
        _draw_pill(page, pymupdf.Rect(px2(310.0), py2(104.0), px2(362.0), py2(94.0)), "FUT-W6 (5')", fut_win_col, fut_text, fill_col=WHITE, fontsize=4.7)
        _draw_pill(page, pymupdf.Rect(px2(342.0), py2(204.0), px2(383.0), py2(194.0)), "FUT-W7 (4')", fut_win_col, fut_text, fill_col=WHITE, fontsize=4.7)

        page.insert_textbox(pymupdf.Rect(px2(18.0), py2(669.0), px2(80.0), py2(640.0)), "[FUT-R1] Wash L\n5'-7½\"×7'-0\"\n(Roof Duct)", fontname="hebo", fontsize=4.8, color=fut_text, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(84.0), py2(702.0), px2(150.0), py2(670.0)), "[FUT-R2]\nOTS Plaza", fontname="hebo", fontsize=4.6, color=fut_text, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(24.0), py2(610.0), px2(138.0), py2(582.0)), "[FUT-R4] FUTURE BEDROOM\n12'-0\"×12'-0\" (144 sf)\nOpen Terrace Today", fontname="hebo", fontsize=5.4, color=fut_text, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(168.0), py2(575.0), px2(231.0), py2(510.0)), "[FUT-R5]\nAlcove\n5'-5\"×12'-0\"\n(65 sf)", fontname="hebo", fontsize=5.2, color=fut_text, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(142.0), py2(156.0), px2(204.0), py2(122.0)), "[FUT-R10]\nSTUDY DESK\n7'-11\"×14'\n(110.8 sf)", fontname="hebo", fontsize=4.8, color=fut_text, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(258.0), py2(256.0), px2(378.0), py2(214.0)), "[FUT-R11] FUTURE FRONT SUITE\n12'-0\"×14'-0\" (168.0 sf)\nVia F-D7 6'-0\" Slider", fontname="hebo", fontsize=5.5, color=fut_text, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(18.0), py2(45.0), px2(78.0), py2(21.0)), "[FUT] INV-BAT\nReloc. Zone", fontname="hebo", fontsize=4.6, color=fut_door_col, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(pymupdf.Rect(px2(92.0), py2(82.0), px2(288.0), py2(28.0)), "F-T1 OPEN TERRACE TODAY  ->  [FUT-BAL] FUTURE BALCONY\n30'-11\" × 7'-8\" (237.0 sf Over R12 + F-T1 East)  |  Terrace Slope 1:80 -> RWH", fontname="hebo", fontsize=5.5, color=fut_text, align=pymupdf.TEXT_ALIGN_CENTER)

        # 5) Update Legend Rows (exact color-matched 34.44pt row pitch!) & Notes on Page 2
        _redact_text_rect(page, pymupdf.Rect(76.0, 1052.0, 428.0, 1284.0))
        page.insert_text(pymupdf.Point(78.6, 1066.0), "F-R6   Synced Big Master Washroom", fontname="hebo", fontsize=7.0, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(322.0, 1066.0), "~112 sf (Over G0 R3/R6)", fontname="hebo", fontsize=6.9, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(78.6, 1100.5), "F-R8   Master Bedroom Suite (OW2 West)", fontname="hebo", fontsize=7.0, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(330.0, 1100.5), "12'-0\"×14'-0\" (168 sf)", fontname="hebo", fontsize=7.0, color=DARK_SLATE)
        page.draw_rect(pymupdf.Rect(43.0, 1123.9, 64.6, 1140.4), color=(91 / 255, 33 / 255, 182 / 255), fill=(237 / 255, 233 / 255, 254 / 255), width=0.8)
        page.insert_text(pymupdf.Point(78.6, 1135.0), "F-R9S  Store Room (Front of Stairs)", fontname="hebo", fontsize=7.0, color=(91 / 255, 33 / 255, 182 / 255))
        page.insert_text(pymupdf.Point(330.0, 1135.0), "9'-6\"×6'-6\" (61.8 sf)", fontname="hebo", fontsize=7.0, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(78.6, 1169.5), "F-R7   First Floor Kitchen (Stacked)", fontname="hebo", fontsize=7.0, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(330.0, 1169.5), "9'-6\"×9'-9\" (92.6 sf)", fontname="hebo", fontsize=7.0, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(78.6, 1204.0), "F-R6D  Walk-in Wardrobe Buffer (R6)", fontname="hebo", fontsize=7.0, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(330.0, 1204.0), "12'-0\"×5'-6\" (66.0 sf)", fontname="hebo", fontsize=7.0, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(78.6, 1238.5), "F-R9 + F-L1  Stair Hub & Gallery -> FUT-R5", fontname="hebo", fontsize=7.0, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(330.0, 1238.5), "9'-6\"×10'-3\" + 7'-11\"×14'", fontname="hebo", fontsize=6.8, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(78.6, 1273.0), "Master Built-in Flush Almirah", fontname="hebo", fontsize=7.0, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(330.0, 1273.0), "6'-6\"×1'-10\"×10'-0\" H", fontname="hebo", fontsize=7.0, color=DARK_SLATE)
        # Sync Right Legend Future Expansion rows (Rows 3..6 at y=1135, 1169.5, 1204, 1238.5) with unified F-R* names!
        _redact_text_rect(page, pymupdf.Rect(464.0, 1120.0, 810.0, 1250.0))
        page.insert_text(pymupdf.Point(465.8, 1135.0), "FUT-R4/R5  Future Rear Bedroom + Alcove", fontname="hebo", fontsize=7.4, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(718.0, 1135.0), "209.0 sf (Faded)", fontname="hebo", fontsize=7.1, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(465.8, 1169.5), "FUT-R11  Future Front Suite (via F-D7 Slider)", fontname="hebo", fontsize=7.4, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(718.0, 1169.5), "168.0 sf (Faded)", fontname="hebo", fontsize=7.1, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(465.8, 1204.0), "FUT-R10  Future Study (F-D11 -> [F-R9])", fontname="hebo", fontsize=7.2, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(718.0, 1204.0), "110.8 sf (Faded)", fontname="hebo", fontsize=7.1, color=DARK_SLATE)
        page.insert_text(pymupdf.Point(465.8, 1238.5), "FUT-R1/R2  Future Wash L + OTS-R2 Rim", fontname="hebo", fontsize=7.2, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(718.0, 1238.5), "~130 sf (Faded)", fontname="hebo", fontsize=7.1, color=DARK_SLATE)
        _redact_text_rect(page, pymupdf.Rect(464.0, 1265.0, 810.0, 1288.0))
        page.insert_text(pymupdf.Point(465.8, 1280.0), "OPEN 3-TURN MS-STAIR + INV-BAT-1F", fontname="hebo", fontsize=7.0, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(672.0, 1280.0), "Top // F-IW1 -> Open +26' Plaza", fontname="hebo", fontsize=6.6, color=DARK_SLATE)
        _redact_text_rect(page, pymupdf.Rect(464.0, 1295.0, 810.0, 1315.0))
        page.insert_text(pymupdf.Point(465.8, 1307.0), "F-D7 & OTS-R2 (Sariya + E-W Slider)", fontname="hebo", fontsize=7.2, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(688.0, 1307.0), "F-D7 6' | OTS 6'-0\"×3'-8\"", fontname="hebo", fontsize=7.0, color=DARK_SLATE)
        _redact_text_rect(page, pymupdf.Rect(40.0, 1446.0, 780.0, 1468.0))
        page.insert_text(
            pymupdf.Point(44.5, 1460.0),
            "3. Synced Updates: R9->1F sunroof restored; OTS-R2 (6'×3'-8\") over R2; OPEN 3-Turn MS-STAIR (open [FUT-R5] entry, top // F-IW1 -> open +26' roof); private beds & room TVs shown!",
            fontname="helv",
            fontsize=6.5,
            color=GREEN_DARK,
        )


def _fix_page3(page: pymupdf.Page) -> None:
    """Rebuild Page 3 Upper Chhat Roof & 7.7 kWp Solar Plan 100% inside Page 2's built +26'-0\" roof polygon."""
    _redact_text_rect(page, pymupdf.Rect(21.0, 15.0, page.rect.width - 21.0, 80.5))
    _draw_header(
        page,
        "PAGE 3 / MAP 3: G+1 UPPER CHHAT (ROOF) UTILITY & COMPACT SOLAR PLAN",
        "Clustered 13-Panel Array on West Chhat (7.15-7.61 kWp) | OHT-1 + LA on SW [F-R6] WC | SWH-1 on East [F-R7]",
    )

    def px3(inx: float) -> float:
        return 195.07 + inx * 1.0828

    def py3(iny: float) -> float:
        return 927.96 - iny * 1.0828

    # Clear plot canvas & table spec cells (all 3 text columns for Rows 1, 3, 5, 6) before redraw!
    _redact_text_rect(page, pymupdf.Rect(195.0, 148.0, 628.0, 929.0))
    _redact_text_rect(page, pymupdf.Rect(75.0, 1058.0, 800.0, 1088.0))
    _redact_text_rect(page, pymupdf.Rect(240.0, 1168.0, 800.0, 1196.0))
    _redact_text_rect(page, pymupdf.Rect(350.0, 1058.0, 800.0, 1365.0))
    _redact_text_rect(page, pymupdf.Rect(75.0, 1278.0, 800.0, 1365.0))
    _redact_text_rect(page, pymupdf.Rect(40.0, 1438.0, 760.0, 1465.0))
    # Clear Front/F-ST old Chhat labels & optional strip note cleanly
    page.draw_rect(pymupdf.Rect(px3(16.0), py3(226.0), px3(135.0), py3(110.0)), color=None, fill=WHITE)

    # --- LAYER 1: UNBUILT OPEN TERRACES (@ +13'-6" BELOW ROOF SLAB) ---
    # Base plot slab border & open terrace slate
    page.draw_rect(pymupdf.Rect(px3(0.0), py3(720.0), px3(399.0), py3(0.0)), color=WALL_STROKE, fill=(0.941, 0.992, 0.957), width=1.0)
    # Perimeter 14" boundary parapets (OW4, OW1, OW2)
    page.draw_rect(pymupdf.Rect(px3(0.0), py3(720.0), px3(14.0), py3(6.0)), color=None, fill=WALL_STROKE)
    page.draw_rect(pymupdf.Rect(px3(0.0), py3(720.0), px3(399.0), py3(706.0)), color=None, fill=WALL_STROKE)
    page.draw_rect(pymupdf.Rect(px3(385.0), py3(720.0), px3(399.0), py3(6.0)), color=None, fill=WALL_STROKE)
    page.draw_rect(pymupdf.Rect(px3(0.0), py3(6.0), px3(399.0), py3(0.0)), color=WALL_STROKE, fill=(203 / 255, 213 / 255, 225 / 255), width=0.8)

    # Open Rear Terrace dashed zones (FUT-R1/R2/R4/R5 — NO +26'-0" roof above!)
    page.draw_rect(pymupdf.Rect(px3(16.0), py3(704.0), px3(306.0), py3(472.0)), color=CARD_BORDER, fill=(0.965, 0.976, 0.988), width=0.8, dashes="[3 3]")
    page.insert_textbox(
        pymupdf.Rect(px3(20.0), py3(660.0), px3(198.0), py3(520.0)),
        "OPEN REAR TERRACE @ +13'-6\"\n(Unbuilt FUT-R1..R5, Open Sky)\nSlope 1:80 -> Rear RWP",
        fontname="hebo",
        fontsize=6.8,
        color=ASPHALT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # Open Front Terrace (F-T1) zones + Future East Strip
    page.draw_rect(pymupdf.Rect(px3(139.0), py3(281.0), px3(383.0), py3(16.0)), color=GREEN_DARK, fill=(0.941, 0.992, 0.957), width=0.8, dashes="[3 2]")
    page.draw_rect(pymupdf.Rect(px3(150.0), py3(130.0), px3(376.0), py3(36.0)), color=SOLAR_BLUE, fill=(224 / 255, 242 / 255, 254 / 255), width=0.8, dashes="[2 2]")
    page.insert_textbox(
        pymupdf.Rect(px3(145.0), py3(245.0), px3(378.0), py3(175.0)),
        "OPEN FRONT TERRACE (F-T1) @ +13'-6\"\n~960 sq. ft. - 100% SUNNY & COLUMN-FREE",
        fontname="hebo",
        fontsize=7.0,
        color=GREEN_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(154.0), py3(114.0), px3(372.0), py3(50.0)),
        "F-T1 / [F-R9S] PANEL-FREE UTILITY ZONE\nAll Solar Clustered on West Chhat (Zero Spread!)\nOptional +2 Panels (+1.17 kW) on [F-R9S] Only If Needed",
        fontname="hebo",
        fontsize=6.2,
        color=BLUE_HDR,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(16.0), py3(96.0), px3(134.0), py3(24.0)),
        "F-T1 East\n(9'-6\"×8'-6\"\nOpen Sky)",
        fontname="helv",
        fontsize=5.8,
        color=GREEN_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # --- LAYER 2: EXACT ACTIVE BUILT +26'-0" CHHAT ROOF POLYGON (FROM PAGE 2) ---
    roof_fill = (0.886, 0.910, 0.941)
    chhat_wings = (
        pymupdf.Rect(px3(308.5), py3(706.0), px3(385.0), py3(613.0)),  # Wing A: [F-R6] WC Core (MS-STAIR 241..308.5 open well!)
        pymupdf.Rect(px3(232.0), py3(622.0), px3(385.0), py3(460.0)),  # Wing B: [F-R6] Bath + [F-R6D]
        pymupdf.Rect(px3(14.0), py3(469.0), px3(385.0), py3(283.0)),   # Wing C: [F-R7] + Gallery + [F-R8]
        pymupdf.Rect(px3(14.0), py3(334.0), px3(241.0), py3(228.0)),   # Wing D1: [F-R9] + Pocket (Sunroof Cutout! Aligned w/ G-C!)
        pymupdf.Rect(px3(14.0), py3(228.0), px3(137.0), py3(106.0)),   # Wing D2: [F-R9S]
    )
    for wr in chhat_wings:
        page.draw_rect(wr, color=None, fill=roof_fill)
    # Break parapet line strictly at Top Deck roof exit (X=208..238", Y=590..622") so Flight 4 parallel to F-IW1 exits OPEN onto +26' Roof Plaza!
    chhat_poly_main = [
        pymupdf.Point(px3(14.0), py3(469.0)),
        pymupdf.Point(px3(232.0), py3(469.0)),
        pymupdf.Point(px3(232.0), py3(590.0)),
        pymupdf.Point(px3(208.0), py3(590.0)),
        pymupdf.Point(px3(208.0), py3(650.0)),
        pymupdf.Point(px3(238.0), py3(650.0)),
        pymupdf.Point(px3(238.0), py3(622.0)),
        pymupdf.Point(px3(308.5), py3(622.0)),
        pymupdf.Point(px3(308.5), py3(706.0)),
        pymupdf.Point(px3(385.0), py3(706.0)),
        pymupdf.Point(px3(385.0), py3(283.0)),
        pymupdf.Point(px3(241.0), py3(283.0)),
        pymupdf.Point(px3(241.0), py3(228.0)),
        pymupdf.Point(px3(137.0), py3(228.0)),
        pymupdf.Point(px3(137.0), py3(106.0)),
        pymupdf.Point(px3(14.0), py3(106.0)),
        pymupdf.Point(px3(14.0), py3(469.0)),
    ]
    page.draw_rect(pymupdf.Rect(px3(208.0), py3(650.0), px3(238.0), py3(590.0)), color=None, fill=roof_fill)
    page.draw_polyline(chhat_poly_main, color=WALL_STROKE, width=1.4)

    # --- LAYER 3: ROOFTOP EQUIPMENT, R9->1F SUNROOF & OPEN MS-STAIR WELL (SYNCED W/ PAGE 2!) ---
    # 1) OHT-1 (2,500 L RCC, 5'-6"x5'-6") over [F-R6] WC Core / G0 R3 / OW2 (X=318..384", Y=636..702") + LA Spike -> OW2 -> E1
    oht_rect = pymupdf.Rect(px3(318.0), py3(702.0), px3(384.0), py3(636.0))
    page.draw_rect(oht_rect, color=SOLAR_BLUE, fill=OHT_BLUE, width=1.2)
    la_pt = pymupdf.Point(px3(378.0), py3(696.0))
    page.draw_circle(la_pt, 4.0, color=RED_DARK, fill=RED_DARK)
    page.draw_line(la_pt, pymupdf.Point(px3(392.0), py3(696.0)), color=RED_DARK, width=1.2, dashes="[2 2]")

    # 2) Restored R9 -> 1F Stairwell Sunroof over [F-R9] (X=16..98", Y=256..324", 10" curb + 12mm sariya + toughened glass!)
    sr_rect = pymupdf.Rect(px3(16.0), py3(324.0), px3(98.0), py3(256.0))
    page.draw_rect(sr_rect, color=WINDOW_BLUE, fill=(219 / 255, 234 / 255, 254 / 255), width=1.2)
    for gx in range(28, 92, 14):
        page.draw_line(pymupdf.Point(px3(float(gx)), py3(324.0)), pymupdf.Point(px3(float(gx)), py3(256.0)), color=WINDOW_BLUE, width=0.45, dashes="[2 2]")

    # 3) SWH-1 (300 LPD, 32° True South) over [F-R7] Kitchen Roof (X=18..114", Y=392..456") + Kitchen Chimney Cowl
    swh_rect = pymupdf.Rect(px3(18.0), py3(456.0), px3(114.0), py3(392.0))
    page.draw_rect(swh_rect, color=(180 / 255, 83 / 255, 9 / 255), fill=SWH_AMBER, width=1.2)
    page.draw_rect(pymupdf.Rect(px3(18.0), py3(362.0), px3(40.0), py3(340.0)), color=RED_DARK, fill=(254 / 255, 226 / 255, 226 / 255), width=0.9)

    # 4) OPEN 3-Turn (4-Flight) MS-STAIR Roof Well (X=208..308.5", Y=622..706"): TOP Flight 4 climbs West // F-IW1 -> OPEN Roof Plaza!
    page.draw_rect(pymupdf.Rect(px3(208.0), py3(706.0), px3(308.5), py3(650.0)), color=MS_CHARCOAL, fill=WHITE, width=1.0, dashes="[3 2]")
    page.draw_rect(pymupdf.Rect(px3(232.0), py3(650.0), px3(308.5), py3(622.0)), color=MS_CHARCOAL, fill=WHITE, width=1.0, dashes="[3 2]")
    for tx in (232.0, 240.9, 249.8, 258.7, 267.6, 276.5):
        page.draw_line(pymupdf.Point(px3(tx), py3(650.0)), pymupdf.Point(px3(tx), py3(622.0)), color=ASPHALT, width=0.5)
    for ty in (658.7, 667.3, 676.0):
        page.draw_line(pymupdf.Point(px3(276.5), py3(ty)), pymupdf.Point(px3(308.5), py3(ty)), color=ASPHALT, width=0.5)
    page.draw_line(pymupdf.Point(px3(238.0), py3(622.0)), pymupdf.Point(px3(238.0), py3(590.0)), color=GREEN_DARK, width=1.6)
    page.draw_polyline([pymupdf.Point(px3(292.0), py3(636.0)), pymupdf.Point(px3(223.0), py3(636.0)), pymupdf.Point(px3(223.0), py3(602.0)), pymupdf.Point(px3(256.0), py3(602.0))], color=GREEN_DARK, width=1.4)
    page.draw_line(pymupdf.Point(px3(249.0), py3(598.0)), pymupdf.Point(px3(256.0), py3(602.0)), color=GREEN_DARK, width=1.4)
    page.draw_line(pymupdf.Point(px3(249.0), py3(606.0)), pymupdf.Point(px3(256.0), py3(602.0)), color=GREEN_DARK, width=1.4)

    # 4) SINGLE CONGESTED 3-ROW SOLAR CLUSTER (5+5+3 Portrait, P13 shifted cleanly to Row 3 East beside P12 so Y=555.5..622" stays WIDE OPEN!)
    setup_poly = [
        pymupdf.Point(px3(139.0), py3(285.0)),
        pymupdf.Point(px3(373.0), py3(285.0)),
        pymupdf.Point(px3(373.0), py3(557.0)),
        pymupdf.Point(px3(231.0), py3(557.0)),
        pymupdf.Point(px3(231.0), py3(468.0)),
        pymupdf.Point(px3(139.0), py3(468.0)),
        pymupdf.Point(px3(139.0), py3(285.0)),
    ]
    page.draw_polyline(setup_poly, color=RED_DARK, width=1.1, dashes="[4 2]")

    pv_specs = [
        # Row 1 (North edge over [F-R8]+Gallery, Y=287..375.8): 5 Portrait cols edge-to-edge (1" clamps)
        (1, 142.0, 287.0, 44.65, 88.82),
        (2, 187.65, 287.0, 44.65, 88.82),
        (3, 233.3, 287.0, 44.65, 88.82),
        (4, 278.95, 287.0, 44.65, 88.82),
        (5, 324.6, 287.0, 44.65, 88.82),
        # Row 2 (Mid over [F-R8]+Gallery, Y=376.8..465.6): 5 Portrait cols edge-to-edge
        (6, 142.0, 376.82, 44.65, 88.82),
        (7, 187.65, 376.82, 44.65, 88.82),
        (8, 233.3, 376.82, 44.65, 88.82),
        (9, 278.95, 376.82, 44.65, 88.82),
        (10, 324.6, 376.82, 44.65, 88.82),
        # Row 3 (Over [F-R6D], Y=466.6..555.5): 3 Portrait cols edge-to-edge (leaves Y=555.5..622" open stair landing plaza!)
        (11, 233.3, 466.64, 44.65, 88.82),
        (12, 278.95, 466.64, 44.65, 88.82),
        (13, 324.6, 466.64, 44.65, 88.82),
    ]
    for pnum, px0_in, ry0, pw, pd in pv_specs:
        pr = pymupdf.Rect(px3(px0_in), py3(ry0 + pd), px3(px0_in + pw), py3(ry0))
        page.draw_rect(pr, color=WHITE, fill=BLUE_HDR, width=0.8)
        tpad = max(6.0, 0.25 * pr.height)
        page.insert_textbox(
            pymupdf.Rect(pr.x0 + 1.0, pr.y0 + tpad, pr.x1 - 1.0, pr.y1 - 4.0),
            f"P{pnum} (7'-6\"×3'-9\" L)" if pd < 50.0 else f"P{pnum}\n550/585W",
            fontname="hebo",
            fontsize=5.2 if pd < 50.0 else 5.6,
            color=WHITE,
            align=pymupdf.TEXT_ALIGN_CENTER,
        )

    # --- LAYER 5: LABELS, DIMENSION CALLOUTS, TABLE SPECS & SYNC CHECK ---
    for wx, wy, wtag in ((px3(1.5), py3(380.0), "OW4"), (px3(190.0), py3(716.0), "OW1 (South Boundary)"), (px3(386.0), py3(380.0), "OW2")):
        page.insert_text(pymupdf.Point(wx, wy), wtag, fontname="hebo", fontsize=4.8, color=WHITE)

    page.insert_textbox(
        pymupdf.Rect(px3(120.0), py3(540.0), px3(228.0), py3(480.0)),
        "BUILT +26'-0\" CHHAT\n(~748 sf Total Roof)\nExact Sync w/ Page 2",
        fontname="hebo",
        fontsize=6.0,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(16.0), py3(220.0), px3(134.0), py3(114.0)),
        "[F-R9S] ROOF CLEAR\n(10'-3\"×10'-2\", 104 sf)\nKept Free of Scattered PV\n(Optional +2 Panels)",
        fontname="hebo",
        fontsize=5.6,
        color=GREEN_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        oht_rect,
        "OHT-1\n2,500 L RCC\n5'-6\"×5'-6\"\n(Over F-R6 WC /\nG0 R3 + OW2)",
        fontname="hebo",
        fontsize=5.2,
        color=BLUE_HDR,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    _draw_pill(page, pymupdf.Rect(px3(308.0), py3(704.0) - 12.0, px3(388.0), py3(704.0) - 1.5), "LA Spike -> OW2 -> E1 Pit", RED_DARK, RED_DARK, fontsize=4.8)
    page.insert_textbox(
        swh_rect,
        "SWH-1: 300 LPD (32° S)\n8'-0\"×5'-4\" (Over F-R7)\nInsulated Header -> F-R6",
        fontname="hebo",
        fontsize=5.3,
        color=(146 / 255, 64 / 255, 14 / 255),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(16.0), py3(362.0), px3(42.0), py3(340.0)),
        "6\"\nChim",
        fontname="hebo",
        fontsize=4.6,
        color=RED_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(244.0), py3(618.0), px3(316.0), py3(564.0)),
        "TOP EXIT ->\nOPEN ROOF\nPLAZA (5'-6\")",
        fontname="hebo",
        fontsize=4.7,
        color=GREEN_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(212.0), py3(704.0), px3(306.0), py3(654.0)),
        "3-TURN MS-STAIR\nTOP // F-IW1\nINV-BAT-1F Below",
        fontname="hebo",
        fontsize=4.4,
        color=RED_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(15.0), py3(322.0), px3(97.0), py3(258.0)),
        "G0->1F STAIR\nSUNROOF\n7'-0\"×5'-8\"\n(Sariya+Glass)",
        fontname="hebo",
        fontsize=4.6,
        color=BLUE_HDR,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px3(138.0), py3(280.0), px3(384.0), py3(244.0)),
        "SINGLE CLUSTER: 13× (550/585W) = 7.15 / 7.61 kWp\n1 Panel: 7'-6\"×3'-9\" (89.7\"×44.6\" / 27.8 sf) | Setup Space: 19'-0\"×22'-4½\" (~352 sf)",
        fontname="hebo",
        fontsize=5.2,
        color=RED_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # Legend Table Left/Mid Columns (Synced Rows 1, 3, 5, 6) + Right Specs (Rows 1..6) + Bottom Sync Check
    page.insert_text(pymupdf.Point(78.6, 1074.5), "7.15/7.61 kWp Solar PV", fontname="hebo", fontsize=7.8, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(242.7, 1070.5), "13 × (7'-6\"×3'-9\")", fontname="hebo", fontsize=7.3, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(242.7, 1078.5), "~352 sf (19'×22'-4½\")", fontname="helv", fontsize=7.1, color=DARK_SLATE)
    page.insert_text(pymupdf.Point(242.7, 1181.5), "8'-0\" × 5'-4\" × 4'-6\" H", fontname="hebo", fontsize=7.3, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(242.7, 1189.5), "(300 LPD, 30 tubes)", fontname="helv", fontsize=7.1, color=DARK_SLATE)
    page.insert_text(pymupdf.Point(78.6, 1296.0), "Open Terraces (Unbuilt)", fontname="hebo", fontsize=7.8, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(242.7, 1292.0), "F-T1 (~960) + Rear (375)", fontname="hebo", fontsize=7.1, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(242.7, 1300.0), "+ [F-R9S] (104 sq. ft.)", fontname="helv", fontsize=7.1, color=DARK_SLATE)
    page.insert_text(pymupdf.Point(78.6, 1351.5), "Optional [F-R9S] PV", fontname="hebo", fontsize=7.8, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(242.7, 1347.5), "10'-3\" × 10'-2\" Bay", fontname="hebo", fontsize=7.3, color=SLATE_TEXT)
    page.insert_text(pymupdf.Point(242.7, 1355.5), "(+2 panels / +1.17 kW)", fontname="helv", fontsize=7.1, color=DARK_SLATE)
    page.insert_textbox(
        pymupdf.Rect(388.0, 1061.0, 785.0, 1085.0),
        "13 Panels (7'-6\"×3'-9\" / 2278×1134mm) = 7.15 kWp (@550W) or 7.61 kWp (@585W TOPCon); 3 rows (5+5+3 @ 8°S, max 3'-8\" H) behind 4'-10\" screen; clear 5'-6\" stair exit!",
        fontname="helv",
        fontsize=6.7,
        color=SLATE_TEXT,
    )
    page.insert_textbox(
        pymupdf.Rect(388.0, 1116.0, 785.0, 1141.0),
        "SOUTH-EAST (Rear-East) over [F-R6] WC Wet Core & G0 R3 columns (C19/C23/OW2); curved M30 RCC roof + vertical LA spike down OW2 -> E1 Garden Pit.",
        fontname="helv",
        fontsize=7.0,
        color=SLATE_TEXT,
    )
    page.insert_textbox(
        pymupdf.Rect(388.0, 1171.0, 785.0, 1196.0),
        "WEST-REAR over [F-R7] Kitchen Roof (32° True South +Y, unshaded by OHT-1); feeds R7/F-R7 directly + insulated 3/4\" PPR/CPVC header along F-IW2 -> [F-R6].",
        fontname="helv",
        fontsize=7.0,
        color=SLATE_TEXT,
    )
    page.insert_textbox(
        pymupdf.Rect(388.0, 1226.0, 785.0, 1251.0),
        "OPEN 3-Turn MS-STAIR (open [FUT-R5]/[FUT-R2] entry -> INV-BAT-1F below F-IW13 -> top Flight 4 // F-IW1 onto open +26' roof plaza)! R9->1F Glass Sunroof restored.",
        fontname="helv",
        fontsize=6.9,
        color=SLATE_TEXT,
    )
    page.insert_textbox(
        pymupdf.Rect(388.0, 1281.0, 785.0, 1306.0),
        "Front F-T1 (~960 sf), [F-R9S] (104 sf) & Rear FUT-R1/2/4/5 remain 100% open & unshaded; zero scattered PV frames across minor roof bays.",
        fontname="helv",
        fontsize=7.0,
        color=SLATE_TEXT,
    )
    page.insert_textbox(
        pymupdf.Rect(388.0, 1336.0, 785.0, 1361.0),
        "Zero OHT-1 morning shade on 5+5+3 PV (P13 sits 6'-8\" North of OHT-1); optional +2 panels (+1.17 kW) on [F-R9S] for 8.25-8.78 kWp.",
        fontname="helv",
        fontsize=6.9,
        color=SLATE_TEXT,
    )
    page.insert_text(
        pymupdf.Point(44.5, 1455.0),
        "SYNC CHECK: 3-Row Chhat PV (8°S, hidden below 4'-10\" front screen), SE OHT-1 [F-R6], West SWH-1 [F-R7], R9->1F Sunroof [F-R9], OPEN 3-Turn MS-STAIR (Top // F-IW1) & OTS-R2 below!",
        fontname="hebo",
        fontsize=6.5,
        color=(120 / 255, 53 / 255, 15 / 255),
    )


def _fix_page5(page: pymupdf.Page) -> None:
    """Add prominent Street Water Nozzle (WN-1) & Street Sewage Manhole (MH-1), sync exterior R7 grease trap & SE OHT-1 on Page 5."""
    # 1. Replace old West OHT-1 roof callout box with synced SE OHT-1 over R3/[F-R6] WC Core
    _redact_text_rect(page, pymupdf.Rect(202.0, 174.0, 265.0, 230.0))
    page.draw_rect(pymupdf.Rect(202.0, 174.0, 265.0, 230.0), color=None, fill=WHITE)
    page.draw_rect(pymupdf.Rect(520.0, 156.0, 584.0, 224.0), color=SOLAR_BLUE, fill=OHT_BLUE, width=1.1)
    page.insert_textbox(
        pymupdf.Rect(522.0, 166.0, 582.0, 214.0),
        "OHT-1 (2,500 L)\nSE Roof Core\nOver R3 / [F-R6]",
        fontname="hebo",
        fontsize=6.2,
        color=SOLAR_BLUE,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # 2. Erase stale indoor R8 Kitchen Waste route -> IC2; draw dedicated exterior OW4/R9 Grease Trap (GT-1) -> Street MH-1!
    _redact_text_rect(page, pymupdf.Rect(288.0, 558.0, 576.0, 648.0))
    page.draw_rect(pymupdf.Rect(288.0, 558.0, 310.0, 648.0), color=None, fill=WHITE)
    page.draw_rect(pymupdf.Rect(312.0, 584.0, 576.0, 593.0), color=None, fill=WHITE)
    page.insert_text(pymupdf.Point(297.0, 644.0), "1\" CPVC Rising Main", fontname="hebo", fontsize=5.3, color=ASPHALT, rotate=90)
    page.insert_text(pymupdf.Point(304.0, 644.0), "(Chased in IW10 Wall)", fontname="hebo", fontsize=5.1, color=ASPHALT, rotate=90)
    _redact_text_rect(page, pymupdf.Rect(577.0, 584.0, 610.0, 605.0))
    page.draw_rect(pymupdf.Rect(578.0, 585.0, 610.0, 604.0), color=None, fill=WHITE)
    page.insert_text(pymupdf.Point(582.0, 593.0), "IC2", fontname="hebo", fontsize=5.4, color=(154 / 255, 52 / 255, 18 / 255))
    page.insert_text(pymupdf.Point(580.0, 601.0), "IL -1'-10\"", fontname="hebo", fontsize=5.1, color=(154 / 255, 52 / 255, 18 / 255))
    page.draw_rect(pymupdf.Rect(156.0, 480.0, 174.0, 498.0), color=DOOR_AMBER, fill=(1.0, 247 / 255, 237 / 255), width=1.1)
    page.insert_text(pymupdf.Point(104.0, 486.0), "GT-1 (Grease +", fontname="hebo", fontsize=5.3, color=(154 / 255, 52 / 255, 18 / 255))
    page.insert_text(pymupdf.Point(104.0, 494.0), "Water-Seal Trap)", fontname="hebo", fontsize=5.3, color=(154 / 255, 52 / 255, 18 / 255))
    # Exterior 75mm kitchen greywater line: R7 -> GT-1 -> down R9 edge -> MH-1 (never crosses R8, pest-isolated outside house!)
    page.draw_polyline(
        [
            pymupdf.Point(198.0, 489.0),
            pymupdf.Point(165.0, 489.0),
            pymupdf.Point(165.0, 974.0),
            pymupdf.Point(205.0, 974.0),
        ],
        color=DOOR_AMBER,
        width=1.3,
        dashes="[4 2] 0",
    )

    # 3. Draw bold 15'-0" North Street Utility Corridor at bottom (Y=928..998) with WN-1 Water Nozzle & MH-1 Sewage Manhole!
    _redact_text_rect(page, pymupdf.Rect(140.0, 926.0, 725.0, 1002.0))
    page.draw_rect(pymupdf.Rect(144.0, 928.0, 720.0, 998.0), color=CARD_BORDER, fill=(241 / 255, 245 / 255, 249 / 255), width=0.8)
    page.insert_text(pymupdf.Point(152.0, 937.0), "15'-0\" NORTH FRONT STREET UTILITY CORRIDOR (SYNCED TO PAGE 1 & 3D):", fontname="hebo", fontsize=5.6, color=ASPHALT)

    # 3a) Municipal 1" Water Main + Street Water Supply Nozzle / Isolation Valve (WN-1) -> UGWT-1
    page.draw_line(pymupdf.Point(148.0, 951.0), pymupdf.Point(461.3, 951.0), color=SOLAR_BLUE, width=1.6)
    page.draw_line(pymupdf.Point(461.3, 951.0), pymupdf.Point(461.3, 885.0), color=SOLAR_BLUE, width=1.5)
    page.draw_rect(pymupdf.Rect(410.0, 944.0, 434.0, 958.0), color=SOLAR_BLUE, fill=(219 / 255, 234 / 255, 254 / 255), width=1.1)
    page.draw_circle(pymupdf.Point(422.0, 951.0), 4.0, color=SOLAR_BLUE, fill=SOLAR_BLUE)
    page.insert_text(pymupdf.Point(156.0, 948.5), "<- MUNICIPAL 1\" WATER SUPPLY NOZZLE & VALVE (WN-1) -> UGWT-1 (7,000 L)", fontname="hebo", fontsize=5.4, color=SOLAR_BLUE)

    # 3b) 6" (150mm) Street Sewer Main + Prominent Cast-Iron Circular Street Sewage Manhole (MH-1)
    page.draw_line(pymupdf.Point(148.0, 974.0), pymupdf.Point(623.5, 974.0), color=RED_DARK, width=1.8)
    page.draw_line(pymupdf.Point(623.5, 895.0), pymupdf.Point(623.5, 974.0), color=RED_DARK, width=1.5)
    page.draw_rect(pymupdf.Rect(195.0, 964.0, 215.0, 984.0), color=RED_DARK, fill=TEAK_LIGHT, width=0.9)
    page.draw_circle(pymupdf.Point(205.0, 974.0), 7.0, color=RED_DARK, fill=TEAK_FILL, width=1.0)
    page.draw_line(pymupdf.Point(200.0, 974.0), pymupdf.Point(210.0, 974.0), color=WHITE, width=0.8)
    page.draw_line(pymupdf.Point(205.0, 969.0), pymupdf.Point(205.0, 979.0), color=WHITE, width=0.8)
    page.insert_text(
        pymupdf.Point(222.0, 972.0),
        "MH-1: 6\" STREET SEWAGE MANHOLE (IL -2'-6\", Flows W)  <-  IC4 (IL -2'-3\") + Ext. OW4 Kitchen GT-1",
        fontname="hebo",
        fontsize=5.3,
        color=RED_DARK,
    )
    page.insert_text(
        pymupdf.Point(222.0, 988.0),
        "R7/F-R7 Sullage Isolated Outside House via Exterior Grease & Water-Seal Gully Trap (GT-1) -> MH-1 (Zero Cockroach Path!)",
        fontname="hebo",
        fontsize=5.0,
        color=(154 / 255, 52 / 255, 18 / 255),
    )

    # 3c) Clean Legend Table & Bottom Sync Check
    row_alt = (248 / 255, 250 / 255, 252 / 255)
    _redact_text_rect(page, pymupdf.Rect(338.0, 1054.0, 800.0, 1265.0))
    page.draw_rect(pymupdf.Rect(338.0, 1048.0, 805.0, 1100.0), color=None, fill=row_alt)
    page.insert_text(pymupdf.Point(348.0, 1076.0), "Street WN-1 Water Nozzle -> UGWT-1 -> IW10 -> S2/OW2 -> SE OHT-1 (over [F-R6] WC).", fontname="helv", fontsize=7.0, color=SLATE_TEXT)
    page.draw_rect(pymupdf.Rect(338.0, 1103.0, 805.0, 1155.0), color=None, fill=WHITE)
    page.insert_text(pymupdf.Point(348.0, 1131.5), "SWH-1 (NW [F-R7]) -> IW2 Foam-Insulated Header -> [F-R6]/R3/R1/R13/R7.", fontname="helv", fontsize=7.0, color=SLATE_TEXT)
    page.draw_rect(pymupdf.Rect(338.0, 1158.0, 805.0, 1210.0), color=None, fill=row_alt)
    page.insert_text(pymupdf.Point(348.0, 1187.0), "S1/S2 ([F-R6]+R3) -> External IC1..IC4 (OW2) -> Street 6\" Sewer & MH-1 Manhole (Flows W).", fontname="helv", fontsize=7.0, color=SLATE_TEXT)
    page.draw_rect(pymupdf.Rect(338.0, 1214.0, 805.0, 1265.0), color=None, fill=WHITE)
    page.insert_text(pymupdf.Point(348.0, 1242.5), "Baths: 75mm -> OW2; R7/F-R7 Kitchen -> Exterior OW4 GT-1 Grease Trap -> Street MH-1!", fontname="helv", fontsize=7.0, color=SLATE_TEXT)


def _fix_page6(page: pymupdf.Page) -> None:
    """Erase legacy CAM5 Rear Lobby sight wedge, clean R5 stairs note, and sync Page 6 Electrical/CCTV schedule."""
    # 1) Completely erase CAM5: Rear camera badge, icon & lavender sight-cone fan inside R2 Back Lobby!
    _redact_text_rect(page, pymupdf.Rect(340.0, 114.0, 444.0, 206.0))
    page.draw_rect(pymupdf.Rect(340.0, 114.0, 443.0, 145.4), color=None, fill=WHITE)
    page.draw_rect(pymupdf.Rect(340.0, 146.5, 443.0, 206.0), color=None, fill=WHITE)
    page.draw_line(pymupdf.Point(340.0, 145.9), pymupdf.Point(443.0, 145.9), color=CARD_BORDER, width=0.9)
    page.insert_textbox(
        pymupdf.Rect(345.0, 168.0, 438.0, 186.0),
        "R2 Back Lobby",
        fontname="hebo",
        fontsize=8.2,
        color=ASPHALT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # 2) Clean stale "R5 Stairs" label in R5 Open Alcove (stairs are in R9 Driveway)
    _redact_text_rect(page, pymupdf.Rect(374.0, 275.0, 418.0, 326.0))
    page.draw_rect(pymupdf.Rect(376.0, 276.0, 416.0, 324.0), color=None, fill=WHITE)
    page.draw_line(pymupdf.Point(374.0, 297.5), pymupdf.Point(418.0, 297.5), color=SOLAR_BLUE, width=1.1, dashes="[3 2]")
    page.insert_textbox(
        pymupdf.Rect(372.0, 278.0, 420.0, 296.0),
        "R5 Open\nAlcove",
        fontname="hebo",
        fontsize=6.5,
        color=ASPHALT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # 3) Cleanly redraw MDB + NetMeter + EV box (erase overlapping legacy white cut at y=608..622)
    _redact_text_rect(page, pymupdf.Rect(225.0, 608.0, 299.0, 634.0))
    page.draw_rect(pymupdf.Rect(225.0, 608.0, 299.0, 634.0), color=None, fill=WHITE)
    page.draw_rect(
        pymupdf.Rect(227.8, 612.2, 296.6, 631.7),
        color=(0.851, 0.467, 0.024),
        fill=(1.0, 0.984, 0.922),
        width=0.9,
    )
    page.insert_textbox(
        pymupdf.Rect(228.5, 613.2, 296.0, 630.8),
        "MDB + NetMeter + EV\n(X=10.5', Y=20.8')",
        fontname="hebo",
        fontsize=5.2,
        color=(146 / 255, 64 / 255, 14 / 255),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # 4) Confirm Legend "PoE CCTV (5 Nos.)" + sync 7-column Electrical/CCTV Table Rows cleanly
    _redact_text_rect(page, pymupdf.Rect(555.0, 972.0, 640.0, 990.0))
    page.insert_text(pymupdf.Point(557.9, 984.0), "PoE CCTV (5 Nos.)", fontname="hebo", fontsize=7.6, color=SLATE_TEXT)

    _redact_text_rect(page, pymupdf.Rect(40.0, 1056.0, 130.0, 1074.0))
    page.insert_text(pymupdf.Point(43.0, 1066.5), "R1, R3, R13, F-R6", fontname="hebo", fontsize=7.0, color=(76 / 255, 29 / 255, 149 / 255))

    _redact_text_rect(page, pymupdf.Rect(40.0, 1096.0, 130.0, 1114.0))
    page.insert_text(pymupdf.Point(43.0, 1107.0), "R4 Back Bed L", fontname="hebo", fontsize=7.0, color=(76 / 255, 29 / 255, 149 / 255))

    # Redact full Row 3 (R7 / F-R7 Kitchen) & Row 7 (R9 Driveway) across all 7 columns so zero overlaps remain
    for y_row, rbg, cols_data in (
        (
            1174.0,
            ROW_ALT,
            [
                (43.0, "R7 / F-R7 Kitchen", "hebo", 7.0, (76 / 255, 29 / 255, 149 / 255)),
                (169.2, "Chimney | RO | Fridge | 6\" Exh", "helv", 6.8, (15 / 255, 23 / 255, 42 / 255)),
                (335.7, "OW4 / IW2", "helv", 6.8, (30 / 255, 41 / 255, 59 / 255)),
                (397.6, "1.5' / 5.5'", "hebo", 6.8, (15 / 255, 23 / 255, 42 / 255)),
                (471.2, "34.0' / 37.5'", "hebo", 6.4, (15 / 255, 23 / 255, 42 / 255)),
                (548.6, "Cnt 3'-9\" | Chim 7'-0\" | RO 5'-6\"", "hebo", 6.0, (3 / 255, 105 / 255, 161 / 255)),
                (708.9, "16A ×3 + 6A ×3", "hebo", 6.2, (185 / 255, 28 / 255, 28 / 255)),
            ],
        ),
        (
            1255.0,
            ROW_ALT,
            [
                (43.0, "R9 Drive + [F-R6] Stair", "hebo", 6.8, (76 / 255, 29 / 255, 149 / 255)),
                (169.2, "MDB+EV | 8kW INV-BAT-1F", "helv", 6.7, (15 / 255, 23 / 255, 42 / 255)),
                (335.7, "IW10 / Under MS-STAIR", "helv", 6.6, (30 / 255, 41 / 255, 59 / 255)),
                (397.6, "10.5' / 18.2'", "hebo", 6.8, (15 / 255, 23 / 255, 42 / 255)),
                (471.2, "20.8' / 22.8'", "hebo", 6.4, (15 / 255, 23 / 255, 42 / 255)),
                (548.6, "MDB 5'-6\" | Under [F-R6] Stair", "hebo", 5.8, (3 / 255, 105 / 255, 161 / 255)),
                (708.9, "3-Ph 63A / 16A", "hebo", 6.2, (185 / 255, 28 / 255, 28 / 255)),
            ],
        ),
    ):
        rrect = pymupdf.Rect(33.0, y_row, page.rect.width - 33.0, y_row + 24.0)
        _redact_text_rect(page, rrect)
        page.draw_rect(rrect, color=CARD_BORDER, fill=rbg, width=0.5)
        for cx, ctxt, cfnt, csz, ccol in cols_data:
            page.insert_text(pymupdf.Point(cx, y_row + 15.0), ctxt, fontname=cfnt, fontsize=csz, color=ccol)


def _fix_page7(page: pymupdf.Page) -> None:
    _redact_text_rect(page, pymupdf.Rect(76.0, 1304.0, 320.0, 1328.0))
    page.insert_text(
        pymupdf.Point(78.6, 1314.5),
        "Plinth Beam (9\"×12\") + DPC (+1'-0\" Flat Plinth):",
        fontname="helv",
        fontsize=6.9,
        color=SLATE_TEXT,
    )
    page.insert_text(
        pymupdf.Point(78.6, 1323.5),
        "Continuous tie-beam + 2\" M20 DPC + 2 coats bitumen barrier.",
        fontname="helv",
        fontsize=6.9,
        color=SLATE_TEXT,
    )

    # Clear old transfer beam drafts, stray red stubs (y=560/610, x=412, x=523.8, y=504) & labels cleanly
    for rect_clear in (
        pymupdf.Rect(243.0, 554.0, 366.0, 566.0),
        pymupdf.Rect(243.0, 604.0, 366.0, 616.0),
        pymupdf.Rect(243.0, 618.0, 366.0, 636.0),
        pymupdf.Rect(243.0, 718.0, 366.0, 732.0),
        pymupdf.Rect(356.0, 707.0, 368.0, 717.0),
        pymupdf.Rect(408.0, 382.0, 417.0, 603.0),
        pymupdf.Rect(360.0, 595.0, 418.0, 605.0),
        pymupdf.Rect(518.0, 234.0, 528.0, 541.0),
        pymupdf.Rect(422.0, 265.0, 588.0, 445.0),
        pymupdf.Rect(356.0, 498.0, 594.0, 512.0),
        pymupdf.Rect(356.0, 440.0, 555.0, 475.0),
        pymupdf.Rect(465.0, 285.0, 622.0, 330.0),
        pymupdf.Rect(356.0, 585.0, 425.0, 606.0),
        pymupdf.Rect(392.0, 383.0, 401.0, 540.0),
        pymupdf.Rect(392.0, 547.0, 401.0, 598.0),
    ):
        _redact_text_rect(page, rect_clear)
        page.draw_rect(rect_clear, color=None, fill=WHITE)

    # Restore continuous Light-Pink Standard Grid Beams (G-A..G-D, G-2..G-5) & Heavy Red Beams (HB1, HB2, HB3)
    # Exact Column Centers measured from Column Fill Boxes:
    # G-A=235.2, G-B=348.3, G-C=450.9, G-D=595.2 | G-6=147.1, G-5=232.5, G-4=379.6, G-3=543.6, G-2=712.1, G-1=807.6
    pink = (0.99, 0.65, 0.65)
    for gx in (235.2, 348.3, 450.9, 595.2):
        page.draw_line(pymupdf.Point(gx, 147.1), pymupdf.Point(gx, 807.6), color=pink, width=2.2)
    for gy in (147.1, 232.5, 379.6, 543.6, 712.1, 807.6):
        page.draw_line(pymupdf.Point(235.2, gy), pymupdf.Point(595.2, gy), color=pink, width=2.2)
    # Heavy beams HB1 (G-1: G-A..G-C), HB2 (G-4: G-B..G-D), HB3 (G-3: G-B..G-D)
    page.draw_line(pymupdf.Point(235.2, 807.6), pymupdf.Point(450.9, 807.6), color=(0.73, 0.11, 0.11), width=3.8)
    page.draw_line(pymupdf.Point(348.3, 379.6), pymupdf.Point(595.2, 379.6), color=(0.73, 0.11, 0.11), width=3.6)
    page.draw_line(pymupdf.Point(348.3, 543.6), pymupdf.Point(595.2, 543.6), color=(0.73, 0.11, 0.11), width=3.6)

    page.insert_textbox(
        pymupdf.Rect(425.0, 444.0, 565.0, 468.0),
        "20'-8\" Hall Span\n(9\"×18\" Heavy Beams HB2/HB3)",
        fontname="hebo",
        fontsize=5.8,
        color=RED_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    purple = (91 / 255, 33 / 255, 182 / 255)
    # 1) TB-C4C5: [F-R9S] South Wall (G-2: C4 <-> C5 @ y=712.1) -> 18"x6" Slab-Flush Band (0" Drop)
    page.draw_line(pymupdf.Point(235.2, 712.1), pymupdf.Point(348.3, 712.1), color=purple, width=2.5)
    page.insert_text(pymupdf.Point(242.0, 725.5), "TB-C4C5: 18\"×6\" Flush (F-R9S, 0\" Drop)", fontname="hebo", fontsize=5.1, color=purple)

    # 2) TB-L1: [F-R9]/[F-R9S] Divider Wall (G-A <-> G-B @ y=629.3) -> 18"x6" Slab-Flush Band (0" Drop)
    page.draw_line(pymupdf.Point(235.2, 629.3), pymupdf.Point(348.3, 629.3), color=purple, width=2.4)
    page.insert_text(pymupdf.Point(242.0, 624.5), "TB-L1: 18\"×6\" Flush (F-R9/R9S)", fontname="hebo", fontsize=5.1, color=purple)

    # 3) TB-POCK: [F-R9] Pocket EW Span (G-B 348.3 -> G-C 450.9 @ y=600.2) -> 18"x6" Flush Band!
    page.draw_line(pymupdf.Point(348.3, 600.2), pymupdf.Point(450.9, 600.2), color=purple, width=2.3)
    page.insert_text(pymupdf.Point(354.0, 595.0), "TB-POCK EW (18\"×6\" Flush)", fontname="hebo", fontsize=4.8, color=purple)

    # 4) F-IW6 ([F-R8] 12'×14' East Wall) stacks 100% directly on Grid G-C (x=450.9 from G-3 y=543.6 to G-4 y=379.6) -> TB-GAL ELIMINATED!
    page.draw_line(pymupdf.Point(450.9, 543.6), pymupdf.Point(450.9, 379.6), color=purple, width=3.0)
    page.draw_rect(pymupdf.Rect(382.0, 444.0, 446.5, 476.0), color=None, fill=WHITE)
    page.insert_textbox(
        pymupdf.Rect(382.0, 444.0, 446.5, 476.0),
        "Grid G-C (C10-C14)\nF-IW6 Stacked\n(0\" Extra Drop!)",
        fontname="hebo",
        fontsize=4.6,
        color=GREEN_DARK,
        align=pymupdf.TEXT_ALIGN_RIGHT,
    )

    # 5) TB-DR: [F-R6D]/[F-R6] Bath Divider (G-C 450.9 <-> G-D 595.2 @ y=309.7 over R6) -> 18"x6" Flush Band (0" Drop)
    page.draw_line(pymupdf.Point(450.9, 309.7), pymupdf.Point(595.2, 309.7), color=purple, width=2.5)
    page.draw_rect(pymupdf.Rect(458.0, 297.5, 588.0, 307.5), color=None, fill=WHITE)
    page.insert_text(pymupdf.Point(460.0, 305.5), "TB-DR: 18\"×6\" Flush (F-R6D/R6, 0\" Drop)", fontname="hebo", fontsize=5.0, color=purple)

    # Restore solid RCC Column Caps (9"x15") over restored grid beams so Z-order junctions are crisp!
    col_stroke = (0.498, 0.114, 0.114)
    col_fill = (0.863, 0.149, 0.149)
    for gx in (235.2, 348.3, 450.9, 595.2):
        for gy in (232.5, 379.6, 543.6, 712.1):
            if (gx, gy) == (450.9, 712.1):
                # Check if C6 is at (450.9, 712.1) — yes, C4(235.2), C5(348.3), C6(450.9), C7(595.2) are on G-2!
                pass
            page.draw_rect(
                pymupdf.Rect(gx - 7.3, gy - 10.6, gx + 7.3, gy + 10.6),
                color=col_stroke,
                fill=col_fill,
                width=1.2,
            )

    # Key Swatch for Purple 1F Flush Bands above bottom audit box
    page.draw_line(pymupdf.Point(44.0, 1423.0), pymupdf.Point(65.0, 1423.0), color=purple, width=2.5)
    page.insert_text(
        pymupdf.Point(78.6, 1426.0),
        "1F Flush Bands TB-* (18\"×6\" 0\" Drop) & Direct Grid G-C Stack (Zero Hanging Drop Beams!)",
        fontname="hebo",
        fontsize=6.3,
        color=purple,
    )

    _redact_text_rect(page, pymupdf.Rect(74.0, 1444.0, 456.0, 1486.0))
    page.draw_rect(
        pymupdf.Rect(74.0, 1444.0, 455.0, 1485.0),
        color=(0.76, 0.14, 0.10),
        fill=(1.0, 0.96, 0.95),
        width=0.9,
    )
    page.insert_text(
        pymupdf.Point(79.0, 1455.5),
        "G0 SLAB & ALL 1F WALL SUPPORT BEAMS (PAGE 2 SYNCED):",
        fontname="hebo",
        fontsize=6.5,
        color=RED_DARK,
    )
    page.insert_text(
        pymupdf.Point(79.0, 1465.5),
        "1. [F-R9S]/[F-R9]/[F-POCK]/[F-R6D] + MS-STAIR Side Wall (4.5\" AAC) -> TB-C4C5, TB-L1, TB-POCK, TB-DR, TB-STAIR (0\" drop).",
        fontname="helv",
        fontsize=6.0,
        color=SLATE_TEXT,
    )
    page.insert_text(
        pymupdf.Point(79.0, 1475.5),
        "2. [F-R8] 12'×14' F-IW6 stacks directly on Grid G-C (TB-GAL removed, 0\" drop!); OTS-R2 sits inside C17-C18-C22-C21.",
        fontname="helv",
        fontsize=5.9,
        color=SLATE_TEXT,
    )


def _rebuild_page11_elevation(page: pymupdf.Page) -> None:
    """Redraw Page 11 dimensioned vector G+1 front elevation synced to +26'-0\" roof, R9 Stair Hood, G2 13'-0\", and rear MS-STAIR."""
    _clear_page_full(page)
    w = page.rect.width

    _draw_header(
        page,
        "PAGE 11 / ELEV 1: DIMENSIONED VECTOR G+1 FRONT ELEVATION (60'-0\" FULL PLOT)",
        "Strictly G+1 Height  |  Exact Datum Levels (+0'-0\" Street to +33'-10\" OHT-1)  |  +1'-0\" Flat GF, +13'-6\" 1F, +26'-0\" Roof",
    )

    sky_rect = pymupdf.Rect(102.0, 195.0, 785.0, 755.0)
    page.draw_rect(sky_rect, color=CARD_BORDER, fill=SKY_BG, width=0.8)

    sx = 10.6
    sz = 10.5
    x0_pt = 115.0
    y0_pt = 695.0

    def px(ft_x: float) -> float:
        return x0_pt + ft_x * sx

    def py(ft_z: float) -> float:
        return y0_pt - ft_z * sz

    def box(x0: float, z0: float, x1: float, z1: float, fill, stroke=WALL_STROKE, lw: float = 0.8) -> None:
        r = pymupdf.Rect(px(x0), py(z1), px(x1), py(z0))
        page.draw_rect(r, color=stroke, fill=fill, width=lw)

    page.draw_line(pymupdf.Point(px(0), py(39.0)), pymupdf.Point(px(33.25), py(39.0)), color=SLATE_TEXT, width=0.9)
    page.draw_line(pymupdf.Point(px(33.25), py(39.0)), pymupdf.Point(px(60.0), py(39.0)), color=SLATE_TEXT, width=0.9)
    page.insert_textbox(
        pymupdf.Rect(px(0), py(41.2), px(33.25), py(39.3)),
        "33'-3\" G+1 House (North Front)",
        fontname="hebo",
        fontsize=8.0,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px(33.25), py(41.2), px(60.0), py(39.3)),
        "26'-9\" Kitchen Garden",
        fontname="hebo",
        fontsize=8.0,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    box(0.0, -3.5, 60.0, 0.0, ASPHALT, stroke=WALL_STROKE, lw=0.9)
    box(15.0, -3.2, 23.0, 0.2, OHT_BLUE, stroke=SOLAR_BLUE, lw=0.8)
    page.insert_textbox(
        pymupdf.Rect(px(15.0), py(-0.2), px(23.0), py(-2.8)),
        "UGWT-1 (7,000 L)",
        fontname="hebo",
        fontsize=6.2,
        color=BLUE_HDR,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(px(0), py(-4.1), px(60), py(-6.2)),
        "15'-0\" WIDE PAVED DEAD-END STREET (DATUM +0'-0\") - CLOSES WITH SOLID WALL AT X=60'-0\"",
        fontname="hebo",
        fontsize=7.6,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    box(0.0, 0.0, 33.25, 1.0, (226 / 255, 232 / 255, 240 / 255))
    box(33.25, 0.0, 60.0, 0.96, (220 / 255, 252 / 255, 231 / 255))

    box(0.0, 1.0, 33.25, 13.5, (248 / 255, 250 / 255, 252 / 255))
    box(1.17, 1.0, 14.17, 8.0, (226 / 255, 232 / 255, 240 / 255), stroke=BLUE_HDR, lw=1.1)
    for k in range(1, 7):
        zk = 1.0 + k * 1.0
        col_bar = TEAK_FILL if k % 2 == 0 else MS_CHARCOAL
        box(1.3, zk - 0.35, 14.05, zk, col_bar, stroke=None, lw=0.0)
    page.insert_textbox(
        pymupdf.Rect(px(1.2), py(9.9), px(14.2), py(8.1)),
        "G1: 13'-0\"×7'-0\" PILLAR-FREE",
        fontname="hebo",
        fontsize=6.2,
        color=BLUE_HDR,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    box(0.6, 0.0, 14.8, 0.95, (203 / 255, 213 / 255, 225 / 255), stroke=DARK_SLATE, lw=0.6)

    box(14.17, 6.0, 26.33, 11.2, (241 / 255, 245 / 255, 249 / 255), stroke=CARD_BORDER, lw=0.6)
    box(14.17, 1.0, 26.33, 6.0, (241 / 255, 245 / 255, 249 / 255), stroke=WALL_STROKE, lw=0.9)
    page.insert_textbox(
        pymupdf.Rect(px(14.3), py(5.5), px(26.2), py(1.8)),
        "OW3 (12'-2\"×5'-0\")\nR12 Porch Behind",
        fontname="hebo",
        fontsize=6.0,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    box(28.25, 1.0, 33.25, 13.0, (241 / 255, 245 / 255, 249 / 255), stroke=WALL_STROKE, lw=0.9)
    for gz in (3.5, 6.0, 8.5, 11.0):
        page.draw_line(pymupdf.Point(px(28.35), py(gz)), pymupdf.Point(px(33.15), py(gz)), color=ASPHALT, width=0.8)
    page.insert_textbox(
        pymupdf.Rect(px(28.3), py(8.0), px(33.2), py(5.6)),
        "R13\nWash\n+D14",
        fontname="hebo",
        fontsize=5.8,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # First Floor Active Built Silhouette (Z-Order: 1F Rooms Behind -> F-P3 Front Railing ON TOP!)
    box(0.0, 13.5, 11.42, 26.0, (248 / 255, 250 / 255, 252 / 255))
    box(4.5, 15.2, 8.2, 17.8, OHT_BLUE, stroke=BLUE_HDR, lw=0.8)
    box(1.4, 13.6, 4.3, 16.5, SWH_AMBER, stroke=DOOR_AMBER, lw=0.8)
    page.insert_textbox(
        pymupdf.Rect(px(0.5), py(24.0), px(11.0), py(19.0)),
        "[F-R9S] Store\n+ [F-R9] Sunroof\n(LPG-1F->F-R7+F-V3)",
        fontname="hebo",
        fontsize=5.3,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    box(20.08, 13.5, 33.25, 26.0, TEAK_LIGHT, stroke=TEAK_FILL, lw=0.7)
    box(21.8, 13.5, 27.8, 20.5, OHT_BLUE, stroke=BLUE_HDR, lw=1.0)
    page.insert_textbox(
        pymupdf.Rect(px(20.2), py(24.5), px(33.2), py(21.2)),
        "[F-R8] Master 12'×14' (to OW2)\nF-D7 6'-0\" Slider <-> North F-T1",
        fontname="hebo",
        fontsize=5.5,
        color=SLATE_TEXT,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    # Draw F-P3 Front Railing (Teak slats + MS charcoal frame at Y=0) IN FRONT OF recessed 1F wings!
    box(0.0, 13.08, 33.25, 13.5, MS_CHARCOAL)
    for pz in (14.2, 15.0, 15.8, 16.6):
        box(0.2, pz, 33.05, pz + 0.25, TEAK_FILL, stroke=None, lw=0.0)
    box(0.0, 16.9, 33.25, 17.15, MS_CHARCOAL, stroke=None, lw=0.0)
    for px_post in (0.2, 6.8, 13.4, 20.0, 26.6, 33.0):
        box(px_post, 13.5, px_post + 0.25, 17.0, MS_CHARCOAL, stroke=None, lw=0.0)

    box(0.0, 25.58, 33.25, 26.0, MS_CHARCOAL)
    box(0.0, 26.0, 33.25, 30.83, (241 / 255, 245 / 255, 249 / 255), stroke=WALL_STROKE, lw=0.9)
    page.draw_line(pymupdf.Point(px(0.1), py(27.6)), pymupdf.Point(px(33.15), py(27.6)), color=ASPHALT, width=1.1)
    page.draw_line(pymupdf.Point(px(0.1), py(29.2)), pymupdf.Point(px(33.15), py(29.2)), color=ASPHALT, width=1.1)
    page.insert_textbox(
        pymupdf.Rect(px(0.5), py(30.4), px(32.8), py(26.3)),
        "UNIFIED 4'-10\" FRONT SCREEN PARAPET (+30'-10\", [F-R9S]/[F-R9]/[F-L1]/[F-R8])\nHides 100% of 7.15/7.61 kWp Compact Solar Array (8° South, max +29'-8\") From Street",
        fontname="hebo",
        fontsize=6.0,
        color=BLUE_HDR,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # SWH-1 (300L, 32° S) on EAST Chhat over [F-R7] Kitchen
    box(1.5, 30.83, 9.5, 32.3, SWH_AMBER, stroke=DOOR_AMBER, lw=0.8)
    page.insert_textbox(
        pymupdf.Rect(px(1.5), py(32.2), px(9.5), py(30.9)),
        "SWH-1 (300L, 32°S, E [F-R7])",
        fontname="hebo",
        fontsize=5.2,
        color=(146 / 255, 64 / 255, 14 / 255),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # OHT-1 (2,500 L) + LA (-> E1) on SOUTH-WEST (SW) over [F-R6] WC Core / G0 R3 / OW2 Shaft!
    box(26.5, 30.83, 32.0, 33.4, OHT_BLUE, stroke=SOLAR_BLUE, lw=0.9)
    page.draw_rect(pymupdf.Rect(px(26.3), py(33.9), px(32.2), py(33.4)), color=SOLAR_BLUE, fill=OHT_BLUE, width=0.8)
    page.insert_textbox(
        pymupdf.Rect(px(26.5), py(33.2), px(32.0), py(31.0)),
        "OHT-1\n2,500 L",
        fontname="hebo",
        fontsize=5.8,
        color=BLUE_HDR,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.draw_line(pymupdf.Point(px(31.5), py(33.9)), pymupdf.Point(px(31.5), py(35.8)), color=RED_DARK, width=1.0)
    page.insert_text(pymupdf.Point(px(27.0), py(35.4)), "LA (-> E1)", fontname="hebo", fontsize=5.4, color=RED_DARK)

    box(46.2, 6.5, 55.2, 14.5, TEAK_LIGHT, stroke=TEAK_FILL, lw=0.8)
    box(45.8, 14.5, 55.6, 15.2, TEAK_FILL, stroke=TEAK_FILL, lw=0.7)
    page.insert_textbox(
        pymupdf.Rect(px(45.5), py(17.0), px(55.5), py(15.3)),
        "Pergola (10'×10')",
        fontname="hebo",
        fontsize=5.8,
        color=(120 / 255, 53 / 255, 15 / 255),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    for tx, ty, tr, lbl in ((41.8, 13.8, 3.0, "Guava"), (56.6, 16.5, 3.2, "Mango /\nLemon")):
        page.draw_line(pymupdf.Point(px(tx), py(6.5)), pymupdf.Point(px(tx), py(ty)), color=TEAK_FILL, width=2.2)
        page.draw_circle(pymupdf.Point(px(tx), py(ty)), tr * sx, color=GREEN_DARK, fill=(134 / 255, 239 / 255, 172 / 255), width=0.9)
        page.insert_textbox(
            pymupdf.Rect(px(tx - tr), py(ty + 1.5), px(tx + tr), py(ty - 1.5)),
            lbl,
            fontname="hebo",
            fontsize=5.8,
            color=GREEN_DARK,
            align=pymupdf.TEXT_ALIGN_CENTER,
        )

    box(33.25, 1.0, 35.25, 6.5, (241 / 255, 245 / 255, 249 / 255))
    box(35.25, 1.0, 48.25, 7.0, (220 / 255, 252 / 255, 231 / 255), stroke=GREEN_DARK, lw=1.0)
    for k in range(1, 6):
        zk = 1.0 + k * 1.0
        col_bar = TEAK_FILL if k % 2 == 0 else MS_CHARCOAL
        box(35.4, zk - 0.35, 48.1, zk, col_bar, stroke=None, lw=0.0)
    box(34.8, 0.0, 48.7, 0.95, (203 / 255, 213 / 255, 225 / 255), stroke=DARK_SLATE, lw=0.6)
    page.draw_rect(pymupdf.Rect(px(35.6), py(8.8), px(47.9), py(7.2)), color=GREEN_DARK, fill=WHITE, width=0.5)
    page.insert_textbox(
        pymupdf.Rect(px(35.3), py(8.7), px(48.2), py(7.2)),
        "G2: 13'-0\"×6'-0\" GARDEN GATE",
        fontname="hebo",
        fontsize=5.8,
        color=GREEN_DARK,
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    box(48.25, 1.0, 59.25, 6.5, (241 / 255, 245 / 255, 249 / 255))
    box(59.25, 0.0, 60.0, 6.5, MS_CHARCOAL)
    page.insert_textbox(
        pymupdf.Rect(px(60.2), py(5.5), px(64.5), py(1.0)),
        "Dead-End\nWall\n(X=60')",
        fontname="hebo",
        fontsize=5.8,
        color=RED_DARK,
        align=pymupdf.TEXT_ALIGN_LEFT,
    )

    datums = [
        (0.0, "+0'-0\" Street"),
        (1.0, "+1'-0\" Flat GF"),
        (13.5, "+13'-6\" 1F Slab"),
        (26.0, "+26'-0\" G+1 Roof"),
        (30.83, "+30'-10\" Parapet"),
        (33.83, "+33'-10\" OHT-1"),
    ]
    for z_ft, label in datums:
        yd = py(z_ft)
        page.draw_line(pymupdf.Point(94.0, yd), pymupdf.Point(px(0.0), yd), color=RED_DARK, width=0.6, dashes="[2 2] 0")
        page.insert_textbox(
            pymupdf.Rect(24.0, yd - 6.0, 92.0, yd + 6.0),
            label,
            fontname="hebo",
            fontsize=6.2,
            color=SLATE_TEXT,
            align=pymupdf.TEXT_ALIGN_RIGHT,
        )

    tbl_x0, tbl_x1 = 33.0, w - 33.0
    tbl_y = 1030.0
    row_h = 56.0
    hdr_h = 44.0
    page.draw_rect(pymupdf.Rect(tbl_x0, tbl_y, tbl_x1, tbl_y + hdr_h), color=None, fill=NAVY)
    page.insert_text(pymupdf.Point(45.0, tbl_y + 26.0), "ELEVATION LEVEL / ELEMENT", fontname="hebo", fontsize=8.2, color=WHITE)
    page.insert_text(pymupdf.Point(281.0, tbl_y + 26.0), "EXACT ELEVATION HEIGHT", fontname="hebo", fontsize=8.2, color=WHITE)
    page.insert_text(pymupdf.Point(460.0, tbl_y + 26.0), "PLAN <-> ELEVATION SYNC VERIFICATION", fontname="hebo", fontsize=8.2, color=WHITE)

    rows = [
        ("Street Crown -> Driveway -> Flat GF", "+0'-0\" -> +1'-0\" (0 Steps)", "Barrier-free flat +1'-0\" GF/Porch/D8/Garden; R9 3-turn stair @ W4 + D9 only; Bullnose ramps G1 & G2."),
        ("Ground Floor (12'-6\" F2F)", "+1'-0\" to +13'-6\" (10'-0\" POP)", "12'-1\" soffit (25\" HVAC/services plenum); R5 open alcoves to R8 -> wide 4'-0\" D5; R6 D7 (3'-0\") + 6'-6\" Alm_R6."),
        ("First Floor (G+1, 12'-6\" F2F)", "+13'-6\" to +26'-0\" (10'-0\" POP)", "F-R9 + F-R9S (9'-6\"×6'-6\"); F-R8 w/ F-D7 6'-0\" slider; F-T1 terrace w/ 3'-6\" Teak/WPC & MS railing."),
        ("OHT-1 (Right SE) & SWH-1 (Left)", "+26'-0\" to +33'-10\" Top", "OHT-1 (2,500 L) + LA (-> E1) stacked over [F-R6] WC/G0 R3/OW2; SWH-1 (300L, 32°S) over [F-R7]."),
        ("7.15/7.61 kWp Solar + Screen", "+26'-0\" to +30'-10\" Parapet", "13×(7'-6\"×3'-9\" / 550-585W) packed in 1 East Chhat cluster (8°S, max +30'-2\"); 100% hidden behind 4'-10\" parapet."),
        ("MS-STAIR & Ext Inv/Bat Cab", "+13'-6\" to +26'-0\" (R9 + F-IW4)", "MS-STAIR stacked over R9 shaft in [F-R9]; 8 kW Inv + 8(+4) Bat Cab (INV-BAT-1F) on shaded exterior F-IW4 right below PV!"),
    ]
    for idx, (c1, c2, c3) in enumerate(rows):
        ry0 = tbl_y + hdr_h + idx * row_h
        bg = WHITE if idx % 2 == 0 else ROW_ALT
        page.draw_rect(pymupdf.Rect(tbl_x0, ry0, tbl_x1, ry0 + row_h), color=CARD_BORDER, fill=bg, width=0.6)
        page.insert_text(pymupdf.Point(45.0, ry0 + 32.0), c1, fontname="hebo", fontsize=7.5, color=SLATE_TEXT)
        page.insert_text(pymupdf.Point(281.0, ry0 + 32.0), c2, fontname="hebo", fontsize=7.4, color=RED_DARK)
        page.insert_textbox(pymupdf.Rect(460.0, ry0 + 16.0, tbl_x1 - 12.0, ry0 + row_h - 8.0), c3, fontname="helv", fontsize=7.2, color=SLATE_TEXT)


def _draw_two_render_page(
    page: pymupdf.Page,
    header_title: str,
    header_subtitle: str,
    top_title: str,
    top_img_path: Path,
    top_caption: str,
    bot_title: str | None = None,
    bot_img_path: Path | None = None,
    bot_caption: str | None = None,
) -> None:
    _clear_page_full(page)
    _draw_header(page, header_title, header_subtitle)

    cards = [(97.34, 765.27, top_title, top_img_path, top_caption)]
    if bot_title and bot_img_path and bot_caption is not None:
        cards.append((792.23, 1460.16, bot_title, bot_img_path, bot_caption))
    for y_top, y_bot, c_title, img_path, caption in cards:
        page.draw_rect(pymupdf.Rect(25.25, y_top, 816.43, y_bot), color=CARD_BORDER, fill=CARD_BG, width=1.1)
        page.draw_rect(pymupdf.Rect(25.25, y_top, 816.43, y_top + 60.11), color=None, fill=BLUE_HDR)
        page.insert_textbox(
            pymupdf.Rect(37.12, y_top + 18.0, 804.0, y_top + 48.0),
            c_title,
            fontname="hebo",
            fontsize=8.8,
            color=WHITE,
            align=pymupdf.TEXT_ALIGN_LEFT,
        )
        img_rect = pymupdf.Rect(37.88, y_top + 96.0, 803.96, y_top + 526.92)
        page.insert_image(img_rect, filename=str(img_path), keep_proportion=True)
        page.insert_textbox(
            pymupdf.Rect(37.12, y_top + 544.0, 804.0, y_bot - 12.0),
            caption,
            fontname="helv",
            fontsize=8.1,
            color=SLATE_TEXT,
            align=pymupdf.TEXT_ALIGN_LEFT,
        )


def _update_concept_page_number(page: pymupdf.Page, old_num: int, new_num: int) -> None:
    old_prefix = f"PAGE {old_num}:"
    if not page.search_for(old_prefix):
        return
    title_text = ""
    sub_text = ""
    for b in page.get_text("dict")["blocks"]:
        if "lines" in b:
            for l in b["lines"]:
                line_str = "".join(s["text"] for s in l["spans"])
                y0 = l["bbox"][1]
                if y0 < 48 and old_prefix in line_str:
                    title_text = line_str.replace(old_prefix, f"PAGE {new_num}:").replace("\u2014", "-")
                elif 48 <= y0 < 78:
                    sub_text = line_str.replace("\u2014", "-")
    if title_text:
        _redact_text_rect(page, pymupdf.Rect(21.0, 15.0, page.rect.width - 21.0, 80.5))
        _draw_header(page, title_text, sub_text)


def sync_pdf(pdf_path: str | Path, renders_dir: str | Path) -> dict[str, int]:
    """Idempotently update floor plans, Page 11 elevation, and Pages 12-17 with all synced Cycles renders."""
    pdf_p = Path(pdf_path)
    rdir = Path(renders_dir)
    required = [
        "page12_view1a_front_elevation.png",
        "page12_view1b_front_elevation_labeled.png",
        "page13_view2a_east_garden.png",
        "page13_view2b_east_garden_labeled.png",
        "page14_view3a_rear_northeast.png",
        "page14_view3b_rear_northeast_labeled.png",
        "page15_view4a_driveway_entry.png",
        "page15_view4b_driveway_entry_labeled.png",
        "page16_view5a_1f_terrace.png",
        "page16_view5b_1f_terrace_labeled.png",
        "page17_view6_r6_tv_almirah.png",
    ]
    for fname in required:
        if not (rdir / fname).exists():
            raise FileNotFoundError(f"Missing render image: {rdir / fname}")

    doc = pymupdf.open(str(pdf_p))

    _fix_page1(doc[0])
    _fix_page2(doc[1])
    _fix_page3(doc[2])
    _fix_page5(doc[4])
    _fix_page6(doc[5])
    _fix_page7(doc[6])
    _rebuild_page11_elevation(doc[10])

    w, h = doc[11].rect.width, doc[11].rect.height
    if len(doc) == 17:
        doc.delete_page(11)
        for p_idx in range(11, 17):
            doc.new_page(pno=p_idx, width=w, height=h)
        for new_pno, old_label_num in ((18, 13), (19, 14), (20, 15), (21, 16), (22, 17)):
            _update_concept_page_number(doc[new_pno - 1], old_label_num, new_pno)
    elif len(doc) == 19:
        for p_idx in range(14, 17):
            doc.new_page(pno=p_idx, width=w, height=h)
        for new_pno, old_label_num in ((18, 15), (19, 16), (20, 17), (21, 18), (22, 19)):
            _update_concept_page_number(doc[new_pno - 1], old_label_num, new_pno)
    elif len(doc) == 21:
        doc.new_page(pno=16, width=w, height=h)
        for new_pno, old_label_num in ((18, 17), (19, 18), (20, 19), (21, 20), (22, 21)):
            _update_concept_page_number(doc[new_pno - 1], old_label_num, new_pno)

    p12, p13, p14, p15, p16, p17 = doc[11], doc[12], doc[13], doc[14], doc[15], doc[16]

    _draw_two_render_page(
        p12,
        "PAGE 12: SYNCED BLENDER 3D RENDERS - VIEW 1: NORTH FRONT ELEVATION",
        "Cycles Photorealistic 3D Model (Clean + Contractor-Labeled)  |  Bhiwani 28.8°N North Front  |  +26'-0\" G+1 Roof",
        "VIEW 1A (CLEAN) - G+1 NORTH FRONT ELEVATION (G1 & G2 13'-0\" GATES | [F-R9S]+[F-R8] | 4'-10\" SCREEN PARAPET)",
        rdir / "page12_view1a_front_elevation.png",
        "Clean street-level view from North looking South (+Y): G1 (13'-0\"×7'-0\" pillar-free) & G2 (13'-0\"×6'-0\") North gates; flat +1'-0\" GF; [F-R9S] Store (LPG-1F cab -> F-R7 + F-V3); [F-R8] (12'×14') w/ F-D7 6'-0\" slider; 3'-6\" Teak/WPC F-P3 railing; and unified 4'-10\" North screen parapets hiding 100% of solar panels.",
        "VIEW 1B (LABELED) - CONTRACTOR DIMENSIONED NORTH FRONT ELEVATION (+13'-6\" 1F | +26'-0\" ROOF | 12'-6\" F2F)",
        rdir / "page12_view1b_front_elevation_labeled.png",
        "Annotated North facade render showing 60'-0\" plot (33'-3\" house + 26'-9\" Kitchen Garden), +13'-6\" 1F & +26'-0\" roof datums (12'-6\" F2F), [F-R9S] Store (LPG-1F cab), [F-R8] (12'×14') + F-D7 6'-0\" slider, OHT-1 on SE [F-R6] WC, SWH-1 on West [F-R7], 13-panel solar completely hidden behind unified 4'-10\" front screen parapets, and closed dead-end street at X=60'-0\".",
    )

    _draw_two_render_page(
        p13,
        "PAGE 13: SYNCED BLENDER 3D RENDERS - VIEW 2: NORTH-WEST GARDEN & WEST OW2 ELEVATION",
        "West OW2 Facade, Flat Zero-Step D8 Exit, Garden Room Exhausts & Kitchen Garden  |  Cycles 3D Model (Clean + Labeled)",
        "VIEW 2A (CLEAN) - WEST OW2 ELEVATION, ZERO-STEP D8 EXIT, [F-R8]/[F-R6], SW OHT-1 & 13'-0\" G2 GATE",
        rdir / "page13_view2a_east_garden.png",
        "Elevated North-West perspective showcasing 26'-9\"×60'-0\" West Kitchen Garden (13'-0\" G2 gate, 4 veg beds, 10'×10' pergola, 6 root-safe fruit trees), zero-step D8 exit, OW2 room exhausts (R3/R6/R7/R8/R11/R13 & [F-R6]/[F-R8]), green RWH pipes, [F-R8] F-W4, SW OHT-1 over [F-R6] WC, and low-profile 8° West PV cluster.",
        "VIEW 2B (LABELED) - CONTRACTOR DIMENSIONED WEST & KITCHEN GARDEN PERSPECTIVE",
        rdir / "page13_view2b_east_garden_labeled.png",
        "Contractor-labeled view marking 26'-9\" West Garden width, G1/G2 13'-0\" North gates, 33'-3\" house width, F-P3 railing, [F-R8] (12'×14') + F-D7 slider, 7.15/7.61 kWp compact West solar (max 4'-2\" H) behind 4'-10\" North parapet, SW OHT-1 (2,500 L curved roof), East SWH-1, and RWH pit/exhaust.",
    )

    _draw_two_render_page(
        p14,
        "PAGE 14: SYNCED BLENDER 3D RENDERS - VIEW 3: SOUTH-WEST REAR, ROOF SOLAR & [F-R6] WC CORE",
        "Blind South Neighbor OW1 Wall, SW OHT-1 + LA Over [F-R6] WC Core, East SWH-1 & 13-Panel West Solar  |  Clean + Labeled",
        "VIEW 3A (CLEAN) - SOUTH REAR OW1, OPEN REAR TERRACE (FUT-R1..R5), SW OHT-1, EAST SWH-1 & COMPACT WEST PV",
        rdir / "page14_view3a_rear_northeast.png",
        "South-East rear perspective showing blind South OW1, OTS-R2 (6'×3'-8\" sariya + E-W pull-slider), OPEN 3-Turn MS-STAIR (open [FUT-R5] entry -> top Flight 4 // F-IW1 -> open +26' roof plaza) + INV-BAT-1F below, restored G0->1F Sunroof, SE OHT-1 (2,500 L) + LA, West SWH-1, and 13×(7'-6\"×3'-9\") PV (8° S).",
        "VIEW 3B (LABELED) - CONTRACTOR DIMENSIONED SOUTH REAR, OTS-R2, OPEN 3-TURN MS-STAIR & SE OHT-1 CORE",
        rdir / "page14_view3b_rear_northeast_labeled.png",
        "Annotated South rear view highlighting blind OW1 rule, OTS-R2 sky well + OPEN 3-Turn MS-STAIR (open [FUT-R5]/[FUT-R2] entry, top // F-IW1 -> open +26' roof plaza, INV-BAT-1F below), R9->1F glass Sunroof over [F-R9], 7.15/7.61 kWp solar (8°S), West SWH-1, SE OHT-1 + LA, and compost/veg beds.",
    )

    _draw_two_render_page(
        p15,
        "PAGE 15: SYNCED BLENDER 3D RENDERS - VIEW 4: R9 3-TURN STAIR @ W4 & SINGLE D9 DOOR",
        "Compact 3-Turn Staircase Starting Adjacent to W4  |  17'-8\"×9'-6\" Car Parking  |  Single Entry Door D9 (3'-6\")",
        "VIEW 4A (CLEAN) - R9 3-TURN STAIR @ W4, 17'-8\" CLEAR CAR PARKING, SINGLE D9 DOOR & R7 CHIMNEY",
        rdir / "page15_view4a_driveway_entry.png",
        "Eye-level entry inside North G1 looking South (+Y) into R9 East Driveway: shows compact 3-turn (4-flight, 20×7.5\") stairs starting beside W4 kitchen window (leaving 17'-8\"×9'-6\" SUV parking + 30\" side aisle to single D9 door), walled LPG-R7 bay, MDB/EV point, and East R7 6\" chimney cowl.",
        "VIEW 4B (LABELED) - CONTRACTOR DIMENSIONED R9 3-TURN STAIRCASE & 17'-8\" PARKING BAY",
        rdir / "page15_view4b_driveway_entry_labeled.png",
        "Contractor-labeled driveway view marking 3-turn stair @ W4 (17'-8\" clear car parking), single driveway door D9 (3'-6\"), R7 6\" chimney cowl (+8'-7\"), W4 (4'-0\"), LPG-R7 bay, MDB + Net Meter + EV 16A pier, and W5 (4'-0\").",
    )

    _draw_two_render_page(
        p16,
        "PAGE 16: SYNCED BLENDER 3D RENDERS - VIEW 5: FIRST FLOOR TERRACE (F-T1) & [F-R9S]/[F-R8]",
        "[F-R9S] Store (LPG-1F + F-V3)  |  [F-R9] Stair Hub (F-W1B + F-D11 Out)  |  Clean F-IW4  |  F-D7 6'-0\" Slider",
        "VIEW 5A (CLEAN) - NORTH F-T1 TERRACE LOOKING SE ([F-R9S], [F-R9] F-D11, [F-L1] GALLERY & [F-R8] 12'×14')",
        rdir / "page16_view5a_1f_terrace.png",
        "First Floor North F-T1 sunny front terrace (~960 sf) looking South-East: shows [F-R9S] Store (9'-6\"×6'-6\" w/ outdoor LPG-1F cab for [F-R7] & F-V3), [F-R9] Stair Hub opening to North F-T1/FUT-R10 via F-D11 (3'-0\") + F-W1B, [F-L1] 7'-11\"×14' Gallery -> F-D8 -> [FUT-R5], and [F-R8] 12'×14' Master w/ F-D7 6'-0\" slider.",
        "VIEW 5B (LABELED) - CONTRACTOR DIMENSIONED 1F TERRACE, [F-R9S] LPG-1F, [F-L1] GALLERY & [F-R8] 12'×14'",
        rdir / "page16_view5b_1f_terrace_labeled.png",
        "Contractor-labeled North 1F terrace view highlighting [F-R9S] Store + outdoor LPG-1F cabinet (for [F-R7]) + F-V3, [F-R9] F-D11 (3'-0\") + F-W1B, [F-L1] 7'-11\"×14' Gallery -> F-D8 -> [FUT-R5], and [F-R8] 12'×14' Master Suite w/ F-D7 6'-0\" slider opening onto F-T1.",
    )

    _draw_two_render_page(
        p17,
        "PAGE 17: SYNCED BLENDER 3D RENDERS - VIEW 6: R6 BEDROOM (12'-0\"×12'-0\") D7 & FLUSH ALMIRAH",
        "Alm_R6 Built-in Flush on IW2 South Wall (6'-6\"×2'-0\"×10'H) East of D7 (3'-0\") Doorway",
        "VIEW 6 (CLEAN) - R6 BEDROOM (12'-0\"×12'-0\") LOOKING SOUTH AT D7 (3'-0\") & IW2 FLUSH ALMIRAH",
        rdir / "page17_view6_r6_tv_almirah.png",
        "Interior render of R6 Bedroom (12'-0\"×12'-0\"): Private East-headboard Bed_R6 on OW2 (avoids full bed view from D7) facing opposite IW11 TV; D7 (3'-0\" clear at X=248..284\"); and 6'-6\"×2'-0\"×10'-0\"H flush Alm_R6 built into IW2.",
    )

    with tempfile.NamedTemporaryFile(dir=pdf_p.parent, suffix=".pdf", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    doc.save(str(tmp_path), garbage=4, deflate=True)
    page_count = len(doc)
    doc.close()
    shutil.move(str(tmp_path), str(pdf_p))

    return {"pages": page_count, "synced_render_pages": 6}
