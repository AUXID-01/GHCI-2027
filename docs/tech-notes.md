# Saathi — Tech notes

Technical decisions moved out of the concept doc (Dec 7, 2026). The concept doc describes what Saathi does for the user; this file records how we've decided to build it. Not expanded beyond what the team has decided.

## Platform and shared base

- Plain responsive website only. No PWA, no Android app, no WhatsApp, no push notifications for now.
- Roadmap: PWA, WhatsApp, push reminders, phone OTP sign-in.
- One person builds the shared base first: voice and language, sign-in, user profile, app shell, API, and a way to plug features in.
- Then each teammate owns one feature folder: Mentor or Network Navigator. Features never depend on each other.
- The shared base owns the user profile. Mentor and Navigator only read it. Business Tools (later) may add fields.
- Profile fields are finalised when we design the database (draft: business, city, location, home-based, stage, language, goal, main problem, constraints). The core/feature contract is `saathi/core/contracts.py`, summarised in ARCHITECTURE §6.
- Follow-up reminders and the Connection Tracker are shown in-app on her next visit (no push).

## Repo layout

- Repo root `GHCI_Saathi/` holds only docs and repo-wide files: `docs/`, `.github/workflows/`, `README.md`, `CLAUDE.md`, `.gitignore`.
- All code lives in `saathi/`: `core/`, `features/`, `web/` side by side, plus `database/`, `scripts/`, `pyproject.toml`, `docker/`, `compose.yaml`, `.env.example`, `.dockerignore`.
- `saathi/` is the project folder, not a Python package: imports stay `core.*` and `features.*`, run from inside `saathi/`.
- A feature's extra Python packages go in `pyproject.toml` as an optional dependency group named after the feature (e.g. `mentor`).

## Database and auth (decided)

- **Supabase (hosted)** for auth, database and vector search (Postgres + pgvector).
- Development and the demo both use the hosted Supabase project. Connection keys come from `saathi/.env`.
- Migrations run against Supabase through a one-off `migrate` command: core migrations first, then each feature's.
- Optional / later: the Supabase CLI can run a full local copy if we ever need offline development.

## Docker

- `saathi/compose.yaml` has two services: `api` (Python: core + all features) and `web` (frontend). No database container.
- Both images are built with `saathi/` as the build context (`docker/api.Dockerfile`, `docker/web.Dockerfile`), so the web build can read `features/<name>/ui/`.
- Secrets come in only through `saathi/.env` at run time and are never built into an image. `.dockerignore` excludes `.env`.
- MCP servers run as child processes inside the `api` container, not as separate containers.
- Pipelines (e.g. collecting story cards) run on demand: `docker compose run api python -m features.<name>.pipelines...`.
- Development: code is mounted into the containers and reloads on save, so a new feature folder appears without a rebuild.
- Production: multi-stage builds; the web app is compiled to static files and served by a small web server or by the api.
- CI lives at the repo root (`.github/workflows/`) and runs against `saathi/`.

## Sign-in

- No login at first: each visitor gets a guest account saved in the browser (anonymous sign-in). This is what makes in-app follow-ups and the Connection Tracker work.
- Optional "Continue with Google" saves the account across devices (account linking). Suggested after her first contact is logged.
- Phone OTP sign-in: roadmap.
- Provider: Supabase Auth (see "Database and auth").

## Nearby-business data

- Google Places API. OpenStreetMap only as a free fallback; thin small-town coverage is accepted.
- Store only the place ID (e.g. in the Connection Tracker). Fetch name, address and other details fresh whenever they're shown. In the contract, these fields are `EPHEMERAL`: core never stores them.
- Show the attribution "Google Maps" (exact words, never translated) inside each place card.
- Places content is shown, never read aloud: the Google Maps Platform Terms (3.2.3) restrict using Google Maps content with text-to-speech. Saathi says how many places it found and why; names and addresses appear only in place cards. To confirm: we read the current clause ourselves before the Navigator is built.
- Never show Places results on a non-Google map.
- If the OpenStreetMap fallback is used, its results carry OpenStreetMap's own attribution.
- Her location: her phone's location, confirmed on a Google map, or the area she names, looked up by core. Coordinates looked up through Google are refreshed within 30 days (Places policies).
- Google needs a billing account even within the free monthly allowance; one of us sets it up with a spending cap, before the Places coverage test.

## Search

- Story Mentor "find more stories" and the Navigator Platform Guide use the same search API, with a domain filter.
- Story Mentor: whitelist of trusted public sites (e.g. YourStory, HerStory, The Better India). Results checked and cited.
- Platform Guide: the platform's own official help/FAQ pages first, then a short whitelist of trusted guides.
- Never read pages behind a login; never bulk-copy content. Reading a few public pages through a search API with no login and no bulk copying, and citing them, is how we stay clear of scraping.

## Story Mentor

- Stories are mainly a curated collection gathered in advance, split into story cards (problem faced, what they did, what happened, source link).
- Retrieval: RAG over a vector store (pgvector in Supabase). No fine-tuning.

## Voice and language

- Speech and translation via Sarvam or Bhashini (not yet chosen).
- Demo: English plus Kannada and/or Hindi (final languages still open).
- Core translates and speaks each reply field as its contract markers say. Names listed in `Reply.keep` are protected from translation; if a protected name does not come back intact, core treats it as a translation error (logged and shown), never as a correct reply.
- Translation uses an everyday (colloquial) register, not formal, where the provider offers it.
- The provider is chosen with a test set of 30–50 real utterances that include ₹ amounts, names and places, by measured error rate.

## Content plan

| Task | Owner | Target | Deadline |
| --- | --- | --- | --- |
| Real story cards | Mentor owner | 40+ cards from 15+ founders; at least half food or home bakers; all public and linked | Dec 31 |
| Opt-in demo mentors | Mentor owner | 2–3 real mentors; at least one confirmed to accept a request live | Jan 10 |
| Google Places coverage test | Navigator owner | 1–2 demo towns (e.g. Tumakuru): cafés, gyms, wholesalers, packaging shops | Dec 20 |
| Google billing account with spending cap | One of us | Before the Places coverage test | Before Dec 20 |

Deadlines may move once the submission deadline and rounds are confirmed.

## Open technical questions

1. **Places call costs:** fetching details fresh each time the tracker is shown means billed calls per contact. A low spending cap could run out mid-demo, and an API failure means the tracker can't show names. Consider limiting each call to the fields we need and watching usage before demo day.
2. **Search API:** not yet chosen. Story Mentor and Platform Guide share it, so the choice affects cost and the Mentor owner's work.
3. ~~**Auth service:** anonymous sign-in plus linking to a Google account needs an auth service that supports both.~~ **Decided:** Supabase Auth. The shared-base builder confirms anonymous sign-in → Google linking works in step 3 of the build order.
4. **Mentor acceptance email:** a mentor receives her request by email with a one-time link to accept or decline (concept doc §6.1). The email service is not yet chosen; it is a new dependency of the mentor feature.
5. **Google text-to-speech clause:** confirm the current wording of Google Maps Platform Terms 3.2.3 before the Navigator is built (see "Nearby-business data").

## Decided (previously open)

- **Database engine:** Supabase: Postgres + pgvector (hosted).
- **Auth service:** Supabase Auth.
