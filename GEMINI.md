# Myia Didot — working notes for Gemini agents

Gemini / Antigravity agents work in `~/src/MyiaDidot` on `main`, following the
project ground rules in `CLAUDE.md` (ignore the paused Codex worktree redirect
in `AGENTS.md`).

To preserve quality and visual review while keeping token spend low, follow
these operating rules:

## 1. Keep context small at startup and across turns

- **Read slices, not whole reference docs.** Read only the active section of
  `TODO.md` (e.g. top ~120 lines or grep for the active phase) and only the
  needed section of `docs/claude/*.md` (e.g. Phase 8 of `docs/claude/redraw.md`),
  never entire 600–1,000+ line files unless specifically required.
- **Batch read-only inspections.** Combine related checks (`git status`, file
  listings, targeted greps, metric queries) into one command instead of
  iterative single-probe turns.

## 2. Control image token cost during visual review

- **Render compact inspection PNGs.** Keep `read_file` inspection crops around
  ~1200 px wide (sharp enough to spot kinks, steps, and curl joins) rather than
  4000–6000 px.
- **Pack into 1–2 contact sheets.** Combine glyphs/pairs into a small number of
  contact sheets instead of reading 10+ separate PNGs into context. (The
  designer's review PDFs in `proofs/` stay full resolution as usual.)
- **Prompt for `/compact` after approval.** Once the designer approves the
  proof sheets and before starting the mechanical baseline/precommit/commit
  phase, suggest `/compact` if multiple images are in context so they are not
  re-sent on every remaining turn.

## 3. Delegate mechanical runs to a lighter subagent (`flash`)

- Offload repetitive or log-heavy mechanical work via `invoke_subagent`
  (`TypeName: "self"`, `Model: "flash"`, or `"flash_lite"` for trivial checks):
  - `scripts/redraw.py` batch trials and sweeps (`redraw_sweep.py`)
  - `make generate`, `make normalize`, `scripts/sync_check.py`
  - `scripts/update_test_data.py` and `scripts/accepted.py` runs
  - `make precommit` and targeted `pytest` runs
- Instruct the subagent to return only a compact summary (≤15 lines: status,
  counts/tables, artifact paths, and any failures or anomalies), keeping verbose
  logs out of the main context.
- Keep the primary model for visual judgement, curve/geometry root-cause
  diagnosis, generator recipe fixes, and communication with the designer.

## 4. Batch cycles

- When redrawing or sweeping routine groups (e.g. figures + punctuation/
  f-ligatures, or Greek + Cyrillic), fit and present combined review sheets so
  they land through **one** `make generate` and **one** `make precommit` cycle
  rather than separate cycles.

## 5. Sandbox & git hygiene

- Run normal build/test/script commands inside the default sandbox.
- Only single commands that must write to `.git/` (`git add`, `make precommit`,
  `git commit`) should use `BypassSandbox: true`.
- Never commit with `--no-verify`; wait for `make precommit` to pass first.
