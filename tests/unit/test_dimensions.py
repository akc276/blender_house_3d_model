"""Unit tests verifying 0.0% dimensional discrepancy and all 5 critical overrides."""

from house_model import dimensions as d


def test_overall_plot_and_house_widths() -> None:
    assert d.HOUSE_W_IN + d.GARDEN_W_IN == d.PLOT_W_IN == 720.0
    assert d.HOUSE_W_IN == 399.0  # 33'-3"


def test_ground_floor_horizontal_rows_zero_discrepancy() -> None:
    # Row 1: R1 + R2 + R3 + 2*OW + 2*IW
    row1 = (d.X_R1_END - d.X_OW4_IN) + (d.X_R2_END - d.X_R2_START) + (d.X_R3_END - d.X_R3_START)
    assert row1 == 67.5 + 218.0 + 67.5 == 353.0
    assert row1 + 2 * d.OUTER_WALL_IN + 2 * d.INNER_WALL_IN == d.HOUSE_W_IN

    # Row 2: R4 + R5 + R6 + 2*OW + 2*IW
    row2 = (d.X_R4_END - d.X_OW4_IN) + (d.X_R5_END - d.X_R5_START) + (d.X_R6_END - d.X_R6_START)
    assert row2 == 144.0 + 65.0 + 144.0 == 353.0
    assert row2 + 2 * d.OUTER_WALL_IN + 2 * d.INNER_WALL_IN == d.HOUSE_W_IN

    # Row 3: R7 + R8 + 2*OW + 1*IW
    row3 = (d.X_R7_END - d.X_OW4_IN) + (d.X_R11_END - d.X_IW10_END)
    assert row3 == 114.0 + 248.0 == 362.0
    assert row3 + 2 * d.OUTER_WALL_IN + d.INNER_WALL_IN == d.HOUSE_W_IN

    # Row 4: R9 + R10 + R11 + 2*OW + 2*IW
    row4 = (d.X_R7_END - d.X_OW4_IN) + (d.X_R10_END - d.X_IW10_END) + (d.X_R11_END - d.X_R11_START)
    assert row4 == 114.0 + 95.0 + 144.0 == 353.0
    assert row4 + 2 * d.OUTER_WALL_IN + 2 * d.INNER_WALL_IN == d.HOUSE_W_IN

    # Row 5: R9 + R12 + R13 + 2*OW + 1*IW
    row5 = (d.X_R7_END - d.X_OW4_IN) + (d.X_R12_END - d.X_R12_START) + (d.X_R13_END - d.X_R13_START)
    assert row5 == 114.0 + 188.0 + 60.0 == 362.0
    assert row5 + 2 * d.OUTER_WALL_IN + d.INNER_WALL_IN == d.HOUSE_W_IN


def test_ground_floor_vertical_depth_zero_discrepancy() -> None:
    assert d.Y_OW1_OUT == d.PLOT_D_IN == 720.0
    assert (d.Y_FRONT_ROW_END - d.Y_OW3_IN) == 92.0        # 7'-8"
    assert (d.Y_MID_FRONT_END - d.Y_IW5_END) == 168.0      # 14'-0"
    assert (d.Y_R8_END - d.Y_IW4_END) == 168.0             # 14'-0"
    assert (d.Y_BED_END - d.Y_IW2_END) == 144.0            # 12'-0"
    assert (d.Y_BACK_END - d.Y_IW1_END) == 84.0            # 7'-0"
    assert (d.Y_R9_END - d.Y_OW3_IN) == 311.0              # 25'-11" R9 Driveway
    assert (d.Y_R7_END - d.Y_R7_SOUTH_WALL_END) == 117.0   # 9'-9" R7 Kitchen


def test_critical_overrides() -> None:
    # Override 1: Single 13'-0" pillar-free G1 gate on far left of OW3
    assert (d.X_G1_END - d.X_G1_START) == 156.0
    assert d.X_G1_START == d.X_OW4_IN
    assert len(d.COLUMNS_SPEC) == 23
    # No column at G-B on G-1
    assert not any(gx == "G-B" and gy == "G-1" for _, gx, gy in d.COLUMNS_SPEC)

    # Override 2: R9, R12, Indoor GF, and D8 Garden exit are flat & step-free for elders (+1'-0")
    assert d.Z_DRIVE_PORCH_IN == 12.0
    assert d.Z_GF_FFL_IN == 12.0
    assert abs(d.Z_GF_FFL_IN - d.Z_GARDEN_FFL_IN) <= 0.5
    # Both GF and FF have 12'-1" (145") slab soffit -> 25" POP + RCC beam + centralized HVAC trunk-duct plenum -> 10'-0" finished ceiling
    assert (d.Z_FF_SLAB_BOT_IN - d.Z_GF_FFL_IN) == 145.0
    assert (d.Z_ROOF_BOT_IN - d.Z_FF_FFL_IN) == 145.0
    assert d.POP_CLEAR_H_IN == 120.0

    # Override 3: Center 12'-2" (146") OW3 compound wall flush on Y=0, R10/R11 set back 7'-8"
    assert (d.X_OW3_WALL_END - d.X_G1_END) == 146.0
    assert (d.Y_FRONT_ROW_END - d.Y_OW3_IN) == 92.0

    # Override 4: R13 (5'-0" x 7'-8") flush on OW3 (Y=0) and OW2 (X=33'-3"); 13'-0" G2 garden gate on front garden wall
    assert (d.X_R13_END - d.X_R13_START) == 60.0
    assert d.X_R13_END == d.X_OW2_IN
    assert (d.X_G2_END - d.X_G2_START) == d.G2_GATE_W_IN == 156.0

    # Override 5: G+1 roof slab at +26'-0" (12'-6" F2F), SW OHT-1 over [F-R6] WC Core (G0 R3), East SWH-1 over [F-R7],
    # compact 13-panel 8-deg West Solar PV cluster (< 58.5" North parapet), [F-R8] = 12'x14' on Grid G-C -> [FUT-R5] clear path,
    # OTS-R2 over R2, OPEN 2-turn MS-STAIR & under-stair INV-BAT beside [F-R6] WC
    assert d.Z_ROOF_TOP_IN == 312.0
    assert (d.X_FR8_END - d.X_FR8_START) == 144.0  # 12'-0" [F-R8] E-W width
    assert (d.Y_FR8_END - d.Y_FR8_START) == 168.0  # 14'-0" [F-R8] N-S depth (HB3..HB2)
    assert d.X_FR8_GALLERY_WALL0 == 232.0 and d.X_FR8_START == 241.0  # Stacks directly on Grid G-C!
    assert d.X_FR9_POCKET_X1 == d.X_FR8_START
    assert d.OHT_X0 >= d.X_FR6_WC_START and d.OHT_X1 <= d.X_FR6_END
    assert d.OHT_Y0 >= d.Y_FR6_END and d.OHT_Y1 <= d.Y_FR6_WC_END
    assert d.SWH_X1 < d.HOUSE_W_IN / 2.0
    assert d.SOLAR_TILT_DEG == 8.0
    assert d.SOLAR_RAIL_BASE_IN == 6.0
    assert d.SWH_TILT_DEG == 32.0
    assert d.PV_MOD_W_IN == 44.65 and d.PV_MOD_L_IN == 89.69
    assert d.OTS_X0 == 96.0 and d.OTS_X1 == 168.0
    assert d.OTS_Y0 == 622.0 and d.OTS_Y1 == 666.0
    assert d.MS_STAIR_X0 == 173.0 and d.MS_STAIR_X1 == 308.5 and d.MS_STAIR_LAND_X0 == 272.0
    assert d.MS_STAIR_Y_START == 622.0 and d.MS_STAIR_Y_F1 == 672.0 and d.MS_STAIR_Y_END == 706.0
    assert d.FD11_DOOR_X0 == 140.0 and d.FD11_DOOR_X1 == 176.0
    assert d.INV_CAB_X0 == 252.0 and d.INV_CAB_X1 == 306.0
    assert d.INV_CAB_Y0 == 680.0 and d.INV_CAB_Y1 == 706.0
    assert d.INV_CAB_Z1 <= d.Z_FF_FFL_IN + 66.0
    assert d.INV_BATTERY_SPARE >= 3
