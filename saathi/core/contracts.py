"""The contract between Saathi's core and every feature.

Changes require agreement from both team members.
(Declare any change with an `APPROACH CHANGED:` line; see CLAUDE.md.)

Core builds a `Context` for each message and passes it to the feature's
`handle()`. The feature returns a `Reply`. Features work in English text
only: core translates the user's message in and the reply out, and turns
the reply into speech.

The field docstrings below are attribute docstrings: with
`use_attribute_docstrings=True` pydantic also uses them as field
descriptions in the JSON schema.
"""

from pydantic import BaseModel, ConfigDict, Field


class Profile(BaseModel):
    """What Saathi knows about the founder's business, built during onboarding.

    Owned by core; features only read it. ALL FIELDS ARE DRAFT, to be
    finalised with the database design (concept doc §4, tech-notes).
    Every field is optional because the profile is filled in gradually and
    stays empty when the user declines consent.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    business: str | None = None
    """Draft. What she makes or sells, in her own words (e.g. "home bakery")."""

    city: str | None = None
    """Draft. Town or city she works from; used for nearby mentors and listings."""

    stage: str | None = None
    """Draft. How far along the business is (e.g. idea, first sales, growing)."""

    language: str = "en"
    """Draft. Language code she speaks in; core translates to and from it."""

    goal: str | None = None
    """Draft. What she wants to achieve next, in her own words."""

    main_problem: str | None = None
    """Draft. The biggest problem she is facing right now."""

    constraints: list[str] = Field(default_factory=list)
    """Draft. Limits she mentions (e.g. works from home, limited time or budget)."""


class Context(BaseModel):
    """Everything core gives a feature for one incoming message."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    user_id: str
    """Stable id of the user (guest or signed in), issued by core's auth."""

    consented: bool
    """Whether she agreed that Saathi may save things about her.
    False means the feature must not save anything about the user.
    Required, with no default, so no feature ever assumes consent."""

    profile: Profile
    """Her profile (read-only for features). Empty if she declined consent."""

    text: str
    """Her message, already translated to English by core."""

    history: list[dict] = Field(default_factory=list)
    """Recent turns of this conversation in this feature, oldest first."""


class Action(BaseModel):
    """A card or button the generic chat UI can render under a reply."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    type: str
    """What kind of card it is, which decides how the UI renders it,
    e.g. "copy_text" | "link" | "steps" | "checklist" | "confirm"."""

    label: str
    """Short English text shown on the card or button; core translates it."""

    payload: dict = Field(default_factory=dict)
    """Data the card needs (e.g. the text to copy, a URL, a list of steps)."""


class Reply(BaseModel):
    """What a feature returns for one message."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    text: str
    """The answer in English; core translates it and speaks it."""

    citations: list[dict] = Field(default_factory=list)
    """Sources the answer relies on (e.g. title and link), shown to the user."""

    actions: list[Action] = Field(default_factory=list)
    """Cards or buttons to show under the answer."""

    tomorrow_step: str | None = None
    """One small, concrete next step for her, if the feature has one."""
