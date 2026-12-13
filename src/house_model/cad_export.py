"""Editable CAD (AutoCAD DXF) and vector SVG exporters from exact house dimensions."""

from __future__ import annotations

from pathlib import Path

import ezdxf
import pymupdf

from house_model import dimensions as d


def _add_rect(msp, x0: float, y0: float, x1: float, y1: float, layer: str) -> None:
    msp.add_lwpolyline(
        [(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
        close=True,
        dxfattribs={"layer": layer},
    )


def _add_wall_x_2d(
    msp,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    openings: list[tuple[float, float, str]],
    layer: str,
) -> None:
    cur_x = x0
    for s, e, kind in sorted(openings, key=lambda o: o[0]):
        s_c = max(x0, s)
        e_c = min(x1, e)
        if s_c > cur_x + 1e-3:
            _add_rect(msp, cur_x, y0, s_c, y1, layer)
        if kind == "window":
            ym = 0.5 * (y0 + y1)
            msp.add_line((s_c, ym - 1.0), (e_c, ym - 1.0), dxfattribs={"layer": "A-WIND"})
            msp.add_line((s_c, ym + 1.0), (e_c, ym + 1.0), dxfattribs={"layer": "A-WIND"})
        cur_x = max(cur_x, e_c)
    if cur_x < x1 - 1e-3:
        _add_rect(msp, cur_x, y0, x1, y1, layer)


def _add_wall_y_2d(
    msp,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    openings: list[tuple[float, float, str]],
    layer: str,
) -> None:
    cur_y = y0
    for s, e, kind in sorted(openings, key=lambda o: o[0]):
        s_c = max(y0, s)
        e_c = min(y1, e)
        if s_c > cur_y + 1e-3:
            _add_rect(msp, x0, cur_y, x1, s_c, layer)
        if kind == "window":
            xm = 0.5 * (x0 + x1)
            msp.add_line((xm - 1.0, s_c), (xm - 1.0, e_c), dxfattribs={"layer": "A-WIND"})
            msp.add_line((xm + 1.0, s_c), (xm + 1.0, e_c), dxfattribs={"layer": "A-WIND"})
        cur_y = max(cur_y, e_c)
    if cur_y < y1 - 1e-3:
        _add_rect(msp, x0, cur_y, x1, y1, layer)


def _add_door_swing(
    msp,
    hx: float,
    hy: float,
    radius: float,
    start_deg: float,
    end_deg: float,
    leaf_end: tuple[float, float],
    label: str,
    lx: float,
    ly: float,
) -> None:
    msp.add_line((hx, hy), leaf_end, dxfattribs={"layer": "A-DOOR"})
    msp.add_arc((hx, hy), radius=radius, start_angle=start_deg, end_angle=end_deg, dxfattribs={"layer": "A-DOOR-SWING"})
    msp.add_text(label, height=5.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((lx, ly))


def export_dxf(output_path: str | Path) -> Path:
    """Export multi-layer 1:1 AutoCAD DXF (inches) covering GF, FF, Roof, Garden, and Street."""
    out = Path(output_path)
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 1  # Inches (1 unit = 1 inch)
    msp = doc.modelspace()

    layers = [
        ("A-WALL-OUTR", 7),
        ("A-WALL-INTR", 8),
        ("A-COLS-RCC", 1),
        ("A-DOOR", 30),
        ("A-DOOR-SWING", 40),
        ("A-WIND", 4),
        ("A-FURN-ALMIRAH", 51),
        ("A-STR-STAIR", 252),
        ("A-STR-BEAM", 12),
        ("A-SOLAR-PV", 5),
        ("A-ROOF-UTIL", 140),
        ("L-GARDEN", 3),
        ("C-STREET", 9),
        ("A-ANNO-TEXT", 2),
        ("A-ANNO-DIMS", 6),
    ]
    for lname, color in layers:
        if lname not in doc.layers:
            doc.layers.add(lname, color=color)

    # =========================================================================
    # SHEET 1 (X_off = 0): GROUND FLOOR + 60'x60' PLOT + KITCHEN GARDEN + 15' STREET
    # =========================================================================
    ox = 0.0
    msp.add_text("GROUND FLOOR + SITE + KITCHEN GARDEN (1:1 INCHES)", height=12.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox, -240.0))

    # Plot & Street
    _add_rect(msp, ox, -d.STREET_W_IN, ox + d.PLOT_W_IN, 0.0, "C-STREET")
    _add_rect(msp, ox + 711.0, -d.STREET_W_IN, ox + d.PLOT_W_IN, 0.0, "A-WALL-OUTR")  # Street closing wall at X=60'
    msp.add_text("15'-0\" DEAD-END STREET (CLOSES AT X=60'-0\")", height=8.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 120.0, -100.0))

    # Kitchen Garden Boundary Walls (with 13'-0" G2 Garden Gate X=423..579)
    _add_rect(msp, ox + d.X_OW2_OUT, 0.0, ox + d.X_G2_START, 9.0, "L-GARDEN")
    _add_rect(msp, ox + d.X_G2_START, 3.0, ox + d.X_G2_END, 6.0, "A-DOOR")
    msp.add_text("G2 13'-0\" GARDEN GATE", height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 440.0, -16.0))
    _add_rect(msp, ox + d.X_G2_END, 0.0, ox + d.PLOT_W_IN, 9.0, "L-GARDEN")
    _add_rect(msp, ox + 711.0, 9.0, ox + d.PLOT_W_IN, d.PLOT_D_IN, "L-GARDEN")
    _add_rect(msp, ox + d.X_OW2_OUT, 711.0, ox + 711.0, d.PLOT_D_IN, "L-GARDEN")

    # Garden features
    for bx0, bx1, by0, by1, bname in (
        (465.0, 561.0, 510.0, 558.0, "VEG BED 1"),
        (465.0, 561.0, 440.0, 488.0, "VEG BED 2"),
        (575.0, 671.0, 195.0, 243.0, "VEG BED 3"),
        (575.0, 671.0, 125.0, 173.0, "VEG BED 4"),
    ):
        _add_rect(msp, ox + bx0, by0, ox + bx1, by1, "L-GARDEN")
        msp.add_text(bname, height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + bx0 + 12.0, by0 + 18.0))
    _add_rect(msp, ox + 568.0, 315.0, ox + 688.0, 435.0, "L-GARDEN")
    msp.add_text("PERGOLA 10'x10'", height=6.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 585.0, 370.0))

    # Ground Floor Outer Walls (OW1 blind rear, OW4 blind left, OW2 with D8, OW3 with G1 + 12'-2" wall + R13)
    _add_rect(msp, ox, 0.0, ox + d.X_OW4_IN, d.Y_OW1_OUT, "A-WALL-OUTR")  # OW4 blind
    _add_rect(msp, ox + d.X_OW4_IN, d.Y_BACK_END, ox + d.X_OW2_OUT, d.Y_OW1_OUT, "A-WALL-OUTR")  # OW1 blind
    _add_wall_y_2d(
        msp, ox + d.X_OW2_IN, ox + d.X_OW2_OUT, 0.0, d.Y_BACK_END,
        [(82.0, 92.0, "window"), (262.0, 272.0, "window"), (358.0, 394.0, "door"), (436.0, 443.0, "window"), (448.0, 456.0, "window"), (478.0, 488.0, "window"), (630.0, 638.0, "window"), (660.0, 670.0, "window")],
        "A-WALL-OUTR",
    )
    msp.add_text("GARDEN EXHAUSTS: R13/R11/R7D/R8/R6/R2D/R3 (NO NEIGHBOR VENTS)", height=4.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 404.0, 500.0))
    # OW3: G1 Gate (14..170), Center 12'-2" Compound Wall (170..316), R13 Front Wall (316..385)
    _add_rect(msp, ox + d.X_G1_START, 5.0, ox + d.X_G1_END, 9.0, "A-DOOR")
    msp.add_text("G1 13'-0\" PILLAR-FREE GATE", height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 35.0, -16.0))
    _add_rect(msp, ox + d.X_G1_END, 0.0, ox + d.X_OW3_WALL_END, d.Y_OW3_IN, "A-WALL-OUTR")
    _add_rect(msp, ox + d.X_R12_END, 0.0, ox + d.X_OW2_IN, d.Y_OW3_IN, "A-WALL-OUTR")

    # Inner Walls
    _add_wall_y_2d(msp, ox + d.X_R12_END, ox + d.X_R13_START, d.Y_OW3_IN, d.Y_FRONT_ROW_END, [(40.0, 70.0, "door")], "A-WALL-INTR")  # IW12 (D12)
    _add_wall_x_2d(
        msp, ox + d.X_R12_START, ox + d.X_OW2_IN, d.Y_FRONT_ROW_END, d.Y_IW5_END,
        [(142.0, 184.0, "window"), (192.0, 228.0, "door"), (243.0, 279.0, "door"), (283.0, 313.0, "window"), (338.0, 368.0, "door")],
        "A-WALL-INTR",
    )  # IW5 with W6, D10, D11, W7, and D14 inside R11!
    _add_wall_y_2d(
        msp, ox + d.X_R7_END, ox + d.X_IW10_END, d.Y_IW5_END, d.Y_R8_END,
        [(150.0, 198.0, "window"), (290.0, 324.0, "door"), (398.0, 440.0, "arch")],
        "A-WALL-INTR",
    )  # IW10 (ONLY 1 driveway door: D9 to R8; D13 removed!)
    _add_wall_y_2d(msp, ox + d.X_R10_END, ox + d.X_R11_START, d.Y_IW5_END, d.Y_MID_FRONT_END, [], "A-WALL-INTR")
    _add_wall_x_2d(msp, ox + d.X_IW10_END, ox + d.X_OW2_IN, d.Y_MID_FRONT_END, d.Y_IW4_END, [(180.0, 190.0, "window"), (283.0, 343.0, "arch")], "A-WALL-INTR")
    _add_wall_x_2d(msp, ox + d.X_OW4_IN, ox + d.X_R7_END, d.Y_R9_END, d.Y_R7_SOUTH_WALL_END, [(66.0, 114.0, "window"), (115.0, 123.0, "window")], "A-WALL-INTR")
    msp.add_text("6\" CHIMNEY OUTLET @ +8\x27", height=3.6, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 100.0, d.Y_R9_END - 12.0))
    # R5 (X=167..232") completely open to R8 Middle Hall! D7 at original X=248..284" clear of IW2 Alm_R6 (305..383")
    _add_wall_x_2d(msp, ox + d.X_OW4_IN, ox + d.X_R5_START, d.Y_R8_END, d.Y_IW2_END, [], "A-WALL-INTR")
    _add_wall_x_2d(msp, ox + d.X_R5_END, ox + d.X_OW2_IN, d.Y_R8_END, d.Y_IW2_END, [(248.0, 284.0, "door")], "A-WALL-INTR")
    _add_wall_y_2d(msp, ox + d.X_R4_END, ox + d.X_R5_START, d.Y_IW2_END, d.Y_BED_END, [(475.0, 511.0, "door"), (545.0, 555.0, "window")], "A-WALL-INTR")
    _add_wall_y_2d(msp, ox + d.X_R5_END, ox + d.X_R6_START, d.Y_IW2_END, d.Y_BED_END, [], "A-WALL-INTR")
    _add_wall_x_2d(
        msp, ox + d.X_OW4_IN, ox + d.X_OW2_IN, d.Y_BED_END, d.Y_IW1_END,
        [(24.0, 54.0, "door"), (104.0, 140.0, "window"), (175.0, 223.0, "door"), (252.0, 300.0, "window"), (340.0, 370.0, "door")],
        "A-WALL-INTR",
    )  # D5 widened to 4'-0" (175..223") in place of ex-R5!
    _add_wall_y_2d(msp, ox + d.X_R1_END, ox + d.X_R2_START, d.Y_IW1_END, d.Y_BACK_END, [(636.0, 646.0, "window"), (660.0, 690.0, "door")], "A-WALL-INTR")
    _add_wall_y_2d(msp, ox + d.X_R2_END, ox + d.X_R3_START, d.Y_IW1_END, d.Y_BACK_END, [(660.0, 690.0, "door")], "A-WALL-INTR")

    # R9 Driveway 3-Turn Staircase footprint (starts at W4 -> 17'-8" clear SUV car parking!)
    _add_rect(msp, ox + d.DRV_STAIR_X_W0, d.DRV_STAIR_Y_S0, ox + d.DRV_STAIR_X_E1, d.DRV_STAIR_Y_N1, "A-STR-STAIR")
    msp.add_text("R9 3-TURN STAIR @ W4", height=4.2, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 18.0, 270.0))

    # Door swing arcs (including D12, D14 & wide D5 4'-0")
    _add_door_swing(msp, ox + 228.0, 115.0, 36.0, 90.0, 180.0, (ox + 228.0, 151.0), "D10 (3'-0\")", ox + 194.0, 136.0)
    _add_door_swing(msp, ox + 243.0, 115.0, 36.0, 0.0, 90.0, (ox + 243.0, 151.0), "D11 (3'-0\")", ox + 245.0, 136.0)
    _add_door_swing(msp, ox + 338.0, 115.0, 30.0, 0.0, 90.0, (ox + 338.0, 145.0), "D14 (2'-6\")", ox + 340.0, 135.0)
    _add_door_swing(msp, ox + 325.0, 70.0, 30.0, 270.0, 360.0, (ox + 355.0, 70.0), "D12 (2'-6\")", ox + 335.0, 48.0)
    _add_door_swing(msp, ox + 175.0, 622.0, 48.0, 0.0, 90.0, (ox + 175.0, 670.0), "D5 (4'-0\" WIDE)", ox + 180.0, 648.0)
    _add_door_swing(msp, ox + 248.0, 469.0, 36.0, 0.0, 90.0, (ox + 248.0, 505.0), "D7 (3'-0\")", ox + 252.0, 488.0)

    # Flush Almirahs (R6 reverted to original IW2 position east of D7) & Under-Slab LPG Bay
    _add_rect(msp, ox + 16.0, d.Y_IW2_END, ox + 118.0, d.Y_IW2_END + 24.0, "A-FURN-ALMIRAH")
    _add_rect(msp, ox + 305.0, d.Y_IW2_END, ox + 383.0, d.Y_IW2_END + 24.0, "A-FURN-ALMIRAH")
    msp.add_text("ALMIRAH 6'-6\"×2'×10'H", height=3.8, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 308.0, d.Y_IW2_END + 30.0))
    _add_rect(msp, ox + d.X_R11_START, 160.0, ox + d.X_R11_START + 24.0, 232.0, "A-FURN-ALMIRAH")
    _add_rect(msp, ox + 24.0, d.Y_R7_SOUTH_WALL_END, ox + 60.0, d.Y_R7_SOUTH_WALL_END + 24.0, "A-FURN-ALMIRAH")

    # 23 RCC Columns
    for cname, gx, gy in d.COLUMNS_SPEC:
        cx = ox + d.GRID_X_CENTERS[gx]
        cy = d.GRID_Y_CENTERS[gy]
        _add_rect(msp, cx - 4.5, cy - 7.5, cx + 4.5, cy + 7.5, "A-COLS-RCC")

    # RWH Pit, First-Flush Filter & Monsoon Overflow/Exhaust Pipe to Street Drain on Sheet 1
    _add_rect(msp, ox + 454.0, 415.0, ox + 490.0, 439.0, "L-GARDEN")
    _add_rect(msp, ox + 448.0, 280.0, ox + 496.0, 328.0, "L-GARDEN")
    msp.add_polyline2d([(ox + 472.0, 415.0), (ox + 472.0, 260.0), (ox + 425.5, 260.0), (ox + 425.5, 9.0), (ox + 414.0, 9.0), (ox + 414.0, -7.0)], dxfattribs={"layer": "L-GARDEN"})
    msp.add_text("RWH PIT + 4\" EXHAUST PIPE", height=4.2, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + 438.0, 266.0))
    # Room labels
    gf_labels = [
        (38.0, 660.0, "R1 WASH L"), (170.0, 660.0, "R2 BACK LOBBY"), (332.0, 660.0, "R3 WASH R"),
        (55.0, 540.0, "R4 BEDROOM L"), (170.0, 540.0, "R5 OPEN ALCOVE -> D5 4'"), (275.0, 540.0, "R6 BEDROOM R"),
        (42.0, 390.0, "R7 KITCHEN"), (215.0, 370.0, "R8 MIDDLE HALL"),
        (40.0, 120.0, "R9 PARKING (17'-8\"x9'-6\")"), (155.0, 200.0, "R10 STUDY"), (280.0, 200.0, "R11 DRAWING ROOM"),
        (175.0, 55.0, "R12 PORCH (+1'-0\")"), (335.0, 82.0, "R13 WASH"),
    ]
    for lx, ly, txt in gf_labels:
        msp.add_text(txt, height=6.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox + lx, ly))

    # =========================================================================
    # SHEET 2 (X_off = 1000"): FIRST FLOOR (G+1) ACTIVE BUILD + F-T1 + F-R* WALLS
    # =========================================================================
    ox2 = 1000.0
    msp.add_text("FIRST FLOOR (G+1) ACTIVE BUILD + F-T1 TERRACE (1:1 INCHES)", height=12.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2, -40.0))
    _add_rect(msp, ox2, 0.0, ox2 + d.X_OW2_OUT, d.Y_OW1_OUT, "A-WALL-OUTR")
    # Active 1F structural & AAC partition walls (Page 2 1:1)
    _add_wall_x_2d(msp, ox2 + d.X_OW4_IN, ox2 + d.X_IW10_END, d.Y_FR9S_FRONT_Y0, d.Y_FR9S_START, [(68.0, 102.0, "window")], "A-WALL-INTR")  # F-C4C5
    _add_wall_x_2d(msp, ox2 + d.X_OW4_IN, ox2 + d.X_FR9_END, d.Y_FR9_DIV_Y0, d.Y_FR9_DIV_Y1, [(82.0, 112.0, "door")], "A-WALL-INTR")       # F-IW12
    _add_wall_y_2d(msp, ox2 + d.X_FR9_END, ox2 + d.X_IW10_END, d.Y_FR9S_START, 234.0, [(202.0, 226.0, "window")], "A-WALL-INTR")            # F-IW10 Front
    _add_wall_x_2d(msp, ox2 + d.X_IW10_END, ox2 + d.X_FR9_POCKET_X1, 228.0, 234.0, [(d.FD11_DOOR_X0, d.FD11_DOOR_X1, "door")], "A-WALL-INTR")
    _add_door_swing(msp, ox2 + d.FD11_DOOR_X0, 234.0, 36.0, 0.0, 90.0, (ox2 + d.FD11_DOOR_X0, 270.0), "F-D11 (3')", ox2 + d.FD11_DOOR_X0 + 2.0, 214.0)
    _add_wall_y_2d(msp, ox2 + d.X_FR8_GALLERY_WALL0, ox2 + d.X_FR9_POCKET_X1, 234.0, d.Y_FR8_SOUTH_WALL0, [], "A-WALL-INTR")
    _add_wall_x_2d(msp, ox2 + d.X_OW4_IN, ox2 + d.X_IW10_END, d.Y_R9_END, d.Y_R7_SOUTH_WALL_END, [(54.0, 102.0, "window")], "A-WALL-INTR")  # F-IW7
    _add_wall_y_2d(msp, ox2 + d.X_R7_END, ox2 + d.X_IW10_END, d.Y_R7_SOUTH_WALL_END, d.Y_R8_END, [(390.0, 426.0, "door")], "A-WALL-INTR")   # F-IW10 Kitchen/Gal
    _add_wall_x_2d(msp, ox2 + d.X_IW10_END, ox2 + d.X_OW2_IN, d.Y_FR8_SOUTH_WALL0, d.Y_FR8_START, [(142.0, 226.0, "door"), (d.FD7_SLIDER_X0, d.FD7_SLIDER_X1, "door")], "A-WALL-OUTR")  # F-IW4
    _add_wall_y_2d(msp, ox2 + d.X_FR8_GALLERY_WALL0, ox2 + d.X_FR8_START, d.Y_FR8_SOUTH_WALL0, d.Y_R8_END, [(324.0, 360.0, "door")], "A-WALL-INTR")  # F-IW6 on Grid G-C!
    _add_wall_x_2d(msp, ox2 + d.X_OW4_IN, ox2 + d.X_OW2_IN, d.Y_R8_END, d.Y_IW2_END, [(46.0, 94.0, "window"), (196.0, 232.0, "door"), (292.0, 328.0, "door")], "A-WALL-INTR")  # F-IW2
    _add_wall_y_2d(msp, ox2 + d.X_R5_END, ox2 + d.X_FR6_START, d.Y_IW2_END, d.Y_IW1_END, [], "A-WALL-INTR")                                # F-IW11
    _add_wall_x_2d(msp, ox2 + d.X_FR6_START, ox2 + d.X_OW2_IN, d.Y_FR6_WALL_Y0, d.Y_FR6_WALL_Y1, [(325.0, 355.0, "door")], "A-WALL-INTR")   # F-IW9
    _add_wall_x_2d(msp, ox2 + d.X_R5_END, ox2 + d.X_FR6_WC_START, d.Y_FR6_END, d.Y_IW1_END, [(260.0, 296.0, "window")], "A-WALL-INTR")      # F-IW1
    _add_wall_y_2d(msp, ox2 + d.X_FR6_WC_WALL0, ox2 + d.X_FR6_WC_START, d.Y_IW1_END, d.Y_FR6_WC_END, [], "A-WALL-INTR")                      # F-IW13
    # 1F Concealed Slab-Flush Support Bands (Page 7: TB-C4C5, TB-L1, TB-POCK_EW, TB-DR) — F-IW6 stacks directly on Grid G-C!
    _add_rect(msp, ox2 + 7.0, d.Y_FR9S_FRONT_Y0 - 4.0, ox2 + 132.5, d.Y_FR9S_START + 4.0, "A-STR-BEAM")
    _add_rect(msp, ox2 + 7.0, d.Y_FR9_DIV_Y0 - 4.0, ox2 + 132.5, d.Y_FR9_DIV_Y1 + 4.0, "A-STR-BEAM")
    _add_rect(msp, ox2 + d.GRID_X_CENTERS["G-C"], d.Y_FR6_WALL_Y0 - 4.0, ox2 + d.GRID_X_CENTERS["G-D"], d.Y_FR6_WALL_Y1 + 4.0, "A-STR-BEAM")
    msp.add_text("TB-C4C5 / TB-L1 / TB-POCK(EW) / TB-DR (FLUSH) + G-C (F-IW6) — ZERO DROP BEAMS", height=4.0, dxfattribs={"layer": "A-STR-BEAM"}).set_placement((ox2 + 138.0, 302.0))
    _add_rect(msp, ox2 + d.FT1_CUT_X0, d.FT1_CUT_Y0, ox2 + d.FT1_CUT_X1, d.FT1_CUT_Y1, "A-STR-STAIR")
    _add_rect(msp, ox2 + d.OTS_X0, d.OTS_Y0, ox2 + d.OTS_X1, d.OTS_Y1, "A-WALL-INTR")
    msp.add_text("OTS-R2 (SARIYA + E-W SLIDER)", height=4.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + d.OTS_X0 + 2.0, d.OTS_Y0 - 8.0))
    _add_rect(msp, ox2 + d.MS_STAIR_X0, d.MS_STAIR_Y_F1, ox2 + d.MS_STAIR_X1, d.MS_STAIR_Y_END, "A-STR-STAIR")
    _add_rect(msp, ox2 + d.MS_STAIR_X0, d.MS_STAIR_Y_START, ox2 + d.MS_STAIR_X0 + 30.0, d.MS_STAIR_Y_F1, "A-STR-STAIR")
    _add_rect(msp, ox2 + d.MS_STAIR_LAND_X0, d.MS_STAIR_Y_START, ox2 + d.MS_STAIR_X1, d.MS_STAIR_Y_F1, "A-STR-STAIR")
    _add_rect(msp, ox2 + 232.0, d.MS_STAIR_Y_START, ox2 + d.MS_STAIR_LAND_X0, 650.0, "A-STR-STAIR")
    _add_rect(msp, ox2 + d.INV_CAB_X0, d.INV_CAB_Y0, ox2 + d.INV_CAB_X1, d.INV_CAB_Y1, "A-ROOF-UTIL")
    msp.add_text("3-TURN MS-STAIR (TOP // F-IW1) + INV-BAT-1F", height=4.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + d.MS_STAIR_X0 - 4.0, d.MS_STAIR_Y_START - 8.0))
    msp.add_text("F-T1 OPEN TERRACE (+13'-6\")", height=7.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 160.0, 50.0))
    msp.add_text("[F-R8] MASTER SUITE (12'x14') / F-D7 6' SLIDER", height=6.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 245.0, 375.0))
    msp.add_text("[F-L1] 7'-11\"x14' GALLERY -> F-D8 (ALIGNED)", height=4.8, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 140.0, 375.0))
    msp.add_text("[F-R7] 1F KITCHEN (6\" ROOF CHIMNEY)", height=5.8, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 22.0, 385.0))
    msp.add_text("[F-R9S] STORE ROOM (9'-6\"x6'-6\")", height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 22.0, 150.0))
    msp.add_text("[F-R9] STAIR LOBBY + F-D11 OUT", height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 22.0, 225.0))
    msp.add_text("[F-R6D] WARDROBE (12'x5'-6\")", height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 255.0, 500.0))
    msp.add_text("[F-R6] MASTER WASHROOM + WC CORE", height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox2 + 255.0, 575.0))

    # =========================================================================
    # SHEET 3 (X_off = 2000"): G+1 UPPER CHHAT (+26'-0") + OHT-1 SW + SWH-1 E + COMPACT 13x WEST PV
    # =========================================================================
    ox3 = 2000.0
    msp.add_text("G+1 UPPER CHHAT (+26'-0\", 12'-6\" F2F) + OHT-1 (SW) + SWH-1 (E) + 7.15/7.61 kWp COMPACT WEST SOLAR", height=12.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox3, -40.0))
    _add_rect(msp, ox3 + d.X_FR6_WC_WALL0, d.Y_IW1_END, ox3 + d.X_OW2_OUT, d.Y_OW1_OUT, "A-WALL-OUTR")
    _add_rect(msp, ox3 + d.MS_STAIR_X0, d.MS_STAIR_Y_F1, ox3 + d.MS_STAIR_X1, d.MS_STAIR_Y_END, "A-STR-STAIR")
    _add_rect(msp, ox3 + d.MS_STAIR_X0, d.MS_STAIR_Y_START, ox3 + 238.0, d.MS_STAIR_Y_F1, "A-STR-STAIR")
    _add_rect(msp, ox3 + d.MS_STAIR_LAND_X0, d.MS_STAIR_Y_START, ox3 + d.MS_STAIR_X1, d.MS_STAIR_Y_F1, "A-STR-STAIR")
    _add_rect(msp, ox3 + 232.0, d.MS_STAIR_Y_START, ox3 + d.MS_STAIR_LAND_X0, 650.0, "A-STR-STAIR")
    msp.add_text("OPEN 3-TURN MS-STAIR (TOP // F-IW1) -> +26' ROOF", height=4.2, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox3 + d.MS_STAIR_X0, 582.0))
    _add_rect(msp, ox3 + d.X_R5_END, d.Y_R8_END, ox3 + d.X_OW2_OUT, d.Y_IW1_END, "A-WALL-OUTR")
    _add_rect(msp, ox3, d.Y_FR8_SOUTH_WALL0, ox3 + d.X_OW2_OUT, d.Y_IW2_END, "A-WALL-OUTR")
    _add_rect(msp, ox3, d.Y_FR9_DIV_Y1, ox3 + d.X_FR9_POCKET_X1, d.Y_FR8_SOUTH_WALL0, "A-WALL-OUTR")
    _add_rect(msp, ox3, d.Y_FR9S_FRONT_Y0, ox3 + d.X_IW10_END, d.Y_FR9_DIV_Y1, "A-WALL-OUTR")
    _add_rect(msp, ox3 + d.FT1_CUT_X0, d.FT1_CUT_Y0, ox3 + d.FT1_CUT_X1, d.FT1_CUT_Y1, "A-GLAZ")
    msp.add_text("R9->1F STAIR SUNROOF (SARIYA + GLASS)", height=4.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox3 + d.FT1_CUT_X0, d.FT1_CUT_Y0 - 8.0))
    # OHT-1 SW & SWH-1 E
    _add_rect(msp, ox3 + d.OHT_X0, d.OHT_Y0, ox3 + d.OHT_X1, d.OHT_Y1, "A-ROOF-UTIL")
    msp.add_text("OHT-1 2500L (SW [F-R6])", height=5.5, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox3 + d.OHT_X0 + 2.0, d.OHT_Y0 + 28.0))
    _add_rect(msp, ox3 + d.SWH_X0, d.SWH_Y0, ox3 + d.SWH_X1, d.SWH_Y1, "A-ROOF-UTIL")
    msp.add_text("SWH-1 300L (32D S, EAST [F-R7])", height=5.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox3 + d.SWH_X0 + 4.0, d.SWH_Y0 + 28.0))
    # Compact 13-panel West Chhat Solar PV cluster (7'-6" x 3'-9" each, 8 deg S low-profile)
    pw, pd_p = d.PV_MOD_W_IN, 88.82
    for r_y in (287.0, 287.0 + pd_p + 1.0):
        for c in range(5):
            px0 = ox3 + 142.0 + c * (pw + 1.0)
            _add_rect(msp, px0, r_y, px0 + pw, r_y + pd_p, "A-SOLAR-PV")
    for c in range(3):
        px0 = ox3 + 233.3 + c * (pw + 1.0)
        _add_rect(msp, px0, 287.0 + 2.0 * (pd_p + 1.0), px0 + pw, 287.0 + 2.0 * (pd_p + 1.0) + pd_p, "A-SOLAR-PV")
    msp.add_text("13x (7'-6\"x3'-9\") COMPACT 3-ROW PV CLUSTER (~352 SF, 7.15/7.61 kWp @ 8D S <=3'-8\" H)", height=6.0, dxfattribs={"layer": "A-ANNO-TEXT"}).set_placement((ox3, -80.0))

    doc.saveas(out)
    return out


SVG_PAGE_SLUGS: dict[int, str] = {
    1: "ground_floor_plan",
    2: "first_floor_plan",
    3: "roof_solar_plan",
    4: "kitchen_garden_plan",
    5: "mep_plumbing_greywater_rwh",
    6: "mep_electrical_lan_earthing",
    7: "structural_columns_beams",
    11: "front_elevation_vector",
}


def export_pdf_pages_svg(
    pdf_path: str | Path,
    output_dir: str | Path,
    pages: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 11),
) -> list[Path]:
    """Export specified 1-based pages of the PDF dossier as page-numbered editable SVG files."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf_path))
    exported: list[Path] = []
    for pno in pages:
        page = doc[pno - 1]
        svg_text = page.get_svg_image(text_as_path=False)
        slug = SVG_PAGE_SLUGS.get(pno)
        fname = f"page{pno:02d}_{slug}.svg" if slug else f"page{pno:02d}.svg"
        target = out_dir / fname
        target.write_text(svg_text, encoding="utf-8")
        exported.append(target)
    doc.close()
    return exported
