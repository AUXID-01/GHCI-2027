# Progress

Covered: 0/18 items · in progress: 3 · last updated: 2026-12-08

## Feature checklist
| Area | Item | Status | Evidence |
| --- | --- | --- | --- |
| Shared base | 0. Contract `core/contracts.py` agreed and committed | in progress | Contract v1 (D-20261208-a-1): typed triggers, typed reply blocks and citations, handling markers, Nudge, FeatureError, CONTRACT_VERSION, schema snapshot; 146 tests pass; awaiting agreement from both owners |
| Shared base | 1. Repo init: Python + web projects, `.env.example`, linting, CI boundary check, compose, Dockerfiles, `.dockerignore` | in progress | Folder skeleton, `.gitignore`, `.env.example` only |
| Shared base | 2. Database: Supabase core tables + `migrate` command | not started | |
| Shared base | 3. API skeleton: server, Supabase auth (guest → Google), `/health` | not started | |
| Shared base | 4. Core services: LLM, database, search, tracing wrappers | not started | |
| Shared base | 5. Language layer: speech-to-text, translation, text-to-speech | not started | |
| Shared base | 6. Registry + `/chat` dispatcher, `_template` end to end | not started | |
| Shared base | 7. Onboarding: a few simple questions, profile built and saved | not started | |
| Shared base | 8. MCP helper + template MCP server | not started | |
| Shared base | 9. Web shell: onboarding → tabs from `/features` → generic chat → custom UI slot | not started | |
| Shared base | 10. Deploy images + `how-to-build-a-feature.md`; `mentor/` and `navigator/` from template | in progress | Stub `feature.py` for mentor and navigator on contract v1 (`CONTRACT = 1`), conformance tests pass |
| Mentor | Story Mentor Bot (cited story cards, "more stories or general answer?" fallback) | not started | |
| Mentor | Nearby Mentors (opt-in list, privacy, match reasons, intro draft) | not started | |
| Navigator | Goal Router | not started | |
| Navigator | Finding nearby businesses (Google Places) | not started | |
| Navigator | Platform Guide (cited steps, "couldn't find reliable steps") | not started | |
| Navigator | Guide → Draft → Safety tip | not started | |
| Navigator | Connection Tracker (status, in-app follow-ups, reply help) | not started | |

### Not in scope now
- Business Tools: Idea Check, Paperwork Agent, Pitch & Grant Writer
- Installable app (PWA), WhatsApp, push reminders, phone OTP sign-in

## Log
<!-- newest last -->

### 2026-12-08 · folder skeleton, contracts and feature stubs · commit: see git log for "feat(core,features): add saathi skeleton, contract and feature stubs"
- Built: `saathi/` folder skeleton per ARCHITECTURE §3-4; `core/contracts.py` (Profile, Context, Action, Reply)
- Built: stub `feature.py` + README for `_template`, `mentor`, `navigator`; `.gitignore`; `saathi/.env.example`
- Evidence: tests 54/54 pass (`cd saathi && python -m pytest`)
- Gates: scope PASS · tests WARN · hardcode PASS · complexity SKIPPED · ui SKIPPED
- Decisions: none
- Known debt: no pyproject/pytest config yet (tests use globally installed pytest, pydantic, fastapi); contract needs both owners' agreement; kn/hi titles need native-speaker check

### 2026-12-08 · share verify-commit state via git · commit: see git log for "chore(config): share verify-commit logs and state through git"
- Built: mistake tally and run state moved to docs/log/ as shared, append-only logs (merge=union)
- Built: state and drift written before the commit; fail counters as FAIL lines reset by PASS/WARN lines
- Built: .verify/ ignored again as scratch only; .claude/settings.local.json ignored
- Evidence: config and docs only; git check-attr and git check-ignore confirm the merge and ignore rules (no real merge exercised yet)
- Gates: scope PASS · tests SKIPPED · hardcode PASS · complexity SKIPPED · ui SKIPPED
- Decisions: none
- Known debt: none

### 2026-12-08 · remove consent theory · commit: see git log for "refactor(docs,core): remove consent from docs and contract for now"
- Built: consent removed from concept doc, CLAUDE.md, ARCHITECTURE.md and the contract (Context.consented)
- Built: onboarding flow is now: open site, a few simple questions, profile built, sections ready
- Evidence: tests 51/51 pass (`cd saathi && python -m pytest`)
- Gates: scope PASS · tests PASS · hardcode PASS · complexity SKIPPED · ui SKIPPED
- Decisions: D-20261208-nt-1
- Known debt: none

### 2026-12-08 · track the changes · commit: see git log for "feat(core,docs): add contract v1 with typed replies and handling markers"
- Built: contract v1 in core/contracts.py: ids, time and typed triggers in Context; status, typed blocks, typed citations, events in Reply; TRANSLATE/SPEAK/KEEP/EPHEMERAL markers; Nudge, FeatureError, CONTRACT_VERSION
- Built: schema snapshot (core/tests/contract_schema.json, scripts/dump_contract_schema.py); feature stubs and conformance tests on v1
- Built: ARCHITECTURE §6-§9, tech-notes, concept doc and CLAUDE.md updated for the contract and product rulings; review status notes
- Evidence: tests 146/146 pass (`cd saathi && python -m pytest`)
- Gates: scope PASS · tests WARN · hardcode PASS · complexity PASS · ui SKIPPED
- Decisions: D-20261208-a-1, D-20261208-a-2, D-20261208-a-3
- Known debt: no pyproject/pytest config (rule D-20261208-a-3); contract v1 and product rulings need both owners' OK; registry version check, marker-driven translation and EPHEMERAL stripping wait for build steps 5-6; business-type vocabulary waits on concept doc §13
