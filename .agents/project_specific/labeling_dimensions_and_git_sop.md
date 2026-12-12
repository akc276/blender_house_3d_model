# Labeling, Color-Coding, Dimensions, Docs & Local Git Commit SOP

## 1. Synced Labels, Color Coding & Explicit Dimensions Everywhere
- **Every Entity Labeled & Dimensioned:** Every room (`R1..R13`, `F-R6`, `F-R7`, `F-H1`, `F-DR`, `F-L1`), every structural wall (`OW1..OW4`, `IW1..IW12`, `F-IW...`), every door/window (`D1..D14`, `W1..W7`, `F-D*`, `F-W*`, `F-V*`), every utility pit/line (`UGWT-1`, `MH-1`, `Grease Trap`, `E1..E3`, `RWP-1..3`, `TB-L1`), and **every leg of non-rectangular (`L-shaped`) spaces** must display explicit dimensions (`ft-in` & `sq. ft.`) right on the drawing — never leave a multi-segment room unlabeled.
- **Uniform Color Legend Sync:** Room fill colors, border styles, and legend key swatches must stay 100% consistent across `outputs/plans/svg/digitalized_floor_plan_page1..4.svg`, `outputs/plans/digitalized_floor_plan_LABELED.pdf`, `outputs/plans/digitalized_floor_plan_LABELED.dxf`, and Blender `materials.py` / `annotations.py`.

---

## 1B. Canonical Artifact Directory Structure (`Never Clutter Root`)
All generated deliverables MUST live cleanly under `outputs/` (never loose in repository root):
- `outputs/plans/` -> `digitalized_floor_plan_LABELED.pdf`, `digitalized_floor_plan_LABELED.dxf`
- `outputs/plans/svg/` -> `digitalized_floor_plan_page1..4.svg`
- `outputs/models_3d/` -> `digitalized_house_3d_model.blend`, `house_3d_model.blend`, `digitalized_house_3d_model.glb`, `digitalized_house_3d_model.fbx`
- `outputs/renders/` -> `view1..6*.png` Cycles clean + contractor-labeled renders (gitignored per `.gitignore`)

---

## 2. Structured Project Docs & PDF Synchronization
Maintain clean Markdown knowledge files inside `docs/` and update the PDF in lockstep:
- `docs/PROJECT_FAQ.md`: Every architectural, structural beam/cost, plumbing, greywater, and electrical FAQ resolved during design discussions.
- `docs/FUTURE_PLAN_ROADMAP.md`: Complete staged Phase 2 / future expansion instructions (column starter bars, future `FUT-R*` rooms, front PV strip, maintenance schedule) — mirrored on PDF Pages 2, 3, and 7.

---

## 3. Local Git Commit on Every Change (`Never Push`)
1. Run verification checks (`PYTHONPATH=src ./.venv/bin/pytest -v tests`) before committing.
2. Stage and commit **every completed logical change** to the local `git` repository with a clear descriptive commit message.
3. **NEVER execute `git push`** or push branches/tags to any remote.
4. Keep binary/heavy output policy clean per `.gitignore`; never hardcode user-specific `/Users/...` or `/home/...` paths inside any repo file.
