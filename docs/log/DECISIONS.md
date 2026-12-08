# Decisions

Intentional drifts from the plan, approach changes, and rules adopted after a repeated mistake. Shared through git and append-only: add new entries at the end; edit an existing entry only to fill in a field marked "fill in". IDs are `D-<YYYYMMDD>-<author initials>-<n>`, so two people never create the same ID. Newest last.

<!-- entries below -->

### D-20261208-nt-1 · Drift · 2026-12-08 · Nandani2024-tech · Consent removed for now
- Was: consent first at onboarding (ask permission; "no" path saves nothing; one re-ask when saving a contact); `Context.consented: bool` required, with ARCHITECTURE rule 6 "features save nothing when it is False"; CLAUDE.md product rule "consent before saving anything"
- Now: no consent anywhere. Demo flow: she opens the site, answers a few simple questions, Saathi builds her profile, Mentor and Network Navigator are ready. The concept doc's last line records that consent will be handled later
- Why: team decision to simplify the demo flow and handle consent later; the consent questions caused most of the contradictions raised in docs/reviews/
- Impact: concept doc §4, §8, §10, §11 and last line; CLAUDE.md; ARCHITECTURE.md §3, §5, §6, §7 (rules renumbered 6-9), §9; saathi/core/contracts.py (Context.consented removed); contract and feature tests
- Needs team OK: yes

### D-20261208-a-1 · Drift · 2026-12-08 · AUXID-01 · Contract v1: typed triggers, typed reply blocks, handling markers
- Was: `Context` (user_id, profile, English text, untyped `history: list[dict]`) and `Reply` (text, `citations: list[dict]`, `actions: list[Action]` with `type: str` and `payload: dict`, optional tomorrow_step); ARCHITECTURE §6 sketch
- Now: contract v1 in saathi/core/contracts.py: Context with conversation/turn/request ids, `now` and a typed trigger (Message / ActionTaken / NudgeOpened); Reply with status (answer / general / question / not_found), typed blocks (Choice, CopyText, Link, Steps, Checklist, SafetyTip, PlaceCard, MentorCard, ContactCard), typed citations, events; TRANSLATE / SPEAK / KEEP / EPHEMERAL markers on every text field; Nudge plus optional `pending()`; FeatureError; CONTRACT_VERSION with `CONTRACT` in each feature.py; JSON schema snapshot test; Profile gains location, home_based, stage values
- Why: the old contract could not carry taps, follow-ups on app open, Google Maps rules, translation rules or a "couldn't find" status (docs/reviews/)
- Impact: saathi/core/contracts.py and tests; all three feature.py stubs and tests; saathi/scripts/dump_contract_schema.py; ARCHITECTURE §4-§9 (rules renumbered 1-11); docs/reviews status notes
- Needs team OK: yes

### D-20261208-a-2 · Drift · 2026-12-08 · AUXID-01 · Product rulings behind contract v1
- Was: Google sign-in suggested after she "sends" her first message; nearby businesses with no defined centre; mentor acceptance undefined; follow-ups name the contact on app open; tracker statuses sent / replied / meeting booked / deal; "every answer" ends with tomorrow's step; uncited safety tips and "1 in 3 replying is normal"; §12 marks compliance and schemes as covered now
- Now: sign-in suggested after the first logged contact; her location captured once and confirmed on a map (or her named area looked up); mentors accept by an emailed one-time link (email service not chosen); place names and addresses shown on cards with "Google Maps" attribution, not read aloud, only place_id stored; safety tips cited from public advisories; tracker records how (message / visit / call) and status (contacted / replied / meeting booked / deal / closed); neutral follow-up reminder, details after she taps; tomorrow's step on final answers only; "1 in 3" removed; §12 corrected; tech-notes adds translation register, protected names and choosing the provider by a measured test set; CLAUDE.md adds the Google Maps product rule
- Why: product decisions taken with the contract fixes (docs/reviews/concept-doc-review.md)
- Impact: concept doc §4, §6.1, §7.1-§7.3, §8, §10, §11, §12; docs/tech-notes.md; CLAUDE.md
- Needs team OK: yes

### D-20261208-a-3 · Rule · 2026-12-08 · AUXID-01 · Commit a test and dependency config
- Mistake: no test runner or dependency config in the repo; tests run on globally installed pytest, pydantic and fastapi (key: `no-test-config`)
- Seen: 2 times (test gate)
- Rule: before the next code task, saathi/pyproject.toml declares the Python dependencies and the pytest configuration (test paths, pytest-asyncio loop scope); tests are run from that config, never from globally installed packages
- Applies to: saathi/ (shared-base build step 1)
