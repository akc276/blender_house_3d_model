"""Blender 3D geometry builder for the G+1 Indian residential house & kitchen garden."""

from __future__ import annotations

import math
from typing import Iterable

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from house_model import dimensions as d
from house_model.dimensions import Opening, in_to_m
from house_model.materials import create_all_materials
from house_model.mep_and_furniture import build_mep_and_furniture
from house_model.annotations import build_annotations


def _get_or_create_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
        target_parent = parent or bpy.context.scene.collection
        target_parent.children.link(col)
    return col


def _clear_scene() -> None:
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for curve in list(bpy.data.curves):
        if curve.users == 0:
            bpy.data.curves.remove(curve)
    for cam in list(bpy.data.cameras):
        if cam.users == 0:
            bpy.data.cameras.remove(cam)


def _link_obj(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def _assign_mat(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def _add_box_in(
    name: str,
    x0_in: float,
    x1_in: float,
    y0_in: float,
    y1_in: float,
    z0_in: float,
    z1_in: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a manifold axis-aligned box from exact inch bounds."""
    x0, x1 = in_to_m(x0_in), in_to_m(x1_in)
    y0, y1 = in_to_m(y0_in), in_to_m(y1_in)
    z0, z1 = in_to_m(z0_in), in_to_m(z1_in)

    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    dx, dy, dz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(dx, dy, dz), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    _link_obj(obj, col)
    _assign_mat(obj, mat)
    return obj


def _add_cylinder_in(
    name: str,
    center_in: tuple[float, float, float],
    radius_in: float,
    depth_in: float,
    mat: bpy.types.Material,
    col: bpy.types.Collection,
    rot_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    segments: int = 24,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=in_to_m(radius_in),
        radius2=in_to_m(radius_in),
        depth=in_to_m(depth_in),
    )
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (in_to_m(center_in[0]), in_to_m(center_in[1]), in_to_m(center_in[2]))
    obj.rotation_euler = rot_euler
    _link_obj(obj, col)
    _assign_mat(obj, mat)
    return obj


def _build_wall_x(
    name: str,
    x0_in: float,
    x1_in: float,
    y0_in: float,
    y1_in: float,
    z0_in: float,
    z1_in: float,
    openings: Iterable[Opening],
    mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> None:
    """Build an East-West wall (along X) with clean rectangular cutouts (no booleans)."""
    ops = sorted(openings, key=lambda o: o.start_in)
    cur_x = x0_in
    idx = 0
    for op in ops:
        s = max(x0_in, op.start_in)
        e = min(x1_in, op.end_in)
        if s > cur_x + 1e-3:
            _add_box_in(f"{name}_P{idx}", cur_x, s, y0_in, y1_in, z0_in, z1_in, mat, col)
            idx += 1
        # Sill below opening
        if op.z_bot_in > z0_in + 1e-3:
            _add_box_in(f"{name}_S{idx}", s, e, y0_in, y1_in, z0_in, op.z_bot_in, mat, col)
        # Lintel above opening
        if op.z_top_in < z1_in - 1e-3:
            _add_box_in(f"{name}_L{idx}", s, e, y0_in, y1_in, op.z_top_in, z1_in, mat, col)
        idx += 1
        cur_x = max(cur_x, e)
    if cur_x < x1_in - 1e-3:
        _add_box_in(f"{name}_P{idx}", cur_x, x1_in, y0_in, y1_in, z0_in, z1_in, mat, col)


def _build_wall_y(
    name: str,
    x0_in: float,
    x1_in: float,
    y0_in: float,
    y1_in: float,
    z0_in: float,
    z1_in: float,
    openings: Iterable[Opening],
    mat: bpy.types.Material,
    col: bpy.types.Collection,
) -> None:
    """Build a North-South wall (along Y) with clean rectangular cutouts (no booleans)."""
    ops = sorted(openings, key=lambda o: o.start_in)
    cur_y = y0_in
    idx = 0
    for op in ops:
        s = max(y0_in, op.start_in)
        e = min(y1_in, op.end_in)
        if s > cur_y + 1e-3:
            _add_box_in(f"{name}_P{idx}", x0_in, x1_in, cur_y, s, z0_in, z1_in, mat, col)
            idx += 1
        if op.z_bot_in > z0_in + 1e-3:
            _add_box_in(f"{name}_S{idx}", x0_in, x1_in, s, e, z0_in, op.z_bot_in, mat, col)
        if op.z_top_in < z1_in - 1e-3:
            _add_box_in(f"{name}_L{idx}", x0_in, x1_in, s, e, op.z_top_in, z1_in, mat, col)
        idx += 1
        cur_y = max(cur_y, e)
    if cur_y < y1_in - 1e-3:
        _add_box_in(f"{name}_P{idx}", x0_in, x1_in, cur_y, y1_in, z0_in, z1_in, mat, col)


def _add_window_assembly_x(
    name: str,
    op: Opening,
    y_center_in: float,
    wall_thick_in: float,
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    add_chajja: bool = False,
    chajja_dir: float = -1.0,
) -> None:
    """Add framed window with glass, MS grill bars, sill, and optional weather shade."""
    ft = 2.0
    # Outer frame
    _add_box_in(f"{name}_FBot", op.start_in, op.end_in, y_center_in - 1.5, y_center_in + 1.5, op.z_bot_in, op.z_bot_in + ft, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FTop", op.start_in, op.end_in, y_center_in - 1.5, y_center_in + 1.5, op.z_top_in - ft, op.z_top_in, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FL", op.start_in, op.start_in + ft, y_center_in - 1.5, y_center_in + 1.5, op.z_bot_in + ft, op.z_top_in - ft, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FR", op.end_in - ft, op.end_in, y_center_in - 1.5, y_center_in + 1.5, op.z_bot_in + ft, op.z_top_in - ft, mats["ms_charcoal"], col)
    mid_x = 0.5 * (op.start_in + op.end_in)
    _add_box_in(f"{name}_FMid", mid_x - 0.8, mid_x + 0.8, y_center_in - 1.2, y_center_in + 1.2, op.z_bot_in + ft, op.z_top_in - ft, mats["ms_charcoal"], col)
    # Glass
    glass_mat = mats["glass_frosted"] if op.kind == "vent" else mats["glass_tinted"]
    _add_box_in(f"{name}_Glass", op.start_in + ft, op.end_in - ft, y_center_in - 0.25, y_center_in + 0.25, op.z_bot_in + ft, op.z_top_in - ft, glass_mat, col)
    # MS grill bars (horizontal)
    if op.kind == "window":
        for frac in (0.25, 0.5, 0.75):
            gz = op.z_bot_in + frac * (op.z_top_in - op.z_bot_in)
            _add_box_in(f"{name}_Bar_{int(frac*100)}", op.start_in + ft, op.end_in - ft, y_center_in - 1.2, y_center_in - 0.7, gz - 0.3, gz + 0.3, mats["ms_charcoal"], col)
    # Granite sill
    _add_box_in(f"{name}_Sill", op.start_in - 1.5, op.end_in + 1.5, y_center_in - wall_thick_in * 0.5 - 1.5, y_center_in + wall_thick_in * 0.5 + 1.5, op.z_bot_in - 1.5, op.z_bot_in, mats["granite_black"], col)
    if add_chajja:
        cy0 = y_center_in - wall_thick_in * 0.5 - 12.0 if chajja_dir < 0 else y_center_in + wall_thick_in * 0.5
        cy1 = y_center_in - wall_thick_in * 0.5 if chajja_dir < 0 else y_center_in + wall_thick_in * 0.5 + 12.0
        _add_box_in(f"{name}_Chajja", op.start_in - 3.0, op.end_in + 3.0, cy0, cy1, op.z_top_in, op.z_top_in + 3.0, mats["accent_slate"], col)


def _add_window_assembly_y(
    name: str,
    op: Opening,
    x_center_in: float,
    wall_thick_in: float,
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
) -> None:
    ft = 2.0
    _add_box_in(f"{name}_FBot", x_center_in - 1.5, x_center_in + 1.5, op.start_in, op.end_in, op.z_bot_in, op.z_bot_in + ft, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FTop", x_center_in - 1.5, x_center_in + 1.5, op.start_in, op.end_in, op.z_top_in - ft, op.z_top_in, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FL", x_center_in - 1.5, x_center_in + 1.5, op.start_in, op.start_in + ft, op.z_bot_in + ft, op.z_top_in - ft, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FR", x_center_in - 1.5, x_center_in + 1.5, op.end_in - ft, op.end_in, op.z_bot_in + ft, op.z_top_in - ft, mats["ms_charcoal"], col)
    mid_y = 0.5 * (op.start_in + op.end_in)
    _add_box_in(f"{name}_FMid", x_center_in - 1.2, x_center_in + 1.2, mid_y - 0.8, mid_y + 0.8, op.z_bot_in + ft, op.z_top_in - ft, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_Glass", x_center_in - 0.25, x_center_in + 0.25, op.start_in + ft, op.end_in - ft, op.z_bot_in + ft, op.z_top_in - ft, mats["glass_tinted"], col)
    _add_box_in(f"{name}_Sill", x_center_in - wall_thick_in * 0.5 - 1.5, x_center_in + wall_thick_in * 0.5 + 1.5, op.start_in - 1.5, op.end_in + 1.5, op.z_bot_in - 1.5, op.z_bot_in, mats["granite_black"], col)


def _add_door_assembly_x(
    name: str,
    op: Opening,
    y_center_in: float,
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
) -> None:
    """Add wooden door or wide glass slider along X wall."""
    ft = 2.0
    if op.kind == "slider":
        # 6'-0" Glass Slider F-D7
        _add_box_in(f"{name}_FTop", op.start_in, op.end_in, y_center_in - 2.0, y_center_in + 2.0, op.z_top_in - ft, op.z_top_in, mats["ms_charcoal"], col)
        _add_box_in(f"{name}_FL", op.start_in, op.start_in + ft, y_center_in - 2.0, y_center_in + 2.0, op.z_bot_in, op.z_top_in - ft, mats["ms_charcoal"], col)
        _add_box_in(f"{name}_FR", op.end_in - ft, op.end_in, y_center_in - 2.0, y_center_in + 2.0, op.z_bot_in, op.z_top_in - ft, mats["ms_charcoal"], col)
        _add_box_in(f"{name}_Track", op.start_in, op.end_in, y_center_in - 2.0, y_center_in + 2.0, op.z_bot_in, op.z_bot_in + 1.2, mats["ms_charcoal"], col)
        mid_x = 0.5 * (op.start_in + op.end_in)
        # Left sliding panel & Right fixed panel
        _add_box_in(f"{name}_StileM1", mid_x - 1.2, mid_x + 0.6, y_center_in - 1.3, y_center_in - 0.1, op.z_bot_in + 1.2, op.z_top_in - ft, mats["ms_charcoal"], col)
        _add_box_in(f"{name}_StileM2", mid_x - 0.6, mid_x + 1.2, y_center_in + 0.1, y_center_in + 1.3, op.z_bot_in + 1.2, op.z_top_in - ft, mats["ms_charcoal"], col)
        _add_box_in(f"{name}_GlassL", op.start_in + ft, mid_x - 1.2, y_center_in - 0.9, y_center_in - 0.5, op.z_bot_in + 1.2, op.z_top_in - ft, mats["glass_tinted"], col)
        _add_box_in(f"{name}_GlassR", mid_x + 1.2, op.end_in - ft, y_center_in + 0.5, y_center_in + 0.9, op.z_bot_in + 1.2, op.z_top_in - ft, mats["glass_tinted"], col)
        return

    # Standard Teak Door
    _add_box_in(f"{name}_FrameL", op.start_in, op.start_in + ft, y_center_in - 2.5, y_center_in + 2.5, op.z_bot_in, op.z_top_in, mats["teak_wood"], col)
    _add_box_in(f"{name}_FrameR", op.end_in - ft, op.end_in, y_center_in - 2.5, y_center_in + 2.5, op.z_bot_in, op.z_top_in, mats["teak_wood"], col)
    _add_box_in(f"{name}_FrameT", op.start_in, op.end_in, y_center_in - 2.5, y_center_in + 2.5, op.z_top_in - ft, op.z_top_in, mats["teak_wood"], col)
    _add_box_in(f"{name}_Leaf", op.start_in + ft, op.end_in - ft, y_center_in - 0.8, y_center_in + 0.8, op.z_bot_in + 0.5, op.z_top_in - ft, mats["teak_wood"], col)
    _add_box_in(f"{name}_Handle", op.end_in - ft - 4.0, op.end_in - ft - 3.0, y_center_in - 1.6, y_center_in + 1.6, op.z_bot_in + 36.0, op.z_bot_in + 44.0, mats["ss_brushed"], col)


def _add_door_assembly_y(
    name: str,
    op: Opening,
    x_center_in: float,
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
) -> None:
    ft = 2.0
    _add_box_in(f"{name}_FrameL", x_center_in - 2.5, x_center_in + 2.5, op.start_in, op.start_in + ft, op.z_bot_in, op.z_top_in, mats["teak_wood"], col)
    _add_box_in(f"{name}_FrameR", x_center_in - 2.5, x_center_in + 2.5, op.end_in - ft, op.end_in, op.z_bot_in, op.z_top_in, mats["teak_wood"], col)
    _add_box_in(f"{name}_FrameT", x_center_in - 2.5, x_center_in + 2.5, op.start_in, op.end_in, op.z_top_in - ft, op.z_top_in, mats["teak_wood"], col)
    _add_box_in(f"{name}_Leaf", x_center_in - 0.8, x_center_in + 0.8, op.start_in + ft, op.end_in - ft, op.z_bot_in + 0.5, op.z_top_in - ft, mats["teak_wood"], col)


def _add_flush_almirah(
    name: str,
    x0_in: float,
    x1_in: float,
    y0_in: float,
    y1_in: float,
    z0_in: float,
    orientation: str,  # "face_east", "face_west", "face_north"
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
) -> None:
    """Almirah framed with 4.5" cheek walls so 4-shutter wardrobe + 2'-6" loft sit 100% flush."""
    z_top = z0_in + d.ALMIRAH_H_IN
    z_loft = z0_in + d.ft_in(7, 6)
    cw = d.CHEEK_WALL_IN

    if orientation in ("face_east", "face_west"):
        # Runs along Y, 2'-0" deep along X
        _add_box_in(f"{name}_CheekS", x0_in, x1_in, y0_in, y0_in + cw, z0_in, z_top, mats["interior_wall"], col)
        _add_box_in(f"{name}_CheekN", x0_in, x1_in, y1_in - cw, y1_in, z0_in, z_top, mats["interior_wall"], col)
        sx0, sx1 = (x1_in - 1.0, x1_in) if orientation == "face_east" else (x0_in, x0_in + 1.0)
        # 4 flush shutters + 2'-6" overhead loft flush with cheek face
        y_in0, y_in1 = y0_in + cw + 0.2, y1_in - cw - 0.2
        _add_box_in(f"{name}_Shutters", sx0, sx1, y_in0, y_in1, z0_in + 1.0, z_loft - 0.5, mats["teak_wood"], col)
        _add_box_in(f"{name}_Loft", sx0, sx1, y_in0, y_in1, z_loft + 0.5, z_top - 0.5, mats["teak_wood"], col)
    else:
        # Runs along X, 2'-0" deep along Y, faces North (+Y)
        _add_box_in(f"{name}_CheekW", x0_in, x0_in + cw, y0_in, y1_in, z0_in, z_top, mats["interior_wall"], col)
        _add_box_in(f"{name}_CheekE", x1_in - cw, x1_in, y0_in, y1_in, z0_in, z_top, mats["interior_wall"], col)
        sy0, sy1 = y1_in - 1.0, y1_in
        x_in0, x_in1 = x0_in + cw + 0.2, x1_in - cw - 0.2
        _add_box_in(f"{name}_Shutters", x_in0, x_in1, sy0, sy1, z0_in + 1.0, z_loft - 0.5, mats["teak_wood"], col)
        _add_box_in(f"{name}_Loft", x_in0, x_in1, sy0, sy1, z_loft + 0.5, z_top - 0.5, mats["teak_wood"], col)


def _add_flush_almirah_with_tv(
    name: str,
    x0_in: float,
    x1_in: float,
    y0_in: float,
    y1_in: float,
    z0_in: float,
    orientation: str,  # "face_east" or "face_west"
    tv_niche_w_in: float,
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
) -> None:
    """Full-wall flush almirah with centered TV niche (>=100\" TV), lower console & full-span overhead loft."""
    z_top = z0_in + d.ALMIRAH_H_IN
    z_loft = z0_in + d.ft_in(7, 6)
    z_console = z0_in + 26.0
    cw = d.CHEEK_WALL_IN
    total_y = y1_in - y0_in
    side_w = 0.5 * (total_y - tv_niche_w_in)
    y_tv0 = y0_in + side_w
    y_tv1 = y1_in - side_w

    # End cheek walls & central TV-bay vertical dividers
    for ctag, cy in (("CheekS", y0_in), ("CheekTV_S", y_tv0 - cw), ("CheekTV_N", y_tv1), ("CheekN", y1_in - cw)):
        _add_box_in(f"{name}_{ctag}", x0_in, x1_in, cy, cy + cw, z0_in, z_top, mats["interior_wall"], col)

    sx0, sx1 = (x1_in - 1.0, x1_in) if orientation == "face_east" else (x0_in, x0_in + 1.0)
    # Left & Right full-height wardrobe shutters
    _add_box_in(f"{name}_ShuttersS", sx0, sx1, y0_in + cw + 0.2, y_tv0 - cw - 0.2, z0_in + 1.0, z_loft - 0.5, mats["teak_wood"], col)
    _add_box_in(f"{name}_ShuttersN", sx0, sx1, y_tv1 + cw + 0.2, y1_in - cw - 0.2, z0_in + 1.0, z_loft - 0.5, mats["teak_wood"], col)
    # Center TV niche: recessed back panel, lower 26" console drawers, and 100" diagonal 16:9 TV (87.2" W x 49" H)!
    bx0, bx1 = (x0_in + 1.0, x0_in + 2.0) if orientation == "face_east" else (x1_in - 2.0, x1_in - 1.0)
    _add_box_in(f"{name}_TVBackPanel", bx0, bx1, y_tv0, y_tv1, z_console, z_loft, mats["stucco_ivory"], col)
    _add_box_in(f"{name}_TVConsole", x0_in, x1_in, y_tv0, y_tv1, z0_in, z_console, mats["teak_wood"], col)
    tv_cx = 0.5 * (y_tv0 + y_tv1)
    tv_cz = z_console + 3.5 + 24.5  # 49" H centered above 26" console
    tx0, tx1 = (bx1 + 0.8, bx1 + 2.4) if orientation == "face_east" else (bx0 - 2.4, bx0 - 0.8)
    _add_box_in(f"{name}_TV100_Frame", tx0, tx1, tv_cx - 44.2, tv_cx + 44.2, tv_cz - 25.0, tv_cz + 25.0, mats["ms_charcoal"], col)
    _add_box_in(
        f"{name}_TV100_Screen",
        tx0 + (0.2 if orientation == "face_east" else -0.2),
        tx1 + (0.2 if orientation == "face_east" else -0.2),
        tv_cx - 43.6,
        tv_cx + 43.6,
        tv_cz - 24.4,
        tv_cz + 24.4,
        mats["screen_black"],
        col,
    )
    # Continuous overhead loft spanning full wall above wardrobes + TV niche
    _add_box_in(f"{name}_LoftS", sx0, sx1, y0_in + cw + 0.2, y_tv0 - cw - 0.2, z_loft + 0.5, z_top - 0.5, mats["teak_wood"], col)
    _add_box_in(f"{name}_LoftMid", sx0, sx1, y_tv0, y_tv1, z_loft + 0.5, z_top - 0.5, mats["teak_wood"], col)
    _add_box_in(f"{name}_LoftN", sx0, sx1, y_tv1 + cw + 0.2, y1_in - cw - 0.2, z_loft + 0.5, z_top - 0.5, mats["teak_wood"], col)


def _add_under_slab_lpg_bay(
    name: str,
    x0_in: float,
    x1_in: float,
    y_wall_south_in: float,
    y_wall_north_in: float,
    z_ffl_in: float,
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
) -> None:
    """Under-kitchen-slab LPG bay (3'-0" W x 2'-0" D x 2'-8" H): 4.5" solid brick inside, louvered shutter outside."""
    bay_d = 24.0
    bay_h = 32.0  # 2'-8"
    granite_z0 = z_ffl_in + bay_h
    granite_z1 = granite_z0 + 1.5
    # Kitchen black granite countertop inside kitchen over the bay
    _add_box_in(f"{name}_Countertop", x0_in - 6.0, x1_in + 6.0, y_wall_north_in, y_wall_north_in + bay_d, granite_z0, granite_z1, mats["granite_black"], col)
    # 4.5" solid brick seal on the INSIDE of the kitchen (north & side cheeks)
    _add_box_in(f"{name}_BrickSealN", x0_in, x1_in, y_wall_north_in + bay_d - 4.5, y_wall_north_in + bay_d, z_ffl_in, granite_z0, mats["interior_wall"], col)
    _add_box_in(f"{name}_BrickSealW", x0_in - 4.5, x0_in, y_wall_north_in, y_wall_north_in + bay_d, z_ffl_in, granite_z0, mats["interior_wall"], col)
    _add_box_in(f"{name}_BrickSealE", x1_in, x1_in + 4.5, y_wall_north_in, y_wall_north_in + bay_d, z_ffl_in, granite_z0, mats["interior_wall"], col)
    # Two red LPG cylinders tucked neatly inside
    for idx, cx in enumerate((x0_in + 9.0, x1_in - 9.0)):
        _add_cylinder_in(f"{name}_Cyl{idx+1}", (cx, y_wall_north_in + 10.0, z_ffl_in + 12.0), 6.2, 24.0, mats["lpg_red"], col)
    # Flush louvered MS shutter opening ONLY to the outside (south face at y_wall_south_in)
    _add_box_in(f"{name}_FrameL", x0_in, x0_in + 1.5, y_wall_south_in, y_wall_south_in + 2.0, z_ffl_in, z_ffl_in + bay_h, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FrameR", x1_in - 1.5, x1_in, y_wall_south_in, y_wall_south_in + 2.0, z_ffl_in, z_ffl_in + bay_h, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FrameT", x0_in, x1_in, y_wall_south_in, y_wall_south_in + 2.0, z_ffl_in + bay_h - 1.5, z_ffl_in + bay_h, mats["ms_charcoal"], col)
    _add_box_in(f"{name}_FrameB", x0_in, x1_in, y_wall_south_in, y_wall_south_in + 2.0, z_ffl_in, z_ffl_in + 1.5, mats["ms_charcoal"], col)
    # Horizontal ventilated louvers flush with exterior wall face
    for i in range(9):
        lz = z_ffl_in + 3.0 + i * 3.0
        _add_box_in(f"{name}_Louver_{i}", x0_in + 1.5, x1_in - 1.5, y_wall_south_in + 0.2, y_wall_south_in + 1.4, lz, lz + 1.4, mats["ms_charcoal"], col)


def _add_tree(
    name: str,
    x_in: float,
    y_in: float,
    height_ft: float,
    canopy_r_ft: float,
    mats: dict[str, bpy.types.Material],
    col: bpy.types.Collection,
    seed_offset: int = 0,
) -> None:
    """Create a realistic multi-cluster tropical/Indian fruit tree (no single-sphere primitives)."""
    h_in = height_ft * 12.0
    r_in = canopy_r_ft * 12.0
    z_base = d.Z_GARDEN_FFL_IN - 1.0
    trunk_h = h_in * 0.45
    _add_cylinder_in(f"{name}_Trunk", (x_in, y_in, z_base + trunk_h * 0.5), 4.0, trunk_h, mats["tree_bark"], col, segments=10)

    # 3 primary limbs anchored cleanly into trunk crown
    branch_angles = [0.2 + seed_offset * 0.7, 2.3 + seed_offset * 0.7, 4.4 + seed_offset * 0.7]
    for i, ang in enumerate(branch_angles):
        bx = x_in + math.cos(ang) * r_in * 0.28
        by = y_in + math.sin(ang) * r_in * 0.28
        bz = z_base + trunk_h + h_in * 0.20
        _add_cylinder_in(
            f"{name}_Limb{i}",
            (0.5 * (x_in + bx), 0.5 * (y_in + by), 0.5 * (z_base + trunk_h * 0.92 + bz)),
            2.0,
            h_in * 0.28,
            mats["tree_bark"],
            col,
            rot_euler=(-0.38 * math.sin(ang), 0.38 * math.cos(ang), 0.0),
            segments=8,
        )

    # Organic leaf clusters (icospheres with subtle vertex jitter)
    clusters = [
        (0.0, 0.0, z_base + trunk_h + h_in * 0.38, r_in * 0.72, mats["foliage_dark"]),
        (r_in * 0.45, r_in * 0.15, z_base + trunk_h + h_in * 0.25, r_in * 0.58, mats["foliage_bright"]),
        (-r_in * 0.42, r_in * 0.28, z_base + trunk_h + h_in * 0.28, r_in * 0.55, mats["foliage_dark"]),
        (r_in * 0.10, -r_in * 0.45, z_base + trunk_h + h_in * 0.24, r_in * 0.56, mats["foliage_bright"]),
        (-r_in * 0.28, -r_in * 0.30, z_base + trunk_h + h_in * 0.36, r_in * 0.50, mats["foliage_dark"]),
        (0.0, 0.0, z_base + trunk_h + h_in * 0.52, r_in * 0.50, mats["foliage_bright"]),
    ]
    for idx, (ox, oy, oz, cr, mat) in enumerate(clusters):
        mesh = bpy.data.meshes.new(f"{name}_Leaf{idx}")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=in_to_m(cr))
        for vi, v in enumerate(bm.verts):
            jitter = 1.0 + 0.14 * math.sin(vi * 2.1 + idx + seed_offset) * math.cos(vi * 1.3)
            v.co.x *= jitter
            v.co.y *= jitter
            v.co.z *= 0.80 * jitter
        bmesh.ops.translate(bm, vec=(in_to_m(x_in + ox), in_to_m(y_in + oy), in_to_m(oz)), verts=bm.verts)
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        for poly in mesh.polygons:
            poly.use_smooth = True
        obj = bpy.data.objects.new(f"{name}_Leaf{idx}", mesh)
        _link_obj(obj, col)
        _assign_mat(obj, mat)


def _build_site_and_street(mats: dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Build 15' dead-end street closing at X=60', plot terrain, and 26'-9"x60' Kitchen Garden."""
    # Huge surrounding ground plane (~750 m) so horizon never exposes void/ocean band
    _add_box_in("Site_Context_Ground", -30000.0, 30000.0, -30000.0, 30000.0, -6.0, -0.5, mats["context_earth"], col)

    # 15'-0" Dead-End Street (Y = -180" to 0", approaching from left X < 0 and closing at X = 720" = 60'-0")
    _add_box_in("Street_Asphalt_15ft", -1200.0, 711.0, -180.0, 0.0, -4.0, 0.0, mats["street_asphalt"], col)
    _add_box_in("Street_South_Curb", -1200.0, 720.0, -188.0, -180.0, -2.0, 4.0, mats["rcc_concrete"], col)

    def _add_rounded_apron_ramp(
        name: str,
        x_gate0_in: float,
        x_gate1_in: float,
        flare_l_in: float,
        flare_r_in: float,
        y_out_in: float,
        z_top_in: float,
        mat: bpy.types.Material,
    ) -> None:
        """Build a smooth S-curved, wing-flared bullnose apron ramp (no sharp turning edges)."""
        x_xs: list[float] = []
        for i in range(6):
            x_xs.append(x_gate0_in - flare_l_in + (flare_l_in * i / 6.0))
        for i in range(11):
            x_xs.append(x_gate0_in + ((x_gate1_in - x_gate0_in) * i / 10.0))
        for i in range(1, 7):
            x_xs.append(x_gate1_in + (flare_r_in * i / 6.0))

        ny = 10
        nx = len(x_xs) - 1
        bm = bmesh.new()
        top_grid: list[list[bmesh.types.BMVert]] = []
        bot_grid: list[list[bmesh.types.BMVert]] = []

        for ix, x_in in enumerate(x_xs):
            if x_in < x_gate0_in:
                t = min(1.0, (x_gate0_in - x_in) / max(flare_l_in, 1e-3))
                lat = 0.5 * (1.0 + math.cos(math.pi * t))
            elif x_in > x_gate1_in:
                t = min(1.0, (x_in - x_gate1_in) / max(flare_r_in, 1e-3))
                lat = 0.5 * (1.0 + math.cos(math.pi * t))
            else:
                lat = 1.0

            y_start_in = y_out_in * (0.25 + 0.75 * lat)
            col_top: list[bmesh.types.BMVert] = []
            col_bot: list[bmesh.types.BMVert] = []
            for iy in range(ny + 1):
                v = iy / ny
                y_in = y_start_in * (1.0 - v)
                s_y = 0.5 * (1.0 - math.cos(math.pi * v))
                z_in = max(0.3, z_top_in * s_y * lat)
                col_top.append(bm.verts.new((in_to_m(x_in), in_to_m(y_in), in_to_m(z_in))))
                col_bot.append(bm.verts.new((in_to_m(x_in), in_to_m(y_in), 0.0)))
            top_grid.append(col_top)
            bot_grid.append(col_bot)

        for ix in range(nx):
            for iy in range(ny):
                bm.faces.new((top_grid[ix][iy], top_grid[ix + 1][iy], top_grid[ix + 1][iy + 1], top_grid[ix][iy + 1]))
                bm.faces.new((bot_grid[ix][iy], bot_grid[ix][iy + 1], bot_grid[ix + 1][iy + 1], bot_grid[ix + 1][iy]))
        # Stitch perimeter skirts smoothly
        for ix in range(nx):
            bm.faces.new((bot_grid[ix][0], bot_grid[ix + 1][0], top_grid[ix + 1][0], top_grid[ix][0]))
            bm.faces.new((bot_grid[ix + 1][ny], bot_grid[ix][ny], top_grid[ix][ny], top_grid[ix + 1][ny]))
        for iy in range(ny):
            bm.faces.new((bot_grid[0][iy + 1], bot_grid[0][iy], top_grid[0][iy], top_grid[0][iy + 1]))
            bm.faces.new((bot_grid[nx][iy], bot_grid[nx][iy + 1], top_grid[nx][iy + 1], top_grid[nx][iy]))

        bm.normal_update()
        rmesh = bpy.data.meshes.new(name)
        bm.to_mesh(rmesh)
        bm.free()
        for poly in rmesh.polygons:
            poly.use_smooth = True
        robj = bpy.data.objects.new(name, rmesh)
        _link_obj(robj, col)
        _assign_mat(robj, mat)

    # Rounded flared entry apron ramp at G1 (X = 14" to 170", swept wings for smooth car turning radius)
    _add_rounded_apron_ramp("Driveway_Entry_Apron", d.X_G1_START, d.X_G1_END, 12.0, 24.0, -30.0, d.Z_DRIVE_PORCH_IN, mats["driveway_paver"])

    # OVERRIDE 5: Solid boundary end wall closing 15'-0" dead-end street at X = 60'-0" (720")
    _add_box_in("Street_Close_EndWall_X60", 711.0, 720.0, -188.0, 0.0, 0.0, 60.0, mats["stucco_ivory"], col)
    _add_box_in("Street_Close_EndWall_Coping", 710.0, 721.0, -189.0, 0.0, 60.0, 62.0, mats["granite_black"], col)

    # Kitchen Garden Boundary Walls with 13'-0" G2 Garden Gate (X = 423" to 579")
    _add_box_in("Garden_Front_Wall_L", d.X_OW2_OUT, d.X_G2_START, 0.0, 9.0, 0.0, 60.0, mats["stucco_ivory"], col)
    _add_box_in("Garden_Front_Wall_CopingL", d.X_OW2_OUT, d.X_G2_START, -0.5, 9.5, 60.0, 62.0, mats["granite_black"], col)
    _add_box_in("Garden_Front_Wall_R", d.X_G2_END, 720.0, 0.0, 9.0, 0.0, 60.0, mats["stucco_ivory"], col)
    _add_box_in("Garden_Front_Wall_CopingR", d.X_G2_END, 721.0, -0.5, 9.5, 60.0, 62.0, mats["granite_black"], col)
    # Rounded flared entry ramp & threshold for G2 13'-0" Garden Gate (clears RWH exhaust at X=414")
    _add_box_in("G2_Threshold_Slab", d.X_G2_START, d.X_G2_END, 0.0, 9.0, 0.0, d.Z_GARDEN_FFL_IN, mats["kota_stone"], col)
    _add_rounded_apron_ramp("G2_Entry_Apron", d.X_G2_START, d.X_G2_END, 4.5, 20.0, -30.0, d.Z_GARDEN_FFL_IN, mats["kota_stone"])
    # G2 13'-0" x 6'-0" pillar-free MS + teak horizontal slat gate matching G1
    g2z0, g2z1 = d.Z_GARDEN_FFL_IN, d.Z_GARDEN_FFL_IN + d.G2_GATE_H_IN
    _add_box_in("G2_Gate_FrameL", d.X_G2_START, d.X_G2_START + 2.5, 3.0, 6.5, g2z0, g2z1, mats["ms_charcoal"], col)
    _add_box_in("G2_Gate_FrameR", d.X_G2_END - 2.5, d.X_G2_END, 3.0, 6.5, g2z0, g2z1, mats["ms_charcoal"], col)
    _add_box_in("G2_Gate_FrameB", d.X_G2_START, d.X_G2_END, 3.0, 6.5, g2z0, g2z0 + 2.5, mats["ms_charcoal"], col)
    _add_box_in("G2_Gate_FrameT", d.X_G2_START, d.X_G2_END, 3.0, 6.5, g2z1 - 2.5, g2z1, mats["ms_charcoal"], col)
    for i in range(11):
        sz = g2z0 + 4.5 + i * 5.8
        if sz + 3.8 < g2z1 - 2.5:
            slat_mat = mats["teak_wood"] if i in (2, 5, 8) else mats["ms_charcoal"]
            _add_box_in(f"G2_Slat_{i}", d.X_G2_START + 2.5, d.X_G2_END - 2.5, 3.8, 5.8, sz, sz + 3.8, slat_mat, col)
    _add_box_in("Garden_Right_Wall_X60", 711.0, 720.0, 9.0, 720.0, 0.0, 60.0, mats["stucco_ivory"], col)
    _add_box_in("Garden_Right_Wall_Coping", 710.0, 721.0, 9.0, 721.0, 60.0, 62.0, mats["granite_black"], col)
    _add_box_in("Garden_Rear_Wall_Y60", d.X_OW2_OUT, 711.0, 711.0, 720.0, 0.0, 60.0, mats["stucco_ivory"], col)

    # Kitchen Garden ground, apron, lawn, herb border graded flush at +11.5"-12" (ZERO steps after D8 for elders!)
    zg_base = d.Z_GARDEN_FFL_IN - 3.5
    _add_box_in("Garden_Base_Ground", d.X_OW2_OUT, 711.0, 9.0, 711.0, -0.5, d.Z_GARDEN_FFL_IN - 1.0, mats["grass"], col)
    _add_box_in("Garden_Plinth_Apron_2ft", d.X_OW2_OUT, d.X_OW2_OUT + 24.0, 9.0, 711.0, 0.0, d.Z_GARDEN_FFL_IN, mats["rcc_concrete"], col)
    _add_box_in("Garden_Soft_Lawn", 432.0, 525.0, 28.0, 172.0, 0.0, d.Z_GARDEN_FFL_IN - 0.5, mats["grass"], col)
    _add_box_in("Garden_Herb_Border", 423.0, 444.0, 300.0, 564.0, 0.0, d.Z_GARDEN_FFL_IN + 3.0, mats["soil"], col)

    # Flush Kota stepping-stone path straight out of D8 (ZERO steps!)
    for i in range(7):
        px0 = 423.0 + i * 24.0
        _add_box_in(f"Garden_Step_EW_{i}", px0, px0 + 21.0, 355.0, 397.0, 0.0, d.Z_GARDEN_FFL_IN + 0.3, mats["kota_stone"], col)
    for i in range(18):
        py0 = 40.0 + i * 32.0
        _add_box_in(f"Garden_Step_NS_{i}", 528.0, 562.0, py0, py0 + 26.0, 0.0, d.Z_GARDEN_FFL_IN + 0.3, mats["kota_stone"], col)

    # 4 Raised Brick Vegetable Beds (8'-0" x 4'-0" x 1'-6" H above garden grade)
    beds = [
        ("VegBed1", 465.0, 561.0, 510.0, 558.0),
        ("VegBed2", 465.0, 561.0, 440.0, 488.0),
        ("VegBed3", 575.0, 671.0, 195.0, 243.0),
        ("VegBed4", 575.0, 671.0, 125.0, 173.0),
    ]
    for bname, bx0, bx1, by0, by1 in beds:
        _add_box_in(f"{bname}_Brick", bx0, bx1, by0, by1, zg_base, d.Z_GARDEN_FFL_IN + 18.0, mats["brick_bed"], col)
        _add_box_in(f"{bname}_Soil", bx0 + 4.5, bx1 - 4.5, by0 + 4.5, by1 - 4.5, d.Z_GARDEN_FFL_IN, d.Z_GARDEN_FFL_IN + 17.0, mats["soil"], col)
        for r in range(3):
            ry = by0 + 11.0 + r * 13.0
            _add_box_in(f"{bname}_Crop_{r}", bx0 + 8.0, bx1 - 8.0, ry - 3.5, ry + 3.5, d.Z_GARDEN_FFL_IN + 17.0, d.Z_GARDEN_FFL_IN + 23.0, mats["foliage_bright"], col)

    # Wooden Pergola Seating (10'-0" x 10'-0" x 8'-6" H flush with garden path)
    px0, px1, py0, py1, ph = 568.0, 688.0, 315.0, 435.0, d.Z_GARDEN_FFL_IN + 102.0
    _add_box_in("Pergola_Floor", px0 - 6.0, px1 + 6.0, py0 - 6.0, py1 + 6.0, 0.0, d.Z_GARDEN_FFL_IN + 0.5, mats["kota_stone"], col)
    for cx, cy, tag in ((px0, py0, "SW"), (px1 - 5.0, py0, "SE"), (px0, py1 - 5.0, "NW"), (px1 - 5.0, py1 - 5.0, "NE")):
        _add_box_in(f"Pergola_Post_{tag}", cx, cx + 5.0, cy, cy + 5.0, d.Z_GARDEN_FFL_IN + 0.5, ph, mats["pergola_wood"], col)
    _add_box_in("Pergola_BeamS", px0 - 6.0, px1 + 6.0, py0, py0 + 5.0, ph - 6.0, ph, mats["pergola_wood"], col)
    _add_box_in("Pergola_BeamN", px0 - 6.0, px1 + 6.0, py1 - 5.0, py1, ph - 6.0, ph, mats["pergola_wood"], col)
    for i in range(8):
        rx = px0 + i * 16.5
        _add_box_in(f"Pergola_Rafter_{i}", rx, rx + 3.0, py0 - 6.0, py1 + 6.0, ph, ph + 5.0, mats["pergola_wood"], col)
    _add_box_in("Pergola_Bench", px0 + 18.0, px1 - 18.0, py1 - 28.0, py1 - 8.0, d.Z_GARDEN_FFL_IN + 0.5, d.Z_GARDEN_FFL_IN + 17.0, mats["pergola_wood"], col)

    # Separate RWH Pit cover (4'x4'x8'D w/ crisp raised RCC collar & inspection lid) + Compost Bin & Earthing pits
    _add_box_in("Garden_RWH_Curb", 446.0, 498.0, 278.0, 330.0, 0.0, d.Z_GARDEN_FFL_IN + 2.5, mats["rcc_concrete"], col)
    _add_box_in("Garden_RWH_Cover", 450.0, 494.0, 282.0, 326.0, d.Z_GARDEN_FFL_IN + 2.5, d.Z_GARDEN_FFL_IN + 3.5, mats["accent_slate"], col)
    _add_box_in("Garden_Compost_Bin", 460.0, 496.0, 610.0, 646.0, 0.0, d.Z_GARDEN_FFL_IN + 28.0, mats["pergola_wood"], col)
    for idx, ey in enumerate((230.0, 200.0, 170.0)):
        _add_box_in(f"Garden_Earthing_E{idx+1}", 435.0, 447.0, ey, ey + 12.0, 0.0, d.Z_GARDEN_FFL_IN + 0.4, mats["ms_charcoal"], col)

    # 6 Fruit & Shade Trees (>=10' = 120" from OW2 at X=399", so X >= 520")
    trees = [
        ("Tree_DwarfMango", 655.0, 640.0, 13.5, 4.5, 1),
        ("Tree_Guava", 560.0, 645.0, 11.5, 3.8, 2),
        ("Tree_KagziLemon", 660.0, 520.0, 10.0, 3.4, 3),
        ("Tree_Pomegranate", 660.0, 265.0, 10.5, 3.5, 4),
        ("Tree_Papaya", 575.0, 72.0, 11.0, 2.8, 5),
        ("Tree_ChampaNeem", 660.0, 82.0, 15.0, 4.8, 6),
    ]
    for tname, tx, ty, th, tr, seed in trees:
        _add_tree(tname, tx, ty, th, tr, mats, col, seed)


def _build_structure_rcc(mats: dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Build plinth, flat +1'-0" driveway/porch, 23 RCC columns, beams, FF slab, and Upper Chhat slab."""
    # OVERRIDE 2: R9 Driveway & R12 Front Porch on ONE flat continuous paved level (+1'-0" = 12")
    # Keep inside OW4/OW3/R13 inner faces to eliminate coplanar Z-fighting on exterior Y=0 wall
    _add_box_in("Driveway_Porch_FlatSlab", d.X_OW4_IN, d.X_R12_END, d.Y_OW3_IN, d.Y_R9_END, 0.0, d.Z_DRIVE_PORCH_IN, mats["driveway_paver"], col)
    _add_box_in("Driveway_GateThreshold_Slab", d.X_G1_START, d.X_G1_END, 0.0, d.Y_OW3_IN, 0.0, d.Z_DRIVE_PORCH_IN, mats["driveway_paver"], col)
    # UGWT-1 (8'x6') flush manhole cover in front of R13 on Porch
    _add_box_in("UGWT1_Manhole", 256.0, 280.0, 36.0, 60.0, d.Z_DRIVE_PORCH_IN, d.Z_DRIVE_PORCH_IN + 0.6, mats["ss_brushed"], col)

    # Indoor Ground Floor Plinth (+1'-0" = 12"): 100% FLAT & STEP-FREE with R9 Driveway, R12 Porch & D8 Garden Exit!
    _add_box_in("GF_Plinth_Main", d.X_OW4_IN, d.X_OW2_IN, d.Y_FRONT_ROW_END, d.Y_BACK_END, 0.0, d.Z_GF_FFL_IN, mats["floor_interior"], col)
    _add_box_in("GF_Plinth_R13", d.X_R13_START, d.X_OW2_IN, d.Y_OW3_IN, d.Y_FRONT_ROW_END, 0.0, d.Z_GF_FFL_IN, mats["floor_interior"], col)

    # 23 RCC Columns (9" x 15"): stop under HB1 (Z=144") on G-1 so zero overlap with front beam
    for cname, gx, gy in d.COLUMNS_SPEC:
        cx = d.GRID_X_CENTERS[gx]
        cy = d.GRID_Y_CENTERS[gy]
        if cname == "C2":
            _add_box_in(f"Col_GF_{cname}", cx - 4.5, cx + 4.5, 0.0, 14.0, 62.0, d.Z_FF_FFL_IN - 18.0, mats["accent_slate"], col)
        elif cname in ("C1", "C3"):
            # Corner columns sit cleanly inside corner piers without coplanar Y=0 overlap
            _add_box_in(f"Col_GF_{cname}", cx - 4.0, cx + 4.0, 1.0, 14.0, 0.0, d.Z_FF_FFL_IN - 18.0, mats["stucco_ivory"], col)
        elif gy == "G-6":
            # Inset 1" from rear outer face Y=720" so columns never Z-fight with GF_OW1
            _add_box_in(f"Col_GF_{cname}", cx - 4.5, cx + 4.5, cy - 7.5, 719.0, 0.0, d.Z_FF_SLAB_BOT_IN, mats["stucco_ivory"], col)
        elif gx == "G-B":
            # Inset 0.5" inside 9" IW10 wall (128.5..136.5) so columns never Z-fight in R9 Driveway
            _add_box_in(f"Col_GF_{cname}", cx - 4.0, cx + 4.0, cy - 7.5, cy + 7.5, 0.0, d.Z_FF_SLAB_BOT_IN, mats["stucco_ivory"], col)
        else:
            _add_box_in(f"Col_GF_{cname}", cx - 4.5, cx + 4.5, cy - 7.5, cy + 7.5, 0.0, d.Z_FF_SLAB_BOT_IN, mats["stucco_ivory"], col)

    # Heavy Beam HB1 (9" x 18") along front edge G-1 spanning over 13'-0" G1 gate (C1 -> C2 -> C3)
    _add_box_in("Beam_HB1_Front", 0.0, d.X_OW2_OUT, 0.0, 14.0, d.Z_FF_FFL_IN - 18.0, d.Z_FF_SLAB_BOT_IN, mats["stucco_ivory"], col)
    # Architectural dark slate fascia band along First Floor Slab edge + crisp light coping reveal
    _add_box_in("Beam_O4_Driveway", d.X_OW4_IN, d.X_R7_END, d.Y_FRONT_ROW_END, d.Y_IW5_END, d.Z_FF_FFL_IN - 15.0, d.Z_FF_SLAB_BOT_IN, mats["stucco_ivory"], col)
    # Synced 1F Support Beams (Page 7): 0"-drop 18"x6" slab-flush bands (TB-C4C5, TB-L1, TB-POCK_EW, TB-DR) — F-IW6 & Pocket East stack directly on Grid G-C (ZERO TB-GAL drop beam!)
    _add_box_in("Beam_1F_TB_C4C5_Flush", d.X_OW4_OUT + 7.0, d.X_IW10_END - 4.5, d.Y_FR9S_FRONT_Y0 - 4.0, d.Y_FR9S_START + 4.0, d.Z_FF_SLAB_BOT_IN - 1.0, d.Z_FF_FFL_IN, mats["rcc_concrete"], col)
    _add_box_in("Beam_1F_TB_L1_Flush", d.X_OW4_OUT + 7.0, d.X_IW10_END - 4.5, d.Y_FR9_DIV_Y0 - 4.0, d.Y_FR9_DIV_Y1 + 4.0, d.Z_FF_SLAB_BOT_IN - 1.0, d.Z_FF_FFL_IN, mats["rcc_concrete"], col)
    _add_box_in("Beam_1F_TB_POCK_EW", d.X_IW10_END - 4.5, d.X_FR8_GALLERY_WALL0 + 4.5, 222.0, 240.0, d.Z_FF_SLAB_BOT_IN - 1.0, d.Z_FF_FFL_IN, mats["rcc_concrete"], col)
    _add_box_in("Beam_1F_TB_DR_Flush", d.GRID_X_CENTERS["G-C"], d.GRID_X_CENTERS["G-D"], d.Y_FR6_WALL_Y0 - 6.0, d.Y_FR6_WALL_Y1 + 6.0, d.Z_FF_SLAB_BOT_IN - 1.0, d.Z_FF_FFL_IN, mats["rcc_concrete"], col)

    # Full First Floor RCC Slab (33'-3" x 60'-0", Z = 157" to 162" = +13'-6") notched cleanly around BOTH R9 Stair (14..98, 256..324) AND OTS-R2 (138..226, 642..690)
    for tag_mat, z0_s, z1_s, prefix in (
        (mats["accent_slate"], d.Z_FF_SLAB_BOT_IN, d.Z_FF_FFL_IN, "FF_Slab_RCC"),
        (mats["terrace_tile"], d.Z_FF_FFL_IN, d.Z_FF_FFL_IN + 0.5, "FF_Terrace_Tile"),
    ):
        _add_box_in(f"{prefix}_S", 0.0, d.X_OW2_OUT, 0.0, d.FT1_CUT_Y0, z0_s, z1_s, tag_mat, col)
        _add_box_in(f"{prefix}_W", 0.0, d.FT1_CUT_X0, d.FT1_CUT_Y0, d.FT1_CUT_Y1, z0_s, z1_s, tag_mat, col)
        _add_box_in(f"{prefix}_E", d.FT1_CUT_X1, d.X_OW2_OUT, d.FT1_CUT_Y0, d.FT1_CUT_Y1, z0_s, z1_s, tag_mat, col)
        _add_box_in(f"{prefix}_Mid", 0.0, d.X_OW2_OUT, d.FT1_CUT_Y1, d.OTS_Y0, z0_s, z1_s, tag_mat, col)
        _add_box_in(f"{prefix}_OTS_W", 0.0, d.OTS_X0, d.OTS_Y0, d.OTS_Y1, z0_s, z1_s, tag_mat, col)
        _add_box_in(f"{prefix}_OTS_E", d.OTS_X1, d.X_OW2_OUT, d.OTS_Y0, d.OTS_Y1, z0_s, z1_s, tag_mat, col)
        _add_box_in(f"{prefix}_Rear_N", 0.0, d.X_OW2_OUT, d.OTS_Y1, d.Y_OW1_OUT, z0_s, z1_s, tag_mat, col)

    # Recessed warm soffit downlights under Porch & Driveway overhang
    for lx in (60.0, 110.0, 180.0, 260.0):
        _add_cylinder_in(f"Porch_Downlight_{int(lx)}", (lx, 54.0, d.Z_FF_SLAB_BOT_IN - 0.3), 2.5, 0.6, mats["sconce_glow"], col)

    # G+1 Upper Chhat Roof Slab at +26'-0" (307" to 312"):
    # - Keep [F-R9] G0->1F Stairwell sunroof opening (X=14..98", Y=256..324") open to sky + topped w/ toughened glass sunroof!
    # - Keep rear 2-turn MS-STAIR beside [F-R6] WC (X=241..308.5", Y=622..706") completely OPEN to +26'-0" roof!
    _add_box_in("Roof_Chhat_WingA_WC", d.X_FR6_WC_WALL0, d.X_OW2_OUT, d.Y_IW1_END, d.Y_OW1_OUT, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["stucco_ivory"], col)
    _add_box_in("Roof_Chhat_WingB_BathDR", d.X_R5_END, d.X_OW2_OUT, d.Y_R8_END, d.Y_IW1_END, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["stucco_ivory"], col)
    _add_box_in("Roof_Chhat_WingC_W", 0.0, d.FT1_CUT_X0, d.Y_FR8_SOUTH_WALL0, d.FT1_CUT_Y1, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["accent_slate"], col)
    _add_box_in("Roof_Chhat_WingC_E", d.FT1_CUT_X1, d.X_OW2_OUT, d.Y_FR8_SOUTH_WALL0, d.FT1_CUT_Y1, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["accent_slate"], col)
    _add_box_in("Roof_Chhat_WingC_N", 0.0, d.X_OW2_OUT, d.FT1_CUT_Y1, d.Y_IW2_END, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["stucco_ivory"], col)
    _add_box_in("Roof_Chhat_WingD1_S", 0.0, d.X_FR9_POCKET_X1, d.Y_FR9_DIV_Y1, d.FT1_CUT_Y0, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["accent_slate"], col)
    _add_box_in("Roof_Chhat_WingD1_W", 0.0, d.FT1_CUT_X0, d.FT1_CUT_Y0, d.Y_FR8_SOUTH_WALL0, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["accent_slate"], col)
    _add_box_in("Roof_Chhat_WingD1_E", d.FT1_CUT_X1, d.X_FR9_POCKET_X1, d.FT1_CUT_Y0, d.Y_FR8_SOUTH_WALL0, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["accent_slate"], col)
    # Wing D2 ([F-R9S] Store Room, 0..137, 106..202)
    _add_box_in("Roof_Chhat_WingD2_Store", 0.0, d.X_IW10_END, d.Y_FR9S_FRONT_Y0, d.Y_FR9_DIV_Y1, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["accent_slate"], col)

    # Upper Chhat Front Screen Parapets: Unified 4'-10" (58.5") screen across ALL stepped front wings ([F-R9S], [F-R9], [F-L1], [F-R8])
    # Hides 100% of Solar PV (max ridge 3'-8") & roof gear from View 1 & View 5 with matching horizontal slate reveals!
    _add_box_in("Roof_Parapet_Front_Master", d.X_FR9_POCKET_X1 - 6.0, d.X_OW2_OUT, 277.0, 283.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 56.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_Front_Reveal1", d.X_FR9_POCKET_X1 - 6.2, d.X_OW2_OUT + 0.2, 276.7, 277.2, d.Z_ROOF_TOP_IN + 20.0, d.Z_ROOF_TOP_IN + 22.0, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_Front_Reveal2", d.X_FR9_POCKET_X1 - 6.2, d.X_OW2_OUT + 0.2, 276.7, 277.2, d.Z_ROOF_TOP_IN + 38.0, d.Z_ROOF_TOP_IN + 40.0, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FrontCap_Master", d.X_FR9_POCKET_X1 - 6.5, d.X_OW2_OUT + 0.5, 276.5, 283.5, d.Z_ROOF_TOP_IN + 56.0, d.Z_ROOF_TOP_IN + 58.5, mats["accent_slate"], col)
    # Unified 4'-10" architectural screen over stepped [F-R9S] & [F-R9] front & side return parapets (matches Master front screen!)
    _add_box_in("Roof_Parapet_FR9S_S", 0.0, d.X_IW10_END, d.Y_FR9S_FRONT_Y0, d.Y_FR9S_FRONT_Y0 + 6.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 56.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_FR9S_Rev1", -0.2, d.X_IW10_END + 0.2, d.Y_FR9S_FRONT_Y0 - 0.3, d.Y_FR9S_FRONT_Y0 + 0.2, d.Z_ROOF_TOP_IN + 20.0, d.Z_ROOF_TOP_IN + 22.0, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FR9S_Rev2", -0.2, d.X_IW10_END + 0.2, d.Y_FR9S_FRONT_Y0 - 0.3, d.Y_FR9S_FRONT_Y0 + 0.2, d.Z_ROOF_TOP_IN + 38.0, d.Z_ROOF_TOP_IN + 40.0, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FR9S_Cap", -0.5, d.X_IW10_END + 0.5, d.Y_FR9S_FRONT_Y0 - 0.5, d.Y_FR9S_FRONT_Y0 + 6.5, d.Z_ROOF_TOP_IN + 56.0, d.Z_ROOF_TOP_IN + 58.5, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FR9S_E", d.X_IW10_END - 6.0, d.X_IW10_END, d.Y_FR9S_FRONT_Y0 + 6.0, d.Y_FR9_DIV_Y1 + 6.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 56.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_FR9S_ECap", d.X_IW10_END - 6.5, d.X_IW10_END + 0.5, d.Y_FR9S_FRONT_Y0 + 6.0, d.Y_FR9_DIV_Y1 + 6.5, d.Z_ROOF_TOP_IN + 56.0, d.Z_ROOF_TOP_IN + 58.5, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FR9P_S", d.X_IW10_END - 6.0, d.X_FR9_POCKET_X1, d.Y_FR9_DIV_Y1, d.Y_FR9_DIV_Y1 + 6.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 56.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_FR9P_Rev1", d.X_IW10_END - 6.2, d.X_FR9_POCKET_X1 + 0.2, d.Y_FR9_DIV_Y1 - 0.3, d.Y_FR9_DIV_Y1 + 0.2, d.Z_ROOF_TOP_IN + 20.0, d.Z_ROOF_TOP_IN + 22.0, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FR9P_Rev2", d.X_IW10_END - 6.2, d.X_FR9_POCKET_X1 + 0.2, d.Y_FR9_DIV_Y1 - 0.3, d.Y_FR9_DIV_Y1 + 0.2, d.Z_ROOF_TOP_IN + 38.0, d.Z_ROOF_TOP_IN + 40.0, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FR9P_Cap", d.X_IW10_END - 6.5, d.X_FR9_POCKET_X1 + 0.5, d.Y_FR9_DIV_Y1 - 0.5, d.Y_FR9_DIV_Y1 + 6.5, d.Z_ROOF_TOP_IN + 56.0, d.Z_ROOF_TOP_IN + 58.5, mats["accent_slate"], col)
    _add_box_in("Roof_Parapet_FR9P_E", d.X_FR9_POCKET_X1 - 6.0, d.X_FR9_POCKET_X1, d.Y_FR9_DIV_Y1 + 6.0, 277.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 56.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_FR9P_ECap", d.X_FR9_POCKET_X1 - 6.5, d.X_FR9_POCKET_X1 + 0.5, d.Y_FR9_DIV_Y1 + 6.0, 277.0, d.Z_ROOF_TOP_IN + 56.0, d.Z_ROOF_TOP_IN + 58.5, mats["accent_slate"], col)
    # Perimeter 14" waterproofing parapets around built Chhat polygon (Wing B West stops @ Y=590" for open 3-turn MS-STAIR roof plaza exit!)
    _add_box_in("Roof_Parapet_West", 0.0, 6.0, d.Y_FR9S_FRONT_Y0 + 6.0, d.Y_IW2_END, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 14.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_WingC_RearL", 6.0, d.X_R5_END, d.Y_IW2_END - 6.0, d.Y_IW2_END, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 14.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_WingB_W", d.X_R5_END, d.X_R5_END + 6.0, d.Y_IW2_END, 590.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 14.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_WingA_S", d.X_FR6_WC_WALL0, d.X_OW2_OUT - 6.0, d.Y_OW1_OUT - 6.0, d.Y_OW1_OUT, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 14.0, mats["stucco_white"], col)
    _add_box_in("Roof_Parapet_East", d.X_OW2_OUT - 6.0, d.X_OW2_OUT, 283.0, d.Y_OW1_OUT, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 14.0, mats["stucco_white"], col)


def _build_ground_floor(mats: dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Build Ground Floor walls, G1 13' pillar-free gate, OW3, R13 flush washroom, doors/windows, flush almirahs, LPG bay."""
    zf = d.Z_GF_FFL_IN
    zt = d.Z_FF_SLAB_BOT_IN

    # --- FRONT STREET LINE OW3 (Y = 0" to 14") ---
    # 1. Left corner wall/pier OW4 at Y=0..14" (stops at Z=144" under Beam_HB1_Front)
    _add_box_in("GF_OW4_FrontPier", 0.0, d.X_OW4_IN, 0.0, d.Y_OW3_IN, 0.0, d.Z_FF_FFL_IN - 18.0, mats["stucco_ivory"], col)

    # 2. OVERRIDE 1: G1 13'-0" wide x 7'-0" high pillar-free MS Gate on far left (X = 14" to 170")
    gx0, gx1 = d.X_G1_START, d.X_G1_END
    gz0, gz1 = d.Z_DRIVE_PORCH_IN, d.Z_DRIVE_PORCH_IN + d.G1_GATE_H_IN  # +1'-0" to +8'-0"
    _add_box_in("G1_Gate_FrameL", gx0, gx0 + 2.5, 5.0, 9.0, gz0, gz1, mats["ms_charcoal"], col)
    _add_box_in("G1_Gate_FrameR", gx1 - 2.5, gx1, 5.0, 9.0, gz0, gz1, mats["ms_charcoal"], col)
    _add_box_in("G1_Gate_FrameB", gx0, gx1, 5.0, 9.0, gz0, gz0 + 2.5, mats["ms_charcoal"], col)
    _add_box_in("G1_Gate_FrameT", gx0, gx1, 5.0, 9.0, gz1 - 2.5, gz1, mats["ms_charcoal"], col)
    # Continuous telescopic 13'-0" horizontal architectural MS/teak slats (ZERO center pillar, ZERO wicket gate)
    for i in range(13):
        sz = gz0 + 4.5 + i * 5.8
        if sz + 3.8 < gz1 - 2.5:
            slat_mat = mats["teak_wood"] if i in (3, 7, 10) else mats["ms_charcoal"]
            _add_box_in(f"G1_Slat_{i}", gx0 + 2.5, gx1 - 2.5, 6.0, 8.0, sz, sz + 3.8, slat_mat, col)

    # 3. OVERRIDE 3: Center 12'-2" OW3 front compound wall (~5'-0" high) flush on Y=0 (ZERO setback, ZERO plants)
    _add_box_in("GF_OW3_CompoundWall", d.X_G1_END, d.X_OW3_WALL_END, 0.0, d.Y_OW3_IN, 0.0, d.OW3_COMPOUND_H_IN, mats["stucco_ivory"], col)
    # Subtle architectural reveal groove strips on OW3 compound wall
    for gz in (18.0, 38.0):
        _add_box_in(f"GF_OW3_Groove_{int(gz)}", d.X_G1_END, d.X_OW3_WALL_END, -0.3, 0.0, gz, gz + 1.2, mats["accent_slate"], col)
    _add_box_in("GF_OW3_CompoundCopingL", d.X_G1_END, 232.0, -0.5, d.Y_OW3_IN + 0.5, d.OW3_COMPOUND_H_IN, d.OW3_COMPOUND_H_IN + 2.0, mats["granite_black"], col)
    _add_box_in("GF_OW3_CompoundCopingC2", 232.0, 241.0, -0.5, d.Y_OW3_IN + 0.5, d.OW3_COMPOUND_H_IN, d.OW3_COMPOUND_H_IN + 2.0, mats["accent_slate"], col)
    _add_box_in("GF_OW3_CompoundCopingR", 241.0, d.X_OW3_WALL_END, -0.5, d.Y_OW3_IN + 0.5, d.OW3_COMPOUND_H_IN, d.OW3_COMPOUND_H_IN + 2.0, mats["granite_black"], col)

    # 4. OVERRIDE 4: Front Right Corner R13 Washroom flush on OW3 (Y=0) & OW2 (X=33'-3"), ZERO plants/G2 gate!
    _add_box_in("GF_R13_FrontWall_OW3", d.X_R12_END, d.X_OW2_OUT, 0.0, d.Y_OW3_IN, 0.0, d.Z_FF_FFL_IN - 18.0, mats["stucco_ivory"], col)
    # Refined contemporary aesthetics on R13 front corner: travertine stone corner pier + horizontal reveal grooves
    _add_box_in("GF_R13_CornerStonePier", d.X_OW2_IN - 4.0, d.X_OW2_OUT + 0.3, -0.5, 1.0, 0.0, d.Z_FF_FFL_IN - 18.0, mats["travertine_stone"], col)
    for gz in (18.0, 38.0, 60.0, 84.0, 108.0, 130.0):
        _add_box_in(f"GF_R13_Groove_{int(gz)}", d.X_R12_END, d.X_OW2_IN - 4.0, -0.3, 0.0, gz, gz + 1.0, mats["accent_slate"], col)
    # IW12 (between R12 Porch and R13 Washroom, with D12 2'-6" door)
    op_d12 = Opening("D12", 40.0, 70.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_y("GF_IW12", d.X_R12_END, d.X_R13_START, d.Y_OW3_IN, d.Y_FRONT_ROW_END, d.Z_DRIVE_PORCH_IN, zt, [op_d12], mats["stucco_ivory"], col)
    _add_door_assembly_y("D12", op_d12, 0.5 * (d.X_R12_END + d.X_R13_START), mats, col)

    # --- OUTER WALLS OW4 (Left X=0..14"), OW2 (Right X=385..399"), OW1 (Rear Y=706..720") ---
    _build_wall_y("GF_OW4", 0.0, d.X_OW4_IN, d.Y_OW3_IN, d.Y_BACK_END, 0.0, zt, [], mats["stucco_ivory"], col)
    op_d8 = Opening("D8", 358.0, 394.0, zf, zf + d.DOOR_H_IN, "door")  # Only garden access from R8 (FLAT +1'-0", ZERO steps!)
    op_r13_vent = Opening("V_R13", 40.0, 64.0, zf + d.VENT_SILL_IN, zf + d.VENT_SILL_IN + d.VENT_H_IN, "vent")
    # Opposite-side room exhaust cores along OW2 Garden side (never neighbor walls OW1/OW4!)
    op_ex_r13 = Opening("EX_R13", 82.0, 92.0, zf + 92.0, zf + 102.0, "vent")
    op_ex_r11 = Opening("EX_R11", 262.0, 272.0, zf + 110.0, zf + 120.0, "vent")
    op_ex_r7d = Opening("EX_R7D", 436.0, 443.0, zf + 123.0, zf + 130.0, "vent")
    op_ex_r8 = Opening("EX_R8", 448.0, 456.0, zf + 110.0, zf + 118.0, "vent")
    op_ex_r6 = Opening("EX_R6", 502.0, 512.0, zf + 110.0, zf + 120.0, "vent")  # Clear of IW2 Alm_R6 (Y=469..493")!
    op_ex_r2d = Opening("EX_R2D", 630.0, 638.0, zf + 121.0, zf + 129.0, "vent")
    op_ex_r3 = Opening("EX_R3", 660.0, 670.0, zf + 91.0, zf + 101.0, "vent")
    _build_wall_y(
        "GF_OW2",
        d.X_OW2_IN,
        d.X_OW2_OUT,
        d.Y_OW3_IN,
        d.Y_BACK_END,
        0.0,
        zt,
        [op_r13_vent, op_ex_r13, op_ex_r11, op_d8, op_ex_r7d, op_ex_r8, op_ex_r6, op_ex_r2d, op_ex_r3],
        mats["stucco_ivory"],
        col,
    )
    _add_door_assembly_y("D8", op_d8, 0.5 * (d.X_OW2_IN + d.X_OW2_OUT), mats, col)
    # Flush Kota stone threshold plate + weather chajja above D8 (ZERO steps!)
    _add_box_in("D8_Flush_Threshold", d.X_OW2_OUT, d.X_OW2_OUT + 24.0, 354.0, 398.0, 0.0, d.Z_GARDEN_FFL_IN + 0.4, mats["kota_stone"], col)
    _add_box_in("D8_Chajja", d.X_OW2_OUT, d.X_OW2_OUT + 12.0, 354.0, 398.0, zf + d.DOOR_H_IN, zf + d.DOOR_H_IN + 3.0, mats["accent_slate"], col)
    _add_window_assembly_y("V_R13", op_r13_vent, 0.5 * (d.X_OW2_IN + d.X_OW2_OUT), d.OUTER_WALL_IN, mats, col)

    # Rear wall OW1 (Y=706..720"): 100% solid blind wall (neighboring plot on backside -> ZERO windows!)
    _build_wall_x("GF_OW1", 0.0, d.X_OW2_OUT, d.Y_BACK_END, d.Y_OW1_OUT, 0.0, zt, [], mats["stucco_ivory"], col)

    # --- RECESSED FRONT WALL IW5 (Y=106..115", R10 Study & R11 Drawing set back 7'-8" behind OW3; also shared with R13) ---
    op_w6 = Opening("W6", 142.0, 184.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_d10 = Opening("D10", 192.0, 228.0, zf, zf + d.DOOR_H_IN, "door")
    op_d11 = Opening("D11", 243.0, 279.0, zf, zf + d.DOOR_H_IN, "door")
    op_w7 = Opening("W7", 283.0, 313.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_d14 = Opening("D14", 338.0, 368.0, zf, zf + d.DOOR_H_IN, "door")  # Attached R13 Washroom door inside R11
    _build_wall_x("GF_IW5", d.X_R12_START, d.X_OW2_IN, d.Y_FRONT_ROW_END, d.Y_IW5_END, d.Z_DRIVE_PORCH_IN, zt, [op_w6, op_d10, op_d11, op_w7, op_d14], mats["stucco_ivory"], col)
    _add_window_assembly_x("W6", op_w6, 0.5 * (d.Y_FRONT_ROW_END + d.Y_IW5_END), d.INNER_WALL_IN, mats, col)
    _add_door_assembly_x("D10", op_d10, 0.5 * (d.Y_FRONT_ROW_END + d.Y_IW5_END), mats, col)
    _add_door_assembly_x("D11", op_d11, 0.5 * (d.Y_FRONT_ROW_END + d.Y_IW5_END), mats, col)
    _add_window_assembly_x("W7", op_w7, 0.5 * (d.Y_FRONT_ROW_END + d.Y_IW5_END), d.INNER_WALL_IN, mats, col)
    _add_door_assembly_x("D14", op_d14, 0.5 * (d.Y_FRONT_ROW_END + d.Y_IW5_END), mats, col)

    # --- INNER WALLS ALONG Y ---
    # IW10 (between R9/R7 and R10/R8): Y=115..460" (ONLY 1 driveway door: D9 to R8 Middle Hall; D13 removed per user!)
    op_w5 = Opening("W5", 146.0, 194.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_d9 = Opening("D9", 290.0, 324.0, zf, zf + d.DOOR_H_IN, "door")  # Single driveway entry door cleanly inside R9!
    op_o2 = Opening("O2", 398.0, 440.0, zf, zf + d.DOOR_H_IN, "arch")
    _build_wall_y("GF_IW10", d.X_R7_END, d.X_IW10_END, d.Y_IW5_END, d.Y_R8_END, d.Z_DRIVE_PORCH_IN, zt, [op_w5, op_d9, op_o2], mats["stucco_ivory"], col)
    _add_window_assembly_y("W5", op_w5, 0.5 * (d.X_R7_END + d.X_IW10_END), d.INNER_WALL_IN, mats, col)
    _add_door_assembly_y("D9", op_d9, 0.5 * (d.X_R7_END + d.X_IW10_END), mats, col)

    # IW11 (between R10 & R11)
    _build_wall_y("GF_IW11", d.X_R10_END, d.X_R11_START, d.Y_IW5_END, d.Y_MID_FRONT_END, zf, zt, [], mats["interior_wall"], col)
    # R11 Drawing Room Flush Almirah (6'-0" x 2'-0" x 10'-0" H, 4.5" cheek walls)
    _add_flush_almirah("Alm_R11", d.X_R11_START, d.X_R11_START + 24.0, 160.0, 232.0, zf, "face_east", mats, col)

    # --- WALL IW4 (between R10/R11 and R8 Middle Hall) ---
    op_ex_r10 = Opening("EX_R10", 180.0, 190.0, zf + 110.0, zf + 120.0, "vent")  # Opposite W6, into R8 Hall
    op_o3 = Opening("O3", 283.0, 343.0, zf, zf + d.DOOR_H_IN, "arch")
    _build_wall_x("GF_IW4", d.X_IW10_END, d.X_OW2_IN, d.Y_MID_FRONT_END, d.Y_IW4_END, zf, zt, [op_ex_r10, op_o3], mats["interior_wall"], col)

    # --- R7 KITCHEN SOUTH WALL (Y=325..334") with W4 (4'-0"), 6" Chimney Vent Core (CHIM_GF at X=116..124) & Under-Slab LPG Bay ---
    op_w4 = Opening("W4", 66.0, 114.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_chim_gf = Opening("CHIM_GF", 115.0, 123.0, zf + 90.0, zf + 98.0, "vent")  # Clear of 3-turn stair in NE corner!
    _build_wall_x("GF_R7_South", d.X_OW4_IN, d.X_R7_END, d.Y_R9_END, d.Y_R7_SOUTH_WALL_END, d.Z_DRIVE_PORCH_IN, zt, [op_w4, op_chim_gf], mats["stucco_ivory"], col)
    _add_window_assembly_x("W4", op_w4, 0.5 * (d.Y_R9_END + d.Y_R7_SOUTH_WALL_END), d.INNER_WALL_IN, mats, col, add_chajja=True, chajja_dir=-1.0)
    # R7 Under-Slab LPG Bay (3'-0" W x 2'-0" D x 2'-8" H, 4.5" brick inside, opens ONLY outside)
    _add_under_slab_lpg_bay("LPG_R7", 24.0, 60.0, d.Y_R9_END, d.Y_R7_SOUTH_WALL_END, zf, mats, col)

    # --- WALL IW2 (between R7/R8 and R4/ex-R5/R6) ---
    # ex-R5 (X=167..232") is 100% OPEN to R8 Middle Hall with ZERO walls/piers in between!
    # Above Z=132" (10'-0" POP ceiling), concealed RCC drop beam carries FF_IW2 above.
    _build_wall_x("GF_IW2_West", d.X_OW4_IN, d.X_R5_START, d.Y_R8_END, d.Y_IW2_END, zf, zt, [], mats["interior_wall"], col)
    _add_box_in("GF_IW2_OpenSpan_Header", d.X_R5_START, d.X_R5_END, d.Y_R8_END, d.Y_IW2_END, zf + d.POP_CLEAR_H_IN, zt, mats["interior_wall"], col)
    # D7 reverted to original X=248..284" so Alm_R6 sits cleanly on IW2 East (X=305..383") with zero blockage!
    op_d7 = Opening("D7", 248.0, 284.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_x("GF_IW2_East", d.X_R5_END, d.X_OW2_IN, d.Y_R8_END, d.Y_IW2_END, zf, zt, [op_d7], mats["interior_wall"], col)
    _add_door_assembly_x("D7", op_d7, 0.5 * (d.Y_R8_END + d.Y_IW2_END), mats, col)

    # --- BEDROOMS & EX-R5 PASSAGE WALLS (R4, ex-R5 Lobby, R6) ---
    op_d6 = Opening("D6", 475.0, 511.0, zf, zf + d.DOOR_H_IN, "door")
    op_ex_r4 = Opening("EX_R4", 545.0, 555.0, zf + 110.0, zf + 120.0, "vent")  # Opposite W1, vents into ex-R5 Lobby
    _build_wall_y("GF_Wall_R4_R5", d.X_R4_END, d.X_R5_START, d.Y_IW2_END, d.Y_BED_END, zf, zt, [op_d6, op_ex_r4], mats["interior_wall"], col)
    _add_door_assembly_y("D6", op_d6, 0.5 * (d.X_R4_END + d.X_R5_START), mats, col)
    _build_wall_y("GF_Wall_R5_R6", d.X_R5_END, d.X_R6_START, d.Y_IW2_END, d.Y_BED_END, zf, zt, [], mats["interior_wall"], col)

    # Flush Almirahs: R4 (8'-6" on IW2 clear of D6) + R6 reverted to original IW2 position (6'-6" east of D7)
    _add_flush_almirah("Alm_R4", 16.0, 118.0, d.Y_IW2_END, d.Y_IW2_END + 24.0, zf, "face_north", mats, col)
    _add_flush_almirah("Alm_R6", 305.0, 383.0, d.Y_IW2_END, d.Y_IW2_END + 24.0, zf, "face_north", mats, col)

    # R9 Driveway 3-Turn Staircase (4 Flights, 20 x 7.5" risers, starts adjacent to W4 Kitchen Window!)
    # Leaves 17'-8" x 9'-6" (Y=14..226") clear front car parking + 30" right aisle (X=98..128") to D9!
    riser_gf = (d.Z_FF_FFL_IN - zf) / 20.0  # 7.50" comfortable riser
    z_l1 = zf + 5 * riser_gf     # +4'-1.5" (49.5")
    z_l2 = zf + 9 * riser_gf     # +6'-7.5" (79.5")
    z_l3 = zf + 14 * riser_gf    # +9'-9.0" (117.0" -> 6'-1" clear above LPG_R7!)

    # Flight 1: 5 risers climbing South from adjacent to W4 (X=68..98", Y=294->256")
    for i in range(5):
        tz = zf + (i + 1) * riser_gf
        ty1 = d.DRV_STAIR_Y_N0 - i * 7.6
        _add_box_in(f"Drv_StairF1_{i}", d.DRV_STAIR_X_E0, d.DRV_STAIR_X_E1, ty1 - 8.5, ty1, tz - 2.0, tz, mats["granite_black"], col)
    # Turn 1 / Landing 1 (SE corner, X=68..98", Y=226..256", Z=49.5")
    _add_box_in("Drv_Stair_Land1", d.DRV_STAIR_X_E0, d.DRV_STAIR_X_E1, d.DRV_STAIR_Y_S0, d.DRV_STAIR_Y_S1, z_l1 - 3.0, z_l1, mats["ms_charcoal"], col)

    # Flight 2: 4 risers climbing West (X=68->44", Y=226..256")
    for i in range(4):
        tz = z_l1 + (i + 1) * riser_gf
        tx1 = d.DRV_STAIR_X_E0 - i * 6.0
        _add_box_in(f"Drv_StairF2_{i}", tx1 - 7.5, tx1, d.DRV_STAIR_Y_S0, d.DRV_STAIR_Y_S1, tz - 2.0, tz, mats["granite_black"], col)
    # Turn 2 / Landing 2 (SW corner, X=14..44", Y=226..256", Z=79.5")
    _add_box_in("Drv_Stair_Land2", d.DRV_STAIR_X_W0, d.DRV_STAIR_X_W1, d.DRV_STAIR_Y_S0, d.DRV_STAIR_Y_S1, z_l2 - 3.0, z_l2, mats["ms_charcoal"], col)

    # Flight 3: 5 risers climbing North along OW4 (X=14..44", Y=256->294")
    for i in range(5):
        tz = z_l2 + (i + 1) * riser_gf
        ty0 = d.DRV_STAIR_Y_S1 + i * 7.6
        _add_box_in(f"Drv_StairF3_{i}", d.DRV_STAIR_X_W0, d.DRV_STAIR_X_W1, ty0, ty0 + 8.5, tz - 2.0, tz, mats["granite_black"], col)
    # Turn 3 / Landing 3 (NW corner above LPG_R7, X=14..44", Y=294..324", Z=117.0")
    _add_box_in("Drv_Stair_Land3", d.DRV_STAIR_X_W0, d.DRV_STAIR_X_W1, d.DRV_STAIR_Y_N0, d.DRV_STAIR_Y_N1, z_l3 - 3.0, z_l3, mats["ms_charcoal"], col)

    # Flight 4: 6 risers climbing East onto F-T1 Open Terrace (X=44->94", Y=294..324") -> +13'-6"
    for i in range(6):
        tz = z_l3 + (i + 1) * riser_gf
        tx0 = d.DRV_STAIR_X_W1 + i * 8.33
        _add_box_in(f"Drv_StairF4_{i}", tx0, tx0 + 9.2, d.DRV_STAIR_Y_N0, d.DRV_STAIR_Y_N1, tz - 2.0, tz, mats["granite_black"], col)

    # Steel corner support columns & clean inner-well handrails
    for px_p, py_p, pz_top in (
        (d.DRV_STAIR_X_E1 - 2.0, d.DRV_STAIR_Y_S0, z_l1 - 3.0),
        (d.DRV_STAIR_X_E0, d.DRV_STAIR_Y_S0, z_l1 - 3.0),
        (d.DRV_STAIR_X_W1 - 2.0, d.DRV_STAIR_Y_S0, z_l2 - 3.0),
        (d.DRV_STAIR_X_W1 - 2.0, d.DRV_STAIR_Y_N0, z_l3 - 3.0),
        (d.DRV_STAIR_X_E1 - 5.5, d.DRV_STAIR_Y_N0, d.Z_FF_SLAB_BOT_IN),
    ):
        _add_box_in(f"Drv_Stair_Post_{int(px_p)}_{int(py_p)}", px_p, px_p + 2.0, py_p, py_p + 2.0, zf, pz_top, mats["ms_charcoal"], col)
    # Continuous perimeter guard rails on inner stairwell core (X=44..68", Y=256..294") & Flight 1 outer edge
    _add_box_in("Drv_Stair_CorePost_SE", d.DRV_STAIR_X_E0 - 1.5, d.DRV_STAIR_X_E0, d.DRV_STAIR_Y_S1, d.DRV_STAIR_Y_S1 + 1.5, z_l1, z_l1 + 34.0, mats["ms_charcoal"], col)
    _add_box_in("Drv_Stair_CorePost_SW", d.DRV_STAIR_X_W1, d.DRV_STAIR_X_W1 + 1.5, d.DRV_STAIR_Y_S1, d.DRV_STAIR_Y_S1 + 1.5, z_l2, z_l2 + 34.0, mats["ms_charcoal"], col)
    _add_box_in("Drv_Stair_CorePost_NW", d.DRV_STAIR_X_W1, d.DRV_STAIR_X_W1 + 1.5, d.DRV_STAIR_Y_N0 - 1.5, d.DRV_STAIR_Y_N0, z_l3, z_l3 + 34.0, mats["ms_charcoal"], col)
    _add_box_in("Drv_Stair_F1_OuterRail", d.DRV_STAIR_X_E1 - 1.5, d.DRV_STAIR_X_E1, d.DRV_STAIR_Y_S0, d.DRV_STAIR_Y_N0, z_l1 + 28.0, z_l1 + 30.0, mats["ms_charcoal"], col)
    _add_box_in("Drv_Stair_F1_OuterPost", d.DRV_STAIR_X_E1 - 1.5, d.DRV_STAIR_X_E1, d.DRV_STAIR_Y_N0 - 1.5, d.DRV_STAIR_Y_N0, zf, z_l1 + 30.0, mats["ms_charcoal"], col)

    # --- BACK ROW WALL IW1 & R1/R2/R3 DIVIDERS ---
    op_d2 = Opening("D2", 24.0, 54.0, zf, zf + d.DOOR_H_IN, "door")
    op_w1 = Opening("W1", 104.0, 140.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_d5 = Opening("D5", 175.0, 223.0, zf, zf + d.DOOR_H_IN, "door")  # Wide 4'-0" door in place of ex-R5 to R2 Back Lobby!
    op_w3 = Opening("W3", 252.0, 300.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_d4 = Opening("D4", 340.0, 370.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_x("GF_IW1", d.X_OW4_IN, d.X_OW2_IN, d.Y_BED_END, d.Y_IW1_END, zf, zt, [op_d2, op_w1, op_d5, op_w3, op_d4], mats["interior_wall"], col)
    _add_door_assembly_x("D5_Wide", op_d5, 0.5 * (d.Y_BED_END + d.Y_IW1_END), mats, col)

    op_ex_r1 = Opening("EX_R1", 636.0, 646.0, zf + 91.0, zf + 101.0, "vent")  # Into R2 utility (never OW4 neighbor!)
    op_d1 = Opening("D1", 660.0, 690.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_y("GF_Wall_R1_R2", d.X_R1_END, d.X_R2_START, d.Y_IW1_END, d.Y_BACK_END, zf, zt, [op_ex_r1, op_d1], mats["interior_wall"], col)
    op_d3 = Opening("D3", 660.0, 690.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_y("GF_Wall_R2_R3", d.X_R2_END, d.X_R3_START, d.Y_IW1_END, d.Y_BACK_END, zf, zt, [op_d3], mats["interior_wall"], col)
    # Rain-shield Chhajja (3'-8" x 3'-2") over R2 Washing Machine niche (X=232..276, Y=668..706") right beside R3 plumbing!
    _add_box_in("R2_WM_Chajja", 232.0, 276.0, 668.0, d.Y_BACK_END, zf + 82.0, zf + 85.0, mats["accent_slate"], col)


def _build_first_floor(mats: dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Build Active G+1 build synced w/ PDF Page 2 (F-R9S, F-R9, F-R7, F-R8, F-R6D, F-R6), F-P3 railing & interior MS-STAIR."""
    zf = d.Z_FF_FFL_IN
    zt = d.Z_ROOF_BOT_IN

    # --- F-P3: 3'-6" (42") TEAK/WPC & CHARCOAL MS RAILING along front of F-T1 Open Front Terrace ---
    _add_box_in("FP3_Curb", 0.0, d.X_OW2_OUT, 0.0, 6.0, zf + 0.5, zf + 6.0, mats["accent_slate"], col)
    _add_box_in("FP3_BotRail", 2.0, d.X_OW2_OUT - 2.0, 2.4, 4.0, zf + 6.5, zf + 8.0, mats["ms_charcoal"], col)
    _add_box_in("FP3_SubTopRail", 2.0, d.X_OW2_OUT - 2.0, 2.2, 4.2, zf + 38.8, zf + 40.3, mats["ms_charcoal"], col)
    _add_box_in("FP3_WoodHandrail", 1.5, d.X_OW2_OUT - 1.5, 1.5, 4.9, zf + 40.3, zf + 42.0, mats["teak_wood"], col)
    n_panels = 8
    step_x = (d.X_OW2_OUT - 4.0) / n_panels
    for i in range(n_panels + 1):
        px = 2.0 + i * step_x
        _add_box_in(f"FP3_Post_{i}", px - 0.9, px + 0.9, 2.1, 4.3, zf + 6.0, zf + 40.3, mats["ms_charcoal"], col)
        if i < n_panels:
            for si in range(5):
                sz = zf + 9.8 + si * 5.8
                _add_box_in(f"FP3_TeakSlat_{i}_{si}", px + 0.9, px + step_x - 0.9, 2.6, 3.8, sz, sz + 3.6, mats["teak_wood"], col)

    # Interior Stairwell Safety Guardrail inside [F-R9] along South & East edges of R9 cutout (X=14..98, Y=256..324)
    _add_box_in("FR9_CutBotRail_S", d.FT1_CUT_X0, d.FT1_CUT_X1 + 1.0, d.FT1_CUT_Y0 - 1.5, d.FT1_CUT_Y0 + 0.5, zf + 0.5, zf + 4.0, mats["ms_charcoal"], col)
    _add_box_in("FR9_CutTopRail_S", d.FT1_CUT_X0, d.FT1_CUT_X1 + 1.0, d.FT1_CUT_Y0 - 1.8, d.FT1_CUT_Y0 + 0.8, zf + 38.0, zf + 40.0, mats["teak_wood"], col)
    for px_p in (d.FT1_CUT_X0 + 2.0, 0.5 * (d.FT1_CUT_X0 + d.FT1_CUT_X1), d.FT1_CUT_X1):
        _add_box_in(f"FR9_CutPost_{int(px_p)}", px_p - 0.8, px_p + 0.8, d.FT1_CUT_Y0 - 1.0, d.FT1_CUT_Y0 + 0.6, zf + 4.0, zf + 38.0, mats["ms_charcoal"], col)

    # Perimeter 1F Terrace Parapets (F-T1 West/East front + Rear Open Terrace FUT-R1..R5, 36" H w/ black granite cap)
    _add_box_in("FF_Parapet_West_Front", 0.0, 9.0, 6.0, d.Y_FR9S_FRONT_Y0, zf, zf + 36.0, mats["stucco_ivory"], col)
    _add_box_in("FF_Parapet_East_Front", d.X_OW2_OUT - 9.0, d.X_OW2_OUT, 6.0, d.Y_FR8_SOUTH_WALL0, zf, zf + 36.0, mats["stucco_ivory"], col)
    _add_box_in("FF_Parapet_Rear_Open", d.X_OW4_IN, d.MS_STAIR_LAND_X0, d.Y_OW1_OUT - 9.0, d.Y_OW1_OUT, zf, zf + 36.0, mats["stucco_ivory"], col)
    _add_box_in("FF_Parapet_West_Cap", -0.5, 9.5, 5.5, d.Y_FR9S_FRONT_Y0, zf + 36.0, zf + 38.0, mats["granite_black"], col)
    _add_box_in("FF_Parapet_East_Cap", d.X_OW2_OUT - 9.5, d.X_OW2_OUT + 0.5, 5.5, d.Y_FR8_SOUTH_WALL0 + 0.5, zf + 36.0, zf + 38.0, mats["granite_black"], col)

    # --- EXTERIOR PERIMETER FULL-HEIGHT BUILT WALLS ---
    # OW4 (West boundary: blind Y=106..469" built wing + low terrace parapet rear 469..720")
    _build_wall_y("FF_OW4_Built", 0.0, d.X_OW4_IN, d.Y_FR9S_FRONT_Y0, d.Y_IW2_END, zf, zt, [], mats["stucco_ivory"], col)
    _add_box_in("FF_OW4_RearParapet", 0.0, d.X_OW4_IN, d.Y_IW2_END, d.Y_OW1_OUT, zf, zf + 36.0, mats["stucco_ivory"], col)
    # OW1 (Rear boundary: built only at [F-R6] WC Core X=308.5..399", blind neighbor boundary!)
    _build_wall_x("FF_OW1_WC", d.X_FR6_WC_WALL0, d.X_OW2_OUT, d.Y_FR6_WC_END, d.Y_OW1_OUT, zf, zt, [], mats["stucco_ivory"], col)
    # OW2 (East Garden boundary: built along [F-R8] + [F-R6D] + [F-R6] Y=283..706")
    # F-W4 centered at Y=328..376" so [F-R8] Master Bed headboard on OW2 (Y=383..449") gets a solid quiet backing wall!
    op_fw4 = Opening("F-W4", 328.0, 376.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_ex_r8 = Opening("EX_FR8", 412.0, 422.0, zf + 110.0, zf + 120.0, "vent")
    op_ex_r6b = Opening("EX_FR6_Bath", 556.0, 580.0, zf + d.VENT_SILL_IN, zf + d.VENT_SILL_IN + d.VENT_H_IN, "vent")
    op_fv_wc = Opening("F-V_WC_OW2", 652.0, 676.0, zf + d.VENT_SILL_IN, zf + d.VENT_SILL_IN + d.VENT_H_IN, "vent")
    _build_wall_y("FF_OW2_East", d.X_OW2_IN, d.X_OW2_OUT, d.Y_FR8_SOUTH_WALL0, d.Y_BACK_END, zf, zt, [op_fw4, op_ex_r8, op_ex_r6b, op_fv_wc], mats["stucco_ivory"], col)
    _add_window_assembly_y("F-W4", op_fw4, 0.5 * (d.X_OW2_IN + d.X_OW2_OUT), d.OUTER_WALL_IN, mats, col)
    _add_window_assembly_y("F-V_WC_OW2", op_fv_wc, 0.5 * (d.X_OW2_IN + d.X_OW2_OUT), d.OUTER_WALL_IN, mats, col)

    # --- [F-R9S] STORE ROOM (X=14..128", Y=115..193", 4.5" AAC over G0 R9) ---
    # Front wall F-C4C5 (Y=106..115") with F-V3 ventilator & LPG-1F outdoor walled bay!
    op_fv3 = Opening("F-V3", 68.0, 102.0, zf + d.VENT_SILL_IN, zf + d.VENT_SILL_IN + d.VENT_H_IN, "vent")
    _build_wall_x("FF_FR9S_Front_FC4C5", d.X_OW4_IN, d.X_IW10_END, d.Y_FR9S_FRONT_Y0, d.Y_FR9S_START, zf, zt, [op_fv3], mats["stucco_white"], col)
    _add_window_assembly_x("F-V3", op_fv3, 0.5 * (d.Y_FR9S_FRONT_Y0 + d.Y_FR9S_START), d.INNER_WALL_IN, mats, col)
    _add_under_slab_lpg_bay("LPG_FR7", 18.0, 54.0, d.Y_FR9S_FRONT_Y0, d.Y_FR9S_START, zf, mats, col)
    # F-IW12 Store/Stair Divider (Y=193..202") with F-D10 (2'-6") + F-IW10 East Wall (X=128..137", Y=115..234") with F-W1B (3'-0")
    op_fd10 = Opening("F-D10", 82.0, 112.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_x("FF_IW12_StoreDiv", d.X_OW4_IN, d.X_FR9_END, d.Y_FR9_DIV_Y0, d.Y_FR9_DIV_Y1, zf, zt, [op_fd10], mats["interior_wall"], col)
    _add_door_assembly_x("F-D10", op_fd10, 0.5 * (d.Y_FR9_DIV_Y0 + d.Y_FR9_DIV_Y1), mats, col)
    op_fw1b = Opening("F-W1B", 202.0, 226.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    _build_wall_y("FF_IW10_FR9S_East", d.X_FR9_END, d.X_IW10_END, d.Y_FR9S_START, 234.0, zf, zt, [op_fw1b], mats["stucco_white"], col)
    _add_window_assembly_y("F-W1B", op_fw1b, 0.5 * (d.X_FR9_END + d.X_IW10_END), d.INNER_WALL_IN, mats, col)
    # [F-R9] Pocket East/South walls: South wall (X=137..185", Y=228..234") opens via exterior F-D11 (3'-0") straight to F-T1 / FUT-R10!
    op_fd11 = Opening("F-D11", d.FD11_DOOR_X0, d.FD11_DOOR_X1, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_x("FF_FR9_Pocket_S", d.X_IW10_END, d.X_FR9_POCKET_X1, 228.0, 234.0, zf, zt, [op_fd11], mats["stucco_white"], col)
    _add_door_assembly_x("F-D11", op_fd11, 231.0, mats, col)
    _add_box_in("FD11_Chajja", d.FD11_DOOR_X0 - 4.0, d.FD11_DOOR_X1 + 4.0, 218.0, 228.0, zf + d.DOOR_H_IN, zf + d.DOOR_H_IN + 3.0, mats["accent_slate"], col)
    _build_wall_y("FF_FR9_Pocket_E", d.X_FR8_GALLERY_WALL0, d.X_FR9_POCKET_X1, 234.0, d.Y_FR8_SOUTH_WALL0, zf, zt, [], mats["stucco_white"], col)

    # --- [F-R7] 1F KITCHEN (X=14..128", Y=334..460") ---
    op_fw3 = Opening("F-W3", 54.0, 102.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    _build_wall_x("FF_IW7_KitSouth", d.X_OW4_IN, d.X_IW10_END, d.Y_R9_END, d.Y_R7_SOUTH_WALL_END, zf, zt, [op_fw3], mats["stucco_white"], col)
    _add_window_assembly_x("F-W3", op_fw3, 0.5 * (d.Y_R9_END + d.Y_R7_SOUTH_WALL_END), d.INNER_WALL_IN, mats, col)
    op_fd4 = Opening("F-D4", 390.0, 426.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_y("FF_IW10_FR7_Gallery", d.X_R7_END, d.X_IW10_END, d.Y_R7_SOUTH_WALL_END, d.Y_R8_END, zf, zt, [op_fd4], mats["interior_wall"], col)
    _add_door_assembly_y("F-D4", op_fd4, 0.5 * (d.X_R7_END + d.X_IW10_END), mats, col)

    # --- [F-R8] MASTER SUITE NORTH FACADE F-IW4 (Y=283..292") w/ Clean N-Shaded Wall + F-D7 Slider (262..334") ---
    op_gal_ent = Opening("Gallery_Open", 142.0, 226.0, zf, zf + 96.0, "arch")
    op_fd7 = Opening("F-D7", d.FD7_SLIDER_X0, d.FD7_SLIDER_X1, zf, zf + d.DOOR_H_IN, "slider")
    _build_wall_x("FF_IW4_MasterFront", d.X_IW10_END, d.X_OW2_IN, d.Y_FR8_SOUTH_WALL0, d.Y_FR8_START, zf, zt, [op_gal_ent, op_fd7], mats["stucco_white"], col)
    _add_door_assembly_x("F-D7", op_fd7, 0.5 * (d.Y_FR8_SOUTH_WALL0 + d.Y_FR8_START), mats, col)
    # Contemporary teak louver cladding & travertine lintel West of F-D7 toward OW2 (X=336..385")
    _add_box_in("FR8_WoodBack_E", d.FD7_SLIDER_X1 + 2.0, d.X_OW2_IN, d.Y_FR8_SOUTH_WALL0 - 0.5, d.Y_FR8_SOUTH_WALL0 + 0.1, zf + 1.0, zt - 1.0, mats["ms_charcoal"], col)
    for pi in range(13):
        pz = zf + 2.0 + pi * 11.0
        if pz + 9.6 <= zt - 1.0:
            _add_box_in(f"FR8_WoodClad_E_{pi}", d.FD7_SLIDER_X1 + 2.0, d.X_OW2_IN, d.Y_FR8_SOUTH_WALL0 - 1.0, d.Y_FR8_SOUTH_WALL0 - 0.3, pz, pz + 9.6, mats["teak_wood"], col)
    _add_box_in("FR8_StoneLintel", d.FD7_SLIDER_X0, d.FD7_SLIDER_X1, d.Y_FR8_SOUTH_WALL0 - 0.8, d.Y_FR8_SOUTH_WALL0, zf + d.DOOR_H_IN, zt, mats["travertine_stone"], col)
    # Architectural teak soffit louvers over [F-R9S] & [F-R8] cornice
    for lx in range(188, int(d.X_OW2_IN) - 4, 14):
        _add_box_in(f"Roof_Soffit_Slat_{lx}", float(lx), float(lx) + 3.0, 277.0, 283.0, d.Z_ROOF_BOT_IN - 1.5, d.Z_ROOF_BOT_IN, mats["teak_wood"], col)

    # [F-R8] East Wall F-IW6 (X=232..241" stacked straight on Grid G-C! Y=283..460") w/ F-D5 (3'-0") & 6'-6" Flush Almirah
    op_fd5 = Opening("F-D5", 324.0, 360.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_y("FF_IW6_GalleryWest", d.X_FR8_GALLERY_WALL0, d.X_FR8_START, d.Y_FR8_SOUTH_WALL0, d.Y_R8_END, zf, zt, [op_fd5], mats["stucco_ivory"], col)
    _add_door_assembly_y("F-D5", op_fd5, 0.5 * (d.X_FR8_GALLERY_WALL0 + d.X_FR8_START), mats, col)
    _add_flush_almirah("Alm_FR8", d.X_FR8_START, d.X_FR8_START + 22.0, 380.0, 458.0, zf, "face_east", mats, col)

    # --- F-IW2 DIVIDER (Y=460..469"): F-W2 (4'-0"), F-D8 (3'-0" Flush w/ F-R8 Wall X=196..232" -> FUT-R5!), F-D6 (3'-0" -> [F-R6D]) ---
    op_fw2 = Opening("F-W2", 46.0, 94.0, zf + d.WIN_SILL_IN, zf + d.WIN_SILL_IN + d.WIN_H_IN, "window")
    op_fd8 = Opening("F-D8", 196.0, 232.0, zf, zf + d.DOOR_H_IN, "door")
    op_fd6 = Opening("F-D6", 292.0, 328.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_x("FF_IW2", d.X_OW4_IN, d.X_OW2_IN, d.Y_R8_END, d.Y_IW2_END, zf, zt, [op_fw2, op_fd8, op_fd6], mats["stucco_ivory"], col)
    _add_window_assembly_x("F-W2", op_fw2, 0.5 * (d.Y_R8_END + d.Y_IW2_END), d.INNER_WALL_IN, mats, col)
    _add_door_assembly_x("F-D8", op_fd8, 0.5 * (d.Y_R8_END + d.Y_IW2_END), mats, col)
    _add_door_assembly_x("F-D6", op_fd6, 0.5 * (d.Y_R8_END + d.Y_IW2_END), mats, col)

    # --- [F-R6D] WALK-IN WARDROBE (Y=469..535") & [F-R6] BIG MASTER WASHROOM + WC CORE (Y=539.5..706") ---
    _build_wall_y("FF_IW11_FR6_West", d.X_R5_END, d.X_FR6_START, d.Y_IW2_END, d.Y_FR6_END, zf, zt, [], mats["stucco_ivory"], col)
    op_fd9 = Opening("F-D9", 325.0, 355.0, zf, zf + d.DOOR_H_IN, "door")
    _build_wall_x("FF_IW9_WardrobeBath", d.X_FR6_START, d.X_OW2_IN, d.Y_FR6_WALL_Y0, d.Y_FR6_WALL_Y1, zf, zt, [op_fd9], mats["interior_wall"], col)
    _add_door_assembly_x("F-D9", op_fd9, 0.5 * (d.Y_FR6_WALL_Y0 + d.Y_FR6_WALL_Y1), mats, col)
    op_fv2 = Opening("F-V2", 260.0, 296.0, zf + d.VENT_SILL_IN, zf + d.VENT_SILL_IN + d.VENT_H_IN, "vent")
    _build_wall_x("FF_IW1_FR6_North", d.X_R5_END, d.X_FR6_WC_START, d.Y_FR6_END, d.Y_IW1_END, zf, zt, [op_fv2], mats["stucco_ivory"], col)
    _add_window_assembly_x("F-V2", op_fv2, 0.5 * (d.Y_FR6_END + d.Y_IW1_END), d.INNER_WALL_IN, mats, col)
    _build_wall_y("FF_IW13_WC_West", d.X_FR6_WC_WALL0, d.X_FR6_WC_START, d.Y_IW1_END, d.Y_FR6_WC_END, zf, zt, [], mats["stucco_ivory"], col)

    # --- OTS-R2 SKYLIGHT WELL (X=138..226", Y=642..690" Over R2 Back Lobby): Curb + 12mm Sariya Mesh + E-W Horizontal Slider (Operable From Below!) ---
    _add_box_in("OTS_R2_Curb_W", d.OTS_X0 - 4.0, d.OTS_X0, d.OTS_Y0 - 4.0, d.OTS_Y1 + 4.0, zf, zf + 6.0, mats["stucco_ivory"], col)
    _add_box_in("OTS_R2_Curb_E", d.OTS_X1, d.OTS_X1 + 4.0, d.OTS_Y0 - 4.0, d.OTS_Y1 + 4.0, zf, zf + 6.0, mats["stucco_ivory"], col)
    _add_box_in("OTS_R2_Curb_S", d.OTS_X0, d.OTS_X1, d.OTS_Y0 - 4.0, d.OTS_Y0, zf, zf + 6.0, mats["stucco_ivory"], col)
    _add_box_in("OTS_R2_Curb_N", d.OTS_X0, d.OTS_X1, d.OTS_Y1, d.OTS_Y1 + 4.0, zf, zf + 6.0, mats["stucco_ivory"], col)
    # Welded 12mm MS sariya safety mesh (~6" grid) inside OTS-R2 opening
    for mx in range(int(d.OTS_X0) + 6, int(d.OTS_X1), 6):
        _add_box_in(f"OTS_Sariya_Y_{mx}", mx - 0.3, mx + 0.3, d.OTS_Y0, d.OTS_Y1, zf + 3.0, zf + 3.6, mats["ms_charcoal"], col)
    for my in range(int(d.OTS_Y0) + 6, int(d.OTS_Y1), 6):
        _add_box_in(f"OTS_Sariya_X_{my}", d.OTS_X0, d.OTS_X1, my - 0.3, my + 0.3, zf + 3.3, zf + 3.9, mats["ms_charcoal"], col)
    # 13'-0" E-W GI Guide Tracks (X=22..170") + Polycarbonate/Metal Horizontal Sliding Cover (shown parked West X=24..98" so sky stays visible; pulls shut East to X=94..168" from R2 below!)
    _add_box_in("OTS_SlideTrack_S", 22.0, d.OTS_X1 + 2.0, d.OTS_Y0 - 3.0, d.OTS_Y0 - 0.5, zf + 6.0, zf + 8.5, mats["gi_steel"], col)
    _add_box_in("OTS_SlideTrack_N", 22.0, d.OTS_X1 + 2.0, d.OTS_Y1 + 0.5, d.OTS_Y1 + 3.0, zf + 6.0, zf + 8.5, mats["gi_steel"], col)
    _add_box_in("OTS_Stop_W", 21.0, 23.0, d.OTS_Y0 - 3.0, d.OTS_Y1 + 3.0, zf + 6.0, zf + 10.6, mats["ms_charcoal"], col)
    _add_box_in("OTS_Stop_E", d.OTS_X1 + 1.5, d.OTS_X1 + 3.5, d.OTS_Y0 - 3.0, d.OTS_Y1 + 3.0, zf + 6.0, zf + 10.8, mats["ms_charcoal"], col)
    _add_box_in("OTS_StormLatch_E", d.OTS_X1, d.OTS_X1 + 3.0, 0.5 * (d.OTS_Y0 + d.OTS_Y1) - 3.5, 0.5 * (d.OTS_Y0 + d.OTS_Y1) + 3.5, zf + 8.5, zf + 11.4, mats["ss_brushed"], col)
    _add_box_in("OTS_Slider_Frame", 24.0, 98.0, d.OTS_Y0 - 2.5, d.OTS_Y1 + 2.5, zf + 8.5, zf + 10.2, mats["ms_charcoal"], col)
    _add_box_in("OTS_Slider_Sheet", 26.0, 96.0, d.OTS_Y0 - 0.5, d.OTS_Y1 + 0.5, zf + 9.2, zf + 10.0, mats["glass_frosted"], col)
    # Overhead SS Pull-Link + Soffit Pulley + GF_IW1 Wall Cleat & Lock-Pin Stop near [D2] (keeps R2 aisle 100% head-clear & locks shut in storms!)
    _add_box_in("OTS_PullLink_Top", 97.5, 166.5, d.OTS_Y0 - 2.0, d.OTS_Y0 - 1.0, zf + 7.2, zf + 7.8, mats["ss_brushed"], col)
    _add_box_in("OTS_Soffit_Fairlead", 154.5, 157.5, d.Y_IW1_END + 0.5, d.Y_IW1_END + 3.0, d.Z_FF_SLAB_BOT_IN - 2.5, d.Z_FF_SLAB_BOT_IN, mats["ms_charcoal"], col)
    _add_cylinder_in("OTS_PullCable_Wall", (156.0, d.Y_IW1_END + 1.8, 0.5 * (d.Z_GF_FFL_IN + 58.0 + d.Z_FF_SLAB_BOT_IN)), 0.25, d.Z_FF_SLAB_BOT_IN - (d.Z_GF_FFL_IN + 58.0), mats["ss_brushed"], col)
    _add_box_in("R2_OTS_WallCleat_Plate", 150.0, 162.0, d.Y_IW1_END, d.Y_IW1_END + 0.8, d.Z_GF_FFL_IN + 52.0, d.Z_GF_FFL_IN + 62.0, mats["ms_charcoal"], col)
    _add_box_in("R2_OTS_Cleat_Horn", 153.5, 158.5, d.Y_IW1_END + 0.8, d.Y_IW1_END + 3.8, d.Z_GF_FFL_IN + 56.2, d.Z_GF_FFL_IN + 58.0, mats["ss_brushed"], col)
    _add_box_in("R2_OTS_LatchPin", 155.3, 156.7, d.Y_IW1_END + 1.5, d.Y_IW1_END + 3.2, d.Z_GF_FFL_IN + 58.0, d.Z_GF_FFL_IN + 61.2, mats["brass_lock"], col)

    # --- OPEN 3-TURN (4-FLIGHT) MS-STAIR (1F -> +26'-0" ROOF) ---
    # Steps UP from wide-open [FUT-R5]/[FUT-R2] terrace plaza (X=208..238", Y=626", 0 blocking door/wall!),
    # turns 3x (South -> East -> North -> West) so TOP Flight 4 runs PARALLEL TO F-IW1 (Y=622..650") onto open +26'-0" roof deck!
    _add_box_in("FF_OW1_Stair_Back", d.MS_STAIR_LAND_X0, d.X_FR6_WC_WALL0, d.Y_BACK_END, d.Y_OW1_OUT, zf, d.Z_ROOF_TOP_IN + 14.0, mats["stucco_ivory"], col)
    sz0 = d.Z_FF_FFL_IN
    riser = (d.Z_ROOF_TOP_IN - sz0) / 20.0  # 20 risers x 7.5" = 150"
    # Flight 1 (4 treads + 5th riser climbing South along open West plaza X=208..238", Y=626->676")
    for i in range(4):
        tz = sz0 + (i + 1) * riser
        ty0 = 626.0 + i * 12.5
        _add_box_in(f"MS_Stair_F1_Tread_{i}", d.MS_STAIR_X0, d.MS_STAIR_X0 + 30.0, ty0, ty0 + 13.5, tz - 1.5, tz, mats["ms_charcoal"], col)
    z_l1 = sz0 + 5 * riser  # 199.5"
    _add_box_in("MS_Stair_Land1_SW", d.MS_STAIR_X0, d.MS_STAIR_X0 + 30.0, d.MS_STAIR_Y_F1, d.MS_STAIR_Y_END, z_l1 - 2.0, z_l1, mats["ms_charcoal"], col)
    # Flight 2 (4 treads + 10th riser climbing East along OW1 X=238->276.5", Y=676..706")
    for i in range(4):
        tz = z_l1 + (i + 1) * riser
        tx0 = 238.0 + i * 9.625
        _add_box_in(f"MS_Stair_F2_Tread_{i}", tx0, tx0 + 10.6, d.MS_STAIR_Y_F1, d.MS_STAIR_Y_END, tz - 1.5, tz, mats["ms_charcoal"], col)
    z_l2 = z_l1 + 5 * riser  # 237.0" (+19'-9" -> cleanly spans above 224" INV-BAT-1F!)
    _add_box_in("MS_Stair_Land2_SE", d.MS_STAIR_LAND_X0, d.MS_STAIR_X1, d.MS_STAIR_Y_F1, d.MS_STAIR_Y_END, z_l2 - 2.2, z_l2, mats["ms_charcoal"], col)
    # Flight 3 (3 treads + 14th riser climbing North along F-IW13 Y=676->650", X=276.5..308.5")
    for i in range(3):
        tz = z_l2 + (i + 1) * riser
        ty1 = d.MS_STAIR_Y_F1 - i * 8.667
        _add_box_in(f"MS_Stair_F3_Tread_{i}", d.MS_STAIR_LAND_X0, d.MS_STAIR_X1, ty1 - 9.6, ty1, tz - 1.5, tz, mats["ms_charcoal"], col)
    z_l3 = z_l2 + 4 * riser  # 267.0" (+22'-3")
    _add_box_in("MS_Stair_Land3_NE", d.MS_STAIR_LAND_X0, d.MS_STAIR_X1, d.MS_STAIR_Y_START, 650.0, z_l3 - 2.2, z_l3, mats["ms_charcoal"], col)
    # Flight 4 TOP (5 treads + 20th riser climbing WEST PARALLEL TO F-IW1 along Y=622..650", X=276.5->232.0")
    for i in range(5):
        tz = z_l3 + (i + 1) * riser
        tx1 = d.MS_STAIR_LAND_X0 - i * 8.9
        _add_box_in(f"MS_Stair_F4_Tread_{i}", tx1 - 9.9, tx1, d.MS_STAIR_Y_START, 650.0, tz - 1.5, tz, mats["ms_charcoal"], col)
    # Top Roof Deck (+26'-0", Z=307..312") at X=208..238", Y=590..650" connecting Top Flight 4 seamlessly onto open Wing B roof plaza!
    _add_box_in("MS_Stair_TopRoofDeck", d.MS_STAIR_X0, 238.0, 590.0, 650.0, d.Z_ROOF_BOT_IN, d.Z_ROOF_TOP_IN, mats["stucco_ivory"], col)
    # Support posts (placed away from Step 1 entry X=208", Y=626..656" and away from INV-BAT-1F X=280.5..308.5"!)
    for ptag, px, py, gz0, gz1 in (
        ("SW_Corner", d.MS_STAIR_X0, d.MS_STAIR_Y_END - 2.5, zf, z_l1),
        ("SW_LandN", d.MS_STAIR_X0, d.MS_STAIR_Y_F1, zf, z_l1),
        ("SE_LandW", d.MS_STAIR_LAND_X0, d.MS_STAIR_Y_F1, zf, z_l2),
        ("SE_LandSW", d.MS_STAIR_LAND_X0, d.MS_STAIR_Y_END - 2.5, zf, z_l2),
        ("NE_LandW", d.MS_STAIR_LAND_X0, 648.0, z_l2, d.Z_ROOF_TOP_IN + 42.0),
        ("TopDeck_NW", d.MS_STAIR_X0, 590.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 42.0),
        ("TopDeck_SW", d.MS_STAIR_X0, 648.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 42.0),
        ("TopDeck_Mid", 236.0, 622.0, d.Z_ROOF_TOP_IN, d.Z_ROOF_TOP_IN + 42.0),
    ):
        _add_box_in(f"MS_Post_{ptag}", px, px + 2.2, py, py + 2.2, gz0, gz1, mats["ms_charcoal"], col)
    # Clean 42" top roof guard rails around stair well drop ONLY (keeps X=238", Y=590..622" walk-off plaza 100% OPEN!)
    _add_box_in("MS_RoofGuard_West", d.MS_STAIR_X0, d.MS_STAIR_X0 + 2.0, 590.0, 650.0, d.Z_ROOF_TOP_IN + 40.0, d.Z_ROOF_TOP_IN + 42.0, mats["ms_charcoal"], col)
    _add_box_in("MS_RoofGuard_WestMid", d.MS_STAIR_X0, d.MS_STAIR_X0 + 2.0, 590.0, 650.0, d.Z_ROOF_TOP_IN + 20.0, d.Z_ROOF_TOP_IN + 21.5, mats["ms_charcoal"], col)
    _add_box_in("MS_RoofGuard_F4_S", d.MS_STAIR_X0, d.MS_STAIR_LAND_X0 + 2.0, 648.0, 650.0, d.Z_ROOF_TOP_IN + 40.0, d.Z_ROOF_TOP_IN + 42.0, mats["ms_charcoal"], col)
    _add_box_in("MS_RoofGuard_F4_N", 236.0, d.MS_STAIR_X1, 622.0, 624.0, d.Z_ROOF_TOP_IN + 40.0, d.Z_ROOF_TOP_IN + 42.0, mats["ms_charcoal"], col)
    _add_box_in("MS_RoofGuard_SouthTop", d.MS_STAIR_LAND_X0, d.X_FR6_WC_WALL0, d.Y_OW1_OUT - 2.0, d.Y_OW1_OUT, d.Z_ROOF_TOP_IN + 40.0, d.Z_ROOF_TOP_IN + 42.0, mats["ms_charcoal"], col)
    _add_box_in("MS_RoofGuard_SouthPostE", d.X_FR6_WC_WALL0 - 2.0, d.X_FR6_WC_WALL0, d.Y_OW1_OUT - 2.0, d.Y_OW1_OUT, d.Z_ROOF_TOP_IN + 14.0, d.Z_ROOF_TOP_IN + 42.0, mats["ms_charcoal"], col)
    _add_box_in("MS_RoofGuard_SouthPostW", d.MS_STAIR_LAND_X0, d.MS_STAIR_LAND_X0 + 2.0, d.Y_OW1_OUT - 2.0, d.Y_OW1_OUT, d.Z_ROOF_TOP_IN + 14.0, d.Z_ROOF_TOP_IN + 42.0, mats["ms_charcoal"], col)


def _build_upper_chhat_utilities(mats: dict[str, bpy.types.Material], col: bpy.types.Collection) -> None:
    """Build OHT-1 (SE over [F-R6] WC), SWH-1 (NW over [F-R7]), low MS-STAIR Hatch, and Compact 13-Panel Solar PV Cluster."""
    z_roof = d.Z_ROOF_TOP_IN  # +26'-0" (312")

    # 1. OHT-1 (2,500 L RCC Tank: 5'-6" x 5'-6" x 4'-0" H on SE [F-R6] WC Wet Core / G0 R3 / OW2)
    ped_h = 36.0
    for px in (d.OHT_X0 + 3.0, d.OHT_X1 - 9.0):
        for py in (d.OHT_Y0 + 3.0, d.OHT_Y1 - 9.0):
            _add_box_in(f"OHT1_Leg_{int(px)}_{int(py)}", px, px + 6.0, py, py + 6.0, z_roof, z_roof + ped_h, mats["rcc_concrete"], col)
    _add_box_in("OHT1_PlatformSlab", d.OHT_X0, d.OHT_X1, d.OHT_Y0, d.OHT_Y1, z_roof + ped_h - 4.0, z_roof + ped_h, mats["rcc_concrete"], col)
    _add_box_in("OHT1_Tank_Body", d.OHT_X0, d.OHT_X1, d.OHT_Y0, d.OHT_Y1, z_roof + ped_h, z_roof + ped_h + d.OHT_H_IN, mats["stucco_ivory"], col)
    _add_box_in("OHT1_Tank_Band", d.OHT_X0 - 0.5, d.OHT_X1 + 0.5, d.OHT_Y0 - 0.5, d.OHT_Y1 + 0.5, z_roof + ped_h + d.OHT_H_IN - 4.0, z_roof + ped_h + d.OHT_H_IN, mats["accent_slate"], col)
    z_tank_top = z_roof + ped_h + d.OHT_H_IN
    ox0, ox1 = d.OHT_X0 - 1.5, d.OHT_X1 + 1.5
    oy0, oy1 = d.OHT_Y0 - 1.5, d.OHT_Y1 + 1.5
    arch_mesh = bpy.data.meshes.new("OHT1_Curved_Roof")
    bm = bmesh.new()
    n_seg = 16
    thick = 2.5
    crown = 8.0
    prof_bot = []
    prof_top = []
    for i in range(n_seg + 1):
        u = i / n_seg
        x_in = ox0 + u * (ox1 - ox0)
        dz = crown * (1.0 - (2.0 * u - 1.0) ** 2)
        v_fb = bm.verts.new((in_to_m(x_in), in_to_m(oy0), in_to_m(z_tank_top + dz)))
        v_ft = bm.verts.new((in_to_m(x_in), in_to_m(oy0), in_to_m(z_tank_top + dz + thick)))
        v_bb = bm.verts.new((in_to_m(x_in), in_to_m(oy1), in_to_m(z_tank_top + dz)))
        v_bt = bm.verts.new((in_to_m(x_in), in_to_m(oy1), in_to_m(z_tank_top + dz + thick)))
        prof_bot.append((v_fb, v_bb))
        prof_top.append((v_ft, v_bt))
    for i in range(n_seg):
        fb0, bb0 = prof_bot[i]
        fb1, bb1 = prof_bot[i + 1]
        ft0, bt0 = prof_top[i]
        ft1, bt1 = prof_top[i + 1]
        bm.faces.new((ft0, ft1, bt1, bt0))
        bm.faces.new((fb1, fb0, bb0, bb1))
        bm.faces.new((fb0, fb1, ft1, ft0))
        bm.faces.new((bb1, bb0, bt0, bt1))
    bm.faces.new((prof_bot[0][0], prof_top[0][0], prof_top[0][1], prof_bot[0][1]))
    bm.faces.new((prof_bot[-1][1], prof_top[-1][1], prof_top[-1][0], prof_bot[-1][0]))
    bm.normal_update()
    bm.to_mesh(arch_mesh)
    bm.free()
    for poly in arch_mesh.polygons:
        poly.use_smooth = True
    arch_obj = bpy.data.objects.new("OHT1_Curved_Roof", arch_mesh)
    _link_obj(arch_obj, col)
    _assign_mat(arch_obj, mats["stucco_white"])
    _add_box_in("OHT1_TopLid", d.OHT_X0 + 21.0, d.OHT_X0 + 45.0, d.OHT_Y0 + 21.0, d.OHT_Y0 + 45.0, z_tank_top + crown + 1.5, z_tank_top + crown + 4.0, mats["ms_charcoal"], col)
    # LA Spike at SE OHT-1 -> straight vertical OW2 garden drop to E1 pit!
    _add_cylinder_in("LA_Spike_E1", (d.OHT_X1 - 4.0, d.OHT_Y1 - 4.0, z_tank_top + 26.0), 0.5, 48.0, mats["ss_brushed"], col)

    # 2. Restored Toughened-Glass Sunroof / Skylight over G0 -> 1F Stairwell ([F-R9], X=14..98", Y=256..324")
    # Waterproof 10" raised stucco curb + 12mm sariya burglar mesh + overhanging MS/glass skylight lid (zero rain leak!)
    sx_w, sx_e = d.FT1_CUT_X0, d.FT1_CUT_X1
    sy_s, sy_n = d.FT1_CUT_Y0, d.FT1_CUT_Y1
    _add_box_in("FR9_Sunroof_Curb_W", sx_w - 4.0, sx_w, sy_s - 4.0, sy_n + 4.0, z_roof, z_roof + 10.0, mats["stucco_ivory"], col)
    _add_box_in("FR9_Sunroof_Curb_E", sx_e, sx_e + 4.0, sy_s - 4.0, sy_n + 4.0, z_roof, z_roof + 10.0, mats["stucco_ivory"], col)
    _add_box_in("FR9_Sunroof_Curb_S", sx_w, sx_e, sy_s - 4.0, sy_s, z_roof, z_roof + 10.0, mats["stucco_ivory"], col)
    _add_box_in("FR9_Sunroof_Curb_N", sx_w, sx_e, sy_n, sy_n + 4.0, z_roof, z_roof + 10.0, mats["stucco_ivory"], col)
    for mx in range(int(sx_w) + 8, int(sx_e), 8):
        _add_box_in(f"FR9_Sunroof_SariyaY_{mx}", mx - 0.3, mx + 0.3, sy_s, sy_n, z_roof + 5.0, z_roof + 5.6, mats["ms_charcoal"], col)
    for my in range(int(sy_s) + 8, int(sy_n), 8):
        _add_box_in(f"FR9_Sunroof_SariyaX_{my}", sx_w, sx_e, my - 0.3, my + 0.3, z_roof + 5.3, z_roof + 5.9, mats["ms_charcoal"], col)
    _add_box_in("FR9_Sunroof_Frame", sx_w - 6.0, sx_e + 6.0, sy_s - 6.0, sy_n + 6.0, z_roof + 10.0, z_roof + 12.2, mats["ms_charcoal"], col)
    _add_box_in("FR9_Sunroof_Glass", sx_w - 3.0, sx_e + 3.0, sy_s - 3.0, sy_n + 3.0, z_roof + 12.0, z_roof + 13.2, mats["glass_clear"], col)

    # 3. SWH-1 (300 LPD True South (+Y) at 32 deg): NW over [F-R7] Kitchen (X=18..114", Y=392..456")
    sx0, sx1 = d.SWH_X0, d.SWH_X1
    sy0, sy1 = d.SWH_Y0, d.SWH_Y1
    tube_pitch = math.radians(d.SWH_TILT_DEG)
    drum_y = sy0 + 12.0
    drum_z = z_roof + 38.0
    for lx in (sx0 + 6.0, sx1 - 6.0):
        _add_box_in(f"SWH1_LegN_{int(lx)}", lx - 1.5, lx + 1.5, drum_y - 1.5, drum_y + 1.5, z_roof, drum_z, mats["gi_steel"], col)
        _add_box_in(f"SWH1_LegS_{int(lx)}", lx - 1.5, lx + 1.5, sy1 - 4.5, sy1 - 1.5, z_roof, drum_z - 54.0 * math.sin(tube_pitch), mats["gi_steel"], col)
    _add_box_in("SWH1_LowerBar", sx0 + 4.0, sx1 - 4.0, sy1 - 4.5, sy1 - 1.5, z_roof + 5.0, z_roof + 7.5, mats["gi_steel"], col)
    _add_cylinder_in(
        "SWH1_Drum",
        (0.5 * (sx0 + sx1), drum_y, drum_z),
        9.0,
        sx1 - sx0,
        mats["swh_drum"],
        col,
        rot_euler=(0.0, math.pi * 0.5, 0.0),
    )
    tube_len = 60.0
    half_t = 0.5 * tube_len
    tube_cy = drum_y + half_t * math.cos(tube_pitch)
    tube_cz = drum_z - half_t * math.sin(tube_pitch)
    for i in range(15):
        tx = sx0 + 6.0 + i * ((sx1 - sx0 - 12.0) / 14.0)
        _add_cylinder_in(
            f"SWH1_Tube_{i}",
            (tx, tube_cy, tube_cz),
            1.4,
            tube_len,
            mats["swh_tube"],
            col,
            rot_euler=(math.pi * 0.5 - tube_pitch, 0.0, 0.0),
            segments=12,
        )

    # 4. Compact Single-Cluster 13-Panel Solar PV Array (7.15/7.61 kWp @ 8 deg True South +Y coplanar plane!)
    # Standard Indian 550W/585W TOPCon: 89.7" x 44.65" (7'-6" x 3'-9") -> ONE dense East Chhat cluster over [F-R8]+[F-R6D]+[F-R6 West]!
    tilt_rad = math.radians(d.SOLAR_TILT_DEG)  # 8 deg low-profile coplanar slope
    pw = d.PV_MOD_W_IN   # 44.65"
    pl = d.PV_MOD_L_IN   # 89.69"
    # Continuous sloped plane anchored at South edge Y=555.5" -> Z = z_roof + 6" (max ridge ~43.7" strictly below 58.5" screen parapet!)
    # Leaves Y=555.5..622" completely OPEN roof plaza in front of MS-STAIR top exit!
    y_plane_s = 555.5
    z_plane_s = z_roof + d.SOLAR_RAIL_BASE_IN

    def _plane_z(yc: float) -> float:
        return z_plane_s + (y_plane_s - yc) * math.tan(tilt_rad)

    # Galvanized steel truss legs & longitudinal purlins supporting compact 3-row cluster (Rows 1-2: 142..369.2", Row 3: 233.3..369.2")
    for sy in (294.0, 375.0, 462.0):
        zs = _plane_z(sy)
        _add_box_in(f"Solar_Purlin_Main_{int(sy)}", 142.0, 369.2, sy - 1.2, sy + 1.2, zs - 2.0, zs, mats["gi_steel"], col)
        for sx in (146.0, 236.0, 310.0, 365.0):
            _add_box_in(f"Solar_Leg_{int(sx)}_{int(sy)}", sx - 1.2, sx + 1.2, sy - 1.2, sy + 1.2, z_roof, zs - 1.0, mats["gi_steel"], col)
    zs_r3 = _plane_z(548.0)
    _add_box_in("Solar_Purlin_WingB_548", 233.3, 369.2, 546.8, 549.2, zs_r3 - 2.0, zs_r3, mats["gi_steel"], col)
    for sx in (237.0, 305.0, 365.0):
        _add_box_in(f"Solar_LegB_{int(sx)}_548", sx - 1.2, sx + 1.2, 546.8, 549.2, z_roof, zs_r3 - 1.0, mats["gi_steel"], col)

    # Exact 13 Portrait modules: Rows 1 & 2 (P1..P10 on [F-R8]) + Row 3 (P11, P12, P13 on [F-R6D])!
    pd_proj = pl * math.cos(tilt_rad)   # 87.73"
    gap = 1.0
    pv_3d_list = []
    for r_idx, y_start in enumerate((287.0, 287.0 + pd_proj + gap)):
        for c_idx in range(5):
            x_start = 142.0 + c_idx * (pw + gap)
            pv_3d_list.append((f"R{r_idx+1}_C{c_idx+1}", x_start + 0.5 * pw, y_start + 0.5 * pd_proj, pw, pl))
    y_r3 = 287.0 + 2.0 * (pd_proj + gap)
    for c_idx in range(3):
        x_start = 233.3 + c_idx * (pw + gap)
        pv_3d_list.append((f"R3_C{c_idx+1}", x_start + 0.5 * pw, y_r3 + 0.5 * pd_proj, pw, pl))

    for tag, cx, cy, mod_x, mod_y in pv_3d_list:
        cz = _plane_z(cy)
        fmesh = bpy.data.meshes.new(f"PV_Frame_{tag}")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(in_to_m(mod_x), in_to_m(mod_y), in_to_m(1.6)), verts=bm.verts)
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Euler((-tilt_rad, 0.0, 0.0)).to_matrix())
        bmesh.ops.translate(bm, vec=(in_to_m(cx), in_to_m(cy), in_to_m(cz)), verts=bm.verts)
        bm.normal_update()
        bm.to_mesh(fmesh)
        bm.free()
        fobj = bpy.data.objects.new(f"PV_Frame_{tag}", fmesh)
        _link_obj(fobj, col)
        _assign_mat(fobj, mats["gi_steel"])

        pmesh = bpy.data.meshes.new(f"PV_Cell_{tag}")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(in_to_m(mod_x - 2.0), in_to_m(mod_y - 2.0), in_to_m(0.4)), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(0.0, 0.0, in_to_m(0.8)), verts=bm.verts)
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Euler((-tilt_rad, 0.0, 0.0)).to_matrix())
        bmesh.ops.translate(bm, vec=(in_to_m(cx), in_to_m(cy), in_to_m(cz)), verts=bm.verts)
        bm.normal_update()
        bm.to_mesh(pmesh)
        bm.free()
        pobj = bpy.data.objects.new(f"PV_Cell_{tag}", pmesh)
        _link_obj(pobj, col)
        _assign_mat(pobj, mats["solar_pv"])


def _setup_lighting_and_view1_camera(col: bpy.types.Collection) -> bpy.types.Object:
    """Configure Cycles, physical Multiple-Scattering sky + sun, and elevation cameras."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 96
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8

    # Physical sky (Multiple Scattering in Blender 5.x -- calibrated strength for realistic daylight)
    world = scene.world or bpy.data.worlds.new("Indian_Physical_Sky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.09
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(32.0)
    sky.sun_rotation = math.radians(260.0)  # Bhiwani late-afternoon WNW sun (~260 deg: hits North front + West garden + South PV)
    sky.air_density = 1.15
    sky.aerosol_density = 1.40
    sky.ground_albedo = 0.25
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Color management
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.exposure = -0.8

    # Warm recessed carport & porch soffit downlights (placed clear of F-T1 stairwell cutout X=14..94, Y=256..324)
    for ltag, lx, ly, lz, power in (
        ("Drive_Soffit_1", 70.0, 75.0, 154.0, 140.0),
        ("Drive_Soffit_2", 70.0, 175.0, 154.0, 150.0),
        ("Drive_Soffit_3", 112.0, 285.0, 154.0, 140.0),
        ("Porch_Soffit_1", 215.0, 58.0, 154.0, 110.0),
        ("Porch_Soffit_2", 285.0, 58.0, 154.0, 110.0),
        ("R6_Ceiling_Fill", 320.0, 541.0, 126.0, 220.0),
    ):
        ldata = bpy.data.lights.new(ltag, type="AREA")
        ldata.energy = power
        ldata.color = (1.0, 0.90, 0.76)
        ldata.size = in_to_m(24.0)
        lobj = bpy.data.objects.new(ltag, ldata)
        lobj.location = (in_to_m(lx), in_to_m(ly), in_to_m(lz))
        lobj.rotation_euler = (0.0, 0.0, 0.0)  # Points straight down (-Z)
        _link_obj(lobj, col)

    # View 1 Camera: Front Elevation from across the 15'-0" Dead-End Street looking South (+Y) at North Facade
    cam_data = bpy.data.cameras.new("Cam_View1_Front_Elevation")
    cam_data.lens = 28.0
    cam_data.sensor_width = 36.0
    cam_data.shift_y = 0.01
    cam_obj = bpy.data.objects.new("Cam_View1_Front_Elevation", cam_data)
    _link_obj(cam_obj, col)

    cam_obj.location = (in_to_m(350.0), in_to_m(-740.0), in_to_m(216.0))
    target = Vector((in_to_m(350.0), in_to_m(120.0), in_to_m(216.0)))
    direction = target - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # View 2 Camera: North-West Garden Elevated 3/4 View (West OW2 facade, flat D8 exit, Kitchen Garden, OPEN MS-STAIR, OHT-1 SW, SWH-1 E, Solar)
    cam2_data = bpy.data.cameras.new("Cam_View2_East_Garden")
    cam2_data.lens = 26.0
    cam2_data.sensor_width = 36.0
    cam2_obj = bpy.data.objects.new("Cam_View2_East_Garden", cam2_data)
    _link_obj(cam2_obj, col)
    cam2_obj.location = (in_to_m(960.0), in_to_m(-360.0), in_to_m(360.0))
    target2 = Vector((in_to_m(340.0), in_to_m(340.0), in_to_m(130.0)))
    cam2_obj.rotation_euler = (target2 - cam2_obj.location).to_track_quat("-Z", "Y").to_euler()

    # View 3 Camera: South-West Rear Elevated 3/4 View (blind South OW1, OTS-R2, OPEN MS-STAIR, OHT-1 SW, SWH-1 East, West Solar)
    cam3_data = bpy.data.cameras.new("Cam_View3_Rear_NorthEast")
    cam3_data.lens = 26.0
    cam3_data.sensor_width = 36.0
    cam3_obj = bpy.data.objects.new("Cam_View3_Rear_NorthEast", cam3_data)
    _link_obj(cam3_obj, col)
    cam3_obj.location = (in_to_m(940.0), in_to_m(1080.0), in_to_m(360.0))
    target3 = Vector((in_to_m(320.0), in_to_m(440.0), in_to_m(150.0)))
    cam3_obj.rotation_euler = (target3 - cam3_obj.location).to_track_quat("-Z", "Y").to_euler()

    # View 4 Camera: Inside North G1 Entry Looking South (+Y) into R9 East Driveway (W4, LPG Bay, R7 Chimney, MDB, D9, W5)
    cam4_data = bpy.data.cameras.new("Cam_View4_Driveway_Entry")
    cam4_data.lens = 21.0
    cam4_data.sensor_width = 36.0
    cam4_obj = bpy.data.objects.new("Cam_View4_Driveway_Entry", cam4_data)
    _link_obj(cam4_obj, col)
    cam4_obj.location = (in_to_m(66.0), in_to_m(16.0), in_to_m(72.0))
    target4 = Vector((in_to_m(86.0), in_to_m(290.0), in_to_m(76.0)))
    cam4_obj.rotation_euler = (target4 - cam4_obj.location).to_track_quat("-Z", "Y").to_euler()

    # View 5 Camera: First Floor North Terrace (F-T1) Looking South-East at [F-R9S], [F-R9] F-D11, Clean F-IW4, F-D7 Slider & F-P3
    cam5_data = bpy.data.cameras.new("Cam_View5_1F_Terrace")
    cam5_data.lens = 22.0
    cam5_data.sensor_width = 36.0
    cam5_obj = bpy.data.objects.new("Cam_View5_1F_Terrace", cam5_data)
    _link_obj(cam5_obj, col)
    cam5_obj.location = (in_to_m(376.0), in_to_m(26.0), in_to_m(224.0))
    target5 = Vector((in_to_m(172.0), in_to_m(280.0), in_to_m(228.0)))
    cam5_obj.rotation_euler = (target5 - cam5_obj.location).to_track_quat("-Z", "Y").to_euler()

    # View 6 Camera: R6 Bedroom Looking South-West at Unblocked D7 Doorway & Original Flush Alm_R6
    cam6_data = bpy.data.cameras.new("Cam_View6_R6_TV_Almirah")
    cam6_data.lens = 20.0
    cam6_data.sensor_width = 36.0
    cam6_obj = bpy.data.objects.new("Cam_View6_R6_TV_Almirah", cam6_data)
    _link_obj(cam6_obj, col)
    cam6_obj.location = (in_to_m(366.0), in_to_m(598.0), in_to_m(72.0))
    target6 = Vector((in_to_m(296.0), in_to_m(475.0), in_to_m(62.0)))
    cam6_obj.rotation_euler = (target6 - cam6_obj.location).to_track_quat("-Z", "Y").to_euler()

    scene.camera = cam_obj
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    return cam_obj


def build_house_scene() -> dict[str, object]:
    """Build the complete G+1 house & kitchen garden scene in Blender."""
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0

    _clear_scene()
    mats = create_all_materials()

    col_site = _get_or_create_collection("01_Site_And_Street")
    col_rcc = _get_or_create_collection("02_Structure_RCC")
    col_gf = _get_or_create_collection("03_Ground_Floor")
    col_ff = _get_or_create_collection("04_First_Floor")
    col_roof = _get_or_create_collection("05_Upper_Chhat_Utilities")
    col_cam = _get_or_create_collection("06_Cameras_And_Lighting")

    _build_site_and_street(mats, col_site)
    _build_structure_rcc(mats, col_rcc)
    _build_ground_floor(mats, col_gf)
    _build_first_floor(mats, col_ff)
    _build_upper_chhat_utilities(mats, col_roof)
    mep_furn_counts = build_mep_and_furniture(mats)
    anno_count = build_annotations(mats)
    cam = _setup_lighting_and_view1_camera(col_cam)

    # Switch open Blender 3D Viewports to Material Preview so colors/textures show immediately!
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == "VIEW_3D":
                for space in area.spaces:
                    if space.type == "VIEW_3D":
                        space.shading.type = "MATERIAL"
                        space.shading.color_type = "MATERIAL"
                        space.shading.use_scene_world = False
                        space.shading.studio_light = "forest.exr"

    bpy.context.view_layer.update()
    return {
        "object_count": len(bpy.data.objects),
        "material_count": len(bpy.data.materials),
        "camera": cam.name,
        "engine": bpy.context.scene.render.engine,
        **mep_furn_counts,
        "annotation_objs": anno_count,
    }
