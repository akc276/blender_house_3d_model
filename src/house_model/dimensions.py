"""Exact architectural coordinates and dimensions (in inches and meters).

Coordinate system (Bhiwani, Haryana — 28.78 deg N, North-facing Front Gate):
- Origin (0, 0, 0): Front-Left exterior corner (OW4 x OW3) at Street / NGL level.
- -Y: North (Front Street -180" to 0", Front Wall OW3 & Gates G1/G2 face True North).
- +Y: South (Rear Boundary OW1 at 720" = 60'-0").
- -X: East (Left Boundary OW4 at 0", House 0" to 399" = 33'-3").
- +X: West (Right Side 399" to 720" = 26'-9" Kitchen Garden).
- +Z: Up (Elevation), Street=0", Driveway/Porch/GF FFL=+12" (+1'-0"), Garden=+11.5",
      FF FFL=+162" (+13'-6", 12'-6" F2F), G+1 Upper Chhat Roof Top=+312" (+26'-0", 12'-6" F2F).
"""

from __future__ import annotations

from dataclasses import dataclass

IN_TO_M: float = 0.0254
FT_TO_M: float = 0.3048


def ft_in(feet: float, inches: float = 0.0) -> float:
    """Convert feet and inches to total inches."""
    return feet * 12.0 + inches


def in_to_m(inches: float) -> float:
    """Convert inches to meters (exact 1 in = 0.0254 m)."""
    return inches * IN_TO_M


# --- Overall Plot & Zone Dimensions (inches) ---
PLOT_W_IN = ft_in(60, 0)         # 720"
PLOT_D_IN = ft_in(60, 0)         # 720"
HOUSE_W_IN = ft_in(33, 3)        # 399"
GARDEN_W_IN = ft_in(26, 9)       # 321"
STREET_W_IN = ft_in(15, 0)       # 180" (Y = -180" to 0")

# Wall thicknesses (inches)
OUTER_WALL_IN = 14.0             # OW1-OW4
INNER_WALL_IN = 9.0              # IW1-IW12
CHEEK_WALL_IN = 4.5              # Flush almirah cheek walls & LPG brick seal
AAC_WALL_IN = 4.5                # F-R6 Store AAC partition walls
SLAB_THICK_IN = 5.0              # M25 5" RCC slab

# --- Elevations / Z-Coordinates (inches) ---
# Elder-friendly barrier-free design + True Central HVAC/POP plenum on BOTH floors:
# 12'-6" (150") F2F = 12'-1" (145") slab soffit on BOTH GF & FF -> 25" full plenum for 12" beams + 10" HVAC trunk ducts -> 10'-0" finished POP ceiling!
Z_STREET_IN = 0.0                # 0'-0" NGL / Street level
Z_DRIVE_PORCH_IN = 12.0          # +1'-0" Flat continuous R9 Driveway & R12 Porch
Z_GF_FFL_IN = 12.0               # +1'-0" Flat elder-friendly GF FFL (ZERO steps into house or after D8!)
Z_GARDEN_FFL_IN = 11.5           # +11.5" Flush garden path/apron level (0.5" rain bevel, zero steps after D8)
Z_FF_FFL_IN = 162.0              # +13'-6" First floor slab top (12'-6" GF F2F = 12'-1" soffit / 10'-0" under 25" POP+HVAC plenum)
Z_FF_SLAB_BOT_IN = Z_FF_FFL_IN - SLAB_THICK_IN  # 157" (+13'-1")
Z_ROOF_TOP_IN = 312.0            # +26'-0" G+1 Upper Chhat top (12'-6" FF F2F = 12'-1" soffit / 10'-0" under 25" POP+HVAC plenum)
Z_ROOF_BOT_IN = Z_ROOF_TOP_IN - SLAB_THICK_IN   # 307" (+25'-7")
POP_CLEAR_H_IN = ft_in(10, 0)    # 120" finished ceiling height under 25" POP + RCC beam + centralized HVAC trunk-duct plenum

# Front street compound wall & gate heights
OW3_COMPOUND_H_IN = 60.0         # ~5'-0" front compound wall flush at Y = 0
G1_GATE_W_IN = ft_in(13, 0)      # 156" pillar-free MS gate
G1_GATE_H_IN = ft_in(7, 0)       # 84" gate height (above +1'-0" driveway)
X_G2_START = 423.0               # 2'-0" east of OW2 (clear of R13 corner & 2' apron)
X_G2_END = 579.0                 # 423 + 156 (13'-0" pillar-free garden gate)
G2_GATE_W_IN = ft_in(13, 0)      # 156" garden gate width
G2_GATE_H_IN = ft_in(6, 0)       # 72" garden gate height (above +11.5" garden grade)
RAILING_F_P3_H_IN = ft_in(3, 6)  # 42" toughened glass railing

# Standard door/window heights (inches above room FFL)
DOOR_H_IN = ft_in(7, 0)          # 84"
WIN_SILL_IN = ft_in(2, 6)        # 30" sill
WIN_H_IN = ft_in(4, 6)           # 54" height -> lintel at 84" (7'-0")
VENT_SILL_IN = ft_in(6, 6)       # 78" sill
VENT_H_IN = ft_in(1, 6)          # 18" height -> lintel at 96" (8'-0")
ALMIRAH_H_IN = ft_in(10, 0)      # 120" full height with 2'-6" overhead loft
ALMIRAH_D_IN = ft_in(2, 0)       # 24" depth

# --- Exact X Grid Lines (inches from OW4 outer face X=0) ---
X_OW4_OUT = 0.0
X_OW4_IN = 14.0                  # 1'-2"

# Back Row (R1 / R2 / R3)
X_R1_END = 81.5                  # 14 + 67.5 (5'-7.5")
X_R2_START = 90.5                # +9" inner wall
X_R2_END = 308.5                 # +218" (18'-2")
X_R3_START = 317.5               # +9" inner wall
X_R3_END = 385.0                 # +67.5" (5'-7.5")

# Bedroom / Stair Row (R4 / R5 / R6)
X_R4_END = 158.0                 # 14 + 144 (12'-0")
X_R5_START = 167.0               # +9" inner wall
X_R5_END = 232.0                 # +65" (5'-5")
X_R6_START = 241.0               # +9" inner wall
X_R6_END = 385.0                 # +144" (12'-0")

# Kitchen / Driveway / Study / Hall / Drawing Row
X_R7_END = 128.0                 # 14 + 114 (9'-6") -> R9 Driveway & R7 Kitchen
X_IW10_END = 137.0               # +9" IW10 -> R10 Study & R8 Hall start
X_R10_END = 232.0                # 137 + 95 (7'-11") -> aligns with X_R5_END
X_R11_START = 241.0              # +9" IW11 -> aligns with X_R6_START
X_R11_END = 385.0                # +144" (12'-0")

# Front Row (G1 Gate, OW3 Compound Wall, R12 Porch, R13 Washroom)
X_G1_START = 14.0                # Far left right after OW4
X_G1_END = 170.0                 # 14 + 156 (13'-0" pillar-free gate)
X_OW3_WALL_END = 316.0           # 170 + 146 (12'-2" center OW3 compound wall!)
X_R12_START = 128.0              # R12 Front Porch starts at R9 right edge
X_R12_END = 316.0                # 128 + 188 (15'-8" Porch width!)
X_R13_START = 325.0              # 316 + 9" IW12
X_R13_END = 385.0                # +60" (5'-0" R13 width)

# Right Outer Wall (OW2) & Kitchen Garden
X_OW2_IN = 385.0                 # 32'-1"
X_OW2_OUT = 399.0                # 33'-3"
X_PLOT_END = 720.0               # 60'-0"

# --- Exact Y Grid Lines (inches from OW3 street face Y=0) ---
Y_OW3_OUT = 0.0
Y_OW3_IN = 14.0                  # 1'-2"

# Front Row (R12 Porch, R13 Washroom)
Y_FRONT_ROW_END = 106.0          # 14 + 92 (7'-8")
Y_IW5_END = 115.0                # +9" IW5 (front wall of R10 & R11)

# Front-Mid Row (R10 Study, R11 Drawing Room)
Y_MID_FRONT_END = 283.0          # 115 + 168 (14'-0")
Y_IW4_END = 292.0                # +9" IW4 (between R10/R11 and R8 Hall)

# R9 Driveway extends 3'-6" (42") past Y_MID_FRONT_END into kitchen alcove
Y_R9_END = 325.0                 # 283 + 42 (3'-6") -> total R9 = 325-14 = 311" (25'-11")
Y_R7_SOUTH_WALL_END = 334.0      # +9" R7 Kitchen south wall
Y_R7_END = 451.0                 # 334 + 117 (9'-9" R7 Kitchen depth)

# Middle Row (R8 Middle Hall)
Y_R8_END = 460.0                 # 292 + 168 (14'-0"), also 451 + 9" R7 north wall!
Y_IW2_END = 469.0                # +9" IW2

# Bedroom / Stairs Row (R4, R5, R6)
Y_BED_END = 613.0                # 469 + 144 (12'-0")
Y_IW1_END = 622.0                # +9" IW1

# Back Row (R1, R2, R3)
Y_BACK_END = 706.0               # 622 + 84 (7'-0")
Y_OW1_OUT = 720.0                # +14" OW1 -> 60'-0" total

# --- Driveway 3-Turn Staircase (adjacent to R7 Kitchen Window W4 -> 17'-8" x 9'-6" full-width car parking!) ---
# Compact 4-flight / 3-landing stair inside rear pocket (X=14..98", Y=226..324"):
# Leaves Y=14..226" (17'-8" x 9'-6") 100% unobstructed for full-size SUV/Sedan parking,
# and leaves X=98..128" (30" clear) for single driveway door D9 -> R8 Middle Hall (D13 removed!).
DRV_STAIR_X_W0 = 14.0            # West outer edge along OW4
DRV_STAIR_X_W1 = 44.0            # 30" Flight 3 / Landing 2-3 width
DRV_STAIR_X_E0 = 68.0            # East flight inner edge (24" Flight 2 E-W run between 44..68")
DRV_STAIR_X_E1 = 98.0            # East outer edge (leaves 30" clear right aisle X=98..128" to D9!)
DRV_STAIR_Y_S0 = 226.0           # South outer edge (leaves 212" = 17'-8" clear car parking behind G1!)
DRV_STAIR_Y_S1 = 256.0           # 30" Landing 1-2 depth
DRV_STAIR_Y_N0 = 294.0           # Flight 1 start (adjacent to W4 window & D9!) / Landing 3 & Flight 4 south edge
DRV_STAIR_Y_N1 = 324.0           # Flush 1" clear of R7 Kitchen south wall (Y=325")
# 1F F-T1 slab stairwell cutout over Flights 3 & 4 (X=14..94", Y=256..324", leaves 20'-10" open F-T1 in front!)
FT1_CUT_X0 = 14.0
FT1_CUT_X1 = 94.0
FT1_CUT_Y0 = 256.0
FT1_CUT_Y1 = 324.0

# --- First Floor Active Build Specific X/Y (inches) — Synced w/ PDF Page 2 (Unified F-R* Naming) ---
# [F-R6] Synced Big Master Washroom (~112 sf) + [F-R6D] Walk-in Wardrobe Buffer (12'-0" x 5'-6" = 66 sf)
X_FR6_START = 241.0              # Aligned with G0 R6 West wall (IW11 = 232..241")
X_FR6_END = 385.0                # Extends East to OW2 outer boundary (144" = 12'-0")
X_FR6_OUT = 385.0                # Flush into OW2 (385..399")
Y_FR6D_START = 469.0             # North side of IW2 (460..469") -> [F-R6D] Wardrobe
Y_FR6D_END = 535.0               # 66" (5'-6") depth
Y_FR6_WALL_Y0 = 535.0            # F-IW9 4.5" AAC divider
Y_FR6_WALL_Y1 = 539.5
Y_FR6_START = 539.5              # Dry Vanity & Shower Lower Bay (12'-0" x 6'-1")
Y_FR6_END = 613.0                # Aligns G0 IW1 (613..622")
# Synced WC Wet Core stacked 100% directly over G0 R3 Washroom along OW2:
X_FR6_WC_WALL0 = 308.5           # 9" wall aligns G0 R2/R3 divider
X_FR6_WC_START = 317.5           # 67.5" (5'-7.5") x 84" (7'-0") = 39.4 sf
Y_FR6_WC_END = 706.0             # Aligns rear OW1 inner face

# [F-R8] Master Bedroom Suite (12'-0" x 14'-0" = 168.0 sf, stacks West on G-C -> OW2) & [F-L1] Gallery (7'-11" x 14'-0" = 110.8 sf)
X_FR8_GALLERY_WALL0 = 232.0      # F-IW6 9" wall stacked 100% directly on Grid G-C (C10<->C14) -> ZERO TB-GAL drop beam!
X_FR8_START = 241.0              # 385 - 241 = 144" (exact 12'-0" W, aligns flush with F-IW11 [F-R6D] & FUT-IW11!)
X_FR8_END = 385.0
Y_FR8_SOUTH_WALL0 = 283.0        # F-IW4 9" North facade wall stacked over G0 IW4 (name kept for API compat)
Y_FR8_START = 292.0              # 460 - 292 = 168" (exact 14'-0" N-S interior depth)
Y_FR8_END = 460.0                # Aligns F-IW2 South divider (460..469")
FD7_SLIDER_X0 = 262.0            # Centered nicely inside 12'-0" [F-R8] (X=241..385") w/ 51" West louver pier
FD7_SLIDER_X1 = 334.0            # 72" (6'-0") Wide Glass Slider <-> North F-T1 Open Terrace

# [F-R9] Stacked Stair Hub + [F-L1] 7'-11" Gallery (East side over G0 R9/R8) & [F-R9S] Store Room (9'-6" x 6'-6" = 61.8 sf)
X_FR9_START = 14.0
X_FR9_END = 128.0                # 114" (9'-6") aligns G0 IW10 (128..137")
X_FR9_POCKET_X1 = 241.0          # Entry pocket Y=228..283" aligns East/West wall line flush with F-IW6 on Grid G-C!
FD11_DOOR_X0 = 140.0             # F-D11 (3'-0") exterior door on FF_FR9_Pocket_S opening onto F-T1 / FUT-R10!
FD11_DOOR_X1 = 176.0
Y_FR9S_FRONT_Y0 = 106.0          # F-C4C5 4.5" AAC over G-2 (C4<->C5) on TB-C4C5 (0" flush)
Y_FR9S_START = 115.0
Y_FR9S_END = 193.0               # 78" (6'-6") Store Room depth
Y_FR9_DIV_Y0 = 193.0             # F-IW12 9" / 4.5" divider (F-D10 2'-6" @ X=82..112")
Y_FR9_DIV_Y1 = 202.0
Y_FR9_END = 325.0

# Stairwell cutout for R9 3-Turn Driveway Stair Shaft (X=14..98", Y=256..324" — stops cleanly at 1F!)
FT1_CUT_X0 = 14.0
FT1_CUT_X1 = 98.0
FT1_CUT_Y0 = 256.0
FT1_CUT_Y1 = 324.0

# OTS-R2: Open-to-Sky Lightwell over G0 R2 Back Lobby (X=98..170", Y=634..678" = 6'-0" x 3'-8", clear West of 3-turn MS-STAIR entry!)
# Includes 12mm MS sariya mesh + E-W horizontal pull-slider operable from G0 R2 (parks West over X=24..96", pulls East to shut!)
OTS_X0 = 98.0
OTS_X1 = 170.0
OTS_Y0 = 634.0
OTS_Y1 = 678.0

# Open 3-Turn (4-Flight) MS-STAIR (1F -> +26'-0" Roof) entering openly from [FUT-R5]/[FUT-R2] Plaza (X=208"),
# turning 3x (S -> E -> N -> W) so TOP Flight 4 runs East->West PARALLEL to F-IW1 onto open +26'-0" roof plaza!
MS_STAIR_X0 = 208.0              # West outer edge (Step 1 opens freely West & North into [FUT-R5]/[FUT-R2] plaza!)
MS_STAIR_X1 = 308.5              # East edge aligns [F-R6] WC F-IW13 (308.5")
MS_STAIR_LAND_W = 30.0           # 30" flight/landing width along perimeter around central well
MS_STAIR_LAND_X0 = 276.5         # East Landing 2/3 & Flight 3 (32" wide against F-IW13)
MS_STAIR_Y_START = 622.0         # North edge along F-IW1 (Top Flight 4 runs Y=622..650" parallel to F-IW1!)
MS_STAIR_Y_F1 = 676.0            # South Landing 1/2 & Flight 2 start (30" wide along OW1)
MS_STAIR_Y_END = 706.0

# Ventilated Lockable 8 kW Hybrid Inverter + 8(+4) Battery Cabinet (INV-BAT-1F) along F-IW13 BELOW Landing 2 + Flight 3!
INV_CAB_X0 = 280.5               # 28" (2'-4") D facing West (-X) into open under-stair bay beneath Landing 2 & Flight 3!
INV_CAB_X1 = 308.5               # Back seal flush against solid [F-R6] F-IW13 masonry (Solar DC drops straight down!)
INV_CAB_Y0 = 650.0               # 56" (4'-8") W along F-IW13 (Y=650..706") under Z=237..267" soffit
INV_CAB_Y1 = 706.0               # Flush against blind South OW1
INV_CAB_Z1 = Z_FF_FFL_IN + 62.0  # 224" (5'-2" H ventilated cabinet -> 10.8"..40.8" clearance below 234.8..264.8" Landing2/F3!)
INV_BATTERY_ACTIVE = 8           # 96V bank (8 x 12V 200Ah tubular or LiFePO4 modules)
INV_BATTERY_SPARE = 4            # 4 extra open expansion trays
INV_BATTERY_TOTAL_BAYS = 12      # Two 6-bay GI rack tiers

# --- Upper Chhat Rooftop Items (inches) — Synced w/ PDF Page 3 Built +26'-0" Chhat Polygon ---
# OHT-1 (2,500 L RCC): 5'-6" x 5'-6" x 4'-0" H on SOUTH-WEST (SW) over [F-R6] WC Wet Core / G0 R3 / West OW2!
OHT_X0, OHT_X1 = 318.0, 384.0    # 66" (5'-6")
OHT_Y0, OHT_Y1 = 636.0, 702.0    # 66" (5'-6")
OHT_H_IN = 48.0                  # 4'-0"

# SWH-1 (300 LPD True South-facing (+Y) at 32 deg): 8'-0" W x 5'-4" D on EAST Chhat over [F-R7] Kitchen!
SWH_X0, SWH_X1 = 18.0, 114.0     # 96" (8'-0")
SWH_Y0, SWH_Y1 = 392.0, 456.0    # 64" (5'-4")
SWH_H_IN = 47.0                  # 3'-11" max height above roof slab
SWH_TILT_DEG = 32.0              # Bhiwani winter-optimized SWH collector tilt facing True South (+Y)

# Compact Single-Cluster 7.15/7.61 kWp East Chhat Solar PV (13 x 550/585W TOPCon, 89.7" x 44.65" / 7'-6" x 3'-9" each)
# Clustered tightly at 8 deg True South (+Y) in 3 compact rows (5+5+3) over [F-R8]+[F-R6D]; leaves Y=555.5..622" open for MS-STAIR roof landing!
PV_MOD_W_IN = 44.65              # 1134 mm (3'-8.6")
PV_MOD_L_IN = 89.69              # 2278 mm (7'-5.7")
SOLAR_X0 = 142.0                 # 5 Portrait cols across X=142..369.2" (19'-0" W) + 1" clamps
SOLAR_W_IN = 227.25
SOLAR_Y0 = 287.0                 # Bounded inside 287..555.5" (22'-4.5" D, peak height ~43.7" strictly below 58.5" North screen!)
SOLAR_D_IN = 268.5
SOLAR_RAIL_BASE_IN = 6.0         # 6" low-profile clearance at South edge over +26'-0" roof waterproofing
SOLAR_TILT_DEG = 8.0             # Low-profile coplanar South tilt so North ridge (43.7") hides well below 4'-10" (58.5") screen wall!

# --- 23 RCC Columns (9" x 15") ---
COL_W_IN = 9.0
COL_D_IN = 15.0
GRID_X_CENTERS = {
    "G-A": 7.0,
    "G-B": 132.5,
    "G-C": 236.5,
    "G-D": 392.0,
}
GRID_Y_CENTERS = {
    "G-1": 7.5,
    "G-2": 110.5,
    "G-3": 287.5,
    "G-4": 464.5,
    "G-5": 617.5,
    "G-6": 712.5,
}
# All 23 columns (C1..C23): G-1 has 3 columns (G-A, G-C, G-D -- NO column at G-B so G1 13' gate is pillar-free!)
# G-2..G-6 each have 4 columns (G-A, G-B, G-C, G-D) -> 3 + 5*4 = 23 columns!
COLUMNS_SPEC: list[tuple[str, str, str]] = [
    ("C1", "G-A", "G-1"),
    ("C2", "G-C", "G-1"),
    ("C3", "G-D", "G-1"),
    ("C4", "G-A", "G-2"), ("C5", "G-B", "G-2"), ("C6", "G-C", "G-2"), ("C7", "G-D", "G-2"),
    ("C8", "G-A", "G-3"), ("C9", "G-B", "G-3"), ("C10", "G-C", "G-3"), ("C11", "G-D", "G-3"),
    ("C12", "G-A", "G-4"), ("C13", "G-B", "G-4"), ("C14", "G-C", "G-4"), ("C15", "G-D", "G-4"),
    ("C16", "G-A", "G-5"), ("C17", "G-B", "G-5"), ("C18", "G-C", "G-5"), ("C19", "G-D", "G-5"),
    ("C20", "G-A", "G-6"), ("C21", "G-B", "G-6"), ("C22", "G-C", "G-6"), ("C23", "G-D", "G-6"),
]


@dataclass(frozen=True)
class Opening:
    """Door, window, arch, or louver cutout along a wall."""
    name: str
    start_in: float
    end_in: float
    z_bot_in: float
    z_top_in: float
    kind: str  # "door", "window", "arch", "slider", "louver", "vent"
