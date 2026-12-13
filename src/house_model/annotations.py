"""Toggleable 3D architectural labels and dimension bars for contractor handoff."""

from __future__ import annotations

import math
import bmesh
import bpy

from house_model import dimensions as d
from house_model.dimensions import in_to_m


def _get_col(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col


def _link(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def _assign(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def _add_3d_text(
    name: str,
    text: str,
    loc_in: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    size_in: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
    align_x: str = "CENTER",
) -> bpy.types.Object:
    curve = bpy.data.curves.new(name=name, type="FONT")
    curve.body = text
    curve.size = in_to_m(size_in)
    curve.extrude = in_to_m(0.35)
    curve.align_x = align_x
    curve.align_y = "CENTER"
    obj = bpy.data.objects.new(name, curve)
    obj.location = (in_to_m(loc_in[0]), in_to_m(loc_in[1]), in_to_m(loc_in[2]))
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.visible_shadow = False
    _link(obj, col)
    _assign(obj, mat)
    return obj


def _add_bar(
    name: str,
    p0_in: tuple[float, float, float],
    p1_in: tuple[float, float, float],
    thick_in: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> bpy.types.Object:
    dx, dy, dz = p1_in[0] - p0_in[0], p1_in[1] - p0_in[1], p1_in[2] - p0_in[2]
    sx = max(abs(dx), thick_in)
    sy = max(abs(dy), thick_in)
    sz = max(abs(dz), thick_in)
    cx, cy, cz = 0.5 * (p0_in[0] + p1_in[0]), 0.5 * (p0_in[1] + p1_in[1]), 0.5 * (p0_in[2] + p1_in[2])
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(in_to_m(sx), in_to_m(sy), in_to_m(sz)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(in_to_m(cx), in_to_m(cy), in_to_m(cz)), verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.visible_shadow = False
    _link(obj, col)
    _assign(obj, mat)
    return obj


def _add_dim_line_x(
    name: str,
    x0_in: float,
    x1_in: float,
    y_in: float,
    z_in: float,
    label: str,
    mat_line: bpy.types.Material,
    mat_text: bpy.types.Material,
    col: bpy.types.Collection,
    facing_front: bool = True,
) -> None:
    _add_bar(f"{name}_Line", (x0_in, y_in, z_in), (x1_in, y_in, z_in), 1.0, mat_line, col)
    _add_bar(f"{name}_TickL", (x0_in, y_in, z_in - 5.0), (x0_in, y_in, z_in + 5.0), 1.0, mat_line, col)
    _add_bar(f"{name}_TickR", (x1_in, y_in, z_in - 5.0), (x1_in, y_in, z_in + 5.0), 1.0, mat_line, col)
    rot = (90.0, 0.0, 0.0) if facing_front else (0.0, 0.0, 0.0)
    _add_3d_text(f"{name}_Txt", label, (0.5 * (x0_in + x1_in), y_in - 1.0, z_in + 7.5), rot, 10.0, mat_text, col)


def _add_dim_line_z(
    name: str,
    x_in: float,
    y_in: float,
    z0_in: float,
    z1_in: float,
    label: str,
    mat_line: bpy.types.Material,
    mat_text: bpy.types.Material,
    col: bpy.types.Collection,
) -> None:
    _add_bar(f"{name}_Line", (x_in, y_in, z0_in), (x_in, y_in, z1_in), 1.0, mat_line, col)
    _add_bar(f"{name}_TickB", (x_in - 4.0, y_in, z0_in), (x_in + 4.0, y_in, z0_in), 1.0, mat_line, col)
    _add_bar(f"{name}_TickT", (x_in - 4.0, y_in, z1_in), (x_in + 4.0, y_in, z1_in), 1.0, mat_line, col)
    _add_3d_text(f"{name}_Txt", label, (x_in - 14.0, y_in - 1.0, 0.5 * (z0_in + z1_in)), (90.0, 0.0, 0.0), 8.5, mat_text, col, align_x="RIGHT")


def build_annotations(mats: dict[str, bpy.types.Material]) -> int:
    """Create toggleable 3D contractor labels & key dimensions in 10_Labels_And_Dimensions subcollections."""
    col_root = _get_col("10_Labels_And_Dimensions")
    col_front = _get_col("Anno_Front_South", col_root)
    col_rear = _get_col("Anno_Rear_North", col_root)
    col_plan = _get_col("Anno_Plan_Top", col_root)
    col_drive = _get_col("Anno_Driveway_Terrace", col_root)
    navy = mats["anno_navy"]
    red = mats["anno_red"]
    white = mats["anno_white"]

    # 1. Key Overall Width & Height Dimension Bars (Front Elevation & Site)
    _add_dim_line_x("Dim_Plot_60ft", 0.0, d.PLOT_W_IN, -36.0, 8.0, "60'-0\" OVERALL PLOT (33'-3\" HOUSE + 26'-9\" GARDEN)", red, red, col_front)
    _add_dim_line_x("Dim_House_33ft3", 0.0, d.X_OW2_OUT, -18.0, 186.0, "33'-3\" HOUSE", navy, navy, col_front)
    _add_dim_line_x("Dim_Garden_26ft9", d.X_OW2_OUT, d.PLOT_W_IN, -18.0, 145.0, "26'-9\" KITCHEN GARDEN", navy, navy, col_front)
    _add_dim_line_x("Dim_G1_13ft", d.X_G1_START, d.X_G1_END, -6.0, 104.0, "G1: 13'-0\"x7'-0\" PILLAR-FREE", navy, navy, col_front)
    _add_dim_line_x("Dim_G2_13ft", d.X_G2_START, d.X_G2_END, -6.0, 88.0, "G2: 13'-0\"x6'-0\" GARDEN GATE", navy, navy, col_front)
    _add_dim_line_x("Dim_OW3_12ft2", d.X_G1_END, d.X_OW3_WALL_END, -6.0, 72.0, "OW3: 12'-2\"x5'-0\" (Y=0)", navy, navy, col_front)

    # Vertical level markers on Left edge (inside frame margin)
    _add_dim_line_z("DimZ_GF_13ft6", -10.0, 0.0, 0.0, d.Z_FF_FFL_IN, "+13'-6\" 1F (12'-6\" F2F)", navy, navy, col_front)
    _add_dim_line_z("DimZ_Roof_26ft", -32.0, 0.0, 0.0, d.Z_ROOF_TOP_IN, "+26'-0\" ROOF", red, red, col_front)

    # 2. Front Elevation / Rooftop / Garden Callout Tags (cleanly staggered so zero overlap)
    front_tags = [
        ("Tag_OHT1", "OHT-1 (2,500 L SW [F-R6] WC)", (350.0, 628.0, 418.0), (90.0, 0.0, 0.0), 7.0, red),
        ("Tag_SWH1", "SWH-1 (300 LPD, 32 deg S ON EAST [F-R7])", (66.0, 382.0, 392.0), (90.0, 0.0, 0.0), 6.2, navy),
        ("Tag_SolarCompact", "4'-10\" SCREEN HIDES 7.15/7.61 kWp WEST SOLAR (8 deg S)", (292.0, 276.0, 382.0), (90.0, 0.0, 0.0), 5.6, navy),
        ("Tag_FD7", "[F-R8] SUITE (12'x14') + F-D7 6'-0\" SLIDER", (312.0, 272.0, 282.0), (90.0, 0.0, 0.0), 5.6, navy),
        ("Tag_FR9S", "[F-R9S] STORE + [F-R9] + LPG-1F", (68.0, 102.0, 286.0), (90.0, 0.0, 0.0), 5.6, navy),
        ("Tag_FP3", "F-P3: 3'-6\" TEAK/WPC & MS RAILING", (200.0, -4.0, 226.0), (90.0, 0.0, 0.0), 6.8, navy),
        ("Tag_R13", "R13 WASH + D14 IN R11", (357.0, -4.0, 96.0), (90.0, 0.0, 0.0), 5.8, navy),
        ("Tag_R9", "R9 DRIVE (+1'-0\" FLAT)", (70.0, 40.0, 142.0), (90.0, 0.0, 0.0), 6.5, navy),
        ("Tag_R12", "R12 PORCH (0 STEPS TO GF/D8)", (222.0, 40.0, 142.0), (90.0, 0.0, 0.0), 6.2, navy),
        ("Tag_NorthFront", "FRONT FACES NORTH (BHIWANI 28.8N)", (225.0, -130.0, 10.0), (90.0, 0.0, 0.0), 6.8, red),
        ("Tag_StreetWN1", "WN-1: MUNICIPAL 1\" WATER NOZZLE", (268.0, -76.0, 14.0), (90.0, 0.0, 0.0), 4.6, white),
        ("Tag_StreetMH1", "MH-1: 6\" SEWER MANHOLE", (54.0, -76.0, 14.0), (90.0, 0.0, 0.0), 4.6, white),
        ("Tag_RWHExhaust", "RWH 4\" EXHAUST -> STREET DRAIN", (414.0, -14.0, 22.0), (90.0, 0.0, 0.0), 4.8, navy),
        ("Tag_StreetEnd", "15' DEAD-END CLOSES AT X=60'", (555.0, -68.0, 28.0), (90.0, 0.0, 0.0), 6.8, red),
    ]
    for name, txt, loc, rot, sz, mat in front_tags:
        _add_3d_text(name, txt, loc, rot, sz, mat, col_front)

    # 3. Top-Down / Plan Callouts inside Rooms, Side Doors, and Garden (for Isometric / Overhead / Cutaway views)
    plan_tags = [
        ("Plan_R1", "R1 WASH L", (48.0, 664.0, 120.0)),
        ("Plan_R2", "R2 BACK LOBBY", (199.0, 664.0, 120.0)),
        ("Plan_R3", "R3 WASH R", (351.0, 664.0, 120.0)),
        ("Plan_R4", "R4 BED L (12'x12')", (86.0, 545.0, 120.0)),
        ("Plan_R5", "R5 OPEN TO R8 -> D5 (4'-0\")", (199.0, 545.0, 120.0)),
        ("Plan_R6", "R6 BED R (12'x12') + 100\" TV ALMIRAH", (313.0, 545.0, 120.0)),
        ("Plan_R7", "R7 KITCHEN (9'-6\"x9'-9\")", (71.0, 392.0, 120.0)),
        ("Plan_R8", "R8 MIDDLE HALL (20'-8\"x14')", (260.0, 376.0, 120.0)),
        ("Plan_R10", "R10 STUDY (7'-11\"x14')", (184.0, 199.0, 120.0)),
        ("Plan_R11", "R11 DRAWING (12'x14') + D14", (313.0, 199.0, 120.0)),
        ("Plan_D8", "D8 (3'-0\") FLAT TO GARDEN (0 STEPS)", (442.0, 376.0, 28.0)),
        ("Plan_Pergola", "PERGOLA 10'x10'x8'-6\"", (628.0, 375.0, 130.0)),
        ("Plan_Trees", "FRUIT TREES >= 10' FROM OW2", (615.0, 220.0, 160.0)),
        ("Plan_VegBeds", "4 RAISED VEG BEDS (8'x4')", (520.0, 480.0, 42.0)),
        ("Plan_RWP", "RWP-1..3 -> FILTER -> RWH PIT -> EXHAUST PIPE", (435.0, 250.0, 36.0)),
    ]
    for name, txt, loc in plan_tags:
        _add_3d_text(name, txt, loc, (0.0, 0.0, 0.0), 8.0, navy, col_plan)

    # 4. Rear / South-West Elevation Callout Tags (facing +Y South for View 3)
    rear_tags = [
        ("Rear_OW1_Blind", "OW1 SOUTH REAR BOUNDARY (BLIND - NO WINDOWS)", (200.0, 724.0, 95.0), (90.0, 0.0, 180.0), 7.2, red),
        ("Rear_FW2", "F-W2 + OTS-R2 SKYLIGHT & MS-STAIR", (142.0, 476.0, 246.0), (90.0, 0.0, 180.0), 6.0, navy),
        ("Rear_OHT1", "OHT-1 (2,500 L SW [F-R6] WC) + LA", (350.0, 712.0, 424.0), (90.0, 0.0, 180.0), 6.8, red),
        ("Rear_SWH1", "SWH-1 (300 LPD, 32 deg S ON EAST [F-R7])", (66.0, 464.0, 384.0), (90.0, 0.0, 180.0), 6.3, navy),
        ("Rear_SolarCompact", "7.15/7.61 kWp WEST CLUSTER (13x @ 8 deg S, <=3'-8\" H)", (255.0, 560.0, 366.0), (90.0, 0.0, 180.0), 6.0, red),
        ("Rear_FR6_Core", "OPEN 3-TURN MS-STAIR (TOP // F-IW1) + INV-BAT-1F", (268.0, 712.0, 248.0), (90.0, 0.0, 180.0), 5.6, red),
        ("Roof_FR9_Sunroof", "R9->1F STAIR SUNROOF (SARIYA + GLASS)", (56.0, 290.0, 332.0), (90.0, 0.0, 0.0), 5.0, navy),
        ("Rear_Compost", "COMPOST 3'x3' & VEG BEDS 1-2", (510.0, 635.0, 48.0), (90.0, 0.0, 180.0), 6.8, navy),
    ]
    for name, txt, loc, rot, sz, mat in rear_tags:
        _add_3d_text(name, txt, loc, rot, sz, mat, col_rear)

    # 5. Driveway (View 4) & 1F Terrace (View 5) Callouts (isolated so Views 1-3 stay clean)
    drive_terrace_tags = [
        ("Drv_Chimney", "R7 6\" CHIMNEY COWL", (88.0, 319.0, 128.0), (90.0, 0.0, 0.0), 3.4, red),
        ("Drv_W4", "R7 W4 (4'-0\")", (68.0, 323.0, 113.0), (90.0, 0.0, 0.0), 3.8, navy),
        ("Drv_LPG", "LPG-R7 BAY", (36.0, 323.0, 56.0), (90.0, 0.0, 0.0), 3.6, navy),
        ("Drv_MDB", "MDB + NET METER + EV", (124.0, 224.0, 122.0), (90.0, 0.0, -90.0), 3.6, red),
        ("Drv_D9", "D9 DOOR TO R8", (124.0, 310.0, 96.0), (90.0, 0.0, -90.0), 3.4, navy),
        ("Drv_W5", "W5 (4'-0\")", (124.0, 165.0, 104.0), (90.0, 0.0, -90.0), 4.0, navy),
        ("Drv_Stair", "3-TURN STAIR (17'-8\" CAR)", (52.0, 222.0, 34.0), (90.0, 0.0, 0.0), 4.0, red),
        ("Ter_FR9S", "[F-R9S] STORE + F-V3", (112.0, 104.0, 272.0), (90.0, 0.0, 15.0), 4.4, red),
        ("Ter_LPG_Cab", "LPG-1F CABINET -> [F-R7]", (66.0, 104.5, 202.0), (90.0, 0.0, 15.0), 3.6, navy),
        ("Ter_FW1B", "[F-R9] STAIRS + F-W1B", (134.0, 210.0, 248.0), (90.0, 0.0, 75.0), 4.2, navy),
        ("Ter_FD11", "F-D11 (3' TO F-T1/FUT-R10)", (168.0, 220.0, 276.0), (90.0, 0.0, 0.0), 3.6, red),
        ("Ter_InvBat", "[F-L1] 7'-11\"x14' GALLERY -> F-D8 -> FUT-R5", (196.0, 254.0, 246.0), (90.0, 0.0, 0.0), 3.8, navy),
        ("Ter_FD7", "[F-R8] 12'x14' + F-D7 6'-0\" SLIDER", (310.0, 276.0, 260.0), (90.0, 0.0, 0.0), 4.6, navy),
        ("Plan_RoomExh", "GARDEN-SIDE ROOM EXHAUSTS (R3/R6/R7/R8/R11/R13/F-R6/F-R8)", (405.0, 460.0, 138.0), (90.0, 0.0, -90.0), 5.2, red),
    ]
    for name, txt, loc, rot, sz, mat in drive_terrace_tags:
        _add_3d_text(name, txt, loc, rot, sz, mat, col_drive)

    return len(col_front.objects) + len(col_rear.objects) + len(col_plan.objects) + len(col_drive.objects)
