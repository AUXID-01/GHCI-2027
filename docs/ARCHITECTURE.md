# Saathi — Project Structure & Architecture Rules

Status: agreed Dec 7, 2026 · Applies to all code in this repo (all of it lives in `saathi/`).
This file lives in `docs/`. Product context: see `docs/Saathi — GHCI 27 Hackathon Concept Doc.md`. Technical decisions: see `docs/tech-notes.md`.

---

## 1. Core idea

Saathi is built as **one shared core + independent feature plug-ins**.

- **Core** (backend + web shell) is built once by one person, then frozen.
- **Each feature** (Mentor, Network Navigator, later Business Tools) lives in **its own folder** and talks to core through **one contract**.
- Features **never** depend on each other. Deleting a feature folder removes the feature cleanly.
- Adding a new feature = copy the template folder, fill it in, restart. No changes to core.

---

## 2. Ownership

| Area | Owner |
| --- | --- |
| `saathi/core/`, `saathi/web/` (shell), `saathi/database/`, `saathi/features/_template/`, `saathi/docker/`, `saathi/compose.yaml`, `saathi/.dockerignore`, CI, setup | Shared-base builder (one person) |
| `saathi/features/mentor/` | Mentor owner |
| `saathi/features/navigator/` | Navigator owner |
| `saathi/core/contracts.py` | Both — agreed on day 1, changed only if both agree |
| `saathi/pyproject.toml` | Shared-base builder; each feature owner adds only their own optional dependency group |

---

## 3. Folder structure

The repo root holds only docs and repo-wide files. **All code lives in `saathi/`**, which is also the Docker build context. `saathi/` is a project folder, not a Python package: imports stay `core.*` and `features.*`, and code runs from inside `saathi/`.

```
GHCI_Saathi/                          # repo root: docs and repo-wide files only
├── docs/
│   ├── Saathi — GHCI 27 Hackathon Concept Doc.md
│   ├── ARCHITECTURE.md               # This file
│   ├── tech-notes.md
│   └── how-to-build-a-feature.md     # written at the end of the shared base
├── .github/workflows/                # CI: lint, tests, import-boundary check (runs against saathi/)
├── README.md                         # What Saathi is + how to run it (cd saathi && docker compose up)
├── CLAUDE.md                         # Short context for the IDE agent
├── .gitignore                        # includes saathi/.env
│
└── saathi/                           # ALL code
    ├── core/                         # ① SHARED BACKEND
    ├── features/                     # ② PLUG-INS (one folder per feature)
    ├── web/                          # ③ SHARED FRONTEND (app shell, own package.json)
    ├── database/migrations/          # Core tables only
    ├── scripts/                      # Setup, seed data, new-feature generator
    ├── pyproject.toml                # Python project + dependencies (per-feature optional groups)
    ├── docker/
    │   ├── api.Dockerfile            # Python: core + all features (+ their MCP servers)
    │   └── web.Dockerfile            # Frontend
    ├── compose.yaml                  # Two services: api, web (database is hosted Supabase)
    ├── .env.example                  # Required keys (never real keys)
    └── .dockerignore                 # Excludes .env, node_modules, etc.
```

`core/`, `features/` and `web/` stay side by side so both images (built from `saathi/`) can see `features/<name>/ui/`.

Inside `saathi/`:

```
saathi/
├── core/                         # ① SHARED BACKEND
│   ├── contracts.py              # The agreement between core and features
│   ├── registry.py               # Finds and loads features automatically
│   ├── api/                      # Web server: routes, auth check, /chat, /features
│   ├── language/                 # Speech-to-text, translation, text-to-speech
│   ├── profile/                  # Onboarding questions, profile
│   ├── services/                 # Shared helpers: LLM, database (Supabase), search, tracing
│   ├── mcp/                      # Helpers to run MCP servers and connect them to agents
│   └── tests/
│
├── features/                     # ② PLUG-INS (one folder per feature)
│   ├── _template/                # Working "hello" feature — copy to start a new one
│   ├── mentor/                   # Story Mentor + Nearby Mentors
│   └── navigator/                # Network Navigator
│
├── web/                          # ③ SHARED FRONTEND (app shell)
│   ├── src/
│   │   ├── shell/                # Layout, tabs, navigation
│   │   ├── onboarding/           # A few simple questions: "tell me about your business"
│   │   ├── chat/                 # Generic chat screen (mic, text, audio, cards)
│   │   ├── components/           # Shared UI pieces (buttons, cards, citations)
│   │   └── features.ts           # Loads each feature's custom UI, if any
│   └── package.json              # Web project + dependencies
│
├── database/
│   └── migrations/               # Core tables only (users, profiles, messages)
│
└── scripts/                      # Setup, seed data, new-feature generator
```

---

## 4. Anatomy of a feature folder

Every feature has the same shape:

```
features/<name>/
├── feature.py        # ★ The ONLY file core reads: name, title, icon, contract version, handle(), optional pending() and router
├── graph.py          # The feature's agents / logic
├── prompts/          # Prompt text files, kept out of the code
├── mcp/              # The feature's own MCP servers
├── pipelines/        # Background jobs (e.g. collecting story cards)
├── migrations/       # The feature's own tables only (prefixed <name>_*)
├── data/             # Seed data
├── ui/               # Optional custom screens
├── tests/
└── README.md         # What it does, how to run it
```

**Dependencies:** a feature's extra Python packages go in `saathi/pyproject.toml` as an optional dependency group named after the feature (e.g. `mentor`). That group is the only part of a shared file a feature owner edits.

Planned contents:

| Feature | `mcp/` | `data/` | `ui/` |
| --- | --- | --- | --- |
| `mentor` | `story_store` | story cards, opt-in demo mentors | mentor match cards (optional) |
| `navigator` | `places`, `platform_guide`, `tracker` | optional Playbook cards | contact tracker list |

---

## 5. Why each part exists

| Part | Purpose |
| --- | --- |
| `core/contracts.py` | Defines what core gives a feature (ids, time, profile, what happened, history) and what a feature returns (status, spoken text, typed cards, sources, tomorrow's step), plus follow-ups and errors. Every text field says how core handles it. Lets both owners build in parallel from day 1. |
| `core/registry.py` | Scans `features/` and plugs in every folder that has a `feature.py`, after checking its contract version. No manual wiring. |
| `core/language/` | All voice and translation in one place. Features receive English text and return English text; core handles her language both ways, guided by each field's handling markers. |
| `core/profile/` | Onboarding and the profile. Features only **read** the profile. |
| `core/services/` | One wrapper per external service. Switching a provider happens in one place. |
| `core/mcp/` | One standard way to start MCP servers and give their tools to agents. |
| `core/api/` | The single entry point: auth, `/chat`, `/voice`, `/profile`, `/features`, and each feature's optional routes. |
| `features/_template/` | Shows the pattern; copied to create new features. |
| `features/<name>/` | Everything about one feature: logic, tools, tables, data, UI, tests. |
| `web/chat/` | One generic chat screen that renders any feature's reply. Most features need no custom UI. |
| `features/<name>/ui/` | Only for screens the generic chat can't show. |
| `database/migrations/` | Core tables only. Feature tables live in their own folders. All migrations run against the hosted Supabase project (Postgres + pgvector) via a one-off `migrate` command: core first, then each feature's. |
| CI boundary check | Fails the build if one feature imports another, or a feature imports core internals. Runs against `saathi/features/`. |
| `docker/`, `compose.yaml` | Two services, `api` (core + all features; MCP servers run as child processes inside it) and `web`. No database container: auth, database and vector search are hosted Supabase. Both images are built from `saathi/`. Feature pipelines run on demand (`docker compose run api python -m features.<name>.pipelines...`). Development mounts the code and reloads on save; production uses multi-stage builds with the web app compiled to static files. |

---

## 6. The contract (version 1)

`saathi/core/contracts.py` is the source of truth; this section summarises it. Profile fields stay draft until the database design. All models reject unknown fields; the models core gives a feature are read-only.

**What core gives a feature: `Context`**

| Field | Meaning |
| --- | --- |
| `user_id`, `conversation_id`, `turn_id`, `request_id` | Who, which conversation (features key their own state on it), which turn, which request (on every log line) |
| `now` | The current time. Features never read the system clock, so tests and the demo never fake dates in code |
| `profile` | Her profile: business, city, location, home-based, stage, language, goal, main problem, constraints (all draft) |
| `trigger` | What happened: `Message` (English text, her original words, her language), `ActionTaken` (she tapped a block or option from the feature's last reply) or `NudgeOpened` (she tapped one of its follow-ups) |
| `history` | Earlier turns of this conversation, typed, from core's message store |

**What a feature returns: `Reply`**

| Field | Meaning |
| --- | --- |
| `status` | `answer` (final, grounded), `general` (final, labelled as general), `question` (Saathi asks her something), `not_found` ("I couldn't find reliable information") |
| `text` | What Saathi says: one to three short spoken sentences. No URLs, no lists, no Google Maps content |
| `keep` | Names inside translated text that core leaves untranslated |
| `blocks` | Typed cards: `Choice`, `CopyText` (draft in the reader's language), `Link`, `Steps` (each step cites a source), `Checklist`, `SafetyTip` (cites its advisory), `PlaceCard` (Google Places, shown not spoken), `MentorCard` (no contact fields), `ContactCard` (after someone agrees to share) |
| `citations` | Typed sources: story, official page or trusted guide |
| `tomorrow_step` | Required for `answer` and `general`; not allowed for `question` and `not_found` |
| `events` | Things core should know about, e.g. `contact_logged` (to suggest Google sign-in) |

**Handling markers.** Every text field carries markers: `TRANSLATE` (into the reader's language), `SPEAK` (also read aloud), `KEEP` (never translated or spoken: names, addresses, URLs), `EPHEMERAL` (never stored: Google Maps content). Core's language layer and storage act on the markers, so core never needs feature-specific code. Tests check that every text field is marked and that the markers are combined consistently.

**Also in the contract:** `Nudge` (a follow-up with a neutral spoken teaser and no names), `FeatureError` (code, message for her, retryable), `CONTRACT_VERSION`, and a JSON schema snapshot (`core/tests/contract_schema.json`) that the tests compare against.

`features/<name>/feature.py` — the only file core reads:

```python
from datetime import datetime
from fastapi import APIRouter
from core.contracts import Context, Nudge, Reply

NAME = "mentor"
TITLE = {"en": "Mentor", "kn": "ಮಾರ್ಗದರ್ಶಕ", "hi": "मार्गदर्शक"}
ICON = "users"
CONTRACT = 1                        # the CONTRACT_VERSION this feature is written against

async def handle(ctx: Context) -> Reply:
    ...                             # call this feature's logic (graph.py)

async def pending(user_id: str, now: datetime) -> list[Nudge]:
    ...                             # optional: follow-ups due when she opens Saathi

router = APIRouter()                # optional extra endpoints, mounted at /features/<name>/
```

---

## 7. Rules that keep it modular

1. **Features talk only to core, never to each other.**
2. **Features import only `core.contracts` and `core.services`.** Never `core.api`, `core.registry` or another feature.
3. **Each feature owns its data:** its own tables (prefixed `<name>_`), its own MCP servers, its own seed data.
4. **Core never contains feature logic.** If a feature needs something new from core, it is added as a general service any feature could use.
5. **Language is core's job.** Features work in English text only. Core translates and speaks each field as its markers say; a draft for someone else (`CopyText`) goes into that reader's language.
6. **Routing is by tab.** The tab the user is on decides which feature handles her message. A tap on a block or a nudge always goes to the feature that made it, whatever the tab.
7. **Contract changes need both owners to agree.** Each change bumps `CONTRACT_VERSION` and refreshes the schema snapshot (`python -m scripts.dump_contract_schema`). Core refuses to load a feature whose `CONTRACT` differs. Everything else is changed freely inside your own folder.
8. **Google Maps content is shown, never spoken or stored.** Place names and addresses go only in `PlaceCard` blocks, with "Google Maps" attribution in the card; `Reply.text` never repeats them; core stores only the `place_id`.
9. **Features use `ctx.now`, never the system clock.**
10. **No secrets in the repo.** Keys go in `saathi/.env`; only `saathi/.env.example` is committed.
11. **No secrets in images.** Secrets (including the Supabase keys) come in only through `saathi/.env` at run time and are never built into a Docker image. `.dockerignore` excludes `.env`.

---

## 8. Adding a new feature (e.g. Business Tools later)

1. Copy `saathi/features/_template/` to `saathi/features/<new_name>/`.
2. Set `NAME`, `TITLE`, `ICON` and `CONTRACT` in `feature.py`.
3. Write the logic in `graph.py` and return a `Reply` from `handle()`. Add `pending()` if the feature has follow-ups.
4. Add tables in `migrations/` (prefixed `<new_name>_`) and tools in `mcp/` if needed; run the `migrate` command. Add any extra Python packages as a `<new_name>` optional group in `pyproject.toml`.
5. Restart. In development the code is mounted into the containers and reloads on save, so the folder appears without a rebuild. For production, rebuild and restart the api container (`docker compose up --build api`). The feature appears as a new tab automatically.

No changes to core, the web shell, or other features.

---

## 9. Shared-base build order (one person)

| # | Step | Done when |
| --- | --- | --- |
| 0 | Agree and commit `core/contracts.py` (both owners, ~1 hour) | Contract committed |
| 1 | Repo init: `saathi/` with Python + web projects, `.env.example`, linting, CI with boundary check, `compose.yaml`, both Dockerfiles, `.dockerignore` | `docker compose up` starts an empty api and web; CI green |
| 2 | Database: hosted Supabase project; core tables (users, profiles, conversations, messages) + `migrate` command | Migrations run against Supabase |
| 3 | API skeleton: server, Supabase auth check, `/health` | A signed-in request (guest, then linked to Google) returns the same user id |
| 4 | Core services: LLM, database, search, tracing wrappers | Each has a smoke test |
| 5 | Language layer: speech-to-text, translation, text-to-speech, driven by the contract's handling markers (protected names, drafts in the reader's language) | Indian-language audio in → correct English text; a reply's marked fields come back translated and spoken correctly |
| 6 | Registry (with the contract version check) + `/chat` dispatcher (translate in → `handle()` → translate out → speech), tap and nudge routing, `pending()` on app open, timeouts and `FeatureError` handling; core stores replies without `EPHEMERAL` fields | `_template` works end to end |
| 7 | Onboarding: a few simple questions, profile built and saved, including her location (confirmed on a Google map, or looked up from the area she names) | A short spoken conversation produces a correct profile |
| 8 | MCP helper + template MCP server | `_template` calls an MCP tool |
| 9 | Web shell: onboarding → tabs from `/features` → generic chat rendering every block type (Google Maps attribution in place cards, private blocks collapsed) → follow-ups on open → custom UI slot | A new feature folder appears as a tab automatically |
| 10 | Deploy the images (multi-stage production builds) + `docs/how-to-build-a-feature.md`; create `mentor/` and `navigator/` from the template | Both tabs say "hello" in an Indian language |

**While the shared base is being built**, the other owner works without waiting: collects content (story cards or Playbook cards), designs their feature's tables and tools, and builds `graph.py` against a mock `Context`.

---

## 10. After the shared base

Each owner works only inside their own folder:

- Edit `feature.py` and `graph.py`; add `mcp/`, `pipelines/`, `migrations/`, `data/`, `ui/` as needed.
- Anything needed from core → request it from the shared-base owner as a general service.
- The contract changes only if both owners agree.
