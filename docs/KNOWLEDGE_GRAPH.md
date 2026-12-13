# Project Architecture & Ripple-Effect Knowledge Graph

**Purpose:** Prevent partial updates, rooftop desyncs, stale Phase-2 `FUT-*` labels, or orphaned CAD/3D files. Before finishing **any** edit, locate the modified node below and follow **every outgoing edge (`--->`)** to update all downstream sheets, docs, code, and outputs.

---

## 1. Visual Dependency Graph (System Topology)

```mermaid
flowchart TD
    G0["G0 Floor Plan & Grid (Page 1, dimensions.py)"] --> G0_WALL["GF Walls & Columns C1..C23 (Page 7)"]
    G0 --> G0_MEP["Street WN-1 Water Nozzle, 6-in MH-1 Manhole & R7 GT-1 Grease Trap (Page 1, Page 5, 3D)"]
    G0_WALL --> G1_ACT["1F Active Built Rooms & Walls (Page 2: F-R8, F-R6D, F-R6, F-R7, F-R9, F-R9S; F-IW*)"]

    G1_ACT --> G1_FUT["1F Phase-2 Future Plan & Area Legend (Page 2 FUT-*, FUTURE_PLAN_ROADMAP.md)"]
    G0 --> G0_OTS["R2 OTS Skylight (Sariya + E-W Pull-Slider + D2 Cleat/Storm Stops) & WM-R2 Chhajja (Page 1, Page 2, 3D)"]
    G1_ACT --> BEAMS["1F Wall Support Beams (Page 7: TB-C4C5, TB-L1, TB-POCK, TB-GAL, TB-DR, TB-STAIR)"]
    G1_ACT --> CHHAT["+26'-0 Built Chhat Roof Polygon (Page 3)"]
    G1_ACT --> ELEV["North Front Elevation (Page 11 - Optional Vector Datum Sheet)"]
    G1_ACT --> MEP2["MEP 2: Electrical, LAN & PoE CCTV (Page 6: CAM1..4,6; 5 Nos.)"]
    G0 --> MEP2

    CHHAT --> ROOF_EQ["Rooftop Utilities & Compact Solar (Page 3: OHT-1, SWH-1, LA, MS-STAIR, 13x East PV)"]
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

    OUT --> VERIFY["250-DPI Zoom Audit + pytest (tests/) + git commit & push"]
```

---

## 2. Ripple-Effect Impact Matrix (`When X Changes -> Must Update Y`)

| Changed Node | Mandatory Downstream Targets to Check & Update |
| :--- | :--- |
| **`G0` Room, Wall, Door or Street Utility** (`Page 1`, `dimensions.py`) | 1. **`Page 1`** (`D*`/`W*` swing arcs via `_draw_swing_door`, Room Legend, Street Water/Sewer strip)<br>2. **`Page 5` & `Page 6`** (`MEP1` Plumbing/Sullage slopes, `MEP2` Electrical/LAN)<br>3. **`Page 7`** (`C1..C23` column grid & heavy beams `HB1..HB3`)<br>4. **`Page 2`** (aligned `1F` stacking walls, `F-R6` WC over `R3`, `[F-R9]/[F-R9S]` over `R9`, `[F-R8]` over `R8`)<br>5. **`Page 11`** (`Elevation`) & **`Blender 3D`** (`builder.py`, `cad_export.py`) |
| **`G+1` Active Room, Wall, Door or Window** (`Page 2`) | 1. **`Page 2` Active Floor & Left Legend** (Section `1E` 5-layer CAD Z-order, unified `F-R*` room codes & `F-IW*`/`F-C4C5` wall labels, `[F-R8]` `12'×14'` on `G-C` -> `[F-L1]` `7'-11"×14'` -> flush `F-D8` -> `[FUT-R5]`, `G0->1F` `[F-R9]` Sunroof, `OTS-R2` `6'-0"×3'-8"`, **OPEN `3`-turn `MS-STAIR`** top parallel to `F-IW1` -> `+26'-0"` open roof plaza, 2D furniture & room TVs)<br>2. **`Page 2` Future Expansion (`FUT-*`) & Right Legend** (full faded CAD detailing stacked on `G0`, deduct built areas)<br>3. **`Page 3` Built `+26'-0"` Chhat Roof Polygon** (recompute exact roof boundary from Page 2 active walls)<br>4. **`Page 7` Structural Beam Audit** (`TB-C4C5`, `TB-L1`, `TB-POCK_EW`, `TB-DR` flush bands; `F-IW6` directly on `G-C` = **`0` `TB-GAL` drop beam**!)<br>5. **`Page 6` Electrical / LAN / CCTV Schedule** & **`Page 11`** Front Elevation + **`outputs/plans/svg/page02,03,06,07,11_*.svg`** |
| **`Page 6` Electrical, LAN or PoE CCTV** (`CAM1..4, 6`) | 1. **`Page 6` Plan Diagram** (erase full camera icon + sight-cone wedge/fan together; restore crossed wall lines & room labels e.g. `R2 Back Lobby`, `R5 Open Alcove`)<br>2. **`Page 6` Legend & Circuit Schedule Table** (exact camera count `PoE CCTV (5 Nos.)`, Row `1` `F-R6`, Row `2` `R4 Back Bed L`, Row `7` `R9 Drive + [F-R8] F-IW4` & `Ext. 8kW INV-BAT-1F @ F-IW4`)<br>3. **`docs/KNOWLEDGE_GRAPH.md`** + **`outputs/plans/svg/page06_*.svg`** |
| **`Page 7` Structural Grid & `1F` Support Beams** (`HB1..3`, `TB-*`) | 1. **`Page 7` Column Grid (`G-A..G-D`, `G-1..G-6`) & Transfer Bands**: `TB-C4C5` (`9'-6"` `F-R9S`), `TB-L1` (`9'-6"` `F-R9/R9S`), `TB-POCK_EW` (`G-B<->G-C`), `F-IW6` (`12'×14'` `[F-R8]` stacked directly on `G-C` `C10..C14`, **`0` `TB-GAL` drop beam!**), `TB-DR` (`12'-0"` `18"×6"` flush band `[F-R6D]/[F-R6]`)<br>2. **`Page 7` Bottom Structural Audit Box** + **`docs/KNOWLEDGE_GRAPH.md`** + **`outputs/plans/svg/page07_*.svg`** |
| **Phase-2 Future Plan (`FUT-R1..11`, `FUT-BAL`)** (`Page 2`, `Roadmap`) | 1. **`Page 2` Faded Architectural Blueprint & Right Legend** (full faded CAD walls on `G0 IW1/IW5/IW8/IW10/IW11`, faded doors `FUT-D1/D2/D11/D14` + 90° arcs, faded windows `FUT-W1/W5/W6/W7`, `FUT-LT` skylight, faded furniture & exact remaining `sq. ft.` — zero openings into neighbor plots `OW1`/`OW4`)<br>2. **Verify no Active Utility Clash** (`INV-BAT-1F` clearance on `F-IW4` & Phase-2 forward shift to `F-T1 West`; `FUT-R4` clear of overhead tanks)<br>3. **`docs/FUTURE_PLAN_ROADMAP.md`** |
| **Rooftop Item (`OHT-1`, `SWH-1`, `13x Compact 5+5+3 PV`, `LA`, `OPEN 3-Turn MS-STAIR`, `R9 Sunroof`)** (`Page 3`) | 1. **`Page 3` Built Chhat Polygon + Legend Table Rows 1–6 + Sync Note**<br>2. **Structural Load & Shadow Check** (`OHT-1` on SE `[F-R6]` WC / `G0 R3`; single `~352 sf` `19'-0"×22'-4½"` `5+5+3` PV cluster hidden behind unified `4'-10"` front screen walls across `[F-R9S]/[F-R9]/[F-L1]/[F-R8]`; `5'-6"` open landing plaza at `MS-STAIR` top exit; `SWH-1` West `[F-R7]`; `[F-R9S]` panel-free; `R9->1F` sunroof @ `X=14..98, Y=256..324`)<br>3. **`Page 11` Front Elevation** (`X` positions of SE `OHT-1`, West `SWH-1`, `LA`, `[F-R9]` Sunroof)<br>4. **`Page 6` / `MEP` Docs** (`LA -> E1`, `OHT-1 -> East OW2`, `PV -> INV-BAT-1F under rear 3-turn MS-STAIR -> MDB`) |
| **Outdoor Mechanical (`INV-BAT-1F`, `LPG-1F`)** (`Page 2`) | 1. **`Page 2`** (`INV-BAT-1F` `4'-8"×2'-4"` lockable ventilated cabinet tucked neatly along `F-IW13` under rear `3`-turn `MS-STAIR` `SE Landing 2 / Flight 3` at `X=280.5..308.5", Y=650..706"`)<br>2. **`Page 3`** Row 4 legend note · **`Page 6`** schedule · **`docs/PROJECT_FAQ.md`** · **`synced_mep_and_plumbing_standards.md`** |
| **Any Python / Export Change** (`src/house_model/`) | 1. Re-run **`sync_pdf(...)`** -> [`outputs/plans/digitalized_floor_plan_LABELED.pdf`](../outputs/plans/digitalized_floor_plan_LABELED.pdf)<br>2. Re-run **`export_pdf_pages_svg(...)`** -> `outputs/plans/svg/page01..11_*.svg`<br>3. Visually inspect **`250-DPI` cropped zoom PNGs** via `read_file`<br>4. Run **`PYTHONPATH=src ./.venv/bin/pytest -v tests`** + update **`.agents/LOGBOOK.md`** + **`git commit` & `git push`** to `origin` |

---

## 3. Single-Source-of-Truth Registry (`Where Facts Live`)

- **Dimensions & Grid Coordinates:** [`src/house_model/dimensions.py`](../src/house_model/dimensions.py) *(100% synced across `2D` PDF Pages `01..11`, Multi-Sheet `DXF`, and `Blender 3D` Pages `12..17`)*
- **2D PDF & Vector Overlay Synchronizer:** [`src/house_model/pdf_sync.py`](../src/house_model/pdf_sync.py)
- **DXF & SVG Exporters:** [`src/house_model/cad_export.py`](../src/house_model/cad_export.py)
- **Page-to-Output File Index:** [`docs/OUTPUT_PAGE_MAP.md`](./OUTPUT_PAGE_MAP.md)
- **Design Rationale FAQ:** [`docs/PROJECT_FAQ.md`](./PROJECT_FAQ.md)
- **Phase-2 Future Expansion Spec:** [`docs/FUTURE_PLAN_ROADMAP.md`](./FUTURE_PLAN_ROADMAP.md)
- **Page 11 Note:** [`Page 11`](../outputs/plans/svg/page11_front_elevation_vector.svg) is an optional 2D orthographic height-datum elevation sheet (`+0'-0"` to `+33'-10"`), visually covered alongside synced Blender `Page 12 View 1B` (pending user keep/remove decision).

> **Living Document Rule (`.agents/AGENTS.md` SOP #2):** Whenever any room, utility, beam, camera, or page is added/removed/relocated, update both the impacted outputs AND this graph in the same commit.
