"""Detailed MEP (Electrical, Lighting, Fans, AC, LAN, CCTV, Plumbing) & Furniture builder."""

from __future__ import annotations

import math
import bmesh
import bpy
from mathutils import Euler

from house_model import dimensions as d
from house_model.dimensions import in_to_m


def _get_col(name: str) -> bpy.types.Collection:
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def _link(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def _mat_assign(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def _box(
    name: str,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(
        bm,
        vec=(in_to_m(abs(x1 - x0)), in_to_m(abs(y1 - y0)), in_to_m(abs(z1 - z0))),
        verts=bm.verts,
    )
    bmesh.ops.translate(
        bm,
        vec=(in_to_m(0.5 * (x0 + x1)), in_to_m(0.5 * (y0 + y1)), in_to_m(0.5 * (z0 + z1))),
        verts=bm.verts,
    )
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    _link(obj, col)
    _mat_assign(obj, mat)
    return obj


def _cyl(
    name: str,
    cx: float,
    cy: float,
    cz: float,
    r: float,
    length: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
    rot: tuple[float, float, float] = (0.0, 0.0, 0.0),
    segs: int = 16,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=in_to_m(r),
        radius2=in_to_m(r),
        depth=in_to_m(length),
    )
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (in_to_m(cx), in_to_m(cy), in_to_m(cz))
    obj.rotation_euler = rot
    _link(obj, col)
    _mat_assign(obj, mat)
    return obj


def _pipe_segment(
    name: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    radius_in: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> None:
    """Create an orthogonal cylindrical pipe/conduit segment from p0 to p1 (inches)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 0.1:
        return
    cx, cy, cz = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]), 0.5 * (p0[2] + p1[2])
    if abs(dx) >= abs(dy) and abs(dx) >= abs(dz):
        rot = (0.0, math.pi * 0.5, 0.0)
    elif abs(dy) >= abs(dx) and abs(dy) >= abs(dz):
        rot = (math.pi * 0.5, 0.0, 0.0)
    else:
        rot = (0.0, 0.0, 0.0)
    _cyl(name, cx, cy, cz, radius_in, length, mat, col, rot=rot, segs=10)


def _add_pipe_run(
    prefix: str,
    pts: list[tuple[float, float, float]],
    radius_in: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> None:
    for i in range(len(pts) - 1):
        _pipe_segment(f"{prefix}_{i}", pts[i], pts[i + 1], radius_in, mat, col)


def _add_ceiling_fan(name: str, cx: float, cy: float, z_ceil: float, mats: dict, col: bpy.types.Collection) -> None:
    _cyl(f"{name}_Rod", cx, cy, z_ceil - 7.0, 0.6, 14.0, mats["ms_charcoal"], col, segs=10)
    _cyl(f"{name}_Motor", cx, cy, z_ceil - 14.5, 4.2, 3.5, mats["ms_charcoal"], col, segs=16)
    for b in range(3):
        ang = b * (2.0 * math.pi / 3.0)
        bx = cx + math.cos(ang) * 14.0
        by = cy + math.sin(ang) * 14.0
        mesh = bpy.data.meshes.new(f"{name}_Blade{b}")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(in_to_m(20.0), in_to_m(4.5), in_to_m(0.4)), verts=bm.verts)
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Euler((0.0, 0.0, ang)).to_matrix())
        bmesh.ops.translate(bm, vec=(in_to_m(bx), in_to_m(by), in_to_m(z_ceil - 14.5)), verts=bm.verts)
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"{name}_Blade{b}", mesh)
        _link(obj, col)
        _mat_assign(obj, mats["teak_wood"])


def _add_led_bulb_panel(name: str, cx: float, cy: float, z_ceil: float, mats: dict, col: bpy.types.Collection) -> None:
    _cyl(f"{name}_Rim", cx, cy, z_ceil - 0.5, 5.0, 1.0, mats["ms_charcoal"], col, segs=18)
    _cyl(f"{name}_Glow", cx, cy, z_ceil - 0.8, 4.3, 0.6, mats["sconce_glow"], col, segs=18)


def _add_switchboard(name: str, x: float, y: float, z: float, normal_axis: str, mats: dict, col: bpy.types.Collection, w: float = 8.0, h: float = 5.0) -> None:
    if normal_axis == "X":
        _box(f"{name}_Plate", x - 0.6, x + 0.6, y - w * 0.5, y + w * 0.5, z - h * 0.5, z + h * 0.5, mats["switch_white"], col)
        _box(f"{name}_Frame", x - 0.8, x + 0.8, y - w * 0.5 - 0.4, y + w * 0.5 + 0.4, z - h * 0.5 - 0.4, z + h * 0.5 + 0.4, mats["ms_charcoal"], col)
    else:
        _box(f"{name}_Plate", x - w * 0.5, x + w * 0.5, y - 0.6, y + 0.6, z - h * 0.5, z + h * 0.5, mats["switch_white"], col)
        _box(f"{name}_Frame", x - w * 0.5 - 0.4, x + w * 0.5 + 0.4, y - 0.8, y + 0.8, z - h * 0.5 - 0.4, z + h * 0.5 + 0.4, mats["ms_charcoal"], col)


def _add_split_ac(name: str, x: float, y: float, z: float, facing: str, mats: dict, col: bpy.types.Collection) -> None:
    if facing in ("S", "N"):
        dy = -9.0 if facing == "S" else 9.0
        y0, y1 = min(y, y + dy), max(y, y + dy)
        _box(f"{name}_Body", x - 18.0, x + 18.0, y0, y1, z, z + 11.5, mats["appliance_white"], col)
        _box(f"{name}_Vent", x - 16.0, x + 16.0, y0 - 0.2 if facing == "S" else y1, y0 + 0.5 if facing == "S" else y1 + 0.2, z + 1.0, z + 3.0, mats["ms_charcoal"], col)
    else:
        dx = 9.0 if facing == "E" else -9.0
        x0, x1 = min(x, x + dx), max(x, x + dx)
        _box(f"{name}_Body", x0, x1, y - 18.0, y + 18.0, z, z + 11.5, mats["appliance_white"], col)


def _add_cctv(name: str, x: float, y: float, z: float, dir_deg_z: float, mats: dict, col: bpy.types.Collection) -> None:
    _box(f"{name}_Mount", x - 2.0, x + 2.0, y - 2.0, y + 2.0, z - 2.0, z + 2.0, mats["ms_charcoal"], col)
    rad = math.radians(dir_deg_z)
    _cyl(
        f"{name}_Cam",
        x + math.cos(rad) * 4.5,
        y + math.sin(rad) * 4.5,
        z - 1.5,
        2.2,
        7.5,
        mats["cctv_purple"],
        col,
        rot=(math.radians(115.0), 0.0, rad - math.pi * 0.5),
        segs=14,
    )


def _build_electrical_lan_cctv(mats: dict, col: bpy.types.Collection) -> None:
    """Build exact outlets, switchboards, fans, bulbs, ACs, MDB/Inverter, NVR rack, LAN & 6 PoE CCTVs (Page 6)."""
    zg = d.Z_GF_FFL_IN          # +30"
    zg_ceil = d.Z_FF_SLAB_BOT_IN  # 157"
    zf = d.Z_FF_FFL_IN          # +162"
    zf_ceil = d.Z_ROOF_BOT_IN   # 283"
    zp = d.Z_DRIVE_PORCH_IN     # +12"

    # --- 1. SWITCHBOARDS, SOCKETS & AC UNITS (EXACT PAGE 6 X, Y, Z) ---
    # R9 Driveway: MDB + Net Meter + EV Point on IW10 (Solar Inverter + Battery Bank relocated outside under MS-STAIR)
    _box("R9_MDB_Box", 125.0, 128.0, 200.0, 216.0, zp + 60.0, zp + 78.0, mats["ms_charcoal"], col)  # MDB 5'-6"
    _box("R9_NetMeter", 125.5, 128.0, 222.0, 232.0, zp + 56.0, zp + 68.0, mats["switch_white"], col)
    _add_switchboard("R9_EV_16A_Point", 128.0, 228.0, zp + 36.0, "X", mats, col, w=7.0, h=7.0)  # EV 3'-0"

    # Outdoor Ventilated 8 kW Hybrid Solar Inverter + Battery Cabinet tucked BELOW Rear 3-Turn MS-STAIR (SE Landing 2 + Flight 3)!
    # Doors face WEST (-X, into open under-stair bay); back wall hugs solid [F-R6] F-IW13 (X=308.5") + OW1 (Y=706")!
    cx0, cx1 = d.INV_CAB_X0, d.INV_CAB_X1  # 280.5..308.5" (28" D)
    cy0, cy1 = d.INV_CAB_Y0, d.INV_CAB_Y1  # 650..706" (56" W along F-IW13)
    cz0, cz1 = zf, d.INV_CAB_Z1            # 162..224" (62" H -> 10.8"..40.8" clear beneath 234.8..264.8" Landing 2 & Flight 3!)
    _box("InvCab_Plinth", cx0, cx1, cy0, cy1, cz0, cz0 + 4.0, mats["rcc_concrete"], col)
    _box("InvCab_Wall_North", cx0, cx1, cy0, cy0 + 4.5, cz0 + 4.0, cz1 - 3.0, mats["stucco_ivory"], col)
    _box("InvCab_Wall_South", cx0, cx1, cy1 - 4.5, cy1, cz0 + 4.0, cz1 - 3.0, mats["stucco_ivory"], col)
    _box("InvCab_Back_Seal", cx1 - 1.5, cx1, cy0 + 4.5, cy1 - 4.5, cz0 + 4.0, cz1 - 3.0, mats["stucco_ivory"], col)
    _box("InvCab_Roof_RCC", cx0 - 2.5, cx1 + 0.5, cy0 - 1.0, cy1 + 1.0, cz1 - 3.0, cz1, mats["accent_slate"], col)
    # 2. Internal GI heavy-duty battery shelves
    _box("InvCab_Shelf_Mid", cx0 + 2.0, cx1 - 1.5, cy0 + 4.5, cy1 - 4.5, cz0 + 22.0, cz0 + 23.5, mats["gi_steel"], col)
    _box("InvCab_Shelf_Inv", cx0 + 2.0, cx1 - 1.5, cy0 + 4.5, cy1 - 4.5, cz0 + 41.0, cz0 + 42.5, mats["gi_steel"], col)
    # 3. 8 Active Batteries + 4 Open Spare Expansion Bays (6 cols x 7.5" pitch along Y=655..700")
    in_y0 = cy0 + 5.5
    for b_idx in range(d.INV_BATTERY_TOTAL_BAYS):
        tier = b_idx // 6
        col_i = b_idx % 6
        by0 = in_y0 + col_i * 7.5
        by1 = by0 + 6.5
        bz0 = (cz0 + 4.2) if tier == 0 else (cz0 + 23.7)
        if b_idx < d.INV_BATTERY_ACTIVE:
            _box(f"Solar_Battery_{b_idx+1}", cx0 + 3.0, cx1 - 2.5, by0, by1, bz0, bz0 + 15.5, mats["ms_charcoal"], col)
            _box(f"Solar_Bat_Cap_{b_idx+1}", cx0 + 3.5, cx1 - 3.0, by0 + 0.3, by1 - 0.3, bz0 + 15.5, bz0 + 16.3, mats["fabric_accent"], col)
        else:
            _box(f"Solar_Spare_Tray_{b_idx+1}", cx0 + 3.5, cx1 - 2.5, by0, by1, bz0, bz0 + 1.0, mats["pipe_rwh_green"], col)
    # 4. 8 kW Hybrid Solar Inverter + DCDB/SPD inside top ventilated bay
    _box("FIW4_8kW_Inverter", cx1 - 10.0, cx1 - 2.0, cy0 + 6.5, cy0 + 26.5, cz0 + 43.5, cz0 + 57.5, mats["appliance_white"], col)
    _box("FIW4_Inverter_Screen", cx1 - 10.3, cx1 - 9.8, cy0 + 12.0, cy0 + 21.0, cz0 + 48.5, cz0 + 53.5, mats["screen_black"], col)
    _box("FIW4_DCDB_SPD", cx1 - 7.5, cx1 - 2.0, cy0 + 31.0, cy1 - 6.5, cz0 + 44.5, cz0 + 56.5, mats["ms_charcoal"], col)
    # 5. Lockable Louvered MS Steel Front Frame, Twin Doors & Brass Padlock Facing West (-X)
    _box("InvCab_DoorFrame_N", cx0, cx0 + 2.0, cy0 + 4.5, cy0 + 6.5, cz0 + 4.0, cz1 - 3.0, mats["ms_charcoal"], col)
    _box("InvCab_DoorFrame_S", cx0, cx0 + 2.0, cy1 - 6.5, cy1 - 4.5, cz0 + 4.0, cz1 - 3.0, mats["ms_charcoal"], col)
    _box("InvCab_DoorFrame_B", cx0, cx0 + 2.0, cy0 + 4.5, cy1 - 4.5, cz0 + 4.0, cz0 + 6.0, mats["ms_charcoal"], col)
    _box("InvCab_DoorFrame_T", cx0, cx0 + 2.0, cy0 + 4.5, cy1 - 4.5, cz1 - 5.0, cz1 - 3.0, mats["ms_charcoal"], col)
    mid_y = 0.5 * (cy0 + cy1)
    for dtag, dy0, dy1 in (("N", cy0 + 6.5, mid_y - 0.5), ("S", mid_y + 0.5, cy1 - 6.5)):
        _box(f"InvCab_Door_{dtag}_StileO", cx0, cx0 + 1.5, dy0, dy0 + 2.0, cz0 + 6.0, cz1 - 5.0, mats["ms_charcoal"], col)
        _box(f"InvCab_Door_{dtag}_StileI", cx0, cx0 + 1.5, dy1 - 2.0, dy1, cz0 + 6.0, cz1 - 5.0, mats["ms_charcoal"], col)
        _box(f"InvCab_Door_{dtag}_BackSolid", cx0 + 0.8, cx0 + 1.4, dy0 + 2.0, dy1 - 2.0, cz0 + 6.0, cz1 - 5.0, mats["accent_slate"], col)
        for li in range(12):
            lz = cz0 + 7.5 + li * 3.8
            _box(f"InvCab_Louver_{dtag}_{li}", cx0 - 0.3, cx0 + 0.7, dy0 + 2.0, dy1 - 2.0, lz, lz + 1.8, mats["ms_charcoal"], col)
    _box("InvCab_Lock_Hasp", cx0 - 1.0, cx0, mid_y - 2.2, mid_y + 2.2, cz0 + 30.0, cz0 + 34.0, mats["ss_brushed"], col)
    _box("InvCab_Padlock_Body", cx0 - 1.8, cx0 - 0.4, mid_y - 1.4, mid_y + 1.4, cz0 + 26.5, cz0 + 29.8, mats["brass_lock"], col)
    _box("InvCab_Padlock_Shackle", cx0 - 1.4, cx0 - 0.8, mid_y - 0.9, mid_y + 0.9, cz0 + 29.8, cz0 + 31.6, mats["ss_brushed"], col)

    # R10 Study: Network Rack (NVR+PoE) at (13.1'=157.2", 20.9'=250.8", Z=6'-6"=78"), Desk SB (15.4'=184.8", 10.5'=126", Z=2'-9"=33"), AC 7'-6"
    _box("R10_Network_Rack_NVR", 137.0, 152.0, 242.0, 260.0, zg + 72.0, zg + 88.0, mats["ms_charcoal"], col)
    _add_switchboard("R10_Desk_SB", 184.8, 115.5, zg + 33.0, "Y", mats, col, w=10.0, h=5.0)
    _add_split_ac("AC_R10", 184.8, 115.5, zg + 90.0, "N", mats, col)

    # R11 Drawing Room: Main SB (IW11 X=241", Y=16.5'=198", Z=4'-0"=48"), TV+LAN (X=26'=312", Y=115.5", Z=3'-6"=42"), AC 7'-6"
    _add_switchboard("R11_Main_SB", 241.5, 198.0, zg + 48.0, "X", mats, col)
    _add_switchboard("R11_TV_LAN_Outlet", 300.0, 115.5, zg + 42.0, "Y", mats, col, w=10.0, h=5.0)
    _add_split_ac("AC_R11", 312.0, 115.5, zg + 90.0, "N", mats, col)

    # R8 Middle Hall: TV+LAN (X=22'=264", Y=292.5", Z=3'-6"=42"), Main SB (X=21'=252", Y=459.5", Z=4'-0"), AC 7'-6", PoE Wi-Fi AP
    _add_switchboard("R8_TV_LAN_Outlet", 264.0, 292.5, zg + 42.0, "Y", mats, col, w=10.0, h=5.0)
    _add_switchboard("R8_Main_SB", 252.0, 459.5, zg + 48.0, "Y", mats, col)
    _add_split_ac("AC_R8", 252.0, 459.5, zg + 90.0, "S", mats, col)
    _cyl("R8_PoE_WiFi_AP", 252.0, 376.0, zg_ceil - 1.2, 3.8, 1.8, mats["appliance_white"], col)

    # R7 & F-R7 Kitchens: Chimney 16A @ 7'-0" (84"), RO 5'-6", Counter 16A x3 at 3'-9" (45")
    for tag, z_base in (("R7", zg), ("FR7", zf)):
        _add_switchboard(f"{tag}_Cnt_16A_1", 14.5, 390.0, z_base + 45.0, "X", mats, col, w=10.0, h=5.0)
        _add_switchboard(f"{tag}_Cnt_16A_2", 14.5, 420.0, z_base + 45.0, "X", mats, col, w=10.0, h=5.0)
        _add_switchboard(f"{tag}_Chimney_16A_Sock", 14.5, 373.0, z_base + 84.0, "X", mats, col, w=5.5, h=5.5)
        _add_switchboard(f"{tag}_RO_Socket", 66.0, 450.5, z_base + 66.0, "Y", mats, col)
        _box(f"{tag}_RO_Unit", 56.0, 72.0, 441.0, 450.5, z_base + 54.0, z_base + 72.0, mats["appliance_white"], col)

    # R4, R6, F-R4 Bedrooms: Main SB 4'-0", Bedside 2'-0", AC 7'-6" (IW1 north headwall)
    _add_switchboard("R4_Main_SB", 157.5, 520.0, zg + 48.0, "X", mats, col)
    _add_switchboard("R4_Bedside_SB", 84.0, 612.5, zg + 24.0, "Y", mats, col)
    _add_split_ac("AC_R4", 84.0, 612.5, zg + 90.0, "S", mats, col)

    _add_switchboard("R6_Main_SB", 324.0, 469.5, zg + 48.0, "Y", mats, col)
    _add_switchboard("R6_TV100_Outlet", 242.5, 541.0, zg + 22.0, "X", mats, col, w=10.0, h=5.0)
    _add_switchboard("R6_Bedside_SB", 384.5, 502.0, zg + 24.0, "X", mats, col)
    _add_split_ac("AC_R6", 325.0, 612.5, zg + 90.0, "S", mats, col)

    # [F-R8] Master Suite (12'x14') 1F Electrical & AC + [F-R6D] + [F-R9S] Store
    _add_switchboard("FR8_Main_SB", 241.5, 316.0, zf + 48.0, "X", mats, col)
    _add_switchboard("FR8_Bedside_SB", 274.0, 459.5, zf + 24.0, "Y", mats, col)
    _add_split_ac("AC_FR8", 324.0, 459.5, zf + 90.0, "S", mats, col)
    _add_switchboard("FR9S_Store_SB", 118.0, 192.5, zf + 48.0, "Y", mats, col)

    # R12 Porch / Gate Motor & Pump Switch
    _box("R12_Gate_Motor", 16.0, 26.0, 14.0, 22.0, zp, zp + 12.0, mats["ms_charcoal"], col)
    _add_switchboard("R12_Pump_Auto_Sw", 315.5, 85.0, zp + 54.0, "X", mats, col)

    # Washrooms (R1, R3, R13, F-R6): Geyser 6'-6" (78"), IP44 Socket 4'-6" (54")
    # F-R6 stacks cleanly over G0 R3 WC Core on OW2! Zero Rear-Left F-R1 wet piping.
    wash_pts = [
        ("R1", 38.4, 705.5, zg),
        ("R3", 357.6, 705.5, zg),
        ("R13", 355.0, 14.5, zg),
        ("FR6", 357.6, 705.5, zf),
    ]
    for wtag, gx, gy, zb in wash_pts:
        _cyl(f"{wtag}_Geyser", gx, gy + (6.0 if gy < 100 else -6.0), zb + 78.0, 6.5, 18.0, mats["appliance_white"], col)
        _add_switchboard(f"{wtag}_IP44_Sock", gx + 14.0, gy, zb + 54.0, "Y", mats, col, w=5.0, h=5.0)

    # Opposite-Side Room Exhausts & Plenum Ducts (Garden OW2 / Open 1F Terrace / Inside House - ZERO Neighbor Walls!)
    def _add_room_exhaust(
        etag: str,
        x0: float,
        x1: float,
        y0: float,
        y1: float,
        z0_b: float,
        z1_b: float,
        axis: str,
        cowl_dir: int = 0,
    ) -> None:
        _box(f"{etag}_Frame", x0, x1, y0, y1, z0_b, z1_b, mats["ms_charcoal"], col)
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0_b + z1_b)
        if axis == "X":
            _cyl(f"{etag}_Hub", cx, cy, cz, 2.2, (x1 - x0) + 0.6, mats["accent_slate"], col, rot=(0.0, math.radians(90.0), 0.0))
            if cowl_dir != 0:
                hx0, hx1 = (x1, x1 + 2.6) if cowl_dir > 0 else (x0 - 2.6, x0)
                _box(f"{etag}_ExtCowl", hx0, hx1, y0 - 0.5, y1 + 0.5, z0_b - 0.5, z1_b + 0.5, mats["ss_brushed"], col)
        else:
            _cyl(f"{etag}_Hub", cx, cy, cz, 2.2, (y1 - y0) + 0.6, mats["accent_slate"], col, rot=(math.radians(90.0), 0.0, 0.0))
            if cowl_dir != 0:
                hy0, hy1 = (y1, y1 + 2.6) if cowl_dir > 0 else (y0 - 2.6, y0)
                _box(f"{etag}_ExtCowl", x0 - 0.5, x1 + 0.5, hy0, hy1, z0_b - 0.5, z1_b + 0.5, mats["ss_brushed"], col)

    # Ground Floor Room Exhausts (all opposite windows/openings, venting to OW2 Garden or inside house):
    _add_room_exhaust("Exh_GF_R1", 81.5, 90.5, 636.0, 646.0, zg + 91.0, zg + 101.0, "X", 0)         # R1 -> R2 Lobby
    _add_room_exhaust("Exh_GF_R2_Out", 385.0, 399.0, 630.0, 638.0, zg + 121.0, zg + 129.0, "X", 1)  # R2/R1 -> OW2 Garden
    _add_pipe_run("Exh_GF_R2_Duct", [(300.0, 634.0, zg + 125.0), (392.0, 634.0, zg + 125.0)], 3.0, mats["gi_steel"], col)
    _add_room_exhaust("Exh_GF_R3", 385.0, 399.0, 660.0, 670.0, zg + 91.0, zg + 101.0, "X", 1)       # R3 -> OW2 Garden
    _add_room_exhaust("Exh_GF_R4", 158.0, 167.0, 545.0, 555.0, zg + 110.0, zg + 120.0, "X", 0)      # R4 (opp W1) -> ex-R5/R8 Hall
    _add_room_exhaust("Exh_GF_R6", 385.0, 399.0, 502.0, 512.0, zg + 110.0, zg + 120.0, "X", 1)      # R6 (opp W3, clear of Alm_R6) -> OW2 Garden
    _add_room_exhaust("Exh_GF_R7_Out", 385.0, 399.0, 436.0, 443.0, zg + 123.0, zg + 130.0, "X", 1)  # R7 (opp W4) -> OW2 Garden
    _add_pipe_run("Exh_GF_R7_Duct", [(118.0, 439.5, zg + 126.5), (392.0, 439.5, zg + 126.5)], 2.8, mats["gi_steel"], col)
    _add_room_exhaust("Exh_GF_R8", 385.0, 399.0, 448.0, 456.0, zg + 110.0, zg + 118.0, "X", 1)      # R8 (opp O2/R9) -> OW2 Garden
    _add_room_exhaust("Exh_GF_R10", 180.0, 190.0, 283.0, 292.0, zg + 110.0, zg + 120.0, "Y", 0)     # R10 (opp W6) -> R8 Hall
    _add_room_exhaust("Exh_GF_R11", 385.0, 399.0, 262.0, 272.0, zg + 110.0, zg + 120.0, "X", 1)     # R11 (opp W7) -> OW2 Garden
    _add_room_exhaust("Exh_GF_R13", 385.0, 399.0, 82.0, 92.0, zg + 92.0, zg + 102.0, "X", 1)        # R13 -> OW2 Garden

    # First Floor Room Exhausts (all opposite windows/openings, venting straight onto OW2 Garden Side / Roof — ZERO Neighbor OW1/OW4!):
    _add_room_exhaust("Exh_FF_FR8", 385.0, 399.0, 412.0, 422.0, zf + 110.0, zf + 120.0, "X", 1)         # F-R8 Master -> OW2 East
    _add_room_exhaust("Exh_FF_FR6_Bath", 385.0, 399.0, 556.0, 580.0, zf + 78.0, zf + 96.0, "X", 1)     # F-R6 Master Bath -> OW2 East
    _add_room_exhaust("Exh_FF_FR6_WC", 385.0, 399.0, 652.0, 676.0, zf + 78.0, zf + 96.0, "X", 1)       # F-R6 WC Core -> OW2 East

    # --- 2. POP FALSE CEILING DROPS (10'-0" clear, 25" beam + centralized HVAC trunk-duct plenum) + FANS & LED PANELS ---
    zg_pop = zg + d.POP_CLEAR_H_IN  # +11'-0" (132", 25" below 157" slab soffit -> clears 12" beams + 10" HVAC trunk ducts!)
    zf_pop = zf + d.POP_CLEAR_H_IN  # +23'-6" (282", 25" below 307" roof soffit -> clears 12" beams + 10" HVAC trunk ducts!)

    # Recessed POP ceiling trays + concealed HVAC linear grilles in habitable rooms
    pop_zones = [
        ("POP_GF_R4", 18.0, 154.0, 496.0, 608.0, zg_pop),
        ("POP_GF_R6", 268.0, 381.0, 474.0, 608.0, zg_pop),
        ("POP_GF_R8", 142.0, 381.0, 296.0, 456.0, zg_pop),
        ("POP_GF_R10", 142.0, 228.0, 118.0, 279.0, zg_pop),
        ("POP_GF_R11", 268.0, 381.0, 118.0, 279.0, zg_pop),
        ("POP_FF_FR8", 244.0, 381.0, 296.0, 456.0, zf_pop),
        ("POP_FF_FL1", 140.0, 229.0, 296.0, 456.0, zf_pop),
        ("POP_FF_FR6D", 244.0, 381.0, 472.0, 532.0, zf_pop),
    ]
    for pname, px0, px1, py0, py1, pz in pop_zones:
        _box(f"{pname}_Slab", px0, px1, py0, py1, pz, pz + 1.5, mats["stucco_white"], col)
        _box(f"{pname}_HVAC_Slot", px0 + 18.0, px1 - 18.0, py0 + 8.0, py0 + 11.0, pz - 0.3, pz + 0.2, mats["ms_charcoal"], col)

    # Centralized HVAC/VRV Insulated Trunk Ductwork (14"x10") passing unobstructed BELOW 12" RCC beams inside 25" POP plenum
    _box("HVAC_GF_MainTrunk_NS", 200.0, 214.0, 140.0, 560.0, zg_pop + 2.5, zg_pop + 12.5, mats["gi_steel"], col)
    _box("HVAC_GF_Branch_Hall_E", 214.0, 340.0, 368.0, 380.0, zg_pop + 2.5, zg_pop + 11.5, mats["gi_steel"], col)
    _box("HVAC_GF_Branch_Bed_R4", 84.0, 200.0, 540.0, 552.0, zg_pop + 2.5, zg_pop + 11.5, mats["gi_steel"], col)
    _box("HVAC_GF_Branch_Bed_R6", 214.0, 325.0, 540.0, 552.0, zg_pop + 2.5, zg_pop + 11.5, mats["gi_steel"], col)
    _box("HVAC_GF_Branch_Draw_R11", 214.0, 325.0, 190.0, 202.0, zg_pop + 2.5, zg_pop + 11.5, mats["gi_steel"], col)
    _box("HVAC_FF_Trunk_1F", 210.0, 224.0, 300.0, 520.0, zf_pop + 2.5, zf_pop + 12.5, mats["gi_steel"], col)
    _box("HVAC_FF_Branch_FR8", 224.0, 360.0, 370.0, 382.0, zf_pop + 2.5, zf_pop + 11.5, mats["gi_steel"], col)

    gf_rooms_fans = [
        ("R4", 86.0, 545.0), ("R6", 313.0, 545.0),
        ("R7", 71.0, 392.0), ("R8_W", 205.0, 376.0), ("R8_E", 320.0, 376.0),
        ("R10", 184.0, 199.0), ("R11", 313.0, 199.0), ("R2", 199.0, 664.0),
    ]
    for rtag, fx, fy in gf_rooms_fans:
        fz = zg_ceil if rtag in ("R7", "R2") else zg_pop
        _add_ceiling_fan(f"Fan_GF_{rtag}", fx, fy, fz, mats, col)
        _add_led_bulb_panel(f"LED_GF_{rtag}_1", fx - 24.0, fy - 24.0, fz, mats, col)
        _add_led_bulb_panel(f"LED_GF_{rtag}_2", fx + 24.0, fy + 24.0, fz, mats, col)

    for wtag, lx, ly, zb in (("R1", 48.0, 664.0, zg), ("R3", 351.0, 664.0, zg), ("R13", 355.0, 60.0, zg), ("FR6", 313.0, 576.0, zf), ("FR6_WC", 351.0, 664.0, zf)):
        _add_led_bulb_panel(f"LED_Wash_{wtag}", lx, ly, zg_ceil if zb == zg else zf_ceil, mats, col)

    for rtag, fx, fy in (("FR8", 324.0, 376.0), ("FR7", 71.0, 392.0), ("FR9", 72.0, 232.0)):
        fz = zf_pop if rtag == "FR8" else zf_ceil
        _add_ceiling_fan(f"Fan_FF_{rtag}", fx, fy, fz, mats, col)
        _add_led_bulb_panel(f"LED_FF_{rtag}_1", fx - 20.0, fy, fz, mats, col)
        _add_led_bulb_panel(f"LED_FF_{rtag}_2", fx + 20.0, fy, fz, mats, col)
    _add_led_bulb_panel("LED_FF_FL1", 184.5, 376.0, zf_pop, mats, col)
    _add_led_bulb_panel("LED_FF_FR9S", 71.0, 154.0, zf_ceil, mats, col)
    _add_led_bulb_panel("LED_FF_FR6D", 313.0, 502.0, zf_pop, mats, col)

    # --- 3. 5 PoE CCTV CAMERAS (CAM5 removed per rear neighbor privacy) ---
    _add_cctv("CAM1_Gate", 6.0, -2.0, 126.0, 240.0, mats, col)
    _add_cctv("CAM2_Driveway", 127.0, 242.0, 126.0, 260.0, mats, col)
    _add_cctv("CAM3_Porch", 312.0, 10.0, 126.0, 235.0, mats, col)
    _add_cctv("CAM4_Garden", 401.0, 380.0, 126.0, 10.0, mats, col)
    _add_cctv("CAM6_1FTerr", 12.0, 106.0, zf + 108.0, 270.0, mats, col)

    # --- 4. ORTHOGONAL POWER (RED) & CAT6 LAN (CYAN) CONDUIT RUNS ---
    # Power spine from R9 MDB (127, 250) -> R10 -> R11 -> R8 -> R4 -> R6 -> First Floor
    _add_pipe_run("Power_Main_Spine", [
        (127.0, 250.0, zp + 68.0), (127.0, 250.0, zg_ceil - 4.0),
        (127.0, 459.0, zg_ceil - 4.0), (240.0, 459.0, zg_ceil - 4.0),
        (240.0, 612.0, zg_ceil - 4.0), (84.0, 612.0, zg_ceil - 4.0),
    ], 0.5, mats["conduit_power_red"], col)
    _add_pipe_run("Power_Branch_Front", [
        (127.0, 250.0, zg_ceil - 4.0), (184.8, 250.0, zg_ceil - 4.0),
        (184.8, 115.5, zg_ceil - 4.0), (312.0, 115.5, zg_ceil - 4.0),
    ], 0.5, mats["conduit_power_red"], col)
    # PV DC drop from Row 3 (Y=554) flush along F-IW13 masonry (X=311") -> INV-BAT-1F top (X=306, Y=676)
    _add_pipe_run("Solar_DC_To_StairCab", [
        (295.0, 554.0, d.Z_ROOF_TOP_IN + 2.0), (311.0, 554.0, d.Z_ROOF_TOP_IN + 2.0),
        (311.0, 676.0, d.Z_ROOF_TOP_IN + 2.0), (311.0, 676.0, d.Z_FF_FFL_IN + 52.0),
        (305.0, 676.0, d.Z_FF_FFL_IN + 52.0),
    ], 0.55, mats["conduit_power_red"], col)
    _add_pipe_run("InvCab_AC_To_MDB", [
        (307.0, 682.0, d.Z_FF_FFL_IN + 48.0), (382.0, 682.0, d.Z_FF_FFL_IN - 2.5),
        (382.0, 464.0, d.Z_FF_FFL_IN - 2.5), (132.0, 464.0, d.Z_FF_FFL_IN - 2.5),
        (132.0, 212.0, d.Z_FF_FFL_IN - 2.5), (127.0, 212.0, zp + 78.0),
    ], 0.55, mats["conduit_power_red"], col)

    # Cat6 LAN Spine from R10 Network Rack (145, 250) -> R8 Wi-Fi / TV, R11 TV, R4, R6
    _add_pipe_run("LAN_Spine_1", [
        (145.0, 250.0, zg + 84.0), (145.0, 250.0, zg_ceil - 6.0),
        (264.0, 250.0, zg_ceil - 6.0), (264.0, 292.5, zg_ceil - 6.0),
        (264.0, 292.5, zg + 42.0),
    ], 0.45, mats["conduit_lan_cyan"], col)
    _add_pipe_run("LAN_Spine_Bedrooms", [
        (145.0, 250.0, zg_ceil - 6.0), (145.0, 545.0, zg_ceil - 6.0),
        (84.0, 545.0, zg_ceil - 6.0), (325.0, 545.0, zg_ceil - 6.0),
    ], 0.45, mats["conduit_lan_cyan"], col)


def _build_plumbing_mep(mats: dict, col: bpy.types.Collection) -> None:
    """Build orthogonal 90-deg Cold/Hot water, Sewer IC1-4, RWH RWP1-3, and PNG Gas pipes (Page 5)."""
    # 1. Cold Water Rising Main (1" CPVC Blue): UGWT-1 -> OW2 Garden shaft (X=388, Y=696) straight up -> SE OHT-1 on [F-R6]!
    _add_pipe_run("ColdWater_RisingMain", [
        (268.0, 48.0, 8.0), (268.0, 110.0, 8.0), (388.0, 110.0, 8.0),
        (388.0, 696.0, 8.0), (388.0, 696.0, d.Z_ROOF_TOP_IN + 36.0),
    ], 0.65, mats["pipe_cold_blue"], col)

    # 2. Solar Hot Water Supply (3/4" CPVC + Foam Red): SWH-1 (NW [F-R7] X=18..114, Y=392..456) -> F-IW2 header -> OW2 ([F-R6]/R3/R1/R13)
    _add_pipe_run("HotWater_Solar_Supply", [
        (30.0, 404.0, d.Z_ROOF_TOP_IN + 36.0), (30.0, 464.0, d.Z_ROOF_TOP_IN + 4.0),
        (30.0, 464.0, d.Z_FF_FFL_IN + 92.0), (378.0, 464.0, d.Z_FF_FFL_IN + 92.0),
        (378.0, 696.0, d.Z_FF_FFL_IN + 92.0), (378.0, 696.0, 108.0),
    ], 0.65, mats["pipe_hot_red"], col)
    _add_pipe_run("HotWater_Kitchen_R13", [
        (30.0, 464.0, 108.0), (22.0, 464.0, 108.0), (22.0, 400.0, 108.0),
        (132.0, 400.0, 108.0), (132.0, 110.0, 108.0), (355.0, 110.0, 108.0), (355.0, 20.0, 108.0),
    ], 0.65, mats["pipe_hot_red"], col)

    # 3. Soil / Sewer Stacks S1, S2 & External Inspection Chambers IC1..IC4 (1:80 along OW2; [F-R6] stacks on G0 R3!)
    _add_pipe_run("Sewer_Stack_S1", [(18.0, 702.0, 48.0), (18.0, 702.0, 12.0), (406.0, 702.0, 12.0), (406.0, 660.0, -18.0)], 2.2, mats["pipe_sewer_brown"], col)
    _add_pipe_run("Sewer_Stack_S2_Synced_R3_FR6", [(381.0, 702.0, d.Z_FF_FFL_IN + 20.0), (381.0, 702.0, 48.0), (406.0, 702.0, 12.0), (406.0, 660.0, -18.0)], 2.2, mats["pipe_sewer_brown"], col)
    _add_pipe_run("Sewer_Main_Trench", [(406.0, 660.0, -18.0), (406.0, 0.0, -27.0), (406.0, -90.0, -30.0)], 2.8, mats["pipe_sewer_brown"], col)
    for idx, (iy, il) in enumerate(((660.0, -18.0), (340.0, -22.0), (120.0, -25.0), (25.0, -27.0))):
        _box(f"Plumb_IC{idx+1}_Chamber", 399.0, 415.0, iy - 8.0, iy + 8.0, il, d.Z_GARDEN_FFL_IN + 0.3, mats["ms_charcoal"], col)

    # 4. Separate RWH System (110mm Green PVC): Built East Chhat -> OW2 Downspouts -> Apron Header -> First-Flush -> RWH Pit -> Street Overflow
    _add_pipe_run("RWH_UpperChhat_Downspout", [
        (396.0, 464.0, d.Z_ROOF_TOP_IN), (396.0, 464.0, d.Z_FF_FFL_IN + 2.0), (401.5, 466.0, d.Z_FF_FFL_IN + 2.0),
    ], 1.8, mats["pipe_rwh_green"], col)
    _add_pipe_run("RWH_UpperChhat_Rear_Downspout", [
        (396.0, 622.0, d.Z_ROOF_TOP_IN), (396.0, 622.0, d.Z_FF_FFL_IN + 2.0), (401.5, 620.0, d.Z_FF_FFL_IN + 2.0),
    ], 1.6, mats["pipe_rwh_green"], col)
    _add_pipe_run("OHT1_Overflow_Drain", [
        (d.OHT_X1, 640.0, d.Z_ROOF_TOP_IN + 78.0), (396.0, 640.0, d.Z_ROOF_TOP_IN + 78.0),
        (396.0, 640.0, d.Z_ROOF_TOP_IN + 2.0), (396.0, 622.0, d.Z_ROOF_TOP_IN + 2.0),
    ], 0.9, mats["pipe_rwh_green"], col)
    for idx, ry in enumerate((620.0, 466.0, 140.0)):
        _add_pipe_run(f"RWH_Downpipe_{idx+1}", [(401.5, ry, d.Z_FF_FFL_IN), (401.5, ry, d.Z_GARDEN_FFL_IN + 2.5)], 2.0, mats["pipe_rwh_green"], col)
    # Visible 4" orthogonal collector header clipped along OW2 concrete apron -> First-Flush Filter (X=454..490, Y=415..439)
    _add_pipe_run("RWH_Apron_Collector_N", [
        (401.5, 620.0, d.Z_GARDEN_FFL_IN + 2.5), (401.5, 427.0, d.Z_GARDEN_FFL_IN + 2.5), (454.0, 427.0, d.Z_GARDEN_FFL_IN + 2.5),
    ], 1.8, mats["pipe_rwh_green"], col)
    _add_pipe_run("RWH_Apron_Collector_S", [
        (401.5, 140.0, d.Z_GARDEN_FFL_IN + 2.5), (401.5, 427.0, d.Z_GARDEN_FFL_IN + 2.5),
    ], 1.8, mats["pipe_rwh_green"], col)
    # Filtered 4" inlet pipe from First-Flush Filter -> Garden RWH Recharge Pit (448..496, Y=280..328) passing under flush D8 path
    _add_pipe_run("RWH_Filter_To_Pit_Inlet", [
        (472.0, 415.0, d.Z_GARDEN_FFL_IN + 1.5), (472.0, 408.0, d.Z_GARDEN_FFL_IN + 1.5),
        (472.0, 408.0, d.Z_GARDEN_FFL_IN - 3.5), (472.0, 336.0, d.Z_GARDEN_FFL_IN - 3.5),
        (472.0, 336.0, d.Z_GARDEN_FFL_IN + 1.5), (472.0, 326.0, d.Z_GARDEN_FFL_IN + 1.5),
    ], 1.9, mats["pipe_rwh_green"], col)
    # 4" Monsoon RWH Pit Water Exhaust / Overflow Pipe -> runs out through front 2' pier to 15' Street Storm Drain
    _add_pipe_run("RWH_Pit_Overflow_Exhaust", [
        (472.0, 282.0, d.Z_GARDEN_FFL_IN + 1.5), (472.0, 260.0, d.Z_GARDEN_FFL_IN + 1.5),
        (425.5, 260.0, d.Z_GARDEN_FFL_IN + 1.5), (425.5, 9.0, d.Z_GARDEN_FFL_IN + 1.5),
        (414.0, 9.0, 7.5), (414.0, -7.0, 7.5),
    ], 1.9, mats["pipe_rwh_green"], col)
    _box("RWH_Exhaust_StreetCollar", 411.0, 417.0, -7.5, -0.2, 4.5, 10.5, mats["ms_charcoal"], col)
    # Flush underground 3'x2'x3'D First-Flush Filter chamber north of D8 path (zero obstruction on D8 walkway!)
    _box("RWH_FirstFlush_Filter", 454.0, 490.0, 415.0, 439.0, -24.0, d.Z_GARDEN_FFL_IN + 1.2, mats["rcc_concrete"], col)
    _box("RWH_FirstFlush_LidHandle", 468.0, 476.0, 424.0, 430.0, d.Z_GARDEN_FFL_IN + 1.2, d.Z_GARDEN_FFL_IN + 1.8, mats["pipe_rwh_green"], col)

    # 5. Street Water Supply Nozzle (WN-1) & Street Sewage Manhole (MH-1) + External R7 Grease/Gully Trap (GT-1 inside R9 edge)
    _box("Street_Water_Nozzle_Pit_WN1", 260.0, 276.0, -60.0, -44.0, -4.0, 0.5, mats["rcc_concrete"], col)
    _box("Street_Water_Nozzle_Cap_WN1", 262.0, 274.0, -58.0, -46.0, 0.5, 1.8, mats["pipe_cold_blue"], col)
    _box("Street_Water_Nozzle_Stem_WN1", 266.0, 270.0, -54.0, -50.0, 1.8, 7.5, mats["brass_lock"], col)
    _box("Street_Water_Nozzle_Wheel_WN1", 264.0, 272.0, -56.0, -48.0, 7.5, 8.8, mats["pipe_cold_blue"], col)
    _add_pipe_run("Municipal_Water_Main_Street", [(-120.0, -52.0, -14.0), (268.0, -52.0, -14.0), (268.0, -52.0, 2.0)], 0.9, mats["pipe_cold_blue"], col)
    _add_pipe_run("Municipal_Inlet_To_UGWT1", [(268.0, -52.0, -14.0), (268.0, 48.0, -14.0), (268.0, 48.0, 8.0)], 0.8, mats["pipe_cold_blue"], col)

    _box("Street_Sewer_MH1_Collar", 14.0, 42.0, -86.0, -58.0, -2.0, 0.4, mats["rcc_concrete"], col)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=in_to_m(11.0), depth=in_to_m(1.2), location=(in_to_m(28.0), in_to_m(-72.0), in_to_m(0.8)))
    mh1_lid = bpy.context.active_object
    mh1_lid.name = "Street_Sewer_MH1_Cover"
    _link(mh1_lid, col)
    _mat_assign(mh1_lid, mats["ms_charcoal"])
    _add_pipe_run("Sewer_Street_Main_West", [(406.0, -72.0, -30.0), (28.0, -72.0, -32.0), (-120.0, -72.0, -34.0)], 3.0, mats["pipe_sewer_brown"], col)
    _box("R7_Ext_GreaseTrap_GT1", 15.0, 27.0, 304.0, 320.0, -6.0, d.Z_DRIVE_PORCH_IN + 0.4, mats["ss_brushed"], col)
    _add_pipe_run("R7_FR7_Sullage_To_GT1_MH1", [
        (21.0, 340.0, d.Z_FF_FFL_IN + 8.0), (21.0, 312.0, d.Z_DRIVE_PORCH_IN - 4.0),
        (21.0, -72.0, -24.0), (28.0, -72.0, -32.0),
    ], 1.5, mats["pipe_hot_red"], col)

    # 6. PNG Gas Pipe (32mm GI Sleeve Yellow along OW4 into R7 & F-R7)
    _add_pipe_run("PNG_Gas_Line", [
        (3.0, 0.0, 24.0), (3.0, 350.0, 24.0), (16.0, 350.0, 24.0),
        (3.0, 350.0, 24.0), (3.0, 350.0, d.Z_FF_FFL_IN + 36.0), (16.0, 350.0, d.Z_FF_FFL_IN + 36.0),
    ], 0.75, mats["pipe_gas_yellow"], col)


def _add_bed(name: str, cx: float, cy_or_yhead: float, z0: float, mats: dict, col: bpy.types.Collection, orient: str = "N") -> None:
    """Queen-size bed (66\" W x 78\" L): orient='N' headboard @ Y=cy_or_yhead; 'E' @ X=cx facing West; 'W' @ X=cx facing East."""
    w, l = 66.0, 78.0
    if orient == "W":
        xh, cy = cx, cy_or_yhead
        _box(f"{name}_Frame", xh, xh + l, cy - w * 0.5, cy + w * 0.5, z0 + 4.0, z0 + 13.0, mats["teak_wood"], col)
        _box(f"{name}_Headboard", xh, xh + 3.0, cy - w * 0.5 - 1.5, cy + w * 0.5 + 1.5, z0, z0 + 40.0, mats["teak_wood"], col)
        _box(f"{name}_Mattress", xh + 3.0, xh + l - 2.0, cy - w * 0.5 + 2.0, cy + w * 0.5 - 2.0, z0 + 13.0, z0 + 21.0, mats["fabric_bed"], col)
        _box(f"{name}_Duvet", xh + 24.0, xh + l - 1.5, cy - w * 0.5 + 1.5, cy + w * 0.5 - 1.5, z0 + 21.0, z0 + 22.5, mats["fabric_accent"], col)
        _box(f"{name}_PillowL", xh + 5.0, xh + 19.0, cy - 26.0, cy - 4.0, z0 + 21.0, z0 + 25.0, mats["ceramic_white"], col)
        _box(f"{name}_PillowR", xh + 5.0, xh + 19.0, cy + 4.0, cy + 26.0, z0 + 21.0, z0 + 25.0, mats["ceramic_white"], col)
        _box(f"{name}_SideTableL", xh + 1.0, xh + 16.0, cy - w * 0.5 - 16.0, cy - w * 0.5 - 2.0, z0, z0 + 18.0, mats["teak_wood"], col)
        _box(f"{name}_SideTableR", xh + 1.0, xh + 16.0, cy + w * 0.5 + 2.0, cy + w * 0.5 + 16.0, z0, z0 + 18.0, mats["teak_wood"], col)
        return
    if orient == "E":
        xh, cy = cx, cy_or_yhead
        _box(f"{name}_Frame", xh - l, xh, cy - w * 0.5, cy + w * 0.5, z0 + 4.0, z0 + 13.0, mats["teak_wood"], col)
        _box(f"{name}_Headboard", xh - 3.0, xh, cy - w * 0.5 - 1.5, cy + w * 0.5 + 1.5, z0, z0 + 40.0, mats["teak_wood"], col)
        _box(f"{name}_Mattress", xh - l + 2.0, xh - 3.0, cy - w * 0.5 + 2.0, cy + w * 0.5 - 2.0, z0 + 13.0, z0 + 21.0, mats["fabric_bed"], col)
        _box(f"{name}_Duvet", xh - l + 1.5, xh - 24.0, cy - w * 0.5 + 1.5, cy + w * 0.5 - 1.5, z0 + 21.0, z0 + 22.5, mats["fabric_accent"], col)
        _box(f"{name}_PillowL", xh - 19.0, xh - 5.0, cy - 26.0, cy - 4.0, z0 + 21.0, z0 + 25.0, mats["ceramic_white"], col)
        _box(f"{name}_PillowR", xh - 19.0, xh - 5.0, cy + 4.0, cy + 26.0, z0 + 21.0, z0 + 25.0, mats["ceramic_white"], col)
        _box(f"{name}_SideTableL", xh - 18.0, xh - 1.0, cy - w * 0.5 - 18.0, cy - w * 0.5 - 2.0, z0, z0 + 18.0, mats["teak_wood"], col)
        _box(f"{name}_SideTableR", xh - 18.0, xh - 1.0, cy + w * 0.5 + 2.0, cy + w * 0.5 + 18.0, z0, z0 + 18.0, mats["teak_wood"], col)
        return
    y_head = cy_or_yhead
    _box(f"{name}_Frame", cx - w * 0.5, cx + w * 0.5, y_head - l, y_head, z0 + 4.0, z0 + 13.0, mats["teak_wood"], col)
    _box(f"{name}_Headboard", cx - w * 0.5 - 1.5, cx + w * 0.5 + 1.5, y_head - 3.0, y_head, z0, z0 + 40.0, mats["teak_wood"], col)
    _box(f"{name}_Mattress", cx - w * 0.5 + 2.0, cx + w * 0.5 - 2.0, y_head - l + 2.0, y_head - 3.0, z0 + 13.0, z0 + 21.0, mats["fabric_bed"], col)
    _box(f"{name}_Duvet", cx - w * 0.5 + 1.5, cx + w * 0.5 - 1.5, y_head - l + 1.5, y_head - 24.0, z0 + 21.0, z0 + 22.5, mats["fabric_accent"], col)
    _box(f"{name}_PillowL", cx - 26.0, cx - 4.0, y_head - 19.0, y_head - 5.0, z0 + 21.0, z0 + 25.0, mats["ceramic_white"], col)
    _box(f"{name}_PillowR", cx + 4.0, cx + 26.0, y_head - 19.0, y_head - 5.0, z0 + 21.0, z0 + 25.0, mats["ceramic_white"], col)
    # Bedside tables
    _box(f"{name}_SideTableL", cx - w * 0.5 - 18.0, cx - w * 0.5 - 2.0, y_head - 18.0, y_head - 1.0, z0, z0 + 18.0, mats["teak_wood"], col)
    _box(f"{name}_SideTableR", cx + w * 0.5 + 2.0, cx + w * 0.5 + 18.0, y_head - 18.0, y_head - 1.0, z0, z0 + 18.0, mats["teak_wood"], col)


def _add_washroom_fixtures(name: str, wc_x: float, wc_y: float, sink_x: float, sink_y: float, z0: float, mats: dict, col: bpy.types.Collection) -> None:
    # Western WC + cistern
    _box(f"{name}_WC_Cistern", wc_x - 8.0, wc_x + 8.0, wc_y - 4.0, wc_y + 4.0, z0 + 16.0, z0 + 32.0, mats["ceramic_white"], col)
    _cyl(f"{name}_WC_Bowl", wc_x, wc_y - 10.0, z0 + 8.0, 7.5, 16.0, mats["ceramic_white"], col)
    # Washbasin + Mirror
    _box(f"{name}_Basin", sink_x - 10.0, sink_x + 10.0, sink_y - 8.0, sink_y + 8.0, z0 + 29.0, z0 + 34.0, mats["ceramic_white"], col)
    _box(f"{name}_Mirror", sink_x - 11.0, sink_x + 11.0, sink_y - 1.0, sink_y + 1.0, z0 + 42.0, z0 + 68.0, mats["glass_clear"], col)


def _add_kitchen_fitout(name: str, z0: float, mats: dict, col: bpy.types.Collection) -> None:
    # L-shaped countertop along West OW4 (X=14..38, Y=334..451) & South (X=38..128, Y=334..358)
    _box(f"{name}_Cab_West", 14.5, 37.5, 358.0, 450.5, z0, z0 + 32.0, mats["teak_wood"], col)
    _box(f"{name}_Granite_West", 14.5, 38.5, 334.5, 450.5, z0 + 32.0, z0 + 33.5, mats["granite_black"], col)
    if z0 < 100.0:
        _box(f"{name}_Cab_South", 60.0, 127.5, 334.5, 357.5, z0, z0 + 32.0, mats["teak_wood"], col)
        _box(f"{name}_Granite_South", 60.0, 127.5, 334.5, 358.5, z0 + 32.0, z0 + 33.5, mats["granite_black"], col)
    else:
        _box(f"{name}_Cab_South", 38.5, 95.5, 334.5, 357.5, z0, z0 + 32.0, mats["teak_wood"], col)
        _box(f"{name}_Granite_South", 38.5, 127.5, 334.5, 358.5, z0 + 32.0, z0 + 33.5, mats["granite_black"], col)
    # SS Sink & Faucet on West counter
    _box(f"{name}_Sink", 19.0, 34.0, 395.0, 420.0, z0 + 33.0, z0 + 34.0, mats["ss_brushed"], col)
    # 3-burner Gas Hob + Chimney Hood + 6" Rigid Exhaust Duct & Exterior Cowl
    _box(f"{name}_GasHob", 20.0, 34.0, 360.0, 386.0, z0 + 33.5, z0 + 35.5, mats["screen_black"], col)
    _box(f"{name}_Chimney", 15.0, 32.0, 361.0, 385.0, z0 + 68.0, z0 + 84.0, mats["ms_charcoal"], col)
    if z0 < 100.0:
        # GF R7 Kitchen: 6" duct exits NE corner (X=119", Y=325") into open R9 Driveway air (clear of 3-turn stair & OW4!)
        _add_pipe_run(f"{name}_Chimney_Duct", [
            (23.5, 373.0, z0 + 84.0), (23.5, 373.0, z0 + 94.0), (119.0, 373.0, z0 + 94.0), (119.0, 324.0, z0 + 94.0),
        ], 3.0, mats["ss_brushed"], col)
        _box(f"{name}_Chimney_ExtCollar", 115.0, 123.0, 324.0, 325.2, z0 + 90.0, z0 + 98.0, mats["ss_brushed"], col)
        _box(f"{name}_Chimney_LouverHood", 115.0, 123.0, 320.5, 324.0, z0 + 91.0, z0 + 98.0, mats["ms_charcoal"], col)
    else:
        # 1F F-R7 Kitchen: 6" vertical duct punches through Upper Chhat roof (screened behind 4'-10" parapet -> zero facade stain!)
        _add_pipe_run(f"{name}_Chimney_RoofDuct", [
            (23.5, 373.0, z0 + 84.0), (23.5, 373.0, d.Z_ROOF_TOP_IN + 24.0),
        ], 3.0, mats["ss_brushed"], col)
        _box(f"{name}_Chimney_RoofFlange", 18.0, 29.0, 367.5, 378.5, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 3.0, mats["accent_slate"], col)
        _cyl(f"{name}_Chimney_RainCap", 23.5, 373.0, d.Z_ROOF_TOP_IN + 25.5, 5.5, 2.5, mats["ss_brushed"], col)
    # Double-door Refrigerator (NE corner of kitchen)
    _box(f"{name}_Fridge", 94.0, 126.0, 420.0, 448.0, z0, z0 + 68.0, mats["ss_brushed"], col)
    # Modular Overhead Wall Cabinets
    _box(f"{name}_UpperCab", 14.5, 28.0, 390.0, 448.0, z0 + 66.0, z0 + 92.0, mats["teak_wood"], col)


def _build_furniture(mats: dict, col: bpy.types.Collection) -> None:
    """Furnish all rooms (GF + FF) realistically without intersecting doors or flush almirahs."""
    zg = d.Z_GF_FFL_IN
    zf = d.Z_FF_FFL_IN

    # Bedrooms: Private Side-Axis Beds (avoid direct head-on bed view from doors D6, D7 & F-D5) + Opposite TVs!
    _add_bed("Bed_R4", d.X_OW4_IN, 542.0, zg, mats, col, orient="W")
    _box("R4_TV_Console", d.X_R4_END - 12.0, d.X_R4_END, 514.0, 570.0, zg, zg + 18.0, mats["teak_wood"], col)
    _box("R4_TV_Screen", d.X_R4_END - 2.5, d.X_R4_END - 0.5, 518.0, 566.0, zg + 28.0, zg + 56.0, mats["screen_black"], col)

    _add_bed("Bed_R6", d.X_OW2_IN, 548.0, zg, mats, col, orient="E")
    _box("R6_TV_Console", d.X_R6_START, d.X_R6_START + 12.0, 520.0, 576.0, zg, zg + 18.0, mats["teak_wood"], col)
    _box("R6_TV_Screen", d.X_R6_START + 0.5, d.X_R6_START + 2.5, 524.0, 572.0, zg + 28.0, zg + 56.0, mats["screen_black"], col)

    _add_bed("Bed_FR8", d.X_OW2_IN, 416.0, zf, mats, col, orient="E")
    _box("FR8_TV_Console", d.X_FR8_START, d.X_FR8_START + 16.0, 390.0, 442.0, zf, zf + 22.0, mats["teak_wood"], col)
    _box("FR8_TV_Screen", d.X_FR8_START + 18.0, d.X_FR8_START + 20.0, 394.0, 438.0, zf + 30.0, zf + 58.0, mats["screen_black"], col)

    # Kitchens: R7, F-R7
    _add_kitchen_fitout("Kit_R7", zg, mats, col)
    _add_kitchen_fitout("Kit_FR7", zf, mats, col)

    # Washrooms: R1, R3, R13 (G0) + [F-R6] Big Master Washroom & Synced WC Core (1F)
    _add_washroom_fixtures("Bath_R1", 28.0, 650.0, 48.0, 698.0, zg, mats, col)
    _add_washroom_fixtures("Bath_R3", 371.0, 650.0, 351.0, 698.0, zg, mats, col)
    _add_washroom_fixtures("Bath_R13", 371.0, 46.0, 355.0, 22.0, zg, mats, col)
    _add_washroom_fixtures("Bath_FR6", 368.0, 696.0, 285.0, 608.0, zf, mats, col)

    # [F-R6D] Walk-in Wardrobe Cabinets (12'-0" x 5'-6") + [F-R9S] Store Racks
    _box("FR6D_Wardrobe_N", 244.0, 360.0, 514.0, 534.0, zf, zf + 96.0, mats["teak_wood"], col)
    _box("FR9S_Store_Rack_W", 15.0, 35.0, 120.0, 190.0, zf, zf + 84.0, mats["gi_steel"], col)
    _box("FR9S_Store_Rack_S", 38.0, 118.0, 116.0, 134.0, zf, zf + 84.0, mats["gi_steel"], col)

    # R2 Back Lobby: Washing machine tucked in dry SE niche (X=240..264", Y=680..704") under solid stair slab + R2_WM_Chajja!
    _box("R2_WashingMachine", 240.0, 264.0, 680.0, 704.0, zg, zg + 34.0, mats["appliance_white"], col)
    _cyl("R2_WM_DrumDoor", 252.0, 679.8, zg + 19.0, 7.5, 1.0, mats["ms_charcoal"], col, rot=(math.radians(90.0), 0.0, 0.0))

    # R8 Middle Hall: 6-Seater Dining Table + Sofa + TV Unit
    _box("R8_Dining_Top", 164.0, 236.0, 356.0, 394.0, zg + 29.0, zg + 31.0, mats["teak_wood"], col)
    for lx in (168.0, 230.0):
        for ly in (360.0, 388.0):
            _box(f"R8_Dining_Leg_{int(lx)}_{int(ly)}", lx, lx + 2.5, ly, ly + 2.5, zg, zg + 29.0, mats["teak_wood"], col)
    for idx, cx in enumerate((176.0, 200.0, 224.0)):
        _box(f"R8_ChairS_{idx}", cx - 8.0, cx + 8.0, 338.0, 354.0, zg, zg + 18.0, mats["fabric_sofa"], col)
        _box(f"R8_ChairN_{idx}", cx - 8.0, cx + 8.0, 396.0, 412.0, zg, zg + 18.0, mats["fabric_sofa"], col)

    _box("R8_Rug", 268.0, 366.0, 326.0, 422.0, zg, zg + 0.6, mats["rug_warm"], col)
    _box("R8_Sofa_Main", 272.0, 362.0, 390.0, 424.0, zg, zg + 17.0, mats["fabric_sofa"], col)
    _box("R8_Sofa_Back", 272.0, 362.0, 416.0, 424.0, zg + 17.0, zg + 32.0, mats["fabric_sofa"], col)
    _box("R8_CoffeeTable", 294.0, 340.0, 350.0, 376.0, zg, zg + 16.0, mats["teak_wood"], col)
    _box("R8_TV_Console", 252.0, 324.0, 293.0, 310.0, zg, zg + 18.0, mats["teak_wood"], col)
    _box("R8_TV_Screen", 262.0, 314.0, 293.0, 295.0, zg + 28.0, zg + 58.0, mats["screen_black"], col)

    # R10 Study: Desk, Chair, Bookshelf & Wall Screen
    _box("R10_Desk_Top", 162.0, 222.0, 152.0, 178.0, zg + 29.0, zg + 30.5, mats["teak_wood"], col)
    _box("R10_Desk_SideL", 162.0, 164.0, 152.0, 178.0, zg, zg + 29.0, mats["ms_charcoal"], col)
    _box("R10_Desk_SideR", 220.0, 222.0, 152.0, 178.0, zg, zg + 29.0, mats["ms_charcoal"], col)
    _box("R10_Chair", 182.0, 202.0, 184.0, 204.0, zg, zg + 18.0, mats["fabric_sofa"], col)
    _box("R10_ChairBack", 183.0, 201.0, 200.0, 204.0, zg + 18.0, zg + 38.0, mats["fabric_sofa"], col)
    _box("R10_Bookshelf", 216.0, 231.0, 205.0, 265.0, zg, zg + 76.0, mats["teak_wood"], col)
    _box("R10_TV_Screen", 229.0, 231.5, 152.0, 196.0, zg + 36.0, zg + 60.0, mats["screen_black"], col)

    # R11 Drawing Room: Sofa along OW2, Coffee table, Rug, & TV Directly Facing Sofa (on West IW11)
    _box("R11_Rug", 282.0, 368.0, 154.0, 248.0, zg, zg + 0.6, mats["rug_warm"], col)
    _box("R11_Sofa_Seat", 346.0, 383.0, 158.0, 248.0, zg, zg + 17.0, mats["fabric_sofa"], col)
    _box("R11_Sofa_Back", 374.0, 383.0, 158.0, 248.0, zg + 17.0, zg + 32.0, mats["fabric_sofa"], col)
    _box("R11_CoffeeTable", 296.0, 328.0, 178.0, 228.0, zg, zg + 16.0, mats["teak_wood"], col)
    _box("R11_TV_Console", 262.0, 274.0, 170.0, 228.0, zg, zg + 18.0, mats["teak_wood"], col)
    _box("R11_TV_Screen", 265.0, 267.0, 174.0, 224.0, zg + 28.0, zg + 58.0, mats["screen_black"], col)

    # [F-L1] 1F Upper Gallery Lounge Sofa + Coffee Table + Opposite TV (clear of F-D4/F-D5/F-D8)
    _box("FL1_Lounge_Sofa", 138.0, 168.0, 304.0, 364.0, zf, zf + 17.0, mats["fabric_sofa"], col)
    _box("FL1_Lounge_Back", 138.0, 146.0, 304.0, 364.0, zf + 17.0, zf + 32.0, mats["fabric_sofa"], col)
    _box("FL1_CoffeeTable", 176.0, 194.0, 320.0, 350.0, zf, zf + 16.0, mats["teak_wood"], col)
    _box("FL1_TV_Screen", 229.0, 231.5, 372.0, 414.0, zf + 36.0, zf + 60.0, mats["screen_black"], col)

    # F-T1 Sunny Open Front Terrace Patio Seating (clear East zone Y=50..180")
    _box("FT1_Patio_Sofa", 280.0, 358.0, 135.0, 170.0, zf, zf + 16.0, mats["fabric_sofa"], col)
    _box("FT1_Patio_Table", 298.0, 340.0, 92.0, 120.0, zf, zf + 15.0, mats["teak_wood"], col)


def build_mep_and_furniture(mats: dict[str, bpy.types.Material]) -> dict[str, int]:
    """Build all MEP systems and room furniture in organized Blender collections."""
    col_elec = _get_col("07_MEP_Electrical_LAN_CCTV")
    col_plumb = _get_col("08_MEP_Plumbing")
    col_furn = _get_col("09_Furniture_And_Fixtures")

    _build_electrical_lan_cctv(mats, col_elec)
    _build_plumbing_mep(mats, col_plumb)
    _build_furniture(mats, col_furn)

    return {
        "mep_elec_objs": len(col_elec.objects),
        "mep_plumb_objs": len(col_plumb.objects),
        "furniture_objs": len(col_furn.objects),
    }
