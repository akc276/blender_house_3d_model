# Project Logbook — G+1 Residential House 3D Model (Blender MCP)

---

## 2026-12-12 15:11 IST — Session 1: PDF Dimension Extraction, Blender 3D Build & View 1 Render

### Completed
1. **Environment & Standards Setup:**
   - Initialized Git repository (`git init`), `.gitignore`, `pyproject.toml`, and `.venv` with `pytest`.
2. **PDF Parsing & Coordinate Extraction (`digitalized_floor_plan_LABELED.pdf`, Pages 1–7):**
   - Verified 0.0% discrepancy across the `60'-0" x 60'-0"` plot (`33'-3"` House + `26'-9"` Kitchen Garden + `15'-0"` Dead-End Street) and applied all 5 Critical Overrides.
3. **Modular Codebase & Verification (`src/house_model/`):**
   - `dimensions.py` (exact inches/meters conversion `1 in = 0.0254 m`, `1 ft = 0.3048 m`) + `tests/unit/test_dimensions.py` (`4/4` unit tests passing).
   - `materials.py` (33 contemporary Indian PBR materials for Cycles) and `builder.py` (682 objects across 6 collections).
4. **Blender MCP Execution & View 1 Render:**
   - Connected to Blender 5.3.1 via MCP (`CYCLES` on Apple M3 Pro Metal GPU).
   - Built scene, saved `house_3d_model.blend`, and rendered `renders/view1_front_elevation.png`.

---

## 2026-12-12 15:15 IST — Visual Inspection & View 1 Polish Pass

### Issues Found in Initial View 1 Render & Fixes Applied
1. **Sky Overexposure (`MULTIPLE_SCATTERING` irradiance):** Initial `Strength = 0.65` and `exposure = -0.3` washed out stucco walls, asphalt, and greenery.
   - *Resolution:* Calibrated sky `Strength = 0.09`, `exposure = -0.8`, sun elevation `32°`, azimuth `225°` (SW afternoon sun).
2. **Coplanar Z-Fighting at Plinth & `C1/C2/C3` Columns:** Plinth slabs and `G-1` columns overlapped `OW3` and `HB1` faces, producing dark black artifacts on `R13` and column tops.
   - *Resolution:* Inset indoor plinth slabs inside outer wall inner faces, stopped `C1/C2/C3` at `Z = 144"` under `Beam_HB1_Front`, and split `OW3` coping cleanly around `C2`.
3. **Solar Panel Grazing Angle & Tree Smoothness:** Low camera (`7'-0"`) was edge-on to the `15°` tilted PV panels; tree icospheres looked faceted and limbs protruded from trunks.
   - *Resolution:* Raised `Cam_View1_Front_Elevation` to `Z = 15'-0"` with `shift_y = 0.04` (keeping verticals plumb while revealing the dark-blue PV array, street, porch, terrace, and garden); upgraded tree canopies to smooth-shaded `subdivisions=3` and anchored limbs inside trunk crowns.
4. **Horizon Slab Edge & Asphalt Specular Glare:** Extended `Site_Context_Ground` to `±6000"` and lowered asphalt/earth `Specular IOR Level` so the `15'-0"` dead-end street and solid `X = 60'-0"` end wall read clearly.
5. **Re-Verification:** Rebuilt `house_3d_model.blend`, re-rendered `renders/view1_front_elevation.png`, visually inspected against all 5 overrides (all verified), and re-ran `pytest` (`4/4` passed). Created `README.md`.

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) before rendering View 2 and remaining elevations.

---

## 2026-12-12 15:18 IST — Rooftop Solar Height & OHT-1 / SWH-1 Visibility Fix

### User Feedback
- User questioned why the `7.7 kWp` solar panels were raised on a tall `7'-6"` pergola and noted that `OHT-1` (water tank) and `SWH-1` (solar water heater) were not visible on the G+1 roof in View 1.

### Root Cause & Resolution
- **Root Cause:** Page 3 specified a `7'-6"` GI pergola, which elevated the PV array to `+31'-6"`—visually resembling a third-story steel frame and completely occluding `OHT-1` and `SWH-1` behind it. Additionally, the `1'-6"` front parapet + `1'-0"` tank base kept `OHT-1`/`SWH-1` below the street camera sightline.
- **Resolution:**
  - Replaced the tall `7'-6"` pergola with a sleek low-profile `15°` South-tilt GI roof-mount rail system (`14"` front rail clearance above the `+24'-0"` Upper Chhat slab).
  - Placed `OHT-1` (`5'-6" x 5'-6" x 4'-0"`) on a `3'-0"` RCC staging frame (`+31'-0"` top) and `SWH-1` (`8'-0" x 6'-6" x 4'-6"`) on an `18"` stand (`+30'-0"` drum top) on the LEFT rear so both are unshaded and clearly visible behind the solar array in View 1.
  - Adjusted `Cam_View1_Front_Elevation` (`Z = 18'-0"`, `shift_y = 0.01`) to keep verticals plumb while displaying the full PV array, `SWH-1` tubes/drum, and `OHT-1` tank.
  - Rebuilt `house_3d_model.blend`, re-rendered `renders/view1_front_elevation.png`, verified visually, and passed `pytest` (`4/4`).

### Remaining Backlog
- Await user approval on updated View 1 (`renders/view1_front_elevation.png`) before moving to View 2.

---

## 2026-12-12 15:23 IST — Blind Boundary Walls (OW1/OW4) & Facade Aesthetic Upgrade

### User Feedback
- Neighboring plots sit behind (`OW1`) and left (`OW4`) of the house—remove windows/vents from the rear outer boundary wall while keeping G+1 interior-terrace windows (`F-W1`, `F-W2`, `F-W3`, `F-D7`).
- Remove the plain brown rectangle on the front-right `R13` washroom wall and improve contemporary facade aesthetics.

### Resolution
- **Blind Boundary Walls (`OW1`, `OW4`):** Removed `W2` from `GF_OW1` and `F-V1` from `FF_OW1_FR1` so the rear (`Y = 60'-0"`) and left (`X = 0'-0"`) outer boundary walls have zero openings toward neighboring plots, while preserving G+1 windows (`F-W1`, `F-W2`, `F-W3`, `F-D7`) that face the house's own open terraces. Added neighboring-plot left front compound continuation (`Neighbor_Plot_Wall_Left`) and expanded `Site_Context_Ground` (`±30,000"`) to eliminate horizon gaps.
- **Contemporary Facade Aesthetics:**
  - Replaced `GF_R13_AccentPanel` with continuous horizontal architectural reveal grooves across `OW3` & `R13`, a travertine corner stone pier (`GF_R13_CornerStonePier`), and a minimalist charcoal up-down exterior sconce (`GF_R13_Sconce`).
  - Refined `Beam_HB1_Front` (warm ivory stucco) below the dark slate `FF_Slab_RCC` fascia band with recessed warm soffit downlights over `R9`/`R12`.
  - Framed `F-L1` / `F-D7` (`6'-0"` glass slider) with a clean travertine stone portal, exterior sconce, and warm teak soffit louvers under the Upper Chhat cantilever.
- **Verification:** Rebuilt `house_3d_model.blend` (`708` objects, `35` materials), re-rendered `renders/view1_front_elevation.png`, inspected visually, and verified `pytest` (`4/4` passing).

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) before rendering View 2.

---

## 2026-12-12 15:27 IST — Removed Wall Sconce Fixtures from Front Facade

### User Feedback
- Asked what the small rectangular black dot on the front `R13` washroom wall was.

### Resolution
- Removed `GF_R13_SconceBody`/`GF_R13_SconceGlow` (and `FL1_Sconce_Body`/`FL1_Sconce_Glow`) from `src/house_model/builder.py`—from street distance the small dark fixture read as a stray black dot.
- Rebuilt `house_3d_model.blend` (`704` objects), re-rendered `renders/view1_front_elevation.png`, and verified `pytest` (`4/4` passing).

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) before moving to View 2.

---

## 2026-12-12 16:07 IST — Synced Labeled View 1 Render & Adopted Dual-Render SOP

### User Directive
- Always update both clean (unlabeled) and contractor-labeled renders on every view update.

### Resolution
- Re-rendered `renders/view1_contractor_labeled.png` with `10_Labels_And_Dimensions` active so both `renders/view1_front_elevation.png` and `renders/view1_contractor_labeled.png` reflect the buried RWH First-Flush Filter and unobstructed `D8` garden path.
- Verified `view1_contractor_labeled.png` visually via `read_file`.

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png` + `renders/view1_contractor_labeled.png`) before rendering both clean and labeled versions of View 2.

---

## 2026-12-12 16:12 IST — Rendered View 2 (South-East Garden & East Elevation, Clean + Labeled)

### Completed
- Added `Cam_View2_East_Garden` (`X=80'`, `Y=-30'`, `Z=28'-4"`, `26mm` lens) in `src/house_model/builder.py` and garden/east callouts (`Plan_Trees`, `Plan_VegBeds`, `Plan_RWP`) in `src/house_model/annotations.py`.
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend`, `.glb`, and `.fbx`.
- Rendered both **View 2** variants:
  - `renders/view2_east_garden.png` (clean)
  - `renders/view2_east_garden_labeled.png` (contractor-labeled)
- Visually verified all features in View 2: `MS-STAIR` strictly on right of `F-R6`, `OHT-1` & `SWH-1` on left rear, `7.7 kWp` Solar PV (`15°` South tilt), flush `F-R7` + `F-L1` (`F-D7` 6' slider + `LPG-1F`), `F-P3` glass railing, `OW2` (`V_R13`, `D8` flat zero-step exit, `RWP-1..3`, `IC1..4`, `CAM4`), `26'-9"×60'` Kitchen Garden (no `G2` gate, trees `≥10'` from `OW2`, 4 veg beds, pergola), and `15'` dead-end street closing solidly at `X=60'`.
- Updated `README.md`.

### Remaining Backlog
- Await user approval on View 2 (`renders/view2_east_garden.png` + `renders/view2_east_garden_labeled.png`) before proceeding to View 3.

---

## 2026-12-12 16:17 IST — Rendered View 3 (North-East Rear & Garden Perspective, Clean + Labeled) & Fixed Rear Column Z-Fighting

### Completed
- Added `Cam_View3_Rear_NorthEast` (`X=78'-4"`, `Y=90'`, `Z=28'-4"`, `26mm` lens) in `src/house_model/builder.py` and split `10_Labels_And_Dimensions` into directional subcollections (`Anno_Front_South`, `Anno_Rear_North`, `Anno_Plan_Top`) in `src/house_model/annotations.py` so labeled rear views have zero mirrored opposite-side text.
- **Z-Fighting Fix Caught During Inspection:** Initial View 3 render showed 4 dark vertical Z-fighting lines along rear wall `OW1` (`Y = 720"`) from `G-6` columns (`C20–C23`). Inset `G-6` columns `1"` inside `Y = 719"` in `src/house_model/builder.py`, completely eliminating the artifacts.
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend`, `.glb`, `.fbx`, passed `6/6` tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`), and rendered both **View 3** variants:
  - `renders/view3_rear_northeast.png` (clean)
  - `renders/view3_rear_northeast_labeled.png` (contractor-labeled)
- Updated `README.md`.

### Remaining Backlog
- Await user approval on View 3 (`renders/view3_rear_northeast.png` + `renders/view3_rear_northeast_labeled.png`) before proceeding to View 4.

---

## 2026-12-12 16:35 IST — Removed CAM5, Added 13'-0" G2 Garden Gate, Relocated MS-STAIR Behind F-R6 & Fixed Driveway MDB/Column Alignment

### User Requests & Queries
1. Remove `CAM5_Rear` (neighboring plot behind `OW1`).
2. Add a `13'-0"` gate (`G2`) on the front wall of the Kitchen Garden.
3. Move external `MS-STAIR` into the open pocket behind `F-R6` Store to reclaim the right-side terrace.
4. Clarify what the door/elements beside `D9` attached to `R10` were in the 3D model.

### Changes Applied
- **`CAM5` Removed (`mep_and_furniture.py` + PDF Page 6):** Removed `CAM5_Rear` (`5 PoE CCTVs` active) and updated Page 6.
- **13'-0" `G2` Garden Gate (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Page 4, SVGs):** Added `G2_Garden_13ft` (`X = 423"–579"`, `13'-0" W × 6'-0" H` charcoal MS + teak horizontal slats with flat Kota stone ramp, leaving `2'-0"` solid pier next to `R13`).
- **`MS-STAIR` Relocated Behind `F-R6` (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Pages 2 & 3, SVGs):** Stopped `Roof_Chhat_Mid_Store` at `F-R6`'s north wall (`Y = 569.5"`), removed the right-side stair landing, and placed `MS-STAIR` (`2'-6" × 10'-6"`, `X = 246"–276"`) climbing Southward from `Y = 696"` (`+13'-6"`) to `Y = 570"` (`+24'-0"`) behind `F-R6` Store—leaving the east terrace 100% unobstructed.
- **`R9` Driveway Inspection (`D9` / `D13` / `MDB` / `G-B` Columns):**
  - Confirmed via inside-driveway inspection render (`inspect_driveway.png`) that the door beside `D9` is `D13 (3'-0")` opening from `R9 Driveway` into `R10 Study` per Page 1.
  - Resolved two geometry overlaps spotted during inspection: shifted `D13` to `Y = 250"–286"` and moved `R9_MDB_Box`/`R9_Solar_Inverter`/`R9_NetMeter`/`R9_EV_16A_Point` onto the clear `56"` wall pier (`Y = 200"–247"`); inset `G-B` columns (`C5, C9, C13, C17, C21`) `0.5"` inside `IW10` to eliminate the vertical Z-fighting stripe between `D13` and `D9`.
- **Synced All Deliverables:** Rebuilt `.blend`, `.glb`, `.fbx`, `.dxf`, `.svg`, `digitalized_floor_plan_LABELED.pdf`, updated clean + labeled renders for **View 1, View 2, and View 3**, updated `README.md`, and passed **6/6** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

---

## 2026-12-12 17:55 IST — 2-Turn Open-East Stair, 11'-1" POP/HVAC Ceiling Height, Bhiwani North-Facing Solar/SWH Orientation, Under-Stair Inverter/Battery Cabinet & Front Screen Parapet

### User Requests & Decision Rationale
1. **2-Turn Open-East `MS-STAIR` (`dimensions.py`, `builder.py`):** Rebuilt `MS-STAIR` behind `F-R6` as a compact 3-flight U-turn stair (`X = 243"–317"`, `Y = 570"–646"`, stopping `5'-5"` clear of `OW1`) whose bottom Flight 1 opens eastward onto the open terrace (`X = 317"`) with zero wall obstruction.
2. **POP & Centralized AC/Heating Ceiling Height (`dimensions.py`, `mep_and_furniture.py`, `tests/`):** Verified/maintained `11'-1"` (`133"`) slab soffits on both Ground Floor (`+1'-0"` → `+12'-6"`) and First Floor (`+12'-6"` → `+24'-0"`), allowing a `13"` POP + centralized HVAC duct plenum with `10'-0"` (`120"`) finished clear ceilings.
3. **Bhiwani, Haryana (`28.78° N`, North-Facing Front Gate) Solar & SWH (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Page 3 & Pages 1–4 North arrows):**
   - Since Front Street (`-Y`) faces True North and Rear (`+Y`) faces True South: flipped `7.7 kWp` Solar PV (`14 × 550 Wp`, **`28.0°` True South `+Y` tilt**, zero East overhang at `X = 10"–288.8"`, `53"` Dec 21 noon shade-free pitch) and `SWH-1` (`300 LPD`, **`32.0°` True South `+Y` tilt**, shifted to `X = 102"–198"`, `Y = 554"–618"` side-by-side beside `OHT-1` so `OHT-1` never shades `SWH-1` at noon/afternoon and `SWH-1` never shades PV Row 2 on Dec 21). Calibrated sky sun azimuth to `260°` (late-afternoon Bhiwani WNW sun catching both North front facade, West garden, and South tilted solar surfaces).
4. **Outdoor Cemented & Locked Inverter + Battery Cabinet (`dimensions.py`, `materials.py`, `mep_and_furniture.py`, `annotations.py`, `cad_export.py`, PDF Pages 2 & 6):**
   - Built a waterproof `5'-6" × 2'-0" × 6'-3"` cemented enclosure (`X = 247.5"–313.5"`, `Y = 570"–594"`, `Z = 150"–225"`, clear of Landing 2 & Flight 1/2) tucked beneath `MS-STAIR`, housing the wall-mounted `8 kW` Hybrid Solar Inverter + DCDB/SPD + **8 active `12V 200Ah` Tall Tubular Batteries (`96V, 19.2 kWh` for 7 kW) + 4 open spare expansion bays** behind lockable louvered charcoal MS doors with stainless hasp and brass padlock.
5. **Front Solar Screen Parapet (`builder.py`, `annotations.py`):**
   - Raised `Roof_Parapet_Front` (`Y = 307"–313"`, `X = 0"–296"`) to **`4'-10"` (`Z = 288"–346.5"`)** with dual `accent_slate` horizontal architectural reveals and short stepped side returns (`Y = 313"–338"`). *Decision Rationale:* Completely conceals solar backs & aluminum struts from North street level (`View 1`) with zero South shading, while keeping `Y > 338"` side parapets low (`14"`) so West (`+X`) afternoon sun is never blocked from PV panels.

### Verification & Synced Outputs
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend` (all annotation layers restored visible), exported `digitalized_house_3d_model.glb`, `digitalized_house_3d_model.fbx`, `digitalized_floor_plan_LABELED.dxf`, and `digitalized_floor_plan_page1.svg`..`page4.svg`, and updated `digitalized_floor_plan_LABELED.pdf`.
- Rendered & visually verified **all 6 synced PNGs**:
  - `renders/view1_front_elevation.png` + `renders/view1_contractor_labeled.png`
  - `renders/view2_east_garden.png` + `renders/view2_east_garden_labeled.png`
  - `renders/view3_rear_northeast.png` + `renders/view3_rear_northeast_labeled.png`
- Passed **`6/6`** pytest checks (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

### Remaining Backlog
- Await user feedback on whether to keep the stepped West parapet (unshaded afternoon PV generation) or wrap a taller louver/parapet along the side, and approval to proceed to **View 4**.

---

## 2026-12-12 18:32 IST — Aligned F-L1/F-R6 + RCC Transfer Beams, Kitchen Chimney Outlets, Full RWH Piping + Curved OHT-1 Roof, Rounded Turning Ramps & Clean Left Boundary

### User Requests & Decision Rationale
1. **Aligned `F-L1` & `F-R6` + Concealed Transfer Beams (`dimensions.py`, `builder.py`, `mep_and_furniture.py`, `cad_export.py`, `tests/`, PDF Pages 2 & 7):**
   - Identified PDF Page 2 discrepancy (`12'-6"` vs `6'-0"` sum `24'-8"` vs `26'-5.5"` while drawn flush). Widened `F-L1` to `14'-8"` (`X_FL1_OUT == X_FR6_OUT == 317.5"`) in `4.5"` AAC, centered `F-D7` (`189"–261"`), and added/documented 3 concealed 1F RCC Transfer Beams inside the `13"` GF POP plenum: `TB-1` (`9"×17"` under `F-L1` front `G-B→G-D`), `TB-2` (`9"×17"` continuous under aligned `F-L1`/`F-R6` East wall `G-3→G-5`), and `TB-3` (`9"×15"` under `F-R6` North + Inv/Bat Cab `G-C→TB-2`). Zero mid-slab point pressure.
2. **Kitchen Chimney Outlets & 16A Sockets (`builder.py`, `mep_and_furniture.py`, `cad_export.py`, PDF Pages 1, 2 & 6):**
   - Avoided venting through blind neighbor wall `OW4`: added `R7` `6"` horizontal duct + louvered exterior cowl exiting `GF_R7_South` at `+8'-0"` into open `R9 Driveway` air, plus `F-R7` `6"` vertical duct exiting through Upper Chhat roof with stainless mushroom rain cap screened behind the `4'-10"` parapet (preventing facade grease stains), and `16A` chimney sockets at `7'-0"`.
3. **Complete RWH Drainage + Curved `OHT-1` Tank Roof + Street Exhaust (`builder.py`, `mep_and_furniture.py`, `annotations.py`, `cad_export.py`, PDF Pages 3–5):**
   - Added barrel-curved waterproof RCC shell (`8"` crown) + overflow drain on `OHT-1` so rainwater never ponds; added dual G+1 Upper Chhat `RWH` downspouts (`Front` & `Rear`, routed along `OW1` parapet away from `MS-STAIR`), continuous visible green `OW2` apron collector header feeding `RWH_FirstFlush_Filter` -> `4'×4'×8'D` `Garden_RWH_Cover` Pit -> `4"` monsoon water exhaust pipe exiting beside `OW2` (`X = 414"`) into the front street drain.
4. **Removed Left Extending Context Wall & Added Rounded Bullnose Turning Ramps (`builder.py`):**
   - Deleted `Neighbor_Plot_Wall_Left` & `Neighbor_Plot_Wall_LeftCap` (`X < 0`); replaced rectangular ramps at `G1` & `G2` with `_add_rounded_apron_ramp` smooth S-curved, flared bullnose shoulder ramps for effortless car turning.
5. **Centralized HVAC Duct Ceiling Check:**
   - Audited `11'-1"` clear slab soffits (`138"` F2F inside `+24'-0"` cap): while `+6"`/`+12"` taller than the PDF (`13"` POP plenum gives `10'-0"` finished height inside each bay), `12"` RCC drop/transfer beams sit right at `10'-0"` soffit. Prepared recommendation to bump roof height to `+25'-0"` (`12'-0"` F2F) or `+26'-0"` (`12'-6"` F2F) if main trunk ducts must cross underneath beams.

### Verification & Synced Outputs
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend` (all annotation layers visible), `.glb`, `.fbx`, `.dxf`, `.svg`, updated `digitalized_floor_plan_LABELED.pdf`, and re-rendered & inspected all 6 synced PNGs (`View 1`, `View 2`, `View 3` × clean + labeled).
- Passed **`6/6`** unit tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

### Remaining Backlog
- Await user decision on whether to raise floor-to-floor height (`+25'-0"` / `+26'-0"` roof cap) for crossing centralized HVAC trunk ducts under RCC beams before proceeding to **View 4**.

---

## 2026-12-12 15:35 IST — Added R13 Washroom Door Inside R11 (`D14`) in 3D Model & PDF Map

### User Request
- Add a door for `R13` Washroom inside `R11` Drawing Room (`D14`), and update `digitalized_floor_plan_LABELED.pdf` Page 1 map as well.

### Changes Applied
- **3D Model (`src/house_model/builder.py` & `house_3d_model.blend`):**
  - Added `D14` (`2'-6"` W × `7'-0"` H teak door assembly at `X = 338"–368"` on `GF_IW5`, `Y = 106"–115"`) opening between `R11` Drawing Room and `R13` Washroom (preserving `D12` from `R12` Front Porch, matching `R1`/`R3` dual-door access).
  - Rebuilt `house_3d_model.blend` (`712` objects, `35` materials) via Blender MCP.
- **PDF Map (`digitalized_floor_plan_LABELED.pdf`, Page 1):**
  - Edited Page 1 vector drawing natively via PyMuPDF to add the `2'-6"` wall cutout on `IW5` above `R13`, the `D14 (2'-6")` door leaf and dashed quarter-circle swing arc (`[3.7 1.6]`) inside `R11`, the `D14 (2'-6")` pill badge formatted identically to `D10`/`D11`/`D12`, and updated the legend entry from `Doors D1–D13` to `Doors D1–D14`.
  - Verified zoomed Page 1 render (`zoom_d14.png`) and full Page 1 (`page_01_updated.png`), and re-ran `pytest` (`4/4` passing).

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) and updated Page 1 map before proceeding to View 2.

---

## 2026-12-12 15:48 IST — Added Editable CAD (DXF/SVG) & Universal 3D Model Files (GLB/FBX/BLEND)

### User Request
- Provide widely accepted, digitally editable floor plan formats and include the 3D model files directly in the workspace root as digitalized versions.

### Changes Applied
- **Editable CAD & Vector Floor Plans (`src/house_model/cad_export.py`):**
  - Exported `digitalized_floor_plan_LABELED.dxf` (AutoCAD R2010 DXF, 1:1 inches, 14 organized CAD layers covering Ground Floor with `D14`, Kitchen Garden + `15'` Dead-End Street, First Floor `G+1`, and Upper Chhat Roof + Solar/OHT-1/SWH-1).
  - Exported `digitalized_floor_plan_page1.svg` through `digitalized_floor_plan_page4.svg` from `digitalized_floor_plan_LABELED.pdf` for vector editing in Illustrator/Inkscape/Figma.
- **Universal 3D Model Files in Workspace Root:**
  - Exported `digitalized_house_3d_model.glb` (`964 KB`, glTF 2.0 with PBR materials, excluding the 1.5 km background plane so viewers frame the `60'×60'` plot + `15'` street tightly).
  - Exported `digitalized_house_3d_model.fbx` (`1.6 MB`) and saved `digitalized_house_3d_model.blend` (`399 KB`).
- **Verification:** Added `tests/unit/test_exports.py`; all `6/6` tests pass via `PYTHONPATH=src ./.venv/bin/pytest -v tests`. Updated `README.md`.

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) before proceeding to View 2.

---

## 2026-12-12 16:00 IST — Elder-Friendly Zero-Step Ground Floor (D8 Flat) & Toggleable 3D Contractor Annotations

### User Request
- Explain why `D8` sat high above the garden, remove steps after `D8` so elders can move freely around the house and garden with minimal/zero steps.
- Advise on and add toggleable 3D labels & dimensions for contractor handoff renders.

### Root Cause & Resolution
- **Why `D8` Sat High:** Ground Floor FFL was originally set to `+2'-6"` (`30"`) per the generic Page 7 plinth note while the garden sat at `0"–4"`, creating a `2'-2"` drop at `D8` and `1'-6"` steps at porch/driveway doorways.
- **Elder-Friendly Flat Design (0 Steps):**
  - Unified `Z_GF_FFL_IN = 12.0"` (`+1'-0"`) with `Z_DRIVE_PORCH_IN = 12.0"` and graded the Kitchen Garden + `D8` Kota stone exit (`Z_GARDEN_FFL_IN = 11.5"`) flush with `D8`—eliminating all steps at `D8`, `D9`, `D10`, `D11`, `D12`, and `D13`.
  - Adjusted `R5` indoor U-turn staircase (`+1'-0"` → `+13'-6"`, `20 × 7.5"` risers) and grounded all garden beds, pergola, trees, and RWH/IC covers cleanly at the raised garden grade.
- **Toggleable Contractor Labels (`src/house_model/annotations.py`):**
  - Added `10_Labels_And_Dimensions` collection (`51` shadow-free `visible_shadow = False` 3D text callouts & dimension lines for plot width `60'-0"`, `33'-3"` house, `26'-9"` garden, `G1`, `OW3`, `+13'-6"`, `+24'-0"`, rooms, `OHT-1`, `SWH-1`, `7.7 kWp` Solar, `MS-STAIR`, and `D8`).
  - Rendered both clean `renders/view1_front_elevation.png` and annotated `renders/view1_contractor_labeled.png` while keeping `10_Labels_And_Dimensions` visible and one-click toggleable in the Outliner of `.blend` files.
- **Verification:** Passed `6/6` tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`); updated `.blend`, `.glb`, `.fbx`, `README.md`.

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png` / `renders/view1_contractor_labeled.png`) and preference on labeled vs. clean renders for Views 2+.

---

## 2026-12-12 16:05 IST — Buried RWH First-Flush Filter Flush Below Garden Grade

### User Feedback
- Asked what the bright green cube sitting right outside `D8` in the garden was.

### Root Cause & Resolution
- **Root Cause:** `RWH_FirstFlush_Filter` (`3'×2'×3'D`) in `src/house_model/mep_and_furniture.py` was extruded `32"` *above* the garden surface (`Y = 370"–394"`), overlapping the `D8` stepping-stone walkway.
- **Resolution:** Moved `RWH_FirstFlush_Filter` north of the `D8` walkway (`Y = 415"–439"`) and buried it underground with a flush concrete inspection lid (`RWH_FirstFlush_LidHandle`), leaving the `D8` garden path 100% flat and unobstructed.
- **Verification:** Rebuilt `house_3d_model.blend`, `.glb`, `.fbx`, re-rendered `renders/view1_front_elevation.png`, inspected visually, and passed `pytest` (`6/6`).

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) before moving to View 2.

---

## 2026-12-12 16:07 IST — Synced Labeled View 1 Render & Adopted Dual-Render SOP

### User Directive
- Always update both clean (unlabeled) and contractor-labeled renders on every view update.

### Resolution
- Re-rendered `renders/view1_contractor_labeled.png` with `10_Labels_And_Dimensions` active so both `renders/view1_front_elevation.png` and `renders/view1_contractor_labeled.png` reflect the buried RWH First-Flush Filter and unobstructed `D8` garden path.
- Verified `view1_contractor_labeled.png` visually via `read_file`.

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png` + `renders/view1_contractor_labeled.png`) before rendering both clean and labeled versions of View 2.

---

## 2026-12-12 16:12 IST — Rendered View 2 (South-East Garden & East Elevation, Clean + Labeled)

### Completed
- Added `Cam_View2_East_Garden` (`X=80'`, `Y=-30'`, `Z=28'-4"`, `26mm` lens) in `src/house_model/builder.py` and garden/east callouts (`Plan_Trees`, `Plan_VegBeds`, `Plan_RWP`) in `src/house_model/annotations.py`.
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend`, `.glb`, and `.fbx`.
- Rendered both **View 2** variants:
  - `renders/view2_east_garden.png` (clean)
  - `renders/view2_east_garden_labeled.png` (contractor-labeled)
- Visually verified all features in View 2: `MS-STAIR` strictly on right of `F-R6`, `OHT-1` & `SWH-1` on left rear, `7.7 kWp` Solar PV (`15°` South tilt), flush `F-R7` + `F-L1` (`F-D7` 6' slider + `LPG-1F`), `F-P3` glass railing, `OW2` (`V_R13`, `D8` flat zero-step exit, `RWP-1..3`, `IC1..4`, `CAM4`), `26'-9"×60'` Kitchen Garden (no `G2` gate, trees `≥10'` from `OW2`, 4 veg beds, pergola), and `15'` dead-end street closing solidly at `X=60'`.
- Updated `README.md`.

### Remaining Backlog
- Await user approval on View 2 (`renders/view2_east_garden.png` + `renders/view2_east_garden_labeled.png`) before proceeding to View 3.

---

## 2026-12-12 16:17 IST — Rendered View 3 (North-East Rear & Garden Perspective, Clean + Labeled) & Fixed Rear Column Z-Fighting

### Completed
- Added `Cam_View3_Rear_NorthEast` (`X=78'-4"`, `Y=90'`, `Z=28'-4"`, `26mm` lens) in `src/house_model/builder.py` and split `10_Labels_And_Dimensions` into directional subcollections (`Anno_Front_South`, `Anno_Rear_North`, `Anno_Plan_Top`) in `src/house_model/annotations.py` so labeled rear views have zero mirrored opposite-side text.
- **Z-Fighting Fix Caught During Inspection:** Initial View 3 render showed 4 dark vertical Z-fighting lines along rear wall `OW1` (`Y = 720"`) from `G-6` columns (`C20–C23`). Inset `G-6` columns `1"` inside `Y = 719"` in `src/house_model/builder.py`, completely eliminating the artifacts.
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend`, `.glb`, `.fbx`, passed `6/6` tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`), and rendered both **View 3** variants:
  - `renders/view3_rear_northeast.png` (clean)
  - `renders/view3_rear_northeast_labeled.png` (contractor-labeled)
- Updated `README.md`.

### Remaining Backlog
- Await user approval on View 3 (`renders/view3_rear_northeast.png` + `renders/view3_rear_northeast_labeled.png`) before proceeding to View 4.

---

## 2026-12-12 16:35 IST — Removed CAM5, Added 13'-0" G2 Garden Gate, Relocated MS-STAIR Behind F-R6 & Fixed Driveway MDB/Column Alignment

### User Requests & Queries
1. Remove `CAM5_Rear` (neighboring plot behind `OW1`).
2. Add a `13'-0"` gate (`G2`) on the front wall of the Kitchen Garden.
3. Move external `MS-STAIR` into the open pocket behind `F-R6` Store to reclaim the right-side terrace.
4. Clarify what the door/elements beside `D9` attached to `R10` were in the 3D model.

### Changes Applied
- **`CAM5` Removed (`mep_and_furniture.py` + PDF Page 6):** Removed `CAM5_Rear` (`5 PoE CCTVs` active) and updated Page 6.
- **13'-0" `G2` Garden Gate (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Page 4, SVGs):** Added `G2_Garden_13ft` (`X = 423"–579"`, `13'-0" W × 6'-0" H` charcoal MS + teak horizontal slats with flat Kota stone ramp, leaving `2'-0"` solid pier next to `R13`).
- **`MS-STAIR` Relocated Behind `F-R6` (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Pages 2 & 3, SVGs):** Stopped `Roof_Chhat_Mid_Store` at `F-R6`'s north wall (`Y = 569.5"`), removed the right-side stair landing, and placed `MS-STAIR` (`2'-6" × 10'-6"`, `X = 246"–276"`) climbing Southward from `Y = 696"` (`+13'-6"`) to `Y = 570"` (`+24'-0"`) behind `F-R6` Store—leaving the east terrace 100% unobstructed.
- **`R9` Driveway Inspection (`D9` / `D13` / `MDB` / `G-B` Columns):**
  - Confirmed via inside-driveway inspection render (`inspect_driveway.png`) that the door beside `D9` is `D13 (3'-0")` opening from `R9 Driveway` into `R10 Study` per Page 1.
  - Resolved two geometry overlaps spotted during inspection: shifted `D13` to `Y = 250"–286"` and moved `R9_MDB_Box`/`R9_Solar_Inverter`/`R9_NetMeter`/`R9_EV_16A_Point` onto the clear `56"` wall pier (`Y = 200"–247"`); inset `G-B` columns (`C5, C9, C13, C17, C21`) `0.5"` inside `IW10` to eliminate the vertical Z-fighting stripe between `D13` and `D9`.
- **Synced All Deliverables:** Rebuilt `.blend`, `.glb`, `.fbx`, `.dxf`, `.svg`, `digitalized_floor_plan_LABELED.pdf`, updated clean + labeled renders for **View 1, View 2, and View 3**, updated `README.md`, and passed **6/6** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

---

## 2026-12-12 17:55 IST — 2-Turn Open-East Stair, 11'-1" POP/HVAC Ceiling Height, Bhiwani North-Facing Solar/SWH Orientation, Under-Stair Inverter/Battery Cabinet & Front Screen Parapet

### User Requests & Decision Rationale
1. **2-Turn Open-East `MS-STAIR` (`dimensions.py`, `builder.py`):** Rebuilt `MS-STAIR` behind `F-R6` as a compact 3-flight U-turn stair (`X = 243"–317"`, `Y = 570"–646"`, stopping `5'-5"` clear of `OW1`) whose bottom Flight 1 opens eastward onto the open terrace (`X = 317"`) with zero wall obstruction.
2. **POP & Centralized AC/Heating Ceiling Height (`dimensions.py`, `mep_and_furniture.py`, `tests/`):** Verified/maintained `11'-1"` (`133"`) slab soffits on both Ground Floor (`+1'-0"` → `+12'-6"`) and First Floor (`+12'-6"` → `+24'-0"`), allowing a `13"` POP + centralized HVAC duct plenum with `10'-0"` (`120"`) finished clear ceilings.
3. **Bhiwani, Haryana (`28.78° N`, North-Facing Front Gate) Solar & SWH (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Page 3 & Pages 1–4 North arrows):**
   - Since Front Street (`-Y`) faces True North and Rear (`+Y`) faces True South: flipped `7.7 kWp` Solar PV (`14 × 550 Wp`, **`28.0°` True South `+Y` tilt**, zero East overhang at `X = 10"–288.8"`, `53"` Dec 21 noon shade-free pitch) and `SWH-1` (`300 LPD`, **`32.0°` True South `+Y` tilt**, shifted to `X = 102"–198"`, `Y = 554"–618"` side-by-side beside `OHT-1` so `OHT-1` never shades `SWH-1` at noon/afternoon and `SWH-1` never shades PV Row 2 on Dec 21). Calibrated sky sun azimuth to `260°` (late-afternoon Bhiwani WNW sun catching both North front facade, West garden, and South tilted solar surfaces).
4. **Outdoor Cemented & Locked Inverter + Battery Cabinet (`dimensions.py`, `materials.py`, `mep_and_furniture.py`, `annotations.py`, `cad_export.py`, PDF Pages 2 & 6):**
   - Built a waterproof `5'-6" × 2'-0" × 6'-3"` cemented enclosure (`X = 247.5"–313.5"`, `Y = 570"–594"`, `Z = 150"–225"`, clear of Landing 2 & Flight 1/2) tucked beneath `MS-STAIR`, housing the wall-mounted `8 kW` Hybrid Solar Inverter + DCDB/SPD + **8 active `12V 200Ah` Tall Tubular Batteries (`96V, 19.2 kWh` for 7 kW) + 4 open spare expansion bays** behind lockable louvered charcoal MS doors with stainless hasp and brass padlock.
5. **Front Solar Screen Parapet (`builder.py`, `annotations.py`):**
   - Raised `Roof_Parapet_Front` (`Y = 307"–313"`, `X = 0"–296"`) to **`4'-10"` (`Z = 288"–346.5"`)** with dual `accent_slate` horizontal architectural reveals and short stepped side returns (`Y = 313"–338"`). *Decision Rationale:* Completely conceals solar backs & aluminum struts from North street level (`View 1`) with zero South shading, while keeping `Y > 338"` side parapets low (`14"`) so West (`+X`) afternoon sun is never blocked from PV panels.

### Verification & Synced Outputs
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend` (all annotation layers restored visible), exported `digitalized_house_3d_model.glb`, `digitalized_house_3d_model.fbx`, `digitalized_floor_plan_LABELED.dxf`, and `digitalized_floor_plan_page1.svg`..`page4.svg`, and updated `digitalized_floor_plan_LABELED.pdf`.
- Rendered & visually verified **all 6 synced PNGs**:
  - `renders/view1_front_elevation.png` + `renders/view1_contractor_labeled.png`
  - `renders/view2_east_garden.png` + `renders/view2_east_garden_labeled.png`
  - `renders/view3_rear_northeast.png` + `renders/view3_rear_northeast_labeled.png`
- Passed **`6/6`** pytest checks (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

### Remaining Backlog
- Await user feedback on whether to keep the stepped West parapet (unshaded afternoon PV generation) or wrap a taller louver/parapet along the side, and approval to proceed to **View 4**.

---

## 2026-12-12 18:32 IST — Aligned F-L1/F-R6 + RCC Transfer Beams, Kitchen Chimney Outlets, Full RWH Piping + Curved OHT-1 Roof, Rounded Turning Ramps & Clean Left Boundary

### User Requests & Decision Rationale
1. **Aligned `F-L1` & `F-R6` + Concealed Transfer Beams (`dimensions.py`, `builder.py`, `mep_and_furniture.py`, `cad_export.py`, `tests/`, PDF Pages 2 & 7):**
   - Identified PDF Page 2 discrepancy (`12'-6"` vs `6'-0"` sum `24'-8"` vs `26'-5.5"` while drawn flush). Widened `F-L1` to `14'-8"` (`X_FL1_OUT == X_FR6_OUT == 317.5"`) in `4.5"` AAC, centered `F-D7` (`189"–261"`), and added/documented 3 concealed 1F RCC Transfer Beams inside the `13"` GF POP plenum: `TB-1` (`9"×17"` under `F-L1` front `G-B→G-D`), `TB-2` (`9"×17"` continuous under aligned `F-L1`/`F-R6` East wall `G-3→G-5`), and `TB-3` (`9"×15"` under `F-R6` North + Inv/Bat Cab `G-C→TB-2`). Zero mid-slab point pressure.
2. **Kitchen Chimney Outlets & 16A Sockets (`builder.py`, `mep_and_furniture.py`, `cad_export.py`, PDF Pages 1, 2 & 6):**
   - Avoided venting through blind neighbor wall `OW4`: added `R7` `6"` horizontal duct + louvered exterior cowl exiting `GF_R7_South` at `+8'-0"` into open `R9 Driveway` air, plus `F-R7` `6"` vertical duct exiting through Upper Chhat roof with stainless mushroom rain cap screened behind the `4'-10"` parapet (preventing facade grease stains), and `16A` chimney sockets at `7'-0"`.
3. **Complete RWH Drainage + Curved `OHT-1` Tank Roof + Street Exhaust (`builder.py`, `mep_and_furniture.py`, `annotations.py`, `cad_export.py`, PDF Pages 3–5):**
   - Added barrel-curved waterproof RCC shell (`8"` crown) + overflow drain on `OHT-1` so rainwater never ponds; added dual G+1 Upper Chhat `RWH` downspouts (`Front` & `Rear`, routed along `OW1` parapet away from `MS-STAIR`), continuous visible green `OW2` apron collector header feeding `RWH_FirstFlush_Filter` -> `4'×4'×8'D` `Garden_RWH_Cover` Pit -> `4"` monsoon water exhaust pipe exiting beside `OW2` (`X = 414"`) into the front street drain.
4. **Removed Left Extending Context Wall & Added Rounded Bullnose Turning Ramps (`builder.py`):**
   - Deleted `Neighbor_Plot_Wall_Left` & `Neighbor_Plot_Wall_LeftCap` (`X < 0`); replaced rectangular ramps at `G1` & `G2` with `_add_rounded_apron_ramp` smooth S-curved, flared bullnose shoulder ramps for effortless car turning.
5. **Centralized HVAC Duct Ceiling Check:**
   - Audited `11'-1"` clear slab soffits (`138"` F2F inside `+24'-0"` cap): while `+6"`/`+12"` taller than the PDF (`13"` POP plenum gives `10'-0"` finished height inside each bay), `12"` RCC drop/transfer beams sit right at `10'-0"` soffit. Prepared recommendation to bump roof height to `+25'-0"` (`12'-0"` F2F) or `+26'-0"` (`12'-6"` F2F) if main trunk ducts must cross underneath beams.

### Verification & Synced Outputs
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend` (all annotation layers visible), `.glb`, `.fbx`, `.dxf`, `.svg`, updated `digitalized_floor_plan_LABELED.pdf`, and re-rendered & inspected all 6 synced PNGs (`View 1`, `View 2`, `View 3` × clean + labeled).
- Passed **`6/6`** unit tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

### Remaining Backlog
- Await user decision on whether to raise floor-to-floor height (`+25'-0"` / `+26'-0"` roof cap) for crossing centralized HVAC trunk ducts under RCC beams before proceeding to **View 4**.

---

## 2026-12-12 15:54 IST — Full MEP Systems, Furniture & Blender Viewport Color Fix

### User Request
- Add full electrical (plugs, sockets, switchboards, LED bulbs, ceiling fans, Split ACs, MDB/Solar Inverter/EV point), LAN (NVR rack, Cat6 conduits, PoE Wi-Fi AP), 6 PoE CCTVs, orthogonal plumbing (Cold CPVC, Solar Hot Water, Sewer + IC1–IC4, Separate RWH + First-Flush, PNG gas), and full interior/terrace furniture.
- Explain and fix why colors were only visible in rendered images and not in the open Blender viewport.

### Root Cause & Resolution
- **Why Blender Viewport Was Grey:** Blender's 3D Viewport defaults to `SOLID` shading mode, which reads `mat.diffuse_color` rather than the Cycles Principled BSDF shader node tree (`Base Color`).
  - *Fix:* Synced `mat.diffuse_color`, `mat.roughness`, and `mat.metallic` across all 51 materials in `src/house_model/materials.py` AND switched open `VIEW_3D` spaces in `src/house_model/builder.py` to `MATERIAL` shading (`color_type = 'MATERIAL'`). Verified visually via Blender window screenshot.
- **Full MEP & Furniture (`src/house_model/mep_and_furniture.py`):**
  - `07_MEP_Electrical_LAN_CCTV` (`208` objects): Exact Page 6 `(X, Y, Z)` switchboards, sockets, Split ACs (`R4, R6, R8, R10, R11, F-R4`), ceiling fans & LED bulbs in all rooms, `R9` MDB/8kW Solar Inverter/EV point, `R10` NVR+PoE Rack, `R8` PoE Wi-Fi AP, 6 PoE CCTVs (`CAM1–CAM6`), and orthogonal red power / cyan Cat6 LAN conduits.
  - `08_MEP_Plumbing` (`41` objects): Exact Page 5 orthogonal `1"` CPVC Cold Rising Main, `3/4"` Solar Hot Water, `110/150mm` Sewer stacks + `IC1–IC4`, Separate RWH downpipes `RWP-1..3` + First-Flush Filter, and `32mm` GI PNG gas line.
  - `09_Furniture_And_Fixtures` (`92` objects): Queen beds + side tables (`R4, R6, F-R4`), L-kitchen counters + sinks + hobs + chimneys + fridges + upper cabinets (`R7, F-R7`), 6-seat dining set + living sofa + TV console (`R8`), study desk + chair + bookshelf (`R10`), drawing room sofa + table + TV console (`R11`), WCs + basins + mirrors (`R1, R3, R13, F-R1`), washing machine (`R2`), and `F-L1`/`F-T1` patio furniture.
- **Re-Export & Verification:** Rebuilt `house_3d_model.blend` (`1,053` objects, `51` materials), updated `digitalized_house_3d_model.blend`, `.glb` (`1.59 MB`), `.fbx` (`2.44 MB`), re-rendered `renders/view1_front_elevation.png`, and verified `pytest` (`6/6` passing).

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) before proceeding to View 2.

---

## 2026-12-12 16:00 IST — Elder-Friendly Zero-Step Ground Floor (D8 Flat) & Toggleable 3D Contractor Annotations

### User Request
- Explain why `D8` sat high above the garden, remove steps after `D8` so elders can move freely around the house and garden with minimal/zero steps.
- Advise on and add toggleable 3D labels & dimensions for contractor handoff renders.

### Root Cause & Resolution
- **Why `D8` Sat High:** Ground Floor FFL was originally set to `+2'-6"` (`30"`) per the generic Page 7 plinth note while the garden sat at `0"–4"`, creating a `2'-2"` drop at `D8` and `1'-6"` steps at porch/driveway doorways.
- **Elder-Friendly Flat Design (0 Steps):**
  - Unified `Z_GF_FFL_IN = 12.0"` (`+1'-0"`) with `Z_DRIVE_PORCH_IN = 12.0"` and graded the Kitchen Garden + `D8` Kota stone exit (`Z_GARDEN_FFL_IN = 11.5"`) flush with `D8`—eliminating all steps at `D8`, `D9`, `D10`, `D11`, `D12`, and `D13`.
  - Adjusted `R5` indoor U-turn staircase (`+1'-0"` → `+13'-6"`, `20 × 7.5"` risers) and grounded all garden beds, pergola, trees, and RWH/IC covers cleanly at the raised garden grade.
- **Toggleable Contractor Labels (`src/house_model/annotations.py`):**
  - Added `10_Labels_And_Dimensions` collection (`51` shadow-free `visible_shadow = False` 3D text callouts & dimension lines for plot width `60'-0"`, `33'-3"` house, `26'-9"` garden, `G1`, `OW3`, `+13'-6"`, `+24'-0"`, rooms, `OHT-1`, `SWH-1`, `7.7 kWp` Solar, `MS-STAIR`, and `D8`).
  - Rendered both clean `renders/view1_front_elevation.png` and annotated `renders/view1_contractor_labeled.png` while keeping `10_Labels_And_Dimensions` visible and one-click toggleable in the Outliner of `.blend` files.
- **Verification:** Passed `6/6` tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`); updated `.blend`, `.glb`, `.fbx`, `README.md`.

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png` / `renders/view1_contractor_labeled.png`) and preference on labeled vs. clean renders for Views 2+.

---

## 2026-12-12 16:05 IST — Buried RWH First-Flush Filter Flush Below Garden Grade

### User Feedback
- Asked what the bright green cube sitting right outside `D8` in the garden was.

### Root Cause & Resolution
- **Root Cause:** `RWH_FirstFlush_Filter` (`3'×2'×3'D`) in `src/house_model/mep_and_furniture.py` was extruded `32"` *above* the garden surface (`Y = 370"–394"`), overlapping the `D8` stepping-stone walkway.
- **Resolution:** Moved `RWH_FirstFlush_Filter` north of the `D8` walkway (`Y = 415"–439"`) and buried it underground with a flush concrete inspection lid (`RWH_FirstFlush_LidHandle`), leaving the `D8` garden path 100% flat and unobstructed.
- **Verification:** Rebuilt `house_3d_model.blend`, `.glb`, `.fbx`, re-rendered `renders/view1_front_elevation.png`, inspected visually, and passed `pytest` (`6/6`).

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png`) before moving to View 2.

---

## 2026-12-12 16:07 IST — Synced Labeled View 1 Render & Adopted Dual-Render SOP

### User Directive
- Always update both clean (unlabeled) and contractor-labeled renders on every view update.

### Resolution
- Re-rendered `renders/view1_contractor_labeled.png` with `10_Labels_And_Dimensions` active so both `renders/view1_front_elevation.png` and `renders/view1_contractor_labeled.png` reflect the buried RWH First-Flush Filter and unobstructed `D8` garden path.
- Verified `view1_contractor_labeled.png` visually via `read_file`.

### Remaining Backlog
- Await user approval on View 1 (`renders/view1_front_elevation.png` + `renders/view1_contractor_labeled.png`) before rendering both clean and labeled versions of View 2.

---

## 2026-12-12 16:12 IST — Rendered View 2 (South-East Garden & East Elevation, Clean + Labeled)

### Completed
- Added `Cam_View2_East_Garden` (`X=80'`, `Y=-30'`, `Z=28'-4"`, `26mm` lens) in `src/house_model/builder.py` and garden/east callouts (`Plan_Trees`, `Plan_VegBeds`, `Plan_RWP`) in `src/house_model/annotations.py`.
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend`, `.glb`, and `.fbx`.
- Rendered both **View 2** variants:
  - `renders/view2_east_garden.png` (clean)
  - `renders/view2_east_garden_labeled.png` (contractor-labeled)
- Visually verified all features in View 2: `MS-STAIR` strictly on right of `F-R6`, `OHT-1` & `SWH-1` on left rear, `7.7 kWp` Solar PV (`15°` South tilt), flush `F-R7` + `F-L1` (`F-D7` 6' slider + `LPG-1F`), `F-P3` glass railing, `OW2` (`V_R13`, `D8` flat zero-step exit, `RWP-1..3`, `IC1..4`, `CAM4`), `26'-9"×60'` Kitchen Garden (no `G2` gate, trees `≥10'` from `OW2`, 4 veg beds, pergola), and `15'` dead-end street closing solidly at `X=60'`.
- Updated `README.md`.

### Remaining Backlog
- Await user approval on View 2 (`renders/view2_east_garden.png` + `renders/view2_east_garden_labeled.png`) before proceeding to View 3.

---

## 2026-12-12 16:17 IST — Rendered View 3 (North-East Rear & Garden Perspective, Clean + Labeled) & Fixed Rear Column Z-Fighting

### Completed
- Added `Cam_View3_Rear_NorthEast` (`X=78'-4"`, `Y=90'`, `Z=28'-4"`, `26mm` lens) in `src/house_model/builder.py` and split `10_Labels_And_Dimensions` into directional subcollections (`Anno_Front_South`, `Anno_Rear_North`, `Anno_Plan_Top`) in `src/house_model/annotations.py` so labeled rear views have zero mirrored opposite-side text.
- **Z-Fighting Fix Caught During Inspection:** Initial View 3 render showed 4 dark vertical Z-fighting lines along rear wall `OW1` (`Y = 720"`) from `G-6` columns (`C20–C23`). Inset `G-6` columns `1"` inside `Y = 719"` in `src/house_model/builder.py`, completely eliminating the artifacts.
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend`, `.glb`, `.fbx`, passed `6/6` tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`), and rendered both **View 3** variants:
  - `renders/view3_rear_northeast.png` (clean)
  - `renders/view3_rear_northeast_labeled.png` (contractor-labeled)
- Updated `README.md`.

### Remaining Backlog
- Await user approval on View 3 (`renders/view3_rear_northeast.png` + `renders/view3_rear_northeast_labeled.png`) before proceeding to View 4.

---

## 2026-12-12 16:35 IST — Removed CAM5, Added 13'-0" G2 Garden Gate, Relocated MS-STAIR Behind F-R6 & Fixed Driveway MDB/Column Alignment

### User Requests & Queries
1. Remove `CAM5_Rear` (neighboring plot behind `OW1`).
2. Add a `13'-0"` gate (`G2`) on the front wall of the Kitchen Garden.
3. Move external `MS-STAIR` into the open pocket behind `F-R6` Store to reclaim the right-side terrace.
4. Clarify what the door/elements beside `D9` attached to `R10` were in the 3D model.

### Changes Applied
- **`CAM5` Removed (`mep_and_furniture.py` + PDF Page 6):** Removed `CAM5_Rear` (`5 PoE CCTVs` active) and updated Page 6.
- **13'-0" `G2` Garden Gate (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Page 4, SVGs):** Added `G2_Garden_13ft` (`X = 423"–579"`, `13'-0" W × 6'-0" H` charcoal MS + teak horizontal slats with flat Kota stone ramp, leaving `2'-0"` solid pier next to `R13`).
- **`MS-STAIR` Relocated Behind `F-R6` (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Pages 2 & 3, SVGs):** Stopped `Roof_Chhat_Mid_Store` at `F-R6`'s north wall (`Y = 569.5"`), removed the right-side stair landing, and placed `MS-STAIR` (`2'-6" × 10'-6"`, `X = 246"–276"`) climbing Southward from `Y = 696"` (`+13'-6"`) to `Y = 570"` (`+24'-0"`) behind `F-R6` Store—leaving the east terrace 100% unobstructed.
- **`R9` Driveway Inspection (`D9` / `D13` / `MDB` / `G-B` Columns):**
  - Confirmed via inside-driveway inspection render (`inspect_driveway.png`) that the door beside `D9` is `D13 (3'-0")` opening from `R9 Driveway` into `R10 Study` per Page 1.
  - Resolved two geometry overlaps spotted during inspection: shifted `D13` to `Y = 250"–286"` and moved `R9_MDB_Box`/`R9_Solar_Inverter`/`R9_NetMeter`/`R9_EV_16A_Point` onto the clear `56"` wall pier (`Y = 200"–247"`); inset `G-B` columns (`C5, C9, C13, C17, C21`) `0.5"` inside `IW10` to eliminate the vertical Z-fighting stripe between `D13` and `D9`.
- **Synced All Deliverables:** Rebuilt `.blend`, `.glb`, `.fbx`, `.dxf`, `.svg`, `digitalized_floor_plan_LABELED.pdf`, updated clean + labeled renders for **View 1, View 2, and View 3**, updated `README.md`, and passed **6/6** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

---

## 2026-12-12 17:55 IST — 2-Turn Open-East Stair, 11'-1" POP/HVAC Ceiling Height, Bhiwani North-Facing Solar/SWH Orientation, Under-Stair Inverter/Battery Cabinet & Front Screen Parapet

### User Requests & Decision Rationale
1. **2-Turn Open-East `MS-STAIR` (`dimensions.py`, `builder.py`):** Rebuilt `MS-STAIR` behind `F-R6` as a compact 3-flight U-turn stair (`X = 243"–317"`, `Y = 570"–646"`, stopping `5'-5"` clear of `OW1`) whose bottom Flight 1 opens eastward onto the open terrace (`X = 317"`) with zero wall obstruction.
2. **POP & Centralized AC/Heating Ceiling Height (`dimensions.py`, `mep_and_furniture.py`, `tests/`):** Verified/maintained `11'-1"` (`133"`) slab soffits on both Ground Floor (`+1'-0"` → `+12'-6"`) and First Floor (`+12'-6"` → `+24'-0"`), allowing a `13"` POP + centralized HVAC duct plenum with `10'-0"` (`120"`) finished clear ceilings.
3. **Bhiwani, Haryana (`28.78° N`, North-Facing Front Gate) Solar & SWH (`dimensions.py`, `builder.py`, `annotations.py`, `cad_export.py`, PDF Page 3 & Pages 1–4 North arrows):**
   - Since Front Street (`-Y`) faces True North and Rear (`+Y`) faces True South: flipped `7.7 kWp` Solar PV (`14 × 550 Wp`, **`28.0°` True South `+Y` tilt**, zero East overhang at `X = 10"–288.8"`, `53"` Dec 21 noon shade-free pitch) and `SWH-1` (`300 LPD`, **`32.0°` True South `+Y` tilt**, shifted to `X = 102"–198"`, `Y = 554"–618"` side-by-side beside `OHT-1` so `OHT-1` never shades `SWH-1` at noon/afternoon and `SWH-1` never shades PV Row 2 on Dec 21). Calibrated sky sun azimuth to `260°` (late-afternoon Bhiwani WNW sun catching both North front facade, West garden, and South tilted solar surfaces).
4. **Outdoor Cemented & Locked Inverter + Battery Cabinet (`dimensions.py`, `materials.py`, `mep_and_furniture.py`, `annotations.py`, `cad_export.py`, PDF Pages 2 & 6):**
   - Built a waterproof `5'-6" × 2'-0" × 6'-3"` cemented enclosure (`X = 247.5"–313.5"`, `Y = 570"–594"`, `Z = 150"–225"`, clear of Landing 2 & Flight 1/2) tucked beneath `MS-STAIR`, housing the wall-mounted `8 kW` Hybrid Solar Inverter + DCDB/SPD + **8 active `12V 200Ah` Tall Tubular Batteries (`96V, 19.2 kWh` for 7 kW) + 4 open spare expansion bays** behind lockable louvered charcoal MS doors with stainless hasp and brass padlock.
5. **Front Solar Screen Parapet (`builder.py`, `annotations.py`):**
   - Raised `Roof_Parapet_Front` (`Y = 307"–313"`, `X = 0"–296"`) to **`4'-10"` (`Z = 288"–346.5"`)** with dual `accent_slate` horizontal architectural reveals and short stepped side returns (`Y = 313"–338"`). *Decision Rationale:* Completely conceals solar backs & aluminum struts from North street level (`View 1`) with zero South shading, while keeping `Y > 338"` side parapets low (`14"`) so West (`+X`) afternoon sun is never blocked from PV panels.

### Verification & Synced Outputs
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend` (all annotation layers restored visible), exported `digitalized_house_3d_model.glb`, `digitalized_house_3d_model.fbx`, `digitalized_floor_plan_LABELED.dxf`, and `digitalized_floor_plan_page1.svg`..`page4.svg`, and updated `digitalized_floor_plan_LABELED.pdf`.
- Rendered & visually verified **all 6 synced PNGs**:
  - `renders/view1_front_elevation.png` + `renders/view1_contractor_labeled.png`
  - `renders/view2_east_garden.png` + `renders/view2_east_garden_labeled.png`
  - `renders/view3_rear_northeast.png` + `renders/view3_rear_northeast_labeled.png`
- Passed **`6/6`** pytest checks (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

### Remaining Backlog
- Await user feedback on whether to keep the stepped West parapet (unshaded afternoon PV generation) or wrap a taller louver/parapet along the side, and approval to proceed to **View 4**.

---

## 2026-12-12 18:32 IST — Aligned F-L1/F-R6 + RCC Transfer Beams, Kitchen Chimney Outlets, Full RWH Piping + Curved OHT-1 Roof, Rounded Turning Ramps & Clean Left Boundary

### User Requests & Decision Rationale
1. **Aligned `F-L1` & `F-R6` + Concealed Transfer Beams (`dimensions.py`, `builder.py`, `mep_and_furniture.py`, `cad_export.py`, `tests/`, PDF Pages 2 & 7):**
   - Identified PDF Page 2 discrepancy (`12'-6"` vs `6'-0"` sum `24'-8"` vs `26'-5.5"` while drawn flush). Widened `F-L1` to `14'-8"` (`X_FL1_OUT == X_FR6_OUT == 317.5"`) in `4.5"` AAC, centered `F-D7` (`189"–261"`), and added/documented 3 concealed 1F RCC Transfer Beams inside the `13"` GF POP plenum: `TB-1` (`9"×17"` under `F-L1` front `G-B→G-D`), `TB-2` (`9"×17"` continuous under aligned `F-L1`/`F-R6` East wall `G-3→G-5`), and `TB-3` (`9"×15"` under `F-R6` North + Inv/Bat Cab `G-C→TB-2`). Zero mid-slab point pressure.
2. **Kitchen Chimney Outlets & 16A Sockets (`builder.py`, `mep_and_furniture.py`, `cad_export.py`, PDF Pages 1, 2 & 6):**
   - Avoided venting through blind neighbor wall `OW4`: added `R7` `6"` horizontal duct + louvered exterior cowl exiting `GF_R7_South` at `+8'-0"` into open `R9 Driveway` air, plus `F-R7` `6"` vertical duct exiting through Upper Chhat roof with stainless mushroom rain cap screened behind the `4'-10"` parapet (preventing facade grease stains), and `16A` chimney sockets at `7'-0"`.
3. **Complete RWH Drainage + Curved `OHT-1` Tank Roof + Street Exhaust (`builder.py`, `mep_and_furniture.py`, `annotations.py`, `cad_export.py`, PDF Pages 3–5):**
   - Added barrel-curved waterproof RCC shell (`8"` crown) + overflow drain on `OHT-1` so rainwater never ponds; added dual G+1 Upper Chhat `RWH` downspouts (`Front` & `Rear`, routed along `OW1` parapet away from `MS-STAIR`), continuous visible green `OW2` apron collector header feeding `RWH_FirstFlush_Filter` -> `4'×4'×8'D` `Garden_RWH_Cover` Pit -> `4"` monsoon water exhaust pipe exiting beside `OW2` (`X = 414"`) into the front street drain.
4. **Removed Left Extending Context Wall & Added Rounded Bullnose Turning Ramps (`builder.py`):**
   - Deleted `Neighbor_Plot_Wall_Left` & `Neighbor_Plot_Wall_LeftCap` (`X < 0`); replaced rectangular ramps at `G1` & `G2` with `_add_rounded_apron_ramp` smooth S-curved, flared bullnose shoulder ramps for effortless car turning.
5. **Centralized HVAC Duct Ceiling Check:**
   - Audited `11'-1"` clear slab soffits (`138"` F2F inside `+24'-0"` cap): while `+6"`/`+12"` taller than the PDF (`13"` POP plenum gives `10'-0"` finished height inside each bay), `12"` RCC drop/transfer beams sit right at `10'-0"` soffit. Prepared recommendation to bump roof height to `+25'-0"` (`12'-0"` F2F) or `+26'-0"` (`12'-6"` F2F) if main trunk ducts must cross underneath beams.

### Verification & Synced Outputs
- Rebuilt `house_3d_model.blend`, `digitalized_house_3d_model.blend` (all annotation layers visible), `.glb`, `.fbx`, `.dxf`, `.svg`, updated `digitalized_floor_plan_LABELED.pdf`, and re-rendered & inspected all 6 synced PNGs (`View 1`, `View 2`, `View 3` × clean + labeled).
- Passed **`6/6`** unit tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

### Remaining Backlog
- Await user decision on whether to raise floor-to-floor height (`+25'-0"` / `+26'-0"` roof cap) for crossing centralized HVAC trunk ducts under RCC beams before proceeding to **View 4**.

---

## 2026-12-12 20:10 IST — Full Deliverable Sync: Re-Rendered All 6 Views (+26'-0"), Updated PDF Pages 2/3/7/11 & Embedded All 6 Cycles Renders (Pages 12–14) + Re-Exported SVG/DXF/BLEND/FBX/GLB

### User Request
- Update `digitalized_floor_plan_LABELED.pdf` with all latest pictures, sync any remaining stale floor plans/renders, and attach all digitalized exports (`.svg`, `.blend`, `.dxf`, `.fbx`, `.glb`, `.pdf`).

### Changes Applied
1. **Clean Scene Rebuild & Re-Render (`src/house_model/builder.py`, `renders/`):**
   - Updated `_clear_scene()` to remove hidden objects (`bpy.data.objects.remove`), eliminating stale hidden `DimZ_Roof_24ft_*` remnants.
   - Rebuilt `house_3d_model.blend` & `digitalized_house_3d_model.blend` (`1,365` objects, `55` materials, `+26'-0"` roof / `12'-6"` F2F / `25"` POP+HVAC plenum) and re-exported `digitalized_house_3d_model.glb` and `digitalized_house_3d_model.fbx`.
   - Re-rendered all 6 Cycles PNGs (`1920×1080`) so **View 1, View 2, and View 3 (Clean + Contractor-Labeled)** all reflect the `+26'-0"` height, `F-P3` Teak/WPC & MS railing, `OW2` teak accents, curved `OHT-1`, `4'-10"` front screen parapet, and `G1`/`G2` bullnose ramps.
2. **Full PDF Dossier Sync (`src/house_model/pdf_sync.py`, `digitalized_floor_plan_LABELED.pdf`):**
   - Cleaned overlapping `F-P3` & clipped load-path text on **Page 2**, clipped `G+1 UPPER CHHAT SLAB` label on **Page 3**, and updated `+2'-6" Plinth` -> `+1'-0" Flat Plinth` on **Page 7**.
   - Rebuilt **Page 11** vector G+1 front elevation & 6-row table cleanly (`+0'-0"` Street, `+1'-0"` Flat GF, `+13'-6"` 1F, `+26'-0"` Roof, `+30'-10"` Screen Parapet, `+33'-10"` OHT-1, `G2 13'-0"` gate, `MS-STAIR` behind `F-R6`).
   - Replaced stale Page 12 Gemini renders with **3 dedicated Synced Cycles Render pages (Pages 12–14)** embedding all 6 latest renders (`View 1A/1B`, `View 2A/2B`, `View 3A/3B`), shifting interior concept pages to **Pages 15–19** (`19` pages total).
3. **CAD, Vector & Documentation Sync (`digitalized_floor_plan_LABELED.dxf`, `digitalized_floor_plan_page1..4.svg`, `README.md`, `tests/unit/test_exports.py`):**
   - Re-exported `digitalized_floor_plan_LABELED.dxf` and `digitalized_floor_plan_page1.svg`..`page4.svg` from the updated PDF.
   - Updated `README.md` (`+26'-0"` / `12'-6"` F2F, `pdf_sync.py`, 19-page PDF) and added PDF sync verification test in `tests/unit/test_exports.py`.

---

## 2026-12-12 20:35 IST — Opposite-Side Room Exhausts, Verified Kitchen Chimneys, View 4 & View 5 Renders + 21-Page PDF Sync

### Completed
1. **Kitchen Chimney Verification & Opposite-Side Room Exhausts (`builder.py`, `mep_and_furniture.py`, `cad_export.py`):**
   - Verified `R7` 6" chimney hood + exterior cowl (`Kit_R7_Chimney_LouverHood` into `R9 Driveway` @ `+8'-7"`) and `F-R7` 6" vertical roof chimney + mushroom rain cap (`Kit_FR7_Chimney_RainCap` screened behind `4'-10"` front parapet).
   - Added real wall vent cores, louvered fan assemblies, exterior cowls, and concealed `25"`-plenum `6"` GI ducts on the **opposite side of windows/openings** for every room (strictly **zero** neighbor `OW1`/`OW4` penetrations):
     - **GF:** `Exh_GF_R1` (`R1 -> R2`), `Exh_GF_R2_Out` (`R2/R1 -> OW2 Garden` duct), `Exh_GF_R3` (`OW2 Garden`), `Exh_GF_R4` (opp `W1 -> R8`), `Exh_GF_R6` (opp `W3 -> OW2`), `Exh_GF_R7_Out` (opp `W4 -> OW2` plenum duct), `Exh_GF_R8` (`OW2`), `Exh_GF_R10` (opp `W6 -> R8`), `Exh_GF_R11` (opp `W7 -> OW2`), `Exh_GF_R13` (`OW2`). Shifted `RWP-2` to `Y=466"` for clean wall clearance.
     - **FF:** `Exh_FF_FR1` (`F-R1 -> East Rear 1F Terrace`), `Exh_FF_FR4_Out` (opp `F-W1 -> East Terrace` plenum duct), `Exh_FF_FR7_Out` (opp `F-W3 -> East Terrace` plenum duct), `Exh_FF_FL1` (`East Terrace`), `Exh_FF_FR6` (`East Terrace`).
   - Tucked `InvCab_AC_To_MDB` inside the `1F` slab chase (`Z = Z_FF_FFL_IN - 2.5"`) so `F-T1` open terrace tiles stay unobstructed.
2. **Continued View Generation (`Cam_View4_Driveway_Entry` & `Cam_View5_1F_Terrace`):**
   - Added warm `3200K` carport/porch soffit lights (`Drive_Soffit_1..3`, `Porch_Soffit_1..2`) and `Anno_Driveway_Terrace` annotations.
   - Rendered & visually verified `renders/view2_*`, `renders/view3_*`, `renders/view4_driveway_entry*.png`, and `renders/view5_1f_terrace*.png`.
3. **Full Sync & Tests:**
   - Updated `digitalized_floor_plan_LABELED.pdf` to **21 pages** (Pages 12–16 embed all 10 Cycles renders across Views 1–5), re-exported `.dxf`, `.svg` (`page1..4`), `.blend`, `.glb`, `.fbx`, and passed **`7/7`** unit tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).
4. **Pending User Decision:**
   - User asked about moving indoor `R5` staircase into `R9 Driveway`; presented exact clearance/car-parking/1F-terrace trade-offs and awaiting user preference before modifying `R5`/`R9`.

---

## 2026-12-12 20:55 IST — Relocated R5 Staircase to R9 Driveway (Option 2), Opened ex-R5 to R8 + Wide D5 (4'-0"), Full-Wall Almirah w/ Centered 100" TV & Fixed D9 Alignment

### User Directives
1. Move indoor `R5` staircase into `R9 Driveway` (Option 2 — comfortable U-turn stair in rear `R9`, two-wheeler front bay, keeping bedrooms `12'-0" × 12'-0"` as-is).
2. Keep `ex-R5` (`5'-5" × 12'-0"`) completely open to `R8 Middle Hall` (no walls in between) and add a wide door (`D5`) to `R2 Back Lobby`.
3. Move almirah onto the `ex-R5` side covering the full `12'-0"` wall, with a `>= 100"` TV niche in the middle of the almirah.
4. Clarify why a second door (`D13`) appeared in `View 4` (`R9 Driveway`) and fix `D9` corner overlap.

### Changes Applied
- **`R9` Driveway U-Turn Staircase + `F-T1` Cutout (`dimensions.py`, `builder.py`):**
  - Built 20-riser (`7.5"` × `10"`) U-turn stair in rear `R9` (`X = 14..90"`, `Y = 150..288"`, `6'-10.5"` clear headroom under mid-landing, `11'-4"` front bike bay, `38"` right side walkway to `W5`/`MDB`/`D13`/`D9`, `37"` rear aisle before `R7` Kitchen `W4`/`LPG-R7`/`6"` Chimney Cowl).
  - Cut `3'-4" × 9'-10"` opening (`X = 51..91"`, `Y = 170..288"`) in `F-T1` Open Terrace (`4` manifold slab strips) with open Teak/WPC & Charcoal MS safety railing + glass rain hood.
- **Open `ex-R5` -> `R8` + Wide `D5 (4'-0")` (`builder.py`, `cad_export.py`, PDF Pages 1 & 2):**
  - Removed indoor `R5` stairs and removed `GF_IW2` wall/arch between `R8` Middle Hall and `ex-R5` (`X = 167..232"` completely open floor-to-ceiling below `10'-0"` POP plenum).
  - Widened `D5` on `GF_IW1` to `4'-0"` (`X = 175..223"`), opening into `R2 Back Lobby`; converted `F-R5` on 1F into a solid-floor `1F Rear Lobby`.
- **Full-Wall `12'-0"` Almirah + Centered `100"` TV Niche (`builder.py`, `mep_and_furniture.py`):**
  - Shifted `D7` east (`X = 276..312"`), built `Alm_R6_FullWallTV` spanning the entire `12'-0"` `ex-R5` wall (`X = 241..265"`, `Y = 469..613"`): `27"` S wardrobe + **`90"` center niche with `100"` 16:9 TV (`87.2" × 49"`) & lower console** + `27"` N wardrobe + continuous `2'-6"` overhead loft. Rotated `Bed_R6` to face West (`3'-6"` aisle).
- **`D9` / `D13` Clarification & Fix (`builder.py`):**
  - `D13 (3'-0")` to `R10 Study` and `D9` to `R8 Middle Hall` both appear on PDF Page 1; adjusted `D9` (`Y = 291..325"`) so it sits cleanly inside `R9 Driveway` without overlapping `GF_R7_South`.
- **Synced & Verified All Outputs:**
  - Rebuilt `.blend`, `.glb`, `.fbx`, `.dxf`, `.svg` (`page1..4`), updated 22-page `digitalized_floor_plan_LABELED.pdf` (Pages 1, 2, 11, 12–17), rendered & visually inspected `View 1`, `View 4`, `View 5`, `View 6` (`view6_r6_tv_almirah.png`), updated `README.md`, and passed **`7/7`** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

---

## 2026-12-12 21:23 IST — R9 3-Turn Stair at W4, Single D9 Driveway Door, Open R5 Naming & Reverted Unblocked R6 Almirah

### User Directives
1. Redesign the `R9 Driveway` stair into a compact **3-turn staircase starting adjacent to `R7` kitchen window `W4`** so maximum front parking depth (`17'-8" × 9'-6"`) is preserved.
2. Remove the second driveway door (`D13`) shown in `View 4` (`R9` must have **only 1 door: `D9`** into `R8`).
3. Remove the leftover green pill box (`O1`) at the `R5` entryway on `digitalized_floor_plan_page1.svg` / PDF Page 1, keep `R5` completely open to `R8`, and rename `EX-R5` back to `R5`.
4. **Revert `R6` Bedroom almirah (`Alm_R6`) back to its original position** because the relocated `R5`-side almirah was blocking the `D7` doorway.

### Changes Applied
- **`R9` 3-Turn Staircase (`dimensions.py`, `builder.py`, `mep_and_furniture.py`, `annotations.py`, `cad_export.py`):**
  - Replaced U-turn stair with a compact 4-flight, 3-turn staircase (`20 × 7.5"` risers, `X = 14..98"`, `Y = 226..324"`) starting adjacent to `W4`, preserving `17'-8" × 9'-6"` unobstructed SUV/car parking behind `G1` plus a `30"` right side walkway to `D9`; relocated `CHIM_GF` outlet to `X = 115..123"` (NE corner of `R9`) and updated `F-T1` cutout + glass rain hood (`X = 14..94"`, `Y = 256..324"`).
- **Single Driveway Door `D9` Only (`builder.py`, `cad_export.py`, `annotations.py`, `pdf_sync.py`):**
  - Removed `D13` completely from `GF_IW10`, DXF, 3D annotations, and Page 1 PDF/SVG (leaving `D9` as the sole driveway door, plus clean `[R10]`/`[R12]` labels and `Doors D1-D12, D14`).
- **Restored `R5` Naming & Removed Entryway Green Box (`pdf_sync.py`, `annotations.py`, `cad_export.py`, `README.md`):**
  - Renamed `EX-R5`/`ex-R5` back to `R5` across PDF, SVGs, annotations, tests, and `README.md`; removed the leftover `O1 (3'-6")` green pill box so `R5` (`5'-5" × 12'-0"`) flows openly into `R8 Middle Hall`.
- **Reverted `R6` Almirah & `D7` (`builder.py`, `mep_and_furniture.py`, `cad_export.py`, `pdf_sync.py`, `README.md`):**
  - Reverted `D7 (3'-0")` to its original `X = 248..284"` opening, reverted `Alm_R6` (`6'-6" × 2'-0" × 10'-0" H`) to its original `GF_IW2` South wall position (`X = 305..383"`, `Y = 469..493"`, `21"` clear east of `D7`), restored `Bed_R6` on the North wall facing South (`Y = 612"`), and shifted `EX_R6` (`Exh_GF_R6`) to `Y = 502..512"` clear of `Alm_R6`.
- **Synced & Verified All Outputs:**
  - Rebuilt `.blend`, `.glb`, `.fbx`, `.dxf`, `digitalized_floor_plan_page1..4.svg`, and 22-page `digitalized_floor_plan_LABELED.pdf`; re-rendered and visually inspected `View 1`, `View 4`, `View 5`, `View 6` (`view6_r6_tv_almirah.png`), and PDF Pages 1, 2, 11, 15, 16, 17. Passed **`7/7`** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`).

---

## 2026-12-12 21:33 IST — Restored Clipped Page 1/2 Labels & Drafted 2D First Floor Replan (Pending Approval Before Blender)

### User Directives
1. Restore all clipped/removed labels noticed on `digitalized_floor_plan_page1.svg` (and check other plans).
2. Orient `R9` Driveway stairs so they **face `D9` (living room entry door), run parallel to `W4` window, with cabinet (`LPG Bay` / utility) below**.
3. Enclose the upper `MS-STAIR` inside the G+1 Shed roof area and replan the First Floor so zero space is wasted — **finalize First Floor 2D plan first, then move to Blender**.

### Changes Applied (2D PDF & SVGs First)
- **Restored Clipped Labels Across `Page 1` & `Page 2` (`src/house_model/pdf_sync.py`):**
  - Added `_draw_pill(...)` using `insert_text` + exact `get_text_length` centering so no badge text is silently clipped by short bounding boxes.
  - Restored `D9 (3'-6")`, `W4 (4'-0")`, `W5 (4'-0")`, `W6 (3'-6")`, `LPG Bay (3'×2')`, `[R10]`, and `[R12]` on Page 1 (removing the sliced `"Unde\nWall"` artifact on `OW4`) and restored `F-W3 (4'-0")`, `LPG-1F (3'×2')`, `[F-L1]`, `FUTURE Wash R (FUT-R3)`, and `F-D7 Wide Glass Slider` on Page 2. Confirmed Pages 3 & 4 intact.
- **2D Replanned `Page 1` (`R9` Stair) & `Page 2` (Option 1 First Floor Inside Shed Roof):**
  - Updated `R9` Driveway stair in Page 1 (`X = 14..98"`, `Y = 256..324"`) to face East toward `D9`, climb West parallel to `W4` window with cabinet/`LPG Bay` below, and preserve `20'-0" × 9'-6"` unobstructed front car parking.
  - Replanned `Page 2` (`digitalized_floor_plan_page2.svg`): converted dead `F-R5` (`5'-5" × 12'-0"`) into an `F-D5`/`F-D3` foyer + covered `MS-STAIR` (`+ 8 kW Inverter & Battery Cabinet` locked underneath inside the G+1 shed), removed the exposed external rear stairs, and expanded `F-R6` Store/Room +50% to a full **`6'-0" × 12'-0"` (`72.0 sq. ft.`)** with new north window `F-W4 (4'-0")`.
- **Verification:** Regenerated `digitalized_floor_plan_LABELED.pdf` and `digitalized_floor_plan_page1..4.svg`; passed **`7/7`** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`). **Remaining Backlog:** Await user confirmation on the finalized Page 2 First Floor plan (`page2.svg`) and Page 1 `R9` stair orientation before updating `dimensions.py`/`builder.py`/`.blend`/`.dxf`/`.fbx`/`.glb`/renders and Page 3 (`SWH-1` shift).

---

## 2026-12-13 02:48 IST — Complete Restructuring of First Floor (Page 2): `[F-L1]` Over `R9` Stairs + Stacked `MS-STAIR` in Shed + `[F-R5]` Bedroom 2 / Study

### User Directives
- `F-R5` stairs are gone; place `[F-L1]` **directly over the `R9` stairs** inside the shed like before, enclose the upper `MS-STAIR` (`+ Inv/Bat Cab`) inside the shed with zero wasted space, and **completely restructure First Floor (`Page 2` first, before moving to Blender)**.
- Confirmed **Restructure A** (`Stacked Stair Shaft inside [F-L1] over R9 stairs`) + freed rear East bay split into **`8'-3½" × 12'-0"` Bedroom 2 / Study (`[F-R5]`)** and **`3'-6" × 8'-7"` Walk-in Store (`[F-R6]`)**.

### Changes Applied (`pdf_sync.py`, `tests/unit/test_exports.py`)
- Updated `Page 2` (`digitalized_floor_plan_page2.svg` & `digitalized_floor_plan_LABELED.pdf`):
  - **`[F-L1]` Covered Stair Hub (`X = 14..128"`, `Y = 202..325"` + `C9` bypass):** Built directly over `R9` stairs inside the G+1 shed; houses both GF `R9` stair arrival and stacked `MS-STAIR` directly above (`0%` Solar PV shade on North side) + enclosed `8 kW Inverter & Battery Cabinet` + exterior `LPG-1F (Out)` & `F-W1B (4')`.
  - **`[F-H1]` 1F Living & Dining Hall (`14'-8" × 14'-9"`, `~195 sq. ft.`):** Sits cleanly on `G-3`/`G-4` beams (`TB-1` along `G-3`, `TB-2` flush East AAC wall) with `F-D7` `6'-0"` Glass Slider onto `F-T1` Open Terrace.
  - **`[F-R7]` 1F Kitchen (`9'-6" × 9'-9"`):** Remains stacked over GF `R7` with `6"` roof chimney + `F-D4` into `[F-H1]` + interior pass-through window `F-W3`.
  - **`[F-R4]` Bedroom (`12'-0" × 12'-0"`) + `[F-R1]` Washroom (`5'-7½" × 7'-0"`):** Restored crisp labels (`F-W1`, `F-D3`, `Flush Almirah`); 100% stacked on `R4`/`R1`.
  - **`[F-R5]` Bedroom 2 / Study (`8'-3½" × 12'-0"`, `100 sq. ft.`) + `[F-R6]` Walk-in Store (`3'-6" × 8'-7"`, `30 sq. ft.` + shared `F-D3/D6` entry niche):** Reclaims 100% of the rear East bay inside the shed (`F-W2 4'-0"`, `F-V2 2'-0"`).
- Regenerated `digitalized_floor_plan_LABELED.pdf` and `digitalized_floor_plan_page1..4.svg`; passed **`7/7`** pytest tests (`tests/unit/test_exports.py` updated for `Bedroom 2 / Study`).
- **Remaining Backlog:** Await user confirmation of the restructured First Floor 2D plan ([digitalized_floor_plan_page2.svg](digitalized_floor_plan_page2.svg)) before implementing full 3D geometry in `dimensions.py`/`builder.py`/`.blend`/`.dxf`/`.fbx`/`.glb`/renders and updating Page 3.

---

## 2026-12-13 03:04 IST — Refined First Floor Plan (Page 2): Single Master Bedroom Suite in `F-H1` w/ Attached Bath & Dressing + Rear Living/Dining

### User Directives
- Do **not** add an extra (`2nd`/`3rd`) bedroom — keep **1 Bedroom total**, placed in **`F-H1`** (front-right over `R8`) with an **Attached Washroom**, keep **`F-R7` Kitchen** stacked on `R7`, combine rear **`F-R4 + F-R5`** into **Living & Dining**, and keep **`[F-L1]` Stair Hub** over `R9` stairs.

### Changes Applied (`pdf_sync.py`, `tests/unit/test_exports.py`)
- Updated `Page 2` (`digitalized_floor_plan_page2.svg` & `digitalized_floor_plan_LABELED.pdf`):
  - **`[F-H1]` Master Bedroom Suite (`10'-10" × 14'-9"`, `160 sq. ft.`):** Front-right (`X = 183.5..313"`, `Y = 283..460"`) with `F-D7 6'-0"` Glass Slider onto `F-T1` Open Front Terrace and a private `3'-6"` entry gallery (`X = 137..179"`) separating Kitchen, Master Bedroom, and Rear Living.
  - **Walk-in Dressing (`5'-0" × 4'-0"`) + Attached Washroom (`5'-0" × 8'-0"`, `40 sq. ft.`):** Directly behind Master Bedroom (`X = 252.5..313"`, `Y = 469..613"`); wall-hung WC & waste drain horizontally through the East outer AAC wall onto the external `OW2` Garden stack (`zero pipes in GF R6/R8 ceilings below`), plus `F-V2 (2'-0")` north ventilator.
  - **`[F-R4 + F-R5]` 1F Living & Dining Hall (`19'-6" × 12'-0"`, `~225 sq. ft.`):** Reclaims rear-left & rear-center (`X = 14..248"`, `Y = 469..613"`) with `F-W1 (4')` & `F-W2 (4')` rear terrace windows and access to `[F-R1]` common/powder washroom (`5'-7½" × 7'-0"`).
  - **`[F-R7]` 1F Kitchen (`9'-6" × 9'-9"`, `92.6 sq. ft.`):** Stacked 100% over GF `R7` Kitchen (`6"` roof chimney + interior `F-W3` + `F-D4`).
  - **`[F-L1]` Covered Stair Hub (`X = 14..128"`, `Y = 202..325"` + `C9` bypass):** Over `R9` stairs inside G+1 shed; houses stacked `MS-STAIR` directly above (`0%` Solar PV shade) + `8 kW Inv & Bat Cab` + exterior `LPG-1F (Out)` & `F-W1B (4')`.
- Regenerated `digitalized_floor_plan_LABELED.pdf` and `digitalized_floor_plan_page1..4.svg`; passed **`7/7`** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`). **Remaining Backlog:** Await user confirmation before applying full 3D changes in Blender (`builder.py`/`dimensions.py`/renders/exports/Page 3).

---

## 2026-12-13 03:16 IST — Removed `F-R1` (`F-V1`) & `F-R4+F-R5`, Moved & Expanded Master Washroom to `OW2` + `R6` Walls

### User Directives
- Remove `F-V1` washroom (`F-R1`) and remove `F-R4 + F-R5`.
- Move Master Washroom right so its end wall is the `OW2` outer wall (`X = 385..399"`), its entry/side walls align with `R6` bedroom walls (`X = 232..241"`, `Y = 460..469"`), and expand it to be roomy.

### Changes Applied (`pdf_sync.py`)
- Updated `Page 2` (`digitalized_floor_plan_page2.svg` & `digitalized_floor_plan_LABELED.pdf`):
  - Removed `[F-R1]` (`F-V1`) washroom and `[F-R4 + F-R5]` rooms (`entire rear X = 14..232", Y = 469..706"` restored to Open Rear Terrace).
  - Moved & expanded **`[F-R6]` Master Washroom** to **`12'-0" × 7'-6"` (`90.0 sq. ft.`, `X = 241..385"`, `Y = 469..559"`)**: East end wall is `OW2` outer wall (`X = 385..399"`), West wall aligns with `R6` West wall (`X = 232..241"`), and South entry wall aligns with `R6` South wall (`IW2`, `Y = 460..469"`, `F-D6 3'-0"` direct from Master Bedroom), with `F-V2 (3'-0")` North window & `OW2` external stack.
  - Expanded **`[F-H1]` Master Bedroom Suite** East to `OW2` (`16'-10" × 14'-9"`, `~248 sq. ft.`) with `6'-0"` `F-D7` Slider to `F-T1`, `F-W4 (4')` East Garden window, and `6'-6"` Flush Almirah; retained `3'-6"` Covered Breezeway Gallery (`F-D8` out to Rear Terrace + `F-D4` to `F-R7` Kitchen w/ North `F-W2 4'-0"`).
  - Kept `[F-L1]` Covered Stair Hub over `R9` stairs (`stacked R9 + MS-STAIR + 8 kW Inv/Bat Cab` inside G+1 shed).
  - Color-matched Page 2 legend rows (`34.44pt` spacing) and passed **`7/7`** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`). **Remaining Backlog:** Await user confirmation before updating Blender 3D geometry (`dimensions.py`/`builder.py`/`.blend`/`.dxf`/`.fbx`/`.glb`/renders/Page 3).

---

## 2026-12-13 03:27 IST — Added Walk-in Wardrobe Buffer (G0+G1 Washroom Plumbing Sync), Page 7 Beam Cost Audit & Page 1 Street Water/Sewage/Kitchen Sullage Plan

### User Directives
1. Place a Walk-in Wardrobe area between Master Bedroom (`F-H1`) and Master Washroom (`F-R6`) so `G0` (`R3`) + `G1` Washroom plumbing aligns vertically.
2. Answer whether this 1F restructuring increases structural beam cost in the `G0` ceiling and update the engineering plan (`Page 7`).
3. Keep kitchen greywater separated from WC sewage (`avoiding indoor roaches and long-run grease blockages`), and show street **Water Supply Inlet**, **Sewage Outlet (`MH-1`)**, and **Kitchen Greywater route** on the `G0` street (`Page 1`).

### Changes Applied (`pdf_sync.py`)
- **`Page 2` ([digitalized_floor_plan_page2.svg](digitalized_floor_plan_page2.svg)):**
  - Placed **`[F-DR]` Walk-in Wardrobe (`12'-0" × 5'-6"`, `66 sq. ft.`, `Y = 469..535"`)** cleanly between Master Bedroom (`F-H1`) and Master Washroom.
  - Aligned **`[F-R6]` Master Washroom (`~112 sq. ft.`)** with Double Vanity/Shower (`X = 241..385"`, `Y = 539.5..613"`) + **WC Wet Core (`5'-7½" × 7'-0"`, `X = 317.5..385"`, `Y = 622..706"`) stacked 100% over `G0 R3 Washroom`**, sharing the same `OW2` vertical soil/waste/water stack with zero WC pipes over `G0 R6 Bedroom`.
- **`Page 7` (`Engineering Plan`, `digitalized_floor_plan_LABELED.pdf` Page 7):**
  - Replaced stale `TB-1/TB-2/TB-3` (`48 ft` mid-span transfer beams eliminated because Master Suite & Bath now ride directly on `G-3`/`G-4`/`G-5`/`G-C`/`OW2`) with **`TB-L1` (`9"×15"` across `G-A->G-B` for `[F-L1]` stair hub)** + light `4.5"` AAC Gallery & Wardrobe dividers inside the `25"` `G0` POP plenum — overall beam & masonry cost is **cost-neutral / slightly lower**.
- **`Page 1` ([digitalized_floor_plan_page1.svg](digitalized_floor_plan_page1.svg)):**
  - Added front **`15'-0"` Dead-End Street (`G0`) MEP Corridor**: Municipal `1"` **Water Supply Inlet** from Left (`-X`) into `UGWT-1 (7,000 L)`, `6"` **Street Sewer Outlet** (`East -> West` to Left municipal collector) + **`MH-1`** manhole, `OW2/R13` Garden IC stack to `MH-1`, and a separate **Roach-Proof Kitchen Greywater Line (`External Grease Trap + Water-Sealed SS Gully Trap` along left `R9` edge -> `MH-1`, zero connection to indoor WC lines & much shorter than crossing 35 ft to `R13`)**.
- Verified `page_01.png`, `page_02.png`, and `page_07.png`; passed **`7/7`** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`). **Remaining Backlog:** Await final user approval to propagate the finalized 1F + MEP plan into Blender (`dimensions.py`/`builder.py`/`.blend`/`.dxf`/`.fbx`/`.glb`/renders/Page 3).

---

## 2026-12-13 03:38 IST — Configured Project Architect Agent Rules, Structured FAQ & Future Plan Docs, Page 2 L-Dimensions & Local Git Commit

### User Directives
1. Answer where Kitchen greywater exit plan is currently documented.
2. Create project-specific `.md` agent rules (Holistic Architect + MEP/LAN/LA/Earthing sync, structural/cost pushback & proactive suggestions, concise label-first Q&A, color-coded labels & explicit dimensions everywhere including both L-legs of `[F-R6]` washroom, local `docs/` FAQ & Future Plan roadmaps kept synced with PDF, local `git commit` on every change, NEVER `git push`).

### Changes Applied
- **Tier 2 Project Agent Configs (`.agents/AGENTS.md`, `.agents/project_specific/`):**
  - `architectural_persona_and_pushback.md`, `synced_mep_and_plumbing_standards.md`, and `labeling_dimensions_and_git_sop.md`.
- **Structured Project Docs (`docs/` + `README.md`):**
  - Created `docs/PROJECT_FAQ.md` (Kitchen greywater & roach-proofing, Street inlet/outlet `MH-1`, Wardrobe + `G0 R3` washroom sync, `TB-L1` vs `TB-1/2/3` cost audit, Electrical/`Cat6A` LAN/`LA`/`E1..E3` earthing) and `docs/FUTURE_PLAN_ROADMAP.md` (Phase 2 expansion & preventive maintenance schedule).
- **Synced Page 2 Dimensions & Wall Labels (`pdf_sync.py`):**
  - Added explicit dimension callouts on both L-legs of `[F-R6]` Master Washroom (`12'-0" × 6'-1"` = `73 sf` + `5'-7½" × 7'-0"` = `39.4 sf`, `13'-10" Total` along `OW2`), `[F-DR]` Wardrobe (`12'-0" × 5'-6"`), wall ID tags (`OW1`, `OW4`, `OW2`, `F-IW2`), and `F-R7` greywater exit label.
- Regenerated `digitalized_floor_plan_LABELED.pdf` & `page1..4.svg`; passed **`7/7`** tests (`PYTHONPATH=src ./.venv/bin/pytest -v tests`); committed all project files locally on `main` (no push).

---

## 2026-12-13 03:41 IST — Organized Deliverable Artifacts out of Repo Root into `outputs/`

### User Directive
- Move loose floor plans, SVGs, `.blend`/`.glb`/`.fbx` models, and `renders/` out of the repository root into a clean directory structure.

### Changes Applied
- Reorganized all artifacts under `outputs/` via `git mv` (`renders/` moved to `outputs/renders/`, removed stale `.blend1` backups):
  - `outputs/plans/digitalized_floor_plan_LABELED.pdf`, `outputs/plans/digitalized_floor_plan_LABELED.dxf`
  - `outputs/plans/svg/digitalized_floor_plan_page1..4.svg`
  - `outputs/models_3d/digitalized_house_3d_model.blend`, `house_3d_model.blend`, `.glb`, `.fbx`
  - `outputs/renders/` (tracked in `.gitignore`)
- Updated `tests/unit/test_exports.py`, `README.md`, `.gitignore`, and `.agents/project_specific/labeling_dimensions_and_git_sop.md` (Section 1B) so all future runs and scripts write exclusively to `outputs/`.

---

## 2026-12-13 03:45 IST — Page-Numbered Output Filenames & PDF Page <-> Output Master Map (`docs/OUTPUT_PAGE_MAP.md`)

### User Directives
1. Question: Should `docs/` be moved into `outputs/`? (Push back: keep `docs/` as source-of-truth Markdown at repo root vs `outputs/` as compiled deliverables).
2. Map which output file is used in every page of the PDF, and name output files by their PDF page numbers.

### Changes Applied
- **Page-Numbered Artifact Naming:**
  - `outputs/plans/page01-03_floor_and_roof_plans.dxf`
  - `outputs/plans/svg/page01_ground_floor_plan.svg` .. `page07_structural_columns_beams.svg`, `page11_front_elevation_vector.svg`
  - `outputs/models_3d/page11-17_*` (`.blend`, `.glb`, `.fbx`)
  - `outputs/renders/page12_view1a_front_elevation.png` .. `page17_view6_r6_tv_almirah.png`
- **Exporter & Sync Code Updated:**
  - Updated `cad_export.py` (`SVG_PAGE_SLUGS`, default `pages=(1,2,3,4,5,6,7,11)`), `pdf_sync.py` (page-prefixed PNG paths), `tests/unit/test_exports.py`, and `render_all.py`.
- **Master Page Map Created:**
  - Added `docs/OUTPUT_PAGE_MAP.md` mapping Pages `01..22` <-> `outputs/` files <-> `docs/` specs (also flagging legacy PDF Pages `18..22` for cleanup during the upcoming Blender sync).
- Re-synced PDF (`sync_pdf`), exported all 8 vector SVGs, verified `7/7` pytest pass, and committed locally on `main`.

---

## 2026-12-13 03:54 IST — Added `[F-ST]` Front-of-Stairs Store Room (`9'-6"×6'-6"`, `No-POP 0"` Drop) to `Page 2`, `Page 3`, `Page 7`, and Docs

### User Directives
1. Evaluate placing a `G+1` Store Room `[F-ST]` directly in front (South) of `[F-L1]` stairs.
2. Ensure **zero visible drop beam below `R9`** even **without POP** (`bare painted ceiling`).

### Changes Applied
- **`Page 2` (`pdf_sync.py` & `outputs/plans/svg/page02_first_floor_plan.svg`):**
  - Added **`[F-ST]` Store Room** (`X=14..128"`, `Y=115..193"`, **`9'-6" × 6'-6"` = `61.8 sq. ft.`**) flush along `OW4` (West), `IW10` (East), and `G-2` (`C4–C5` South line).
  - Added **`F-D10 (2'-6")`** door from `[F-L1]` stair landing, relocated **`F-W1B (3'-0")`** to `[F-L1]` East wall (`X=128"`, `Y=198..224"`) facing `F-T1` for bright stair daylight, and placed **`F-V3 (2'-10")`** + **`LPG-1F (Out)`** along `[F-ST]` South wall. Updated Legend Row 3 & Bottom Note 3.
- **`Page 3` (`pdf_sync.py` & `outputs/plans/svg/page03_roof_solar_plan.svg`):**
  - Added `[F-L1] + [F-ST]` front-left `+26'-0"` Chhat Roof Wing (`~692 sq. ft.` total roof, `0%` Solar PV shading).
- **`Page 7` (`pdf_sync.py` & `outputs/plans/svg/page07_structural_columns_beams.svg`):**
  - Added **`TB-C4C5` (`18"×6"` flush slab band on `G-2` `C4–C5`)** + updated **`TB-L1` (`18"×6"` flush band)** + `No-POP` Cost Audit noting **`4.5"` AAC walls + flush slab bands inside `6"` RCC slab = `0"` visible drop beam without POP**.
- **Docs (`docs/PROJECT_FAQ.md`, `docs/FUTURE_PLAN_ROADMAP.md`):** Synced `[F-ST]` specs & no-POP `TB-C4C5` audit.

---

## 2026-12-13 03:58 IST — Relocated `8 kW` Inverter & Battery Cabinet (`INV-BAT-1F`) Outside `[F-ST]` East Wall for Blast Safety

### User Directive
- Move inverter and batteries outside the `[F-ST]` store room (and away from indoor `[F-L1]` stair landing) so a potential battery blast/thermal runaway cannot trap exits or damage indoor storage.

### Changes Applied
- **`Page 2` (`pdf_sync.py` & `outputs/plans/svg/page02_first_floor_plan.svg`):**
  - Removed indoor `8kW Inv + Bat Cab` from `[F-L1]` stair landing (keeps exit stair clear & smoke-free).
  - Placed weatherproof louvered **`INV-BAT-1F (Out)`** (`5'-6" W × 2'-0" D × 6'-6" H`, `X=137..161"`, `Y=120..186"`) on `[F-ST]` exterior East wall (`IW10` vertical conduit spine to `G0 MDB`, `>=8'-0"` around fire-wall corner from `LPG-1F (Out)` on South wall, shaded by `2'-6"` RCC chhajja).
- **`Page 3` & `Page 11` (`pdf_sync.py` + `outputs/plans/svg/`):** Updated Row 1 Solar note & Page 11 elevation table row 6.
- **Docs & Rules:** Updated `docs/PROJECT_FAQ.md` and `.agents/project_specific/synced_mep_and_plumbing_standards.md`.

---

## 2026-12-13 04:02 IST — Unified `G0`/`G+1` Door Swing CAD Style, Fixed `INV-BAT-1F` Visual Duplicate & Added `1C` Drafting Rule

### User Directives
1. Fix visual appearance of two `Inv+Bat` boxes on `Page 2` (duplicate bordered pill beside cabinet box).
2. Enforce identical `G0` swing-door & sliding-door CAD symbols across `G+1` (`Page 2`).
3. Codify strict anti-drift CAD drafting rules in `.agents/` so this cannot recur.

### Changes Applied
- **Agent Rule (`labeling_dimensions_and_git_sop.md` Section 1C):** Mandated uniform swing-door helper (`G0 == G+1`), dual-track slider symbol, one-footprint-one-box rule (borderless leader text instead of duplicate callout boxes), and cross-sheet stale-text sweeps.
- **`Page 2` (`pdf_sync.py` & `outputs/plans/svg/page02_first_floor_plan.svg`):**
  - Added `_draw_swing_door` (1.5pt `#B45309` leaf + 90° quarter-circle swing arc) to **`F-D4`, `F-D5`, `F-D6`, `F-D8`, `F-D9`, `F-D10`**, plus `_draw_sliding_door` 2-track glass panels for **`F-D7`**.
  - Replaced duplicate `INV-BAT-1F` pill box with one crisp `5'-6" × 2'-0"` exterior box + borderless leader label.
- **`Page 3` (`pdf_sync.py` & `outputs/plans/svg/page03_roof_solar_plan.svg`):**
  - Removed stale rear-right `MS-STAIR Behind F-R6` staircase & synced Legend Row 4 to `[F-L1]` over `R9`.

---

## 2026-12-13 04:07 IST — Enforced Professional Drawing Terminology & Misplaced-Label Audit Across PDF (`Section 1D`)

### User Directive
- Add project instructions requiring an audit for misplaced labels and banning conversational/chat phrases from all drawings and captions.

### Changes Applied
- **Agent Rule (`labeling_dimensions_and_git_sop.md` Section 1D):** Banned conversational/revision phrases (`"blast-safe"`, `"zero roaches"`, `"awkward step-backs"`, `"no POP"`, `"removed"`, `"reverted"`, `"unblocked"`, `"per floor map"`, `"under stair"`) and mandated a visual PNG placement audit before commit.
- **PDF & SVG Cleanup (`pdf_sync.py`):**
  - **`Page 1`:** Removed stale `"under stair"` from `D6 (3'-0")`, shifted `Street` utility labels right of vertical kitchen sullage pipe (`x=232`) with clean box clearances, and replaced casual text with `"Odor/Pest Isolated"`, `"2-Turn Stair @ D9"`, and municipal street specs.
  - **`Page 2`, `Page 3`, `Page 7`, `Page 11`, `Page 15`, `Page 17`:** Updated all labels, bottom engineering notes, transfer-beam boxes, and render captions to formal contractor-ready architectural language.

---

## 2026-12-13 04:12 IST — Enforced Section `1E` Z-Order CAD Layering, Orphan Vector Cleanup & 250-DPI Zoom Audit

### User Directives
- Fix empty pill box + stray vertical line under `D5` on `Page 1`, and add strict project rules so small graphical details (`hidden door arcs`, `empty badges`, `stray lines`) are never missed again.

### Changes Applied
- **Agent Rule (`labeling_dimensions_and_git_sop.md` Section `1E`):** Enforced strict 5-layer CAD Z-order (`room fills -> walls -> furniture -> doors/windows/arcs -> pills/labels`), mandatory orphan-graphics erasure after redacting base vector PDF objects, and `250 DPI` cropped zoom visual audits before commits.
- **`Page 1` (`pdf_sync.py` & `outputs/plans/svg/page01_ground_floor_plan.svg`):**
  - Erased orphaned empty window pill rectangle + stray leaf lines in `R2`/`R5` around `D5`, restored `D2 (2'-6")` pill, drew dashed 90° swing arcs (`_draw_swing_door`) on both `D5 (4'-0" WIDE)` and `D7 (3'-0")`, erased `R6` inner hairline remnants, healed `IW10` wall corner notch, and detoured `R7` exterior sullage pipe west (`x=178`) around `"G1: 13'-0\"..."` text.
- **`Page 2` (`pdf_sync.py` & `outputs/plans/svg/page02_first_floor_plan.svg`):**
  - Refactored `_fix_page2` to strict 5-layer CAD Z-order so ALL 6 dashed 90° swing door arcs & pills (`F-D4`, `F-D5`, `F-D6`, `F-D8`, `F-D9`, `F-D10`) + `F-D7` dual-track slider sit cleanly on top of walls/fills; nudged `F-W1B` north (`Y=204..226"`) clear of corner wall & `[F-R7]` text left clear of `F-D4`.

---

## 2026-12-13 04:18 IST — Rebuilt `Page 3` Chhat Roof & `Page 11` Elevation to Sync Vertically w/ Page 2 + Added Section `1F` Rule

### User Directive
- Re-check placement of Solar PV, `OHT-1`, and `SWH-1` on `G+1` roof after Page 2 restructuring; add rule to agent config so rooftop-vs-1F desync never gets missed.

### Audit Findings
- Prior `Page 3` drew `OHT-1`, `SWH-1`, and half of `7.7 kWp` Solar PV over the removed `FUT-R1/R4/R5` unbuilt Open Rear Terrace (floating off active `+26'-0"` roof), while `Page 11` still placed `OHT-1` on the Left and `MS-STAIR` behind `F-R6`.

### Changes Applied
- **Agent Rules (`architectural_persona_and_pushback.md` Rule #2 + `labeling_dimensions_and_git_sop.md` Section `1F`):** Mandatory Cross-Floor Vertical Projection Gate (`Page 2` room/wall edits MUST immediately recompute `Page 3`'s active `+26'-0"` built Chhat polygon & re-verify zero floating rooftop loads, Dec 21 shade clearances, and `Page 11` alignment).
- **Rebuilt `Page 3` (`pdf_sync.py` & `outputs/plans/svg/page03_roof_solar_plan.svg`):**
  - Rendered exact `+26'-0"` built Chhat polygon (`~748 sq. ft.`) synced 1:1 with Page 2 active rooms; marked `FUT-R1..R5` & `F-T1` open terraces (`@ +13'-6"`).
  - Relocated **`OHT-1 (2,500 L RCC)` + `LA` spike (`-> OW2 -> E1`)** onto **SE `[F-R6]` WC Core (`X=318..384"`, `Y=636..702"`, stacked on `G0 R3`/columns/`OW2` shaft)**.
  - Placed **`SWH-1 (300 LPD, 32° S)`** over **NW `[F-R7]` Kitchen (`X=18..114"`, `Y=392..456"`)** + **`MS-STAIR` Low Hatch** in `[F-L1]` (`<=18"` tall) + **`14 × 550 Wp` Solar PV (`3 [F-DR] + 6 [F-H1] + 2 [F-L1] + 3 [F-ST]`, `>=52"` Dec 21 pitch)** 100% inside built Chhat.
- **Synced `Page 11`, `docs/PROJECT_FAQ.md`, `docs/FUTURE_PLAN_ROADMAP.md`, `synced_mep_and_plumbing_standards.md`.**

---

## 2026-12-13 04:22 IST — Created Ripple-Effect Knowledge Graph (`docs/KNOWLEDGE_GRAPH.md`) & Synced `Page 2` Phase-2 Future Plan

### User Directives
- Fix forgotten Phase-2 Future Expansion labels/legend on `Page 2` (`FUT-*`), and build a project **Knowledge Graph** so every dependency & ripple effect is checked automatically on future edits.

### Changes Applied
- **Dependency Knowledge Graph (`docs/KNOWLEDGE_GRAPH.md` + `.agents/AGENTS.md`):**
  - Created Mermaid system topology + `Change X -> Must Update Y` impact matrix covering `G0`, `G+1 Active`, `G+1 Future (FUT-*)`, `Built +26' Chhat & Rooftop`, `Exterior Equipment`, and `CAD/3D/PDF/Test` verification, wired into `.agents/AGENTS.md` SOP Rule #2.
- **`Page 2` Future Plan Sync (`pdf_sync.py`, `outputs/plans/svg/page02_first_floor_plan.svg`, `docs/FUTURE_PLAN_ROADMAP.md`):**
  - Replaced stale Right Legend rows (`FUT-R8 289.3 sf`, `FUT-R9/10 244 sf`, `FUT-R2/R3 166.6 sf`) with accurate post-`F-ST`/`F-R6` deductions:
    - `FUT-R4/R5 Future Rear Bedroom + Alcove` (`209.0 sf`)
    - `FUT-R11 Future Front Suite (via F-D7 Slider)` (`168.0 sf`)
    - `FUT-R10 Future Study (Over R10; INV-BAT Moves)` (`110.8 sf`)
    - `FUT-R1/R2 Future Wash L + Rear Lobby (No R3)` (`166.6 sf`)
  - Cleared stale `SWH-1 / OHT-1 Above Shed` note from `FUT-R4` Rear Terrace and added `INV-BAT-1F` forward relocation callout (`F-T1 West`) on `FUT-R10`.

---

## 2026-12-13 04:30 IST — Living Knowledge Graph, `Page 6` `CAM5` Cleanup & `Page 7` `1F` Support Beams (`TB-*`)

### User Directives
- Keep `docs/KNOWLEDGE_GRAPH.md` continuously updated whenever future updates happen.
- Remove leftover `CAM5` sight-cone symbol in `R2 Back Lobby` on `Page 06` (`MEP 2`).
- Update `Page 07` (`ENG 1`) structural beams to support all restructured `G+1` walls from `Page 2`.
- Explain the purpose of `Page 11` (`Dimensioned Vector G+1 Front Elevation`) and whether it is really required.

### Changes Applied
- **Living Knowledge Graph Enforcement (`.agents/AGENTS.md` SOP #2, `labeling_dimensions_and_git_sop.md` Section `1F.4`, `docs/KNOWLEDGE_GRAPH.md`):**
  - Updated SOP & Knowledge Graph with explicit `Page 6` CCTV/electrical edge (`CAM1..4, 6`, `5 Nos.`, `R5 Open Alcove`, `F-R6`, `INV-BAT-1F`), `Page 7` complete `1F` wall-to-beam table (`TB-C4C5`, `TB-L1`, `TB-POCK`, `TB-GAL`, `TB-DR`), and `Page 11` optional orthographic elevation status.
- **`Page 6` Electrical / LAN / CCTV Sync (`src/house_model/pdf_sync.py` -> `_fix_page6`):**
  - Cleared leftover lavender `CAM5` sight-cone wedge in `R2 Back Lobby`, restored `R2` border wall & label, renamed stale `R5 Stairs` -> `R5 Open Alcove`, updated CCTV legend to `PoE CCTV (5 Nos.)`, and updated Circuit Rows `1`, `2`, `7` (`F-R6`, `2-Turn Stair @ D9`, `8kW INV-BAT-1F Ext. East of [F-ST]`).
- **`Page 7` Structural Beam Grid (`src/house_model/pdf_sync.py` -> `_fix_page7`):**
  - Redacted old stacked beam labels/lines and drew exact grid-synced `1F` wall support beams: `TB-C4C5` (`9'-6"`, `18"×6"` flush), `TB-L1` (`9'-6"`, `18"×6"` flush), `TB-POCK` (`4'-9"` + `3'-0"`, `18"×6"` flush), `TB-GAL` (`14'-0"` span between `HB2` & `HB3`, `12"×10"` shallow rib for `[F-H1]` West Gallery wall), and `TB-DR` (`12'-0"`, `18"×6"` flush between `[F-DR]` & `[F-R6]`), plus restored continuous grid beams & column caps.
- **Compact Single-Cluster Solar PV Layout (`Page 3`, `Page 11`, `docs/PROJECT_FAQ.md`, `docs/KNOWLEDGE_GRAPH.md`):**
  - Eliminated scattered panels across `[F-L1]` and `[F-ST]`; packed **13 standard Indian panels (`7'-6" × 3'-9"` / `2278 × 1134 mm` = `27.8 sq. ft.` each)** tightly at `12°` South in **ONE contiguous East Chhat cluster (`19'-0" × 25'-10"` L-footprint = `~385 sq. ft.` allocated inside `483 sq. ft.` `[F-H1]+[F-DR]+[F-R6 West]`)** yielding **`7.15 kWp (@550W)` / `7.61 kWp (@585W TOPCon)`** (`12` panels = `6.60/7.02 kWp` strict zero AM `OHT-1` shade; optional `+2` on `[F-ST]` = `8.25/8.78 kWp`).

---

## 2026-12-13 04:55 IST — Full Faded Phase-2 Future Construction Detailing on `Page 2`

### User Directive
- Include full future construction plan (`FUT-R1`, `FUT-R2`, `FUT-R4`, `FUT-R5`, `FUT-R10`, `FUT-R11`, `FUT-BAL`) on `Page 02` using the same architectural CAD detailing as active Phase-1 rooms, styled in a faded palette for clear visual distinction.

### Changes Applied
- **`Page 2` Faded Phase-2 Blueprint (`src/house_model/pdf_sync.py`, `outputs/plans/svg/page02_first_floor_plan.svg`):**
  - Parameterized `_draw_swing_door(..., stroke_col=..., leaf_width=...)` to reuse exact 90-deg swing-arc CAD logic for muted amber Phase-2 doors.
  - Added faded room fills, `G0`-stacked `IW1/IW5/IW8/IW10/IW11` dashed-edge partition walls, interior furniture & wet fixtures (WC/basin/bed/almirah/study desk/lounge daybed/table), doors (`FUT-D1`, `FUT-D2`, `FUT-D11`, `FUT-D14`), North/East/Shaft windows (`FUT-W1`, `FUT-W5`, `FUT-W6`, `FUT-W7`, `FUT-LT` skylight — zero windows into neighbor `OW1`/`OW4`), and `[FUT] INV-BAT` relocation bay on `F-T1 West`.
- **Synced Docs (`docs/FUTURE_PLAN_ROADMAP.md`, `docs/KNOWLEDGE_GRAPH.md`):** Updated Phase-2 structural/window specs & aligned Solar section to the `13`-panel East Chhat cluster.

---

## 2026-12-13 05:00 IST — Relocated `INV-BAT-1F` to Shaded `F-IW4` Wall, Added All `G+1` Wall IDs & Unified Room Names to `F-R*`

### User Directives
- Place `INV-BAT-1F` adjacent to `[F-R8]`'s front exterior wall (`F-IW4`) for shorter Solar DC / AC wires; surface missing wall ID labels on `Page 02`.
- Rename `G+1` rooms consistently using `F-R*` naming tied to `G0` room stacking.

### Changes Applied
- **Unified `F-R*` Room Taxonomy (`Page 2`, `Page 3`, `Page 6`, `Page 7`, `Page 11`, `docs/`):**
  - `[F-H1]` -> **`[F-R8]`** Master Bedroom Suite (`over G0 R8`)
  - `[F-DR]` -> **`[F-R6D]`** Walk-in Wardrobe Buffer (`for R6`)
  - `[F-L1]` -> **`[F-R9]`** Stair Hub + Entry Gallery (`over G0 R9`)
  - `[F-ST]` -> **`[F-R9S]`** Front-of-Stairs Store Room (`over G0 R9`)
- **`G+1` Wall Labels Added (`Page 2`):** Labeled `OW1`, `OW2`, `OW4`, `F-IW1`, `F-IW2`, `F-IW4`, `F-IW5`, `F-IW6`, `F-IW7`, `F-IW8`, `F-IW9`, `F-IW10`, `F-IW11`, `F-IW12`, `F-IW13`, `F-C4C5`.
- **`INV-BAT-1F` on Shaded `F-IW4` (`Page 2/3/6/11`):** Shifted `F-D7` (`6'-0"` Slider) `11"` East (`X=258..330"`) and mounted outdoor `INV-BAT-1F` (`5'-6"×2'-0"`) against North-shaded `9"` `F-IW4` (`X=186..252", Y=259..283"`) right below the `13`-panel Solar PV cluster (`~14–16 ft` shortest DC run, cool N-shade, `9"` brick barrier, `~10 ft` run along `IW4->IW10` to `MDB`).

---

## 2026-12-13 09:05 IST — Applied Frozen `G+1` / `Chhat` / `MEP` / `Structural` Updates to Blender 3D, Multi-Sheet DXF & `Page 12..17` Renders

### User Directives
- Apply the finalized 2D `G+1`, rooftop, beam, and MEP updates onto the 3D Blender pipeline and regenerate views & digitalized exports.
- Identify and remove the two decorative WPC wood-cladding rectangles flanking `D8` on `OW2`.

### Changes Applied
- **`src/house_model/dimensions.py` & `src/house_model/builder.py`:**
  - Updated `1F` structure & beams (`TB-C4C5`, `TB-L1`, `TB-POCK`, `TB-GAL`, `TB-DR`), stairwell shaft (`14..98", 256..324"`), built `+26'-0"` Chhat L-polygon + `4'-10"` front grooved screen parapet.
  - Built unified `F-R*` active `1F` layout: `[F-R9S]` Store (`F-C4C5`, `F-V3`, `LPG-1F`, `F-D10`), `[F-R9]` Stair Hub (`F-W1B`, enclosed 2-flight `MS-STAIR` up to Chhat hatch), `[F-R7]` Kitchen, `[F-R8]` Master Bedroom Suite (`F-IW4`, shifted `F-D7` `6'-0"` slider `X=258..330"`), `[F-R6D]` Walk-in Wardrobe, and `[F-R6]` WC Wet Core stacked over `G0 R3`.
  - Relocated rooftop equipment: SE `OHT-1` (`2,500 L`) + `LA` spike on `[F-R6]` WC Core, NW `SWH-1` (`300 LPD`, `32° S`) over `[F-R7]`, and single compact `13`-panel `12° S` East Solar PV pergola (`7.15/7.61 kWp`, `44.65"×89.69"` modules) over `[F-R8]+[F-R6D]+[F-R6 West]`.
  - Removed `OW2_WoodBack_*` / `OW2_WoodClad_*` exterior wood panels flanking `D8` on `OW2` per user confirmation (`View 2A/B` & `View 3A/B` visually verified).
- **`src/house_model/mep_and_furniture.py` & `src/house_model/annotations.py`:**
  - Relocated ventilated `8 kW INV-BAT-1F` cabinet outdoors on cool North-shaded `F-IW4` (`186..252", 259..283"`) with shortened Solar DC drop & AC trunk to `MDB`, synced `ColdWater` / `Sewer` (`OW2`) / `HotWater` / `RWH` runs, `1F` POP/HVAC/exhausts, and `1F` furniture.
  - Updated and staggered `10_Labels_And_Dimensions` callouts (`front_tags`, `rear_tags`, `drive_terrace_tags`) with corrected facing normals and non-overlapping clearances across `Views 1B..5B`.
- **Rebuilt Exports & Docs (`outputs/`, `cad_export.py`, `pdf_sync.py`, `tests/unit/test_dimensions.py`, `README.md`, `docs/KNOWLEDGE_GRAPH.md`):**
  - Exported `.blend` (`page11-17_digitalized_house_3d_model.blend`, `page11-17_house_3d_model.blend`), `.fbx`, `.glb`, all `11` Cycles Metal renders (`page12..17_*.png`), multi-sheet `DXF` (`page01-03_floor_and_roof_plans.dxf`), `22`-page `digitalized_floor_plan_LABELED.pdf`, and `page01..11_*.svg`.
  - Updated `test_critical_overrides` to assert frozen `1F`/Chhat specs; verified `7 passed` in `pytest`.

---

## 2026-12-13 09:16 IST — Lowered East Chhat Solar PV Below `4'-10"` Front Screen Parapet (`8° S`, `6"` Base)

### User Directive
- Reduce height of the `13`-panel East Chhat Solar PV array so it hides completely behind the `4'-10"` (`58.5"`) front screen parapet.

### Changes Applied
- **`src/house_model/dimensions.py` & `src/house_model/builder.py`:** Lowered `SOLAR_RAIL_BASE_IN` (`24.0"` -> `6.0"`) and `SOLAR_TILT_DEG` (`12.0°` -> `8.0°`), bringing the North array ridge to `50.1"` (`4'-2.1"`, `+30'-2.1"`) — strictly `8.4"` below `Roof_Parapet_FrontCap_Master` (`58.5"`).
- **Synced Exports & Docs:** Updated projected footprints (`88.82"×44.65"`, `SOLAR_D_IN = 313.7"`), `cad_export.py` Sheet 3 DXF, `pdf_sync.py` (Pages `03/11/12/13/14`), `annotations.py` (`Tag_SolarCompact`, `Rear_SolarCompact`, `Tag_SWH1`), `tests/unit/test_dimensions.py`, `docs/PROJECT_FAQ.md`, `docs/FUTURE_PLAN_ROADMAP.md`, and `README.md`; rebuilt `.blend`/`.fbx`/`.glb`/`.dxf`/`PDF`/`SVGs` and visually verified zero PV protrusion in `View 1A/B` and tucked profile in `View 2A/B` & `View 3A/B`.

---

## 2026-12-13 09:26 IST — Added Street `WN-1` Water Nozzle & `MH-1` Sewage Manhole (`Page 1/5/3D`) + `[F-R9]` Exterior Door `F-D11` to `F-T1 / FUT-R10`

### User Directives
- Show municipal street water supply nozzle and street sewage manhole clearly on the sewage & plumbing maps (`Page 5` + `Page 1` + `3D`).
- Open `[F-R9]` 1F staircase lobby directly to the outside (`F-T1` / future `FUT-R10`) with a door.

### Changes Applied
- **`F-D11 (3'-0")` Exterior Stair-Lobby Door (`dimensions.py`, `builder.py`, `cad_export.py`, `pdf_sync.py` Page 2/16, `annotations.py`):**
  - Cut `3'-0"` exterior door `F-D11` (`X=140..176"`, `Y=228..234"`) in `FF_FR9_Pocket_S` with weather chajja (`FD11_Chajja`), swinging inward into `[F-R9]` pocket and opening straight onto sunny `F-T1` / future `FUT-R10` (renamed Phase-2 `FUT-R10 <-> FUT-R11` connector door pill from `FUT-D11` to `FUT-D12`).
- **Street `WN-1` Nozzle, `MH-1` Sewage Manhole & Exterior `OW4` Grease Trap (`pdf_sync.py` Page 1/5, `mep_and_furniture.py`, `annotations.py`):**
  - Added `_fix_page5(doc[4])` adding the dedicated `15'-0"` North Street Utility Corridor on Page 5 (`MEP 1`) with prominent **Municipal 1" Water Nozzle & Valve (`WN-1`)**, **Cast-Iron Street Sewage Manhole (`MH-1`, `Ø 2'-0"`, `IL -2'-6"`)**, synced SE `OHT-1` over `R3/[F-R6]`, and exterior `OW4`/`R9` **Grease & Water-Seal Gully Trap (`GT-1`) -> `MH-1`** (replacing the stale indoor `R8 -> IC2` kitchen waste trace).
  - Synced `WN-1` & `MH-1` icons onto `Page 1` street strip and added 3D street fixtures (`Street_Water_Nozzle_*_WN1`, `Street_Sewer_MH1_*`, `R7_Ext_GreaseTrap_GT1`) + `View 1B` callouts.

---

## 2026-12-13 09:44 IST — Enabled Project-Only `git push` SOP

### User Directive
- Update the Git rule for **this project only** to allow pushing along with commits (`leave global_agent_standards untouched`), and add remote `origin`.

### Changes Applied
- Updated [`.agents/AGENTS.md`](../.agents/AGENTS.md), [`.agents/project_specific/labeling_dimensions_and_git_sop.md`](./project_specific/labeling_dimensions_and_git_sop.md), and [`docs/KNOWLEDGE_GRAPH.md`](../docs/KNOWLEDGE_GRAPH.md) to replace `Never Push` with `git commit` + `git push` to `origin` (`project-only`).
- Verified `gh` is signed in as `@akc276` with no existing `blender_house_3d_model` repository; awaiting user confirmation of remote URL / repo visibility to create `origin` and push `main`.

---

## 2026-12-13 09:46 IST — Tracked & Pushed `outputs/renders/page12..17_*.png`

- Removed `outputs/renders/` from `.gitignore`, updated `labeling_dimensions_and_git_sop.md`, verified `pytest`, committed all `11` Cycles renders (`34 MB` total), and pushed `main` to `origin`.

---

## 2026-12-13 10:52 IST — Added `OTS-R2` Open Roof (`Sariya Mesh + E-W Pull-Slider`), `WM-R2` Chhajja & Relocated `2`-Turn `MS-STAIR` + Under-Stair `INV-BAT-1F` Beside `[F-R6]` WC

### User Directives
- Keep open roof (`OTS-R2`) over `R2 Back Lobby` with `12mm` MS `sariya` safety mesh, horizontal length-wise (`E-W`) sliding cover operable from `G0 R2` below, and a protective chhajja for the `R2` Washing Machine (`WM-R2`).
- Move ONLY the `1F -> +26'-0" Roof` (`MS-STAIR`) 2-turn U-turn stairs beside `[F-R6]` Washroom (`over R2 East`) and keep `8 kW INV-BAT-1F` cabinet tucked below the stairs (`keeping R9 G0->1F 3-turn stairs unchanged`).

### Changes Applied
- **`dimensions.py` & `builder.py`:**
  - Cut `OTS-R2` (`7'-4"×4'-0"`, `X=138..226"`, `Y=642..690"`) cleanly inside columns `C17–C18–C22–C21` over `D5 (4'-0")`; built `6"` waterproof curb, `12mm` MS `sariya` grid, `15'-0"` E-W tracks (`X=48..228"`), frosted horizontal pull-slider + SS pull-rod reaching `G0 R2`, and `3'-8"×3'-2"` `R2_WM_Chajja` over SE `R2_WashingMachine` (`X=240..264", Y=680..704"`).
  - Relocated `2`-turn `MS-STAIR` (`X=241..308.5", Y=622..706"`) beside `[F-R6]` WC Core (`[F-R9]` `+26'-0"` roof restored solid & leak-free; `Wing A` Chhat extended West cleanly to `X=232"`).
- **`mep_and_furniture.py`, `annotations.py`, `cad_export.py`, `pdf_sync.py`, `tests/` & `docs/`:**
  - Tucked ventilated `8 kW INV-BAT-1F` cabinet (`X=241..307", Y=678..706", Z=162..226"`) beneath the `228.6"` `MS-STAIR` mid-landing with `~9 ft` Solar DC drop down `F-IW13` and cleared `F-IW4`.
  - Updated live open Blender GUI via MCP (`execute_blender_code`), regenerated `.blend`/`.fbx`/`.glb`/`.dxf`/`PDF Pages 1..17`/`SVGs`, verified `7/7` `pytest`, committed & pushed to `origin/main`.

- **Page 1 `R2 Back Lobby` PDF/SVG Visual Cleanup:** Redacted and repainted stale `R2` interior strokes (`_fix_page1`) so `[R2] Back Lobby (18'-2"×7'-0")`, `OTS-R2 SKY ABOVE (7'-4" × 4'-0") / Sariya Mesh + E-W Slider`, `WM-R2 + Chhajja`, `D1`, `D2`, `D3`, and `D5` render with zero overlapping strokes/text at `250 DPI`.

---

## 2026-12-13 11:20 IST — Added `OTS-R2` `D2` Wall Cleat & Storm Latch Stops + Enabled Git LFS

- **`OTS-R2` Storm Securing Hardware ([`src/house_model/builder.py`](../src/house_model/builder.py)):** Replaced open-air hanging rod with roof-level **`OTS_Stop_W`**, **`OTS_Stop_E`**, **`OTS_StormLatch_E`**, ceiling soffit fairlead pulley (`OTS_Soffit_Fairlead`), vertical wall-hugging `SS` pull-cable (`OTS_PullCable_Wall`), and **`GF_IW1` `SS` Wall Cleat + Lock-Pin Stop (`R2_OTS_WallCleat_Plate`, `R2_OTS_Cleat_Horn`, `R2_OTS_LatchPin`)** right beside `[D2]` in `R2 Back Lobby` (`0` headroom obstruction above `[D5]`).
- **Sync & Docs:** Updated live Blender (`5.3.1`, `1,561` objects) via MCP, re-exported `.blend`/`.fbx`/`.glb`, re-synced `PDF` + `SVGs` (`Page 1` `Cleat` badge verified via `250-DPI` crop), and updated [`docs/PROJECT_FAQ.md`](../docs/PROJECT_FAQ.md) & [`docs/KNOWLEDGE_GRAPH.md`](../docs/KNOWLEDGE_GRAPH.md).
- **Git LFS Enabled:** Installed `git-lfs/3.8.1`, ran `git lfs install --local`, tracked `*.pdf`, `*.glb`, `*.fbx`, `*.blend` in `.gitattributes`, renormalized tracked binary outputs into Git LFS pointers, verified `7/7` `pytest`, committed & pushed to `origin/main`.

---

## 2026-12-13 11:32 IST — Clarified `[F-R9S]` `LPG-1F` Cabinet, Restored `G0->1F` Stairwell Sunroof & Made `1F->+26'` `MS-STAIR` Open

- **Restored `G0 -> 1F` Stairwell Sunroof ([`src/house_model/builder.py`](../src/house_model/builder.py)):** Re-opened `(X=14..98", Y=256..324")` in the `+26'-0"` Chhat (`Roof_Chhat_WingC_W/E/N` + `WingD1_S/W/E`) and added weatherproof **`FR9_Sunroof_*`** (`10"` raised curb + `12mm` MS `sariya` burglar mesh + clear toughened overhanging glass lid) over `[F-R9]` so natural zenithal daylight floods the `G0 -> 1F` `R9` 3-turn staircase.
- **Opened `1F -> +26'-0"` `MS-STAIR` Beside `[F-R6]` WC:** Removed `MS_Hatch_*` roof lid, `FF_Stair_Wall_HeaderN`, and overhead `WingA_StairS/W` slab overhang; kept blind `OW1` solid (`FF_OW1_Stair_Back`), lowered west wall to a `4.5"` rain-splash curb behind `INV-BAT-1F` (`Y=676..706"` under `MS_Stair_Landing1`), added `42"` open `MS` safety guard rails (`MS_RoofGuard_*`), and eliminated a `Y=720"` coplanar Z-fighting seam between `FF_Parapet_Rear_Open` and `FF_OW1_Stair_Back`.
- **`[F-R9S]` `LPG-1F` Label & Sync:** Added `Ter_LPG_Cab` callout (`LPG-1F CABINET -> [F-R7]`), rebuilt live Blender (`1,593` objects), re-rendered Cycles `View 3A/3B` & `View 5B`, regenerated `.blend`/`.fbx`/`.glb`/`.dxf`/`.pdf`/`.svg`, updated `docs/PROJECT_FAQ.md` & `docs/KNOWLEDGE_GRAPH.md`, verified `7/7` `pytest`, committed & pushed via Git LFS to `origin/main`.

---

## 2026-12-13 11:48 IST — Corrected `[F-R8]` to `12'-0" × 14'-0"` on Grid `G-C` (Aligning `F-D8` -> `[FUT-R5]`), Fixed `14'-9"` Typo & Corrected `N/S/E/W` Compass Labels (`G1 = North`)

- **`[F-R8]` = `12'-0" × 14'-0"` (`168.0 sq. ft.`) & Zero Drop Beams ([`src/house_model/dimensions.py`](../src/house_model/dimensions.py), [`src/house_model/builder.py`](../src/house_model/builder.py)):**
  - Confirmed `IW4 <-> IW2` fixed clear depth = `14'-0"` (`168.0"`, removing old `14'-9"` typo everywhere) and set `[F-R8]` width to `12'-0"` (`X=241..385"`) with `F-IW6` (`X=232..241"`) stacked **100% directly on Grid `G-C` (`C10<->C14`)**, eliminating `TB-GAL (12"×10")` & `TB-POCK_NS` completely (`0"` drop beams anywhere on `G0`!).
  - Kept the vacated East corridor roofed as **`[F-L1]` `7'-11" × 14'-0"` (`110.8 sf`) Indoor Gallery/Lounge** (preserving all `13` West Chhat PV panels) and aligned **`F-D8 (3'-0")`** at `X=196..232"` flush against `[F-R8]` / `[F-R6D]` (`G-C` wall) opening straight into **`[FUT-R5]`** (`5'-5" × 12'-0"`) with zero `F-IW8` collision.
  - Corrected `Alm_FR8` orientation (`face_east` into `[F-R8]`), centered `Bed_FR8` / `AC_FR8` / `Fan_FF_FR8`, and synced `Gallery_Open` arch (`X=142..226"`).
- **Compass Audit (`G1 = North`):** Corrected swapped `East`/`West` & `SE`/`NW` labels across [`dimensions.py`](../src/house_model/dimensions.py), [`annotations.py`](../src/house_model/annotations.py), [`cad_export.py`](../src/house_model/cad_export.py), [`pdf_sync.py`](../src/house_model/pdf_sync.py), [`tests/unit/test_dimensions.py`](../tests/unit/test_dimensions.py), and `docs/` (`-Y = North/G1`, `+Y = South/OW1`, `-X = East/OW4/SWH-1/F-R9S`, `+X = West/OW2/Garden/OHT-1 SW/West PV`).
- **Verification:** Rebuilt live Blender (`1,599` objects), re-rendered Cycles `View 1A/1B`, `View 3B`, `View 5A/5B`, verified `Page 2/3/7` & renders visually, ran `pytest` (`7/7 passed`), committed & pushed via Git LFS to `origin/main`.

---

## 2026-12-13 15:56 IST — Redesigned `1F -> +26'-0"` `MS-STAIR` to Simple Open `1`-Turn L-Shape With Open Entry & Unobstructed Roof Exit

- **Root Cause Fixed:** Previously the cramped `2`-turn `MS-STAIR` (`X=241..308.5"`, `Y=622..706"`) was boxed in on all 4 sides on `1F` (`F-IW1` North wall + `F-IW13` East + `OW1` South + solid dark `X=236.5..241"` bar / `36"` `WestRail_Base` West), used steep `5.8"` treads, and topped out at `Y=622"` just `21"` behind Solar `P13`.
- **Changes Applied:**
  - **[`src/house_model/dimensions.py`](../src/house_model/dimensions.py) & [`src/house_model/builder.py`](../src/house_model/builder.py):** Converted `MS-STAIR` to a clean, open **`1`-turn L-shape (`19 × 7.895"` risers, `10"` treads, `3'-0"` clear width)** starting with an open bottom Step 1 (`X=173"`, `Y=672..706"`) right in the `[FUT-R2]/[FUT-R5]` terrace plaza (`5'-8"` unobstructed path from `F-D8`, `0` blocking wall/rail), climbing East along blind `OW1` (`36"` terrace parapet) over sheltered **`INV-BAT-1F` (`4'-6"×2'-2"`, `X=252..306"`, `32.7"` clear headroom beneath Landing 1)**, and climbing North (`Flight 2`, `X=272..308.5"`) to exit flush onto an unobstructed **`5'-6" × 12'-0"` `+26'-0"` roof plaza (`Y=555.5..622"`)**. Fixed sloped `MS_Flight1_TopRail/MidRail` pivot, removed `FF_IW11`/`FF_OW1_Stair_Back` Z-fighting seams, shifted **`OTS-R2` (`6'-0"×3'-8"`, `X=96..168"`, `Y=622..666"`)**, and shifted Solar **`P13`** into compact `Row 3 East` (`5+5+3`, `~352 sf`, `<= 3'-8"` H).
  - **[`src/house_model/mep_and_furniture.py`](../src/house_model/mep_and_furniture.py), [`annotations.py`](../src/house_model/annotations.py), [`cad_export.py`](../src/house_model/cad_export.py), [`pdf_sync.py`](../src/house_model/pdf_sync.py) & `docs/`:** Routed `Solar_DC_To_StairCab` cleanly down `F-IW13` (`X=311"`) outside the stairwell, synced Page 1/2/3/11/14/DXF/SVGs (`Page 2` open `ENTRY -> UP` arrow, `Page 3` open `TOP EXIT` parapet break & `5+5+3` PV), rebuilt live Blender (`1,610` objects) & `.blend/.fbx/.glb`, re-rendered `View 2A/2B`, `View 3A/3B` & close-up 3D stair/roof audit renders, and updated [`docs/PROJECT_FAQ.md`](../docs/PROJECT_FAQ.md) & [`docs/KNOWLEDGE_GRAPH.md`](../docs/KNOWLEDGE_GRAPH.md).
  - **Verification:** Visually audited `250-DPI` Page 1/2/3 crops & Cycles 3D close-ups and ran `PYTHONPATH=src ./.venv/bin/pytest -v tests` (`7/7 passed`).

---

## 2026-12-13 17:02 IST — Converted `MS-STAIR` to Open `3`-Turn (`Top // F-IW1`), Unified `4'-10"` Front Screen Parapets & Added Private Bed / TV Floor Plan Furniture

- **Open `3`-Turn `MS-STAIR` (`Top Flight 4` Parallel to `F-IW1`):** Built a `20 × 7.5"` riser `3`-turn (`4`-flight) stair inside `X=208..308.5"`, `Y=622..706"` (`Step 1` wide-open West/North in `[FUT-R5]/[FUT-R2]`, climbing `South -> East -> North -> West` along `F-IW1` onto `MS_Stair_TopRoofDeck` stepping out onto the `5'-6"` `+26'-0"` roof plaza), with `INV-BAT-1F` (`X=280.5..308.5", Y=650..706"`) recessed cleanly along `F-IW13` beneath `Landing 2` & `Flight 3`, and `OTS-R2` synced at `X=98..170", Y=634..678"`.
- **Unified `4'-10"` Front Screen Parapets:** Upgraded `Roof_Parapet_FR9S_*` & `Roof_Parapet_FR9P_*` (plus returns & twin horizontal slate reveals) to match `Roof_Parapet_Front_Master` (`58.5"` H), hiding `100%` of the `3`-row (`5+5+3`) Solar PV array from View 1 & View 5 (`synced on Page 11 & View 1A/1B/2A/2B/5A/5B`).
- **Room Furniture, Bed Privacy & TVs (`Pages 1 & 2` + `mep_and_furniture.py`):** Oriented `Bed_R4` (West headboard on `OW4`) and `Bed_R6`/`Bed_FR8` (East headboards on `OW2`, shifting `F-W4` to `Y=328..376"`) laterally out of direct `D6/D7/F-D5` doorway sightlines; added dedicated `TV` consoles/screens opposite beds & sofas across `R4`, `R6`, `R8`, `R10`, `R11`, `[F-R8]`, and `[F-L1]` on `Pages 1 & 2` (`FUT-R4` blueprint styling) and in 3D.
- **Verification:** Visually audited `View 1A`, `View 5A`, `View 6`, 3D stair close-up, and `Page 1/2/3` high-DPI crops; ran `PYTHONPATH=src ./.venv/bin/pytest -v tests` (`7/7 passed`), committed & pushed to `origin/main`.
