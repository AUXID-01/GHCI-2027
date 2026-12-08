"""The contract between Saathi's core and every feature (version 1).

Changes require agreement from both team members, a bump of
`CONTRACT_VERSION`, and a refreshed schema snapshot (from `saathi/`:
`python -m scripts.dump_contract_schema`). Declare any change with an
`APPROACH CHANGED:` line; see CLAUDE.md.

What a feature provides (`features/<name>/feature.py`)
------------------------------------------------------
- `NAME`, `TITLE` (one title per `Language`), `ICON`.
- `CONTRACT`: the `CONTRACT_VERSION` the feature was written against, as a
  literal integer. Core refuses to load a feature whose `CONTRACT` differs.
- `async def handle(ctx: Context) -> Reply`: called for each trigger in one
  of the feature's conversations: a message on its tab, a tap on one of its
  blocks, or a tap on one of its nudges (from any tab).
- Optional `async def pending(user_id: str, now: datetime) -> list[Nudge]`:
  called when she opens Saathi; returns the follow-ups that are due.
- Optional `router`: a FastAPI `APIRouter`, mounted at `/features/<NAME>/`.

A feature raises `FeatureError` when it cannot answer. "I couldn't find
reliable information" is not an error: it is a `Reply` with status
`"not_found"`.

How core handles a reply
------------------------
Features work in English. Every human-readable field carries markers that
tell core what to do with it, so core handles any reply without
feature-specific code:

- `TRANSLATE`: translated into the reader's language.
- `SPEAK`: also read aloud (always together with `TRANSLATE`).
- `KEEP`: never translated and never read aloud (names, addresses, URLs).
- `EPHEMERAL`: never stored by core (Google Maps content; of a place, only
  its `place_id` may be stored).

Fields without a marker are ids or fixed values, never shown as text.
Markers also appear in the JSON schema as `x-handling`.

Field docstrings are attribute docstrings: with `use_attribute_docstrings`
pydantic uses them as field descriptions in the JSON schema.
"""

from datetime import date
from typing import Annotated, Any, ClassVar, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    GetJsonSchemaHandler,
    HttpUrl,
    model_validator,
)
from pydantic_core import CoreSchema

CONTRACT_VERSION = 1
"""Bumped on every contract change; each feature declares the version it targets."""

Language = Literal["en", "kn", "hi"]
"""Languages Saathi supports. Adding one is a contract change."""

Text = Annotated[str, Field(min_length=1, pattern=r"\S")]
"""Non-blank text."""

Id = Annotated[str, Field(min_length=1, pattern=r"^\S+$")]
"""An identifier: non-empty, no whitespace."""


# --- Handling markers ----------------------------------------------------------

class Marker:
    """Base of the handling markers. Core reads them from each field's metadata."""

    name: ClassVar[str]

    def __repr__(self) -> str:
        return self.name.upper()

    def __get_pydantic_json_schema__(
        self, core_schema: CoreSchema, handler: GetJsonSchemaHandler
    ) -> dict[str, Any]:
        json_schema = handler(core_schema)
        json_schema.setdefault("x-handling", []).append(self.name)
        return json_schema


class Translate(Marker):
    """Core translates the field into the reader's language."""

    name = "translate"


class Speak(Marker):
    """Core also reads the field aloud. Always used together with TRANSLATE."""

    name = "speak"


class Keep(Marker):
    """Core never translates the field and never reads it aloud."""

    name = "keep"


class Ephemeral(Marker):
    """Core never stores the field (Google Maps content)."""

    name = "ephemeral"


TRANSLATE = Translate()
SPEAK = Speak()
KEEP = Keep()
EPHEMERAL = Ephemeral()


class _Model(BaseModel):
    model_config = ConfigDict(use_attribute_docstrings=True, extra="forbid")


class _Frozen(_Model):
    model_config = ConfigDict(frozen=True)


# --- What core gives a feature -----------------------------------------------------

Stage = Literal["idea", "first_sales", "growing"]
"""How far along her business is."""


class GeoPoint(_Frozen):
    """Where she works from: the centre for nearby searches and mentor distance."""

    lat: float = Field(ge=-90, le=90)
    """Latitude in degrees."""

    lng: float = Field(ge=-180, le=180)
    """Longitude in degrees."""

    source: Literal["device", "geocoded"]
    """"device": her phone's location, which she confirmed on a map.
    "geocoded": looked up from the area she named; core refreshes it within
    30 days (Google Maps terms)."""

    captured_at: AwareDatetime
    """When the location was taken or looked up."""


class Profile(_Frozen):
    """What Saathi knows about the founder's business, built during onboarding.

    Owned by core; features only read it. ALL FIELDS ARE DRAFT, to be
    finalised with the database design (concept doc §4, tech-notes).
    Every field is optional because the profile is filled in gradually.
    """

    business: Text | None = None
    """Draft. What she makes or sells, in her own words (e.g. "home bakery")."""

    city: Text | None = None
    """Draft. Town or city she works from."""

    location: GeoPoint | None = None
    """Draft. Where she works from; needed for nearby businesses and mentors."""

    home_based: bool | None = None
    """Draft. Whether she runs the business from home."""

    stage: Stage | None = None
    """Draft. How far along the business is."""

    language: Language = "en"
    """Draft. The language she speaks; core translates to and from it."""

    goal: Text | None = None
    """Draft. What she wants to achieve next, in her own words."""

    main_problem: Text | None = None
    """Draft. The biggest problem she is facing right now."""

    constraints: tuple[Text, ...] = ()
    """Draft. Limits she mentions (e.g. works from home, limited time or budget)."""


class Message(_Frozen):
    """She said or typed something."""

    kind: Literal["message"] = "message"
    """Which trigger this is."""

    text: Text
    """Her message in English, translated by core if she used another language."""

    original_text: Text
    """Her message exactly as she said or typed it, before translation."""

    language: Language
    """The language she used for this message."""


class ActionTaken(_Frozen):
    """She tapped a block from the feature's previous reply in this conversation.

    Core has already checked that the block (and option) belong to that reply.
    """

    kind: Literal["action"] = "action"
    """Which trigger this is."""

    block_id: Id
    """The `id` of the block she tapped."""

    option_id: Id | None = None
    """The option she chose, for a `Choice` block; None for other blocks."""


class NudgeOpened(_Frozen):
    """She tapped one of the feature's nudges (from any tab)."""

    kind: Literal["nudge"] = "nudge"
    """Which trigger this is."""

    nudge_id: Id
    """The `id` of the nudge she tapped."""


Trigger = Annotated[Message | ActionTaken | NudgeOpened, Field(discriminator="kind")]
"""What made core call the feature."""


class Turn(_Frozen):
    """One earlier turn of the conversation, from core's message store."""

    role: Literal["user", "saathi"]
    """Who spoke: the founder or Saathi."""

    text: Text
    """What was said, in English. For a tap, core records the chosen label."""

    at: AwareDatetime
    """When the turn happened."""


class Context(_Frozen):
    """Everything core gives a feature for one trigger. Read-only."""

    user_id: Id
    """Stable id of the user (guest or signed in), issued by core's auth."""

    conversation_id: Id
    """The conversation this turn belongs to. Key the feature's own state on it."""

    turn_id: Id
    """This turn, unique within the conversation."""

    request_id: Id
    """This request; core puts it on every log line and trace."""

    now: AwareDatetime
    """The current time. Features use this, never the system clock."""

    profile: Profile
    """Her profile, built from her onboarding answers."""

    trigger: Trigger
    """What happened: a message, a tap on a block, or a tap on a nudge."""

    history: tuple[Turn, ...] = ()
    """Earlier turns of this conversation, oldest first."""


# --- What a feature returns ------------------------------------------------------

class _Block(_Model):
    id: Id
    """Unique within the reply; comes back in `ActionTaken` when she taps it."""

    private: bool = False
    """True: collapsed and not read aloud until she taps it (shared phones)."""


class Option(_Model):
    """One answer she can pick in a `Choice`."""

    id: Id
    """Unique within the choice; comes back as `ActionTaken.option_id`."""

    label: Annotated[Text, TRANSLATE]
    """What the option says."""


class Choice(_Block):
    """A question with options to tap, e.g. "more stories or a general answer?"."""

    type: Literal["choice"] = "choice"
    """Which block this is."""

    prompt: Annotated[Text, TRANSLATE, SPEAK]
    """The question."""

    options: list[Option] = Field(min_length=2)
    """The options, at least two."""

    @model_validator(mode="after")
    def _option_ids_are_unique(self) -> "Choice":
        ids = [o.id for o in self.options]
        if len(ids) != len(set(ids)):
            raise ValueError(f"choice {self.id!r} has duplicate option ids")
        return self


class CopyText(_Block):
    """A draft she copies and sends or says herself (message, post, walk-in script)."""

    type: Literal["copy_text"] = "copy_text"
    """Which block this is."""

    label: Annotated[Text, TRANSLATE]
    """The button text, e.g. "Copy message for the gym"."""

    text: Annotated[Text, TRANSLATE]
    """The draft. Core translates it into `audience_language`, not hers, and
    shows her a preview in her language."""

    audience_language: Language
    """The language of the person who will read or hear the draft."""


class Link(_Block):
    """A link to open, e.g. a platform's sign-up page."""

    type: Literal["link"] = "link"
    """Which block this is."""

    label: Annotated[Text, TRANSLATE]
    """The link text."""

    url: Annotated[HttpUrl, KEEP]
    """Where it goes."""


class Step(_Model):
    """One step of a how-to, with its source."""

    text: Annotated[Text, TRANSLATE]
    """What to do."""

    source_id: Id
    """The `Citation.id` this step comes from; every step shows its source."""


class Steps(_Block):
    """Numbered steps, e.g. how to list on a marketplace."""

    type: Literal["steps"] = "steps"
    """Which block this is."""

    title: Annotated[Text, TRANSLATE]
    """What the steps achieve."""

    items: list[Step] = Field(min_length=1)
    """The steps, in order."""


class ChecklistItem(_Model):
    """One point of a checklist."""

    text: Annotated[Text, TRANSLATE]
    """The point to check or agree on."""


class Checklist(_Block):
    """Points to check or agree on, e.g. "what to agree on" with a buyer."""

    type: Literal["checklist"] = "checklist"
    """Which block this is."""

    title: Annotated[Text, TRANSLATE]
    """What the checklist is for."""

    items: list[ChecklistItem] = Field(min_length=1)
    """The points."""

    note: Annotated[Text | None, TRANSLATE] = None
    """A caveat shown under the list, e.g. "This is a checklist, not legal advice"."""


class SafetyTip(_Block):
    """A safety or money tip, wherever money or strangers are involved."""

    type: Literal["safety"] = "safety"
    """Which block this is."""

    text: Annotated[Text, TRANSLATE, SPEAK]
    """The tip."""

    source_id: Id
    """The `Citation.id` of the public advisory the tip comes from."""


class PlaceCard(_Block):
    """A business from Google Places. Shown, never read aloud, never stored.

    The UI shows the attribution "Google Maps" (untranslated) inside the card.
    `Reply.text` must not repeat its name or address.
    """

    type: Literal["place"] = "place"
    """Which block this is."""

    place_id: Id
    """Google's place ID: the only part of a place core may store."""

    name: Annotated[Text, KEEP, EPHEMERAL]
    """The business name, fetched fresh from Google."""

    address: Annotated[Text, KEEP, EPHEMERAL]
    """The address, fetched fresh from Google."""

    maps_url: Annotated[HttpUrl, KEEP, EPHEMERAL]
    """The place's Google Maps link."""

    reason: Annotated[Text, TRANSLATE]
    """Why Saathi suggests this place, in Saathi's own words."""


class MentorCard(_Block):
    """A matched mentor from the opt-in list.

    Has no contact field by design: contact details reach her only through a
    `ContactCard`, after the mentor accepts.
    """

    type: Literal["mentor"] = "mentor"
    """Which block this is."""

    mentor_id: Id
    """The mentor's id in the mentor feature's opt-in list."""

    first_name: Annotated[Text, KEEP]
    """The mentor's first name only."""

    city: Annotated[Text, KEEP]
    """The mentor's city."""

    expertise: Annotated[Text, TRANSLATE]
    """What the mentor knows about."""

    reason: Annotated[Text, TRANSLATE]
    """Why this mentor fits her."""


class ContactCard(_Block):
    """Contact details someone agreed to share, e.g. a mentor who accepted."""

    type: Literal["contact"] = "contact"
    """Which block this is."""

    private: bool = True
    """Contact details are private by default (shared phones)."""

    first_name: Annotated[Text, KEEP]
    """The person's first name."""

    phone: Annotated[str | None, Field(pattern=r"^\+[1-9]\d{6,14}$"), KEEP] = None
    """Phone number in international format, e.g. +91..."""

    email: Annotated[str | None, Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"), KEEP] = None
    """Email address."""

    @model_validator(mode="after")
    def _has_a_way_to_reach(self) -> "ContactCard":
        if self.phone is None and self.email is None:
            raise ValueError(f"contact {self.id!r} needs a phone or an email")
        return self


Block = Annotated[
    Choice | CopyText | Link | Steps | Checklist | SafetyTip | PlaceCard | MentorCard | ContactCard,
    Field(discriminator="type"),
]
"""Anything shown under the reply text."""


class Citation(_Model):
    """A public source the reply relies on, shown to her."""

    id: Id
    """Unique within the reply; blocks refer to it by `source_id`."""

    kind: Literal["story", "official", "guide"]
    """"story": a founder's published story. "official": a platform's or
    government's own page. "guide": a trusted third-party guide."""

    title: Annotated[Text, KEEP]
    """The page title, as published."""

    url: Annotated[HttpUrl, KEEP]
    """The page address."""

    author: Annotated[Text | None, KEEP] = None
    """Who wrote or said it, e.g. the founder in a story."""

    publisher: Annotated[Text | None, KEEP] = None
    """The site or organisation that published it."""

    retrieved_at: date
    """When Saathi read the page."""


Status = Literal["answer", "general", "question", "not_found"]
"""What kind of reply this is:
"answer": a final answer, grounded in sources or her own data.
"general": a final answer that is clearly labelled as general, not from stories.
"question": Saathi asks her something before it can answer.
"not_found": "I couldn't find reliable information" (no guessing)."""

Event = Literal["contact_logged"]
"""Something core should know happened, e.g. to suggest Google sign-in."""

FINAL_STATUSES: frozenset[str] = frozenset({"answer", "general"})
"""Statuses that must end with a tomorrow's step."""


class Reply(_Model):
    """What a feature returns for one trigger."""

    status: Status
    """What kind of reply this is; the UI labels "general" answers."""

    text: Annotated[Text, TRANSLATE, SPEAK]
    """What Saathi says: one to three short spoken sentences, in English.
    No URLs, no lists, and no Google Maps content (names go in place cards)."""

    keep: list[Text] = Field(default_factory=list)
    """Names inside translated text that core must leave untranslated
    (people, towns, platforms)."""

    blocks: list[Block] = Field(default_factory=list)
    """Cards and buttons shown under the text."""

    citations: list[Citation] = Field(default_factory=list)
    """Sources the reply relies on."""

    tomorrow_step: Annotated[Text | None, TRANSLATE, SPEAK] = None
    """One small, concrete action for tomorrow. Required for "answer" and
    "general"; not allowed for "question" and "not_found"."""

    events: list[Event] = Field(default_factory=list)
    """Things that happened in this turn that core should know about."""

    @model_validator(mode="after")
    def _check_consistency(self) -> "Reply":
        block_ids = [b.id for b in self.blocks]
        if len(block_ids) != len(set(block_ids)):
            raise ValueError("block ids must be unique within a reply")

        citation_ids = {c.id for c in self.citations}
        if len(citation_ids) != len(self.citations):
            raise ValueError("citation ids must be unique within a reply")

        source_ids = [s.source_id for b in self.blocks if isinstance(b, Steps) for s in b.items]
        source_ids += [b.source_id for b in self.blocks if isinstance(b, SafetyTip)]
        unknown = sorted(set(source_ids) - citation_ids)
        if unknown:
            raise ValueError(f"source ids without a citation: {unknown}")

        if self.status in FINAL_STATUSES and self.tomorrow_step is None:
            raise ValueError(f'a "{self.status}" reply must have a tomorrow_step')
        if self.status not in FINAL_STATUSES and self.tomorrow_step is not None:
            raise ValueError(f'a "{self.status}" reply must not have a tomorrow_step')

        if self.status == "general" and any(c.kind == "story" for c in self.citations):
            raise ValueError('a "general" answer must not cite founder stories')
        return self


class Nudge(_Model):
    """A follow-up shown when she opens Saathi, e.g. "any reply from the café?".

    Only the neutral teaser is shown and read aloud; details (names, places)
    come in the feature's reply after she taps it (shared phones).
    """

    id: Id
    """Unique for this user within the feature; comes back in `NudgeOpened`."""

    due_at: AwareDatetime
    """When the follow-up becomes due."""

    teaser: Annotated[Text, TRANSLATE, SPEAK]
    """A neutral line with no names, e.g. "You have a follow-up. Shall I show it?"."""


class FeatureError(Exception):
    """Raised by a feature that cannot answer (a service is down, a timeout).

    Core logs it with the request id and shows `user_message`, translated.
    """

    def __init__(self, code: str, user_message: str, *, retryable: bool = False) -> None:
        if not code.strip():
            raise ValueError("FeatureError needs a code")
        if not user_message.strip():
            raise ValueError("FeatureError needs a user_message")
        super().__init__(f"{code}: {user_message}")
        self.code = code
        """Short machine-readable reason, e.g. "places_unavailable"."""
        self.user_message = user_message
        """What she should do, in English, e.g. "Please try again in a minute"."""
        self.retryable = retryable
        """Whether trying again may work."""


def contract_json_schema() -> dict[str, Any]:
    """JSON schema of everything that crosses the core/feature boundary."""
    return {
        "contract_version": CONTRACT_VERSION,
        "Context": Context.model_json_schema(),
        "Reply": Reply.model_json_schema(),
        "Nudge": Nudge.model_json_schema(),
    }
