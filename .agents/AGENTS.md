# Project Agent Instructions & Submodule Architecture

This repository uses a **Two-Tier Agent Customization System**:

---

## Tier 1: Generic Global Agent Standards (`.agents/global_agent_standards/`)
*Git Submodule Candidate — Portable user standards synced across all projects.*

- [`.agents/global_agent_standards/AGENTS.md`](./global_agent_standards/AGENTS.md) - Submodule Master Entrypoint (Global Core Rules, Skills & Revision Log).

---

## Tier 2: Project-Specific Architectural & Engineering Rules (`.agents/project_specific/`)
*Rules governing the Bhiwani North-Facing G+1 House & Kitchen Garden 3D/CAD/PDF Project.*

- [`.agents/project_specific/architectural_persona_and_pushback.md`](./project_specific/architectural_persona_and_pushback.md) - Holistic Architect persona, structural/cost pushback mandate, proactive improvement suggestions & ultra-concise label-first communication.
- [`.agents/project_specific/synced_mep_and_plumbing_standards.md`](./project_specific/synced_mep_and_plumbing_standards.md) - Synced plumbing, roach-proof greywater/sewage separation, electrical + Cat6A LAN, lightning rod (`LA`), earthing (`E1..E3`), and maintainability standards.
- [`.agents/project_specific/labeling_dimensions_and_git_sop.md`](./project_specific/labeling_dimensions_and_git_sop.md) - Color-coded labels + exact dimensions everywhere, structured `docs/` FAQ & Future Plan sync, and mandatory `git commit` + `git push` to `origin` per change.

---

## Structured Project Knowledge & Memory Ledgers

- [`docs/KNOWLEDGE_GRAPH.md`](../docs/KNOWLEDGE_GRAPH.md) - **Mandatory Dependency & Ripple-Effect Knowledge Graph** (`trace every outgoing edge before finishing any G0, G+1, FUT-*, Roof, MEP, or 3D update`).
- [`docs/OUTPUT_PAGE_MAP.md`](../docs/OUTPUT_PAGE_MAP.md) - Master mapping of PDF Pages `01..22` <-> `outputs/` deliverables.
- [`docs/PROJECT_FAQ.md`](../docs/PROJECT_FAQ.md) - Structured Q&A / FAQ ledger capturing every design rationale, cost/structural check, and plumbing decision.
- [`docs/FUTURE_PLAN_ROADMAP.md`](../docs/FUTURE_PLAN_ROADMAP.md) - Staged Phase 2 future-expansion specifications (kept strictly in sync with PDF Page 2 & Page 3).
- [`.agents/LOGBOOK.md`](./LOGBOOK.md) - Timestamped engineering session ledger tracking completed work, tests, and decision rationale.

---

## Agent Precedence & Maintenance SOP
1. **Generic Rules Primacy:** Global agent standards in `global_agent_standards/AGENTS.md` define core agent behavior and must never be overridden by project code.
2. **Knowledge-Graph Traversal & Living Updates Mandatory:** Before modifying any floor, wall, utility, camera, or script, check [`docs/KNOWLEDGE_GRAPH.md`](../docs/KNOWLEDGE_GRAPH.md) and update every downstream dependent sheet, legend, future plan (`FUT-*`), doc, SVG, and elevation. Whenever new rooms, beams, cameras, scripts, or dependencies are introduced, **update `docs/KNOWLEDGE_GRAPH.md` in the same change** so the graph never goes stale.
3. **Preserve User Directives:** Never alter core user design constraints without explicit user approval first.
4. **Commit & Push Every Change (`origin`):** Run `pytest`, commit every completed change (`git add` + `git commit`), and run `git push` to `origin` (never modify global `.agents/global_agent_standards/` push defaults for other projects).
5. **No Hardcoded Absolute Paths:** Never hardcode user-specific absolute paths in version-controlled markdown or code files.
