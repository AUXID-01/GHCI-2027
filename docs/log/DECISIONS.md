# Decisions

Intentional drifts from the plan, approach changes, and rules adopted after a repeated mistake. Shared through git and append-only: add new entries at the end; edit an existing entry only to fill in a field marked "fill in". IDs are `D-<YYYYMMDD>-<author initials>-<n>`, so two people never create the same ID. Newest last.

<!-- entries below -->

### D-20261208-nt-1 · Drift · 2026-12-08 · Nandani2024-tech · Consent removed for now
- Was: consent first at onboarding (ask permission; "no" path saves nothing; one re-ask when saving a contact); `Context.consented: bool` required, with ARCHITECTURE rule 6 "features save nothing when it is False"; CLAUDE.md product rule "consent before saving anything"
- Now: no consent anywhere. Demo flow: she opens the site, answers a few simple questions, Saathi builds her profile, Mentor and Network Navigator are ready. The concept doc's last line records that consent will be handled later
- Why: team decision to simplify the demo flow and handle consent later; the consent questions caused most of the contradictions raised in docs/reviews/
- Impact: concept doc §4, §8, §10, §11 and last line; CLAUDE.md; ARCHITECTURE.md §3, §5, §6, §7 (rules renumbered 6-9), §9; saathi/core/contracts.py (Context.consented removed); contract and feature tests
- Needs team OK: yes
