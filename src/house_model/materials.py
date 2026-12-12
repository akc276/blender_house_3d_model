"""Contemporary Indian architectural PBR materials for Blender Cycles."""

from __future__ import annotations

import bpy


def _clear_and_get_bsdf(mat: bpy.types.Material) -> tuple[bpy.types.NodeTree, bpy.types.ShaderNodeBsdfPrincipled]:
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (100, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def _set_input(node: bpy.types.Node, name: str, value) -> None:
    if name in node.inputs:
        node.inputs[name].default_value = value


def _sync_viewport_color(
    mat: bpy.types.Material,
    color: tuple[float, float, float, float],
    roughness: float = 0.5,
    metallic: float = 0.0,
) -> None:
    """Set Solid-mode diffuse_color/roughness/metallic so Blender viewport shows colors immediately."""
    mat.diffuse_color = color
    mat.roughness = roughness
    mat.metallic = metallic


def _add_noise_bump(
    nt: bpy.types.NodeTree,
    bsdf: bpy.types.ShaderNodeBsdfPrincipled,
    scale: float = 120.0,
    distance: float = 0.004,
    strength: float = 0.15,
) -> None:
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-600, -150)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-380, -150)
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-140, -150)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _make_simple_pbr(
    name: str,
    color: tuple[float, float, float, float],
    roughness: float = 0.5,
    metallic: float = 0.0,
    noise_scale: float = 0.0,
    bump_strength: float = 0.1,
) -> bpy.types.Material:
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "Metallic", metallic)
    _sync_viewport_color(mat, color, roughness, metallic)
    if noise_scale > 0.0:
        _add_noise_bump(nt, bsdf, scale=noise_scale, strength=bump_strength)
    return mat


def _make_brick_tile_pbr(
    name: str,
    color1: tuple[float, float, float, float],
    color2: tuple[float, float, float, float],
    mortar: tuple[float, float, float, float],
    scale: float = 4.0,
    brick_w: float = 0.6,
    row_h: float = 0.3,
    roughness: float = 0.6,
    bump_strength: float = 0.25,
) -> bpy.types.Material:
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-700, 0)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.location = (-400, 50)
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = color1
    brick.inputs["Color2"].default_value = color2
    brick.inputs["Mortar"].default_value = mortar
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Mortar Smooth"].default_value = 0.2
    brick.inputs["Brick Width"].default_value = brick_w
    brick.inputs["Row Height"].default_value = row_h

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-150, -120)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    _set_input(bsdf, "Roughness", roughness)
    _sync_viewport_color(mat, color1, roughness, 0.0)
    return mat


def _make_glass_pbr(
    name: str,
    color: tuple[float, float, float, float] = (0.78, 0.90, 0.92, 1.0),
    roughness: float = 0.03,
    transmission: float = 0.90,
) -> bpy.types.Material:
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name)
    _, bsdf = _clear_and_get_bsdf(mat)
    _set_input(bsdf, "Base Color", color)
    _set_input(bsdf, "Roughness", roughness)
    _set_input(bsdf, "IOR", 1.52)
    _set_input(bsdf, "Transmission Weight", transmission)
    _sync_viewport_color(mat, (color[0], color[1], color[2], 0.35), roughness, 0.0)
    return mat


def _make_wood_pbr(
    name: str,
    color_a: tuple[float, float, float, float] = (0.24, 0.105, 0.036, 1.0),
    color_b: tuple[float, float, float, float] = (0.14, 0.055, 0.018, 1.0),
    roughness: float = 0.42,
) -> bpy.types.Material:
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name)
    nt, bsdf = _clear_and_get_bsdf(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-800, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-600, 0)
    mp.inputs["Scale"].default_value = (2.0, 14.0, 2.0)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.location = (-380, 0)
    wave.wave_type = "RINGS"
    wave.inputs["Scale"].default_value = 6.0
    wave.inputs["Distortion"].default_value = 4.5
    wave.inputs["Detail"].default_value = 4.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-160, 0)
    mix.inputs["A"].default_value = color_a
    mix.inputs["B"].default_value = color_b
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    _set_input(bsdf, "Roughness", roughness)
    _sync_viewport_color(mat, color_a, roughness, 0.0)
    return mat


def create_all_materials() -> dict[str, bpy.types.Material]:
    """Create and return the full palette of contemporary Indian PBR materials."""
    mats: dict[str, bpy.types.Material] = {}

    # Exterior stucco & accent finishes
    mats["stucco_ivory"] = _make_simple_pbr(
        "Mat_Stucco_Ivory", (0.85, 0.81, 0.74, 1.0), roughness=0.78, noise_scale=140.0, bump_strength=0.07
    )
    mats["stucco_white"] = _make_simple_pbr(
        "Mat_Stucco_White", (0.91, 0.90, 0.87, 1.0), roughness=0.72, noise_scale=160.0, bump_strength=0.05
    )
    mats["accent_slate"] = _make_simple_pbr(
        "Mat_Accent_Slate", (0.11, 0.12, 0.135, 1.0), roughness=0.58, noise_scale=95.0, bump_strength=0.12
    )
    mats["accent_terracotta"] = _make_simple_pbr(
        "Mat_Accent_Terracotta", (0.56, 0.26, 0.16, 1.0), roughness=0.68, noise_scale=85.0, bump_strength=0.10
    )
    mats["interior_wall"] = _make_simple_pbr(
        "Mat_Interior_Wall", (0.90, 0.89, 0.85, 1.0), roughness=0.76
    )

    # Woods, metals, glass, stone
    mats["teak_wood"] = _make_wood_pbr("Mat_Teak_Wood")
    mats["pergola_wood"] = _make_wood_pbr(
        "Mat_Pergola_Wood", (0.26, 0.12, 0.05, 1.0), (0.14, 0.06, 0.02, 1.0), roughness=0.52
    )
    mats["ms_charcoal"] = _make_simple_pbr(
        "Mat_MS_Charcoal", (0.06, 0.065, 0.075, 1.0), roughness=0.32, metallic=0.85
    )
    mats["gi_steel"] = _make_simple_pbr(
        "Mat_GI_Steel", (0.58, 0.60, 0.62, 1.0), roughness=0.35, metallic=0.88
    )
    mats["ss_brushed"] = _make_simple_pbr(
        "Mat_SS_Brushed", (0.76, 0.78, 0.80, 1.0), roughness=0.22, metallic=0.95
    )
    mats["glass_clear"] = _make_glass_pbr("Mat_Glass_Clear", (0.82, 0.91, 0.93, 1.0), roughness=0.02, transmission=0.92)
    mats["glass_tinted"] = _make_glass_pbr("Mat_Glass_Tinted", (0.58, 0.78, 0.84, 1.0), roughness=0.03, transmission=0.86)
    mats["glass_frosted"] = _make_glass_pbr("Mat_Glass_Frosted", (0.86, 0.90, 0.92, 1.0), roughness=0.35, transmission=0.65)

    mats["granite_black"] = _make_simple_pbr(
        "Mat_Granite_Black", (0.05, 0.055, 0.06, 1.0), roughness=0.18, noise_scale=220.0, bump_strength=0.04
    )
    mats["driveway_paver"] = _make_brick_tile_pbr(
        "Mat_Driveway_Paver",
        (0.32, 0.33, 0.35, 1.0),
        (0.26, 0.27, 0.29, 1.0),
        (0.16, 0.16, 0.17, 1.0),
        scale=3.2,
        brick_w=0.45,
        row_h=0.22,
        roughness=0.58,
    )
    mats["terrace_tile"] = _make_brick_tile_pbr(
        "Mat_Terrace_Tile",
        (0.72, 0.68, 0.61, 1.0),
        (0.67, 0.63, 0.56, 1.0),
        (0.42, 0.39, 0.35, 1.0),
        scale=2.2,
        brick_w=0.50,
        row_h=0.50,
        roughness=0.55,
    )
    mats["floor_interior"] = _make_brick_tile_pbr(
        "Mat_Floor_Interior",
        (0.82, 0.79, 0.74, 1.0),
        (0.79, 0.76, 0.71, 1.0),
        (0.55, 0.53, 0.50, 1.0),
        scale=1.5,
        brick_w=0.8,
        row_h=0.8,
        roughness=0.25,
        bump_strength=0.05,
    )
    mats["street_asphalt"] = _make_simple_pbr(
        "Mat_Street_Asphalt", (0.045, 0.048, 0.054, 1.0), roughness=0.88, noise_scale=260.0, bump_strength=0.22
    )
    _set_input(next(n for n in mats["street_asphalt"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), "Specular IOR Level", 0.20)
    mats["rcc_concrete"] = _make_simple_pbr(
        "Mat_RCC_Concrete", (0.52, 0.53, 0.52, 1.0), roughness=0.82, noise_scale=70.0, bump_strength=0.15
    )

    # Solar PV, SWH & Rooftop
    mats["solar_pv"] = _make_brick_tile_pbr(
        "Mat_Solar_PV",
        (0.025, 0.055, 0.16, 1.0),
        (0.020, 0.048, 0.14, 1.0),
        (0.65, 0.68, 0.72, 1.0),
        scale=6.0,
        brick_w=0.45,
        row_h=0.90,
        roughness=0.12,
        bump_strength=0.05,
    )
    _set_input(next(n for n in mats["solar_pv"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), "Metallic", 0.30)
    _set_input(next(n for n in mats["solar_pv"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), "Coat Weight", 0.70)

    mats["swh_drum"] = _make_simple_pbr("Mat_SWH_Drum", (0.86, 0.87, 0.89, 1.0), roughness=0.26, metallic=0.55)
    mats["swh_tube"] = _make_simple_pbr("Mat_SWH_Tube", (0.03, 0.04, 0.09, 1.0), roughness=0.08, metallic=0.25)
    mats["lpg_red"] = _make_simple_pbr("Mat_LPG_Red", (0.62, 0.06, 0.05, 1.0), roughness=0.35, metallic=0.40)

    # Kitchen Garden materials
    mats["grass"] = _make_simple_pbr(
        "Mat_Grass", (0.10, 0.24, 0.06, 1.0), roughness=0.90, noise_scale=90.0, bump_strength=0.22
    )
    mats["context_earth"] = _make_simple_pbr(
        "Mat_Context_Earth", (0.16, 0.19, 0.12, 1.0), roughness=0.95, noise_scale=80.0, bump_strength=0.25
    )
    _set_input(next(n for n in mats["context_earth"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), "Specular IOR Level", 0.10)
    mats["soil"] = _make_simple_pbr(
        "Mat_Soil", (0.14, 0.09, 0.05, 1.0), roughness=0.95, noise_scale=110.0, bump_strength=0.30
    )
    mats["brick_bed"] = _make_brick_tile_pbr(
        "Mat_Brick_Bed",
        (0.46, 0.19, 0.12, 1.0),
        (0.40, 0.16, 0.10, 1.0),
        (0.62, 0.60, 0.56, 1.0),
        scale=4.5,
        brick_w=0.45,
        row_h=0.20,
        roughness=0.78,
    )
    mats["kota_stone"] = _make_simple_pbr(
        "Mat_Kota_Stone", (0.28, 0.32, 0.29, 1.0), roughness=0.55, noise_scale=60.0, bump_strength=0.10
    )
    mats["tree_bark"] = _make_simple_pbr(
        "Mat_Tree_Bark", (0.18, 0.12, 0.07, 1.0), roughness=0.90, noise_scale=50.0, bump_strength=0.35
    )
    mats["foliage_dark"] = _make_simple_pbr(
        "Mat_Foliage_Dark", (0.05, 0.16, 0.035, 1.0), roughness=0.72, noise_scale=40.0, bump_strength=0.15
    )
    mats["foliage_bright"] = _make_simple_pbr(
        "Mat_Foliage_Bright", (0.10, 0.26, 0.055, 1.0), roughness=0.68, noise_scale=45.0, bump_strength=0.15
    )
    mats["sconce_glow"] = _make_simple_pbr(
        "Mat_Sconce_Glow", (1.0, 0.88, 0.68, 1.0), roughness=0.20
    )
    _set_input(next(n for n in mats["sconce_glow"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), "Emission Color", (1.0, 0.85, 0.60, 1.0))
    _set_input(next(n for n in mats["sconce_glow"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), "Emission Strength", 2.5)
    mats["travertine_stone"] = _make_brick_tile_pbr(
        "Mat_Travertine_Stone",
        (0.76, 0.72, 0.65, 1.0),
        (0.70, 0.66, 0.59, 1.0),
        (0.48, 0.45, 0.40, 1.0),
        scale=1.8,
        brick_w=0.90,
        row_h=0.35,
        roughness=0.52,
        bump_strength=0.12,
    )
    mats["anno_navy"] = _make_simple_pbr("Mat_Anno_Navy", (0.04, 0.12, 0.28, 1.0), roughness=0.40)
    mats["anno_red"] = _make_simple_pbr("Mat_Anno_Red", (0.72, 0.10, 0.08, 1.0), roughness=0.40)
    mats["anno_white"] = _make_simple_pbr("Mat_Anno_White", (0.98, 0.98, 0.98, 1.0), roughness=0.45)

    # --- MEP & Interior Furniture Materials ---
    mats["pipe_cold_blue"] = _make_simple_pbr("Mat_Pipe_Cold_Blue", (0.04, 0.36, 0.80, 1.0), roughness=0.35)
    mats["pipe_hot_red"] = _make_simple_pbr("Mat_Pipe_Hot_Red", (0.78, 0.12, 0.08, 1.0), roughness=0.45)
    mats["pipe_sewer_brown"] = _make_simple_pbr("Mat_Pipe_Sewer_Brown", (0.32, 0.18, 0.08, 1.0), roughness=0.55)
    mats["pipe_rwh_green"] = _make_simple_pbr("Mat_Pipe_RWH_Green", (0.08, 0.55, 0.22, 1.0), roughness=0.40)
    mats["pipe_gas_yellow"] = _make_simple_pbr("Mat_Pipe_Gas_Yellow", (0.85, 0.66, 0.05, 1.0), roughness=0.35)
    mats["brass_lock"] = _make_simple_pbr("Mat_Brass_Lock", (0.78, 0.58, 0.14, 1.0), roughness=0.25, metallic=0.88)
    mats["conduit_power_red"] = _make_simple_pbr("Mat_Conduit_Power_Red", (0.85, 0.14, 0.14, 1.0), roughness=0.45)
    mats["conduit_lan_cyan"] = _make_simple_pbr("Mat_Conduit_LAN_Cyan", (0.06, 0.58, 0.85, 1.0), roughness=0.40)
    mats["cctv_purple"] = _make_simple_pbr("Mat_CCTV_Body", (0.92, 0.92, 0.94, 1.0), roughness=0.28)
    mats["switch_white"] = _make_simple_pbr("Mat_Switch_White", (0.94, 0.94, 0.95, 1.0), roughness=0.25)
    mats["appliance_white"] = _make_simple_pbr("Mat_Appliance_White", (0.93, 0.94, 0.95, 1.0), roughness=0.22)
    mats["ceramic_white"] = _make_simple_pbr("Mat_Ceramic_White", (0.96, 0.96, 0.97, 1.0), roughness=0.12)
    mats["fabric_sofa"] = _make_simple_pbr("Mat_Fabric_Sofa", (0.28, 0.32, 0.36, 1.0), roughness=0.88, noise_scale=240.0, bump_strength=0.10)
    mats["fabric_bed"] = _make_simple_pbr("Mat_Fabric_Bed", (0.78, 0.76, 0.72, 1.0), roughness=0.85)
    mats["fabric_accent"] = _make_simple_pbr("Mat_Fabric_Accent", (0.16, 0.32, 0.42, 1.0), roughness=0.85)
    mats["screen_black"] = _make_simple_pbr("Mat_Screen_Black", (0.02, 0.02, 0.025, 1.0), roughness=0.08, metallic=0.1)
    mats["rug_warm"] = _make_simple_pbr("Mat_Rug_Warm", (0.62, 0.55, 0.46, 1.0), roughness=0.92, noise_scale=180.0, bump_strength=0.18)
    return mats
