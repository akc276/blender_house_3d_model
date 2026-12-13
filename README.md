# G+1 Residential House — Dimension-Accurate 3D Model (Blender MCP)

100% dimension-accurate 3D architectural model of a **G+1 contemporary Indian residence** on a **60'-0" × 60'-0"** plot (`33'-3" × 60'-0"` house on the left + `26'-9" × 60'-0"` kitchen garden on the right + `15'-0"` dead-end front street), built directly from `outputs/plans/digitalized_floor_plan_LABELED.pdf` (Pages 1–7) and project overrides via **Blender MCP**.

## Project Structure

```text
├── src/house_model/
│   ├── dimensions.py        # Exact inch/meter coordinate system (0.0% discrepancy) & overrides
│   ├── materials.py         # 55 contemporary Indian PBR materials (Cycles + viewport diffuse_color)
│   ├── builder.py           # Procedural Blender mesh, lighting, and camera builder
│   ├── mep_and_furniture.py # Electrical, LAN, CCTV, plumbing, lighting, fans & room furniture
│   ├── annotations.py       # Toggleable 3D contractor labels & dimension bars (10_Labels_And_Dimensions)
│   ├── cad_export.py        # AutoCAD DXF & vector SVG exporters
│   └── pdf_sync.py          # Syncs PDF floor plans, Page 11 elevation & Pages 12-14 Cycles renders
├── docs/
│   ├── KNOWLEDGE_GRAPH.md     # Architectural dependency & ripple-effect graph (G0->G1->Roof->Outputs)
│   ├── PROJECT_FAQ.md         # Structured architectural, beam/cost, greywater & MEP FAQ
│   ├── FUTURE_PLAN_ROADMAP.md # Phase 2 expansion & maintenance roadmap (synced w/ Pages 2-3)
│   └── OUTPUT_PAGE_MAP.md     # Master PDF Page (01-22) <-> output file mapping
├── tests/
│   └── unit/
├── outputs/
│   ├── plans/
│   │   ├── digitalized_floor_plan_LABELED.pdf # Master 22-page synced dossier
│   │   ├── page01-03_floor_and_roof_plans.dxf # Editable 1:1 multi-layer AutoCAD DXF (Pages 01-03)
│   │   └── svg/
│   │       └── page01..07,11_*.svg            # Page-numbered vector SVGs matching PDF Pages
│   ├── models_3d/
│   │   ├── page11-17_digitalized_house_3d_model.blend # Labeled Blender scene (drives Pages 11-17)
│   │   ├── page11-17_house_3d_model.blend             # Base Blender scene
│   │   ├── page11-17_digitalized_house_3d_model.glb   # Universal glTF 2.0 3D model (PBR)
│   │   └── page11-17_digitalized_house_3d_model.fbx   # Universal FBX 3D model
│   └── renders/
│       └── page12..17_view1..6*.png           # Page-numbered Cycles 3D PNG renders (Views 1-6)
├── pyproject.toml
└── .agents/                 # Global + Project-specific architectural SOPs & LOGBOOK.md
```

## Setup & Verification

Run the dimensional verification test suite:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install pytest
PYTHONPATH=src ./.venv/bin/pytest -v tests
```

## Key Architectural Overrides Enforced

1. **Front Gate (`G1`) & Smooth Bullnose Turning Ramps**: Single `13'-0"` wide × `7'-0"` tall pillar-free MS main gate on the far left of `OW3` (no pedestrian wicket gate, clean `X = 0"` boundary with no extending left wall), fronted by S-curved, flared bullnose ramps (`G1` & `G2`) for easy car turning.
2. **Flat Elder-Friendly Ground Level (`+1'-0"`) & POP/HVAC Ceiling Heights**: `R9 Driveway`, `R12 Front Porch`, all Ground Floor indoor rooms (`R1–R8`, `R10`, `R11`, `R13`), and the `D8` exit into the Kitchen Garden sit on one flat, step-free `+1'-0"` (`11.5"–12"`) barrier-free level for elders. Both Ground (`+1'-0"` → `+13'-6"`) and First (`+13'-6"` → `+26'-0"`) floors provide `12'-6"` F2F (`12'-1"` slab soffit) for a `25"` POP + `12"` beam + `10"` centralized AC/heating trunk duct plenum (`10'-0"` finished ceiling).
3. **Front Street Setback (`OW3`) — Bhiwani North-Facing (`28.8° N`)**: Center `12'-2"` front compound wall (`5'-0"` high) sits flush on `Y = 0` facing **True North** (`-Y`) in Bhiwani, Haryana (zero setback, zero plants in front); `R10 Study` and `R11 Drawing Room` are set back `7'-8"` behind `OW3`.
4. **Front-Right Corner (`R13`) & Garden Gate (`G2`)**: `R13 Washroom` (`5'-0" × 7'-8"`, plus interior door `D14` from `R11`) sits flush on `OW3` (`Y = 0`) and `OW2` (`X = 33'-3"`). The Kitchen Garden front wall includes a matching **`13'-0"` pillar-free gate (`G2`)** (`X = 35'-3"` to `48'-3"`), in addition to indoor garden access via `D8` from `R8 Middle Hall`.
5. **G+1 Roof, `R9` 3-Turn Stair, Open `R5`, Restructured `F-R*` 1F & Compact East Chhat Solar**: Strictly 2 stories (Upper Chhat at `+26'-0"`, `12'-6"` F2F); main `20-riser` 3-turn staircase in rear `R9 Driveway` starting beside kitchen window `W4` (`17'-8" × 9'-6"` SUV parking + single `D9` door + `MDB`/`W5` on `IW10`, rising into `[F-R9]` w/ exterior **`F-D11 (3'-0")`** door out to `F-T1`/`FUT-R10` + `[F-R9S]` `9'-6"×6'-6"` front store room); **`OTS-R2` (`7'-4"×4'-0"` sky well over `R2 Back Lobby`)** w/ `12mm` MS sariya mesh, E-W horizontal pull-slider operable from below & `R2` SE Washing Machine + protective chhajja; **2-turn `MS-STAIR` (`1F -> +26'-0"` Chhat)** beside `[F-R6]` WC Core (`[F-R9]` roof stays leak-free solid) w/ **8 kW `INV-BAT-1F`** tucked under stair mid-landing; `R5` completely open to `R8` leading to wide `4'-0"` `D5`; `R6` retains unblocked `D7` + original `6'-6"` flush `Alm_R6`; `G+1` Active Suite uses unified `F-R*` taxonomy (`[F-R8]` `16'-10"×14'-9"` Master Suite to `OW2` w/ `F-D7` `6'-0"` slider, `[F-R6D]` `12'-0"×5'-6"` walk-in wardrobe, `[F-R6]` `~112 sf` Washroom w/ WC stacked over `G0 R3`, `[F-R7]` Kitchen w/ `6"` roof chimney); **`OHT-1` (`2,500 L` + `LA -> OW2 -> E1`)** on SE `[F-R6]` WC Core, **`SWH-1` (`300 LPD`, `32°` S)** on NW `[F-R7]`, and **Compact `13`-panel (`7'-6"×3'-9"`) Solar PV (`7.15/7.61 kWp` @ `8°` S, max `4'-2"` H)** clustered tightly in ONE East Chhat block so it hides cleanly behind the `4'-10"` screen parapet (`[F-R9S]` panel-free); faded Phase-2 `FUT-*` plan on Page 2; opposite-side room exhausts (zero neighbor `OW1`/`OW4` vents); complete RWH piping; `15'-0"` front dead-end street closing at `X = 60'-0"`.
