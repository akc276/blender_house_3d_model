# Project Architecture & Ripple-Effect Knowledge Graph

**Purpose:** Prevent partial updates, rooftop desyncs, stale Phase-2 `FUT-*` labels, or orphaned CAD/3D files. Before finishing **any** edit, locate the modified node below and follow **every outgoing edge (`--->`)** to update all downstream sheets, docs, code, and outputs.

---

## 1. Visual Dependency Graph (System Topology)

```mermaid
flowchart TD
    G0["G0 Floor Plan & Grid (Page 1, dimensions.py)"] --> G0_WALL["GF Walls & Columns C1..C23 (Page 7)"]
    G0 --> G0_MEP["Street Inlet, 6-in Sewer MH-1 & R7 Grease Trap (Page 1, Page 5)"]
    G0_WALL --> G1_ACT["1F Active Built Rooms & Walls (Page 2: F-H1, F-DR, F-R6, F-R7, F-L1, F-ST)"]

    G1_ACT --> G1_FUT["1F Phase-2 Future Plan & Area Legend (Page 2 FUT-*, FUTURE_PLAN_ROADMAP.md)"]
    G1_ACT --> BEAMS["0-Drop Slab-Flush Bands & Beams (Page 7: TB-L1, TB-C4C5)"]
    G1_ACT --> CHHAT["+26'-0 Built Chhat Roof Polygon (Page 3)"]
    G1_ACT --> ELEV["North Front Elevation (Page 11)"]

    CHHAT --> ROOF_EQ["Rooftop Utilities & Solar Shading (Page 3: OHT-1, SWH-1, LA, MS-STAIR, 14x PV)"]
    ROOF_EQ --> MEP_VERT["Vertical Stacks, OW2 Shaft & LA->E1 Earthing (Page 5, Page 6, FAQ, SOP)"]
    ROOF_EQ --> ELEV

    MEP_EXT["Exterior 1F Equipment (INV-BAT-1F, LPG-1F)"] --> G1_ACT
    MEP_EXT --> G1_FUT
    MEP_EXT --> ELEV
    MEP_EXT --> MEP_VERT

    G1_ACT --> SYNC["pdf_sync.py + cad_export.py"]
    CHHAT --> SYNC
    BEAMS --> SYNC
    ELEV --> SYNC
    SYNC --> OUT["outputs/plans/ (.pdf, .dxf, page01..11_*.svg)"]

    G1_ACT --> B3D["Blender 3D Pipeline (builder.py, mep_and_furniture.py, annotations.py)"]
    ROOF_EQ --> B3D
    B3D --> REND["outputs/models_3d/ & outputs/renders/page12..17_*.png"]
    REND --> OUT

    OUT --> VERIFY["250-DPI Zoom Audit + pytest (tests/) + git commit (local)"]
```

---

## 2. Ripple-Effect Impact Matrix (`When X Changes -> Must Update Y`)

| Changed Node | Mandatory Downstream Targets to Check & Update |
| :--- | :--- |
| **`G0` Room, Wall, Door or Street Utility** (`Page 1`, `dimensions.py`) | 1. **`Page 1`** (`D*`/`W*` swing arcs via `_draw_swing_door`, Room Legend, Street Water/Sewer strip)<br>2. **`Page 5` & `Page 6`** (`MEP1` Plumbing/Sullage slopes, `MEP2` Electrical/LAN)<br>3. **`Page 7`** (`C1..C23` column grid & heavy beams `HB1..HB3`)<br>4. **`Page 2`** (aligned `1F` stacking walls, `F-R6` WC over `R3`, `[F-L1]/[F-ST]` over `R9`)<br>5. **`Page 11`** (`Elevation`) & **`Blender 3D`** (`builder.py`, `cad_export.py`) |
| **`G+1` Active Room, Wall, Door or Window** (`Page 2`) | 1. **`Page 2` Active Floor & Left Legend** (Section `1E` 5-layer CAD Z-order, `F-D*` dashed swing arcs, `L`-legs dimensioned)<br>2. **`Page 2` Future Expansion (`FUT-*`) & Right Legend** (deduct built areas like `F-ST`/`F-R6 WC`, check dashed `FUT-*` overlap & future door/utility impact)<br>3. **`Page 3` Built `+26'-0"` Chhat Roof Polygon** (recompute exact roof boundary from Page 2 active walls — zero floating tanks/PV!)<br>4. **`Page 7` Beam Audit** (verify wall-on-wall stacking or slab-flush bands `TB-L1` / `TB-C4C5`)<br>5. **`Page 11` Front Elevation** + **`docs/FUTURE_PLAN_ROADMAP.md`** + **`outputs/plans/svg/page02,03,07,11_*.svg`** |
| **Phase-2 Future Plan (`FUT-R1..11`, `FUT-BAL`)** (`Page 2`, `Roadmap`) | 1. **`Page 2` Faded Dashed Overlays & Right Legend** (exact remaining `sq. ft.` + Phase-1 column/slider hooks like `F-D7`)<br>2. **Verify no Active Utility Clash** (`INV-BAT-1F` clearance from `FUT-R10`; `FUT-R4` clear of removed `OHT-1/SWH-1` labels)<br>3. **`docs/FUTURE_PLAN_ROADMAP.md`** |
| **Rooftop Item (`OHT-1`, `SWH-1`, `14 PV`, `LA`, `MS-STAIR`)** (`Page 3`) | 1. **`Page 3` Built Chhat Polygon + Legend Table Rows 1–6 + Sync Note**<br>2. **Structural Load & Shadow Check** (`OHT-1` over `4`-wall WC core `G0 R3`; `>=52"` Dec 21 Bhiwani PV pitch)<br>3. **`Page 11` Front Elevation** (`X` positions of `OHT-1`, `SWH-1`, `LA`)<br>4. **`Page 6` / `MEP` Docs** (`LA -> E1`, `OHT-1 -> OW2`, `INV-BAT-1F -> MDB`) |
| **Outdoor Mechanical (`INV-BAT-1F`, `LPG-1F`)** (`Page 2`) | 1. **`Page 2`** (Single scaled footprint + borderless leader text — never 2 boxes; `>=8'` LPG-to-Battery clearance; clear of stair exits)<br>2. **`Page 3`** Row 1/4 legend note · **`Page 11`** facade · **`docs/PROJECT_FAQ.md`** · **`synced_mep_and_plumbing_standards.md`** |
| **Any Python / Export Change** (`src/house_model/`) | 1. Re-run **`sync_pdf(...)`** -> [`outputs/plans/digitalized_floor_plan_LABELED.pdf`](../outputs/plans/digitalized_floor_plan_LABELED.pdf)<br>2. Re-run **`export_pdf_pages_svg(...)`** -> `outputs/plans/svg/page01..11_*.svg`<br>3. Visually inspect **`250-DPI` cropped zoom PNGs** via `read_file`<br>4. Run **`PYTHONPATH=src ./.venv/bin/pytest -v tests`** + update **`.agents/LOGBOOK.md`** + **local `git commit`** (`never push`) |

---

## 3. Single-Source-of-Truth Registry (`Where Facts Live`)

- **Dimensions & Grid Coordinates:** [`src/house_model/dimensions.py`](../src/house_model/dimensions.py) *(Note: Blender 3D update for restructured `1F`/`Chhat` pending final 2D plan freeze)*
- **2D PDF & Vector Overlay Synchronizer:** [`src/house_model/pdf_sync.py`](../src/house_model/pdf_sync.py)
- **DXF & SVG Exporters:** [`src/house_model/cad_export.py`](../src/house_model/cad_export.py)
- **Page-to-Output File Index:** [`docs/OUTPUT_PAGE_MAP.md`](./OUTPUT_PAGE_MAP.md)
- **Design Rationale FAQ:** [`docs/PROJECT_FAQ.md`](./PROJECT_FAQ.md)
- **Phase-2 Future Expansion Spec:** [`docs/FUTURE_PLAN_ROADMAP.md`](./FUTURE_PLAN_ROADMAP.md)
