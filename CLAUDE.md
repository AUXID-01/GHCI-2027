# CLAUDE.md — Saathi (GHCI 27 Hackathon)

## What this project is
Saathi is a voice-first AI co-founder for first-time, home-based and small-town founders across India, in the founder's own language. We are entering GHCI 27, Problem Statement 1: "Founder's Edge — GenAI for Equitable Entrepreneurship".

Building now: **onboarding + profile**, the **Mentor** section (Story Mentor Bot, Nearby Mentors) and the **Network Navigator** (buyers, partners, suppliers).
Later (roadmap, do not build): Business Tools (Idea Check, Paperwork Agent, Pitch & Grant Writer), installable app, WhatsApp, push reminders, phone-number sign-in.

## Read before any task
1. `docs/Saathi — GHCI 27 Hackathon Concept Doc.md` — the product: user, sections, flows, rules. Final; changes only through team decisions.
2. `docs/ARCHITECTURE.md` — folder structure, ownership, the core/feature contract, modularity rules, build order.
3. `docs/tech-notes.md` — technical decisions and open technical questions.
4. `docs/log/DECISIONS.md` (if present) — approved drifts and rules learned from repeated mistakes. Follow every rule there.
5. `docs/log/PROGRESS.md` (if present) — what is already built.

## Repo layout (short)
- Repo root holds only docs and repo-wide files.
- All code lives in `saathi/`: `core/` (shared, frozen once built), `features/<name>/` (one folder per feature), `web/`, `database/`, `scripts/`, `docker/`.
- Full details: `docs/ARCHITECTURE.md`.

## Hard rules
- **Modularity:** features never import each other. Features import only `core.contracts` and `core.services`. Each feature owns its own tables (prefixed with its name), MCP servers, data and UI.
- **Contract:** `saathi/core/contracts.py` changes only if both team members agree. Declare any change with an `APPROACH CHANGED:` line.
- **Scope:** build only what the current task asks for. No roadmap items. No new dependencies without saying why.
- **Real implementation:** no hardcoded outputs, no fake or sample data standing in for real data, no special-casing demo inputs (e.g. "Lakshmi", "Tumakuru"), no stubs returning fake success.
- **Never invent content:** founder stories, platform steps, statistics and business listings must be real and cited. Illustrative examples must be labelled as such.
- **No patches:** state the root cause before fixing. No empty or swallowed exceptions, no sleep-to-fix-timing, no disabled or weakened tests, no workaround flags.
- **Errors:** log them and show the user what to do. Never silently fall back to fake data.
- **Secrets:** only through `saathi/.env` at run time. Never in code, never in an image. Only `.env.example` is committed.
- **Product rules the code must respect:** cite sources; say "I couldn't find reliable information" instead of guessing; never log in to other platforms as the user; only public information; safety tips wherever money or strangers are involved; Google Maps content (place names, addresses) is shown in place cards, never read aloud and never stored (only the `place_id`).
- **Tests:** every task ships with tests (happy path, edge cases, failure cases). Run them and show the output before saying done.

## How we work
- The coding agent builds; the user runs `/verify-commit <label>` to check and commit.
- **Do NOT commit or push.** Leave all changes in the working tree.
- End every task report with:
  - `Files changed:` list
  - `Tests:` command run and result
  - `Shortcuts:` anything stubbed or skipped (should be "none")
  - `APPROACH CHANGED: was / now / why` — only if you replaced an existing approach, algorithm or library
  - `DRIFT: what / why` — only if you intentionally departed from the docs
  - `STUCK: symptom / what was tried / hypothesis` — only if you got stuck
- **Stuck protocol:** after 2 failed attempts at the same problem, stop, write the `STUCK:` section, and propose 2 alternatives (one using an existing library, one simpler approach). Do not keep patching.
- **Deviation protocol:** if the docs look wrong or impossible for the task, stop and say why. Wait for a decision.

## Current phase
Shared base not started yet. Next step: step 0 + folder skeleton from `docs/ARCHITECTURE.md` §9.
