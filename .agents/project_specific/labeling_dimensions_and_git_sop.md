# Labeling, Color-Coding, Dimensions, Docs & Git Commit/Push SOP

## 1. Synced Labels, Color Coding & Explicit Dimensions Everywhere
- **Every Entity Labeled & Dimensioned:** Every room (`R1..R13`, `F-R6`, `F-R7`, `F-H1`, `F-DR`, `F-L1`), every structural wall (`OW1..OW4`, `IW1..IW12`, `F-IW...`), every door/window (`D1..D14`, `W1..W7`, `F-D*`, `F-W*`, `F-V*`), every utility pit/line (`UGWT-1`, `MH-1`, `Grease Trap`, `E1..E3`, `RWP-1..3`, `TB-L1`), and **every leg of non-rectangular (`L-shaped`) spaces** must display explicit dimensions (`ft-in` & `sq. ft.`) right on the drawing — never leave a multi-segment room unlabeled.
- **Uniform Color Legend Sync:** Room fill colors, border styles, and legend key swatches must stay 100% consistent across `outputs/plans/svg/page01..11_*.svg`, `outputs/plans/digitalized_floor_plan_LABELED.pdf`, `outputs/plans/page01-03_floor_and_roof_plans.dxf`, and Blender `materials.py` / `annotations.py`.

---

## 1B. Canonical Artifact Directory Structure (`Never Clutter Root` + Page-Numbered Naming)
All generated deliverables MUST live cleanly under `outputs/` (with PDF page prefixes in filenames), while source Markdown specs stay in `docs/`:
- `outputs/plans/` -> `digitalized_floor_plan_LABELED.pdf`, `page01-03_floor_and_roof_plans.dxf`
- `outputs/plans/svg/` -> `page01_ground_floor_plan.svg` .. `page07_structural_columns_beams.svg`, `page11_front_elevation_vector.svg`
- `outputs/models_3d/` -> `page11-17_digitalized_house_3d_model.blend`, `page11-17_house_3d_model.blend`, `.glb`, `.fbx`
- `outputs/renders/` -> `page12_view1a..page17_view6_*.png` Cycles renders (tracked and pushed with project updates)
- `docs/` (repo root, source specs) -> `PROJECT_FAQ.md`, `FUTURE_PLAN_ROADMAP.md`, `OUTPUT_PAGE_MAP.md`

---

## 1C. Identical CAD Drafting Style & Single-Object Rule Across All Floors
- **Uniform Door & Slider Symbol Standard (`G0 == G+1`):** Every swing door on every floor (`D1..D14`, `F-D4..F-D10`) MUST use the exact same shared helper (`#FFFBEB` wall cutout + `1.4pt` `#B45309` perpendicular leaf + solid `0.9pt` 90° quarter-circle swing arc into the room). Every sliding glass door (`F-D7`) MUST render overlapping dual slider panes. Never draw bare rectangular gaps without swing arcs.
- **One Footprint = One Visual Box (`No Duplicate Callout Boxes`):** Never place a large bordered/colored pill box beside a physical equipment rectangle (`INV-BAT-1F`, `LPG`, `OHT-1`, `SWH-1`, `UGWT-1`) where it looks like two units. Put the label inside the single scaled box or use plain borderless text/leader line.
- **Cross-Sheet Stale Sweep & Visual PNG Audit:** Whenever any component moves (`INV-BAT-1F`, `MS-STAIR`, `F-ST`), remove/redact all prior silhouettes and old legend text across Pages 1–7 & 11, and visually inspect rendered page PNGs (`read_file`) before committing.

---

## 1D. Professional Architectural Terminology & Misplaced-Label Audit
- **Zero Conversational or Revision Phrases:** Drawings, legends, schedules, and render captions are contractor-facing engineering documents — **never** include casual chat idioms, emotional phrasing, or discussion diff history (`"blast-safe"`, `"zero roaches"`, `"awkward step-backs"`, `"no POP"`, `"removed"`, `"reverted"`, `"unblocked"`, `"per floor map"`, `"removes w/ zero cuts"`). Use crisp architectural/IS-code terms (`"Ventilated Outdoor Enclosure"`, `"Odor/Pest-Isolated Gully Trap"`, `"0\" Slab-Flush Concealed Band"`, `"Single Entry Door D9 (3'-6\")"`, `"Demountable Multi-Track Opening"`).
- **Mandatory Visual Label Placement Audit:** Render modified PDF/SVG pages to PNG and inspect **every label, pill, legend row, street utility callout, and dimension line** via `read_file` to catch overlaps, shifted leaders, clipped glyphs (`?`), or stray text before committing.

---

## 1E. Strict CAD Layering, Orphan-Graphics Cleanup & 250-DPI Zoom Verification
- **Strict Rendering Z-Order (`Never Paint Rooms Over Doors/Arcs`):** All 2D plan drawing code MUST execute in strict back-to-front layer order: `(1) Room fills -> (2) Walls -> (3) Furniture & Equipment -> (4) Doors, Sliders, Windows & 90° Swing Arcs -> (5) Pills & Dimension Annotations`.
- **Clean Up Vector Orphans After Text Redaction:** `_redact_text_rect` (`graphics=0`) deletes text only and leaves old pill borders and door leaves behind (`empty D5/D2 boxes`, `stray leaves`). Whenever modifying or widening any opening or label, always erase/repaint the enclosing floor/wall zone first so zero empty rectangles or stray door strokes remain.
- **250-DPI Cropped Zoom Audit:** Full-page PNGs hide small defects (`empty badges`, `missing door arcs`, `stray hairlines`). Before committing plan changes, render `250 DPI` zoomed crops of modified regions and inspect every door pill, swing arc, wall corner, and street utility line via `read_file`.

---

## 1F. Cross-Floor Vertical Projection Gate (`G0 -> G+1 -> Chhat Roof`)
1. **Exact `+26'-0"` Built Chhat Polygon Required:** Never leave a legacy rectangular slab on `Page 3` (`Chhat Plan`) after `Page 2` (`1F`) rooms change. Trace the exact active `+26'-0"` built roof boundary directly from `Page 2`'s built rooms (`leave FUT-* unbuilt terraces hatched outside the roof`).
2. **Zero Floating Rooftop Loads:** Verify mathematically that `OHT-1` (`2.5 tonnes`, ideally over the tightest 4-wall/column WC wet core + `OW2` shaft), `SWH-1`, `LA`, `MS-STAIR` hatch, and **every single Solar PV module** lie `100%` within the built `+26'-0"` Chhat perimeter.
3. **Bhiwani (`28.8° N`) Winter Shade & Elevation Sync:** Verify `>=52"` Dec 21 pitch between True-South PV rows (`+Y`), zero Dec 21 noon shadows from `OHT-1`/`SWH-1`, and update `Page 11` elevation to reflect exact `X`-positions of `OHT-1`, `SWH-1`, `F-ST`, and `MS-STAIR`.
4. **Living Knowledge Graph (`Always Keep Synced`):** Whenever any subsequent change introduces or alters a component dependency (`Page 6` CCTV/electrical, `Page 7` beams, `FUT-*` areas, new SVG/3D files), immediately update [`docs/KNOWLEDGE_GRAPH.md`](../../docs/KNOWLEDGE_GRAPH.md).

---

## 2. Structured Project Docs & PDF Synchronization
Maintain clean Markdown knowledge files inside `docs/` and update the PDF in lockstep:
- `docs/PROJECT_FAQ.md`: Every architectural, structural beam/cost, plumbing, greywater, and electrical FAQ resolved during design discussions.
- `docs/FUTURE_PLAN_ROADMAP.md`: Complete staged Phase 2 / future expansion instructions (column starter bars, future `FUT-R*` rooms, front PV strip, maintenance schedule) — mirrored on PDF Pages 2, 3, and 7.

---

## 3. Git Commit & Push on Every Change (`Project Only`)
1. Run verification checks (`PYTHONPATH=src ./.venv/bin/pytest -v tests`) before committing.
2. Stage and commit **every completed logical change** to the local `git` repository with a clear descriptive commit message.
3. Push `main` (and tags, if any) to `origin` (`git push`) once verified (`applies to this project only; keep global_agent_standards unchanged`).
4. Keep binary/heavy output policy clean per `.gitignore`; never hardcode user-specific `/Users/...` or `/home/...` paths inside any repo file.
