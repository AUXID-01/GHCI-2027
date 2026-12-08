"""Tests for core/contracts.py, the contract between core and features (version 1).

Expected values come from docs/ARCHITECTURE.md §6-§7 and the concept doc;
each test names the rule it checks.

Run from inside saathi/:  python -m pytest
"""

import types
import typing
from datetime import date, datetime, timedelta, timezone

import pytest
from pydantic import BaseModel, HttpUrl, ValidationError

from core.contracts import (
    CONTRACT_VERSION,
    EPHEMERAL,
    KEEP,
    SPEAK,
    TRANSLATE,
    ActionTaken,
    Checklist,
    ChecklistItem,
    Choice,
    Citation,
    ContactCard,
    Context,
    CopyText,
    FeatureError,
    GeoPoint,
    Link,
    Marker,
    MentorCard,
    Message,
    Nudge,
    NudgeOpened,
    Option,
    PlaceCard,
    Profile,
    Reply,
    SafetyTip,
    Step,
    Steps,
    Turn,
)
from scripts.dump_contract_schema import SNAPSHOT, render

NOW = datetime(2026, 12, 9, 10, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))

BLOCK_MODELS = [Choice, CopyText, Link, Steps, Checklist, SafetyTip, PlaceCard, MentorCard, ContactCard]
REPLY_SIDE_MODELS = BLOCK_MODELS + [Option, Step, ChecklistItem, Citation, Reply, Nudge]
ALL_MODELS = [GeoPoint, Profile, Message, ActionTaken, NudgeOpened, Turn, Context] + REPLY_SIDE_MODELS


def message(**overrides) -> dict:
    fields = {"kind": "message", "text": "How do I find my first customers?",
              "original_text": "How do I find my first customers?", "language": "en"}
    fields.update(overrides)
    return fields


def make_context(**overrides) -> Context:
    fields = {
        "user_id": "user-1",
        "conversation_id": "conv-1",
        "turn_id": "turn-1",
        "request_id": "req-1",
        "now": NOW,
        "profile": Profile(),
        "trigger": message(),
    }
    fields.update(overrides)
    return Context(**fields)


def story(id_: str = "s1") -> Citation:
    return Citation(id=id_, kind="story", title="How I got my first 100 orders",
                    url="https://example.org/story", author="A founder", retrieved_at=date(2026, 12, 1))


def official(id_: str = "o1") -> Citation:
    return Citation(id=id_, kind="official", title="Seller help", url="https://example.org/help",
                    retrieved_at=date(2026, 12, 1))


def markers(model: type[BaseModel], name: str) -> set[Marker]:
    return {m for m in model.model_fields[name].metadata if isinstance(m, Marker)}


# --- Version -----------------------------------------------------------------------

def test_contract_version_is_a_positive_integer():
    # ARCHITECTURE §7: features declare the version they target; core compares integers.
    assert isinstance(CONTRACT_VERSION, int) and CONTRACT_VERSION >= 1


# --- Profile -----------------------------------------------------------------------

def test_empty_profile_is_valid_because_profile_fills_in_gradually():
    profile = Profile()
    assert profile.business is None and profile.city is None and profile.location is None
    assert profile.home_based is None and profile.stage is None
    assert profile.goal is None and profile.main_problem is None
    assert profile.constraints == ()


def test_profile_language_defaults_to_english():
    assert Profile().language == "en"


def test_profile_has_exactly_the_draft_fields_from_the_docs():
    # Concept doc §4 draft fields, plus location, home-based and stage for matching (§6, §7).
    assert set(Profile.model_fields) == {
        "business", "city", "location", "home_based", "stage", "language",
        "goal", "main_problem", "constraints",
    }


def test_profile_fields_are_marked_as_draft():
    assert all(f.description.startswith("Draft.") for f in Profile.model_fields.values())


def test_profile_is_read_only_for_features():
    profile = Profile(constraints=["evenings only"])
    with pytest.raises(ValidationError):
        profile.city = "Mysuru"
    assert isinstance(profile.constraints, tuple)


def test_profile_accepts_a_plain_dict_inside_context():
    ctx = make_context(profile={"business": "home bakery", "constraints": ["evenings only"]})
    assert isinstance(ctx.profile, Profile)
    assert ctx.profile.constraints == ("evenings only",)


@pytest.mark.parametrize("field, value", [
    ("language", "ta"),          # not a supported language
    ("stage", "big"),            # not a stage
    ("business", "   "),         # blank text
    ("constraints", "works from home"),  # not a list
])
def test_profile_rejects_invalid_values(field, value):
    with pytest.raises(ValidationError):
        Profile(**{field: value})


def test_location_must_be_on_earth():
    with pytest.raises(ValidationError):
        GeoPoint(lat=91, lng=77.1, source="device", captured_at=NOW)
    with pytest.raises(ValidationError):
        GeoPoint(lat=13.3, lng=181, source="device", captured_at=NOW)


def test_location_needs_a_timezone_aware_time():
    with pytest.raises(ValidationError):
        GeoPoint(lat=13.3, lng=77.1, source="geocoded", captured_at=datetime(2026, 12, 9, 10, 0))


# --- Context and triggers ------------------------------------------------------------

def test_context_has_exactly_the_documented_fields():
    # ARCHITECTURE §6. Adding a field is a contract change.
    assert set(Context.model_fields) == {
        "user_id", "conversation_id", "turn_id", "request_id", "now", "profile", "trigger", "history",
    }


@pytest.mark.parametrize("trigger, expected", [
    (message(), Message),
    ({"kind": "action", "block_id": "more", "option_id": "stories"}, ActionTaken),
    ({"kind": "nudge", "nudge_id": "followup-7"}, NudgeOpened),
])
def test_context_parses_each_trigger_kind(trigger, expected):
    assert isinstance(make_context(trigger=trigger).trigger, expected)


def test_message_keeps_her_original_words_and_language():
    ctx = make_context(trigger=message(text="I want bulk buyers", original_text="ನನಗೆ ಬಲ್ಕ್ ಖರೀದಿದಾರರು ಬೇಕು",
                                       language="kn"))
    assert ctx.trigger.text == "I want bulk buyers"
    assert ctx.trigger.original_text == "ನನಗೆ ಬಲ್ಕ್ ಖರೀದಿದಾರರು ಬೇಕು"
    assert ctx.trigger.language == "kn"


def test_unknown_trigger_kind_is_rejected():
    with pytest.raises(ValidationError):
        make_context(trigger={"kind": "push", "id": "x"})


@pytest.mark.parametrize("missing", ["user_id", "conversation_id", "turn_id", "request_id",
                                     "now", "profile", "trigger"])
def test_context_requires_every_id_time_profile_and_trigger(missing):
    fields = {"user_id": "u", "conversation_id": "c", "turn_id": "t", "request_id": "r",
              "now": NOW, "profile": Profile(), "trigger": message()}
    del fields[missing]
    with pytest.raises(ValidationError):
        Context(**fields)


def test_context_time_must_be_timezone_aware():
    with pytest.raises(ValidationError):
        make_context(now=datetime(2026, 12, 9, 10, 0))


@pytest.mark.parametrize("bad_id", ["", "has space"])
def test_ids_must_be_non_empty_without_spaces(bad_id):
    with pytest.raises(ValidationError):
        make_context(conversation_id=bad_id)


def test_context_is_read_only_and_history_is_a_tuple():
    ctx = make_context(history=[{"role": "user", "text": "hi", "at": NOW}])
    assert isinstance(ctx.history, tuple) and isinstance(ctx.history[0], Turn)
    with pytest.raises(ValidationError):
        ctx.user_id = "someone-else"


def test_context_rejects_fields_that_are_not_in_the_contract():
    # Consent was removed (D-20261208-nt-1); an old caller passing it must fail loudly.
    with pytest.raises(ValidationError):
        make_context(consented=True)


# --- Reply status and tomorrow's step -----------------------------------------------

def test_a_question_reply_needs_only_status_and_text():
    reply = Reply(status="question", text="How many cakes can you make in a week?")
    assert reply.blocks == [] and reply.citations == [] and reply.events == []
    assert reply.tomorrow_step is None


@pytest.mark.parametrize("status", ["answer", "general"])
def test_final_answers_must_end_with_tomorrows_step(status):
    # Concept doc §8: every final answer ends with one concrete action.
    with pytest.raises(ValidationError):
        Reply(status=status, text="Here is what other bakers did.")
    assert Reply(status=status, text="x", tomorrow_step="Bake 10 samples.").tomorrow_step


@pytest.mark.parametrize("status", ["question", "not_found"])
def test_questions_and_not_found_replies_have_no_tomorrows_step(status):
    with pytest.raises(ValidationError):
        Reply(status=status, text="x", tomorrow_step="Bake 10 samples.")


def test_general_answer_must_not_cite_founder_stories():
    # Concept doc §6.2: a general answer is labelled as not grounded in founder stories.
    with pytest.raises(ValidationError):
        Reply(status="general", text="x", tomorrow_step="y", citations=[story()])
    assert Reply(status="general", text="x", tomorrow_step="y", citations=[official()])


def test_reply_rejects_unknown_status_and_blank_text():
    with pytest.raises(ValidationError):
        Reply(status="maybe", text="x")
    with pytest.raises(ValidationError):
        Reply(status="question", text="  ")


def test_reply_rejects_a_misspelt_field_instead_of_dropping_it():
    with pytest.raises(ValidationError):
        Reply(status="answer", text="x", tomorow_step="typo")


def test_reply_rejects_unknown_events():
    with pytest.raises(ValidationError):
        Reply(status="question", text="x", events=["message_sent"])


# --- Blocks --------------------------------------------------------------------------

def test_block_ids_must_be_unique():
    link = {"type": "link", "id": "b1", "label": "Open", "url": "https://example.org"}
    with pytest.raises(ValidationError):
        Reply(status="question", text="x", blocks=[link, dict(link)])


def test_citation_ids_must_be_unique():
    with pytest.raises(ValidationError):
        Reply(status="answer", text="x", tomorrow_step="y", citations=[story("c1"), official("c1")])


def test_every_step_must_point_to_a_citation():
    # Concept doc §7.1: every platform step shows its source.
    steps = Steps(id="b1", title="List on the marketplace", items=[Step(text="Open the seller page", source_id="o1")])
    with pytest.raises(ValidationError):
        Reply(status="answer", text="x", tomorrow_step="y", blocks=[steps])
    assert Reply(status="answer", text="x", tomorrow_step="y", blocks=[steps], citations=[official()])


def test_every_safety_tip_must_point_to_a_citation():
    tip = SafetyTip(id="b1", text="Never pay a registration fee to a buyer.", source_id="o1")
    with pytest.raises(ValidationError):
        Reply(status="answer", text="x", tomorrow_step="y", blocks=[tip])
    assert Reply(status="answer", text="x", tomorrow_step="y", blocks=[tip], citations=[official()])


def test_steps_and_checklists_need_at_least_one_item():
    with pytest.raises(ValidationError):
        Steps(id="b1", title="t", items=[])
    with pytest.raises(ValidationError):
        Checklist(id="b1", title="t", items=[])


def test_a_choice_needs_two_options_with_unique_ids():
    with pytest.raises(ValidationError):
        Choice(id="b1", prompt="More stories?", options=[Option(id="yes", label="Yes")])
    with pytest.raises(ValidationError):
        Choice(id="b1", prompt="More stories?",
               options=[Option(id="a", label="More stories"), Option(id="a", label="General answer")])


def test_unknown_block_type_is_rejected():
    with pytest.raises(ValidationError):
        Reply(status="question", text="x", blocks=[{"type": "banner", "id": "b1", "label": "x"}])


def test_contact_card_needs_a_phone_or_email_and_is_private_by_default():
    with pytest.raises(ValidationError):
        ContactCard(id="b1", first_name="Asha")
    card = ContactCard(id="b1", first_name="Asha", email="asha@example.org")
    assert card.private is True


@pytest.mark.parametrize("phone", ["98450 12345", "9845012345", "+0123456789"])
def test_contact_phone_must_be_in_international_format(phone):
    with pytest.raises(ValidationError):
        ContactCard(id="b1", first_name="Asha", phone=phone)


def test_mentor_card_cannot_carry_contact_details():
    # Concept doc §6.1: only first name, city and expertise until the mentor accepts.
    assert not {"phone", "email", "contact"} & set(MentorCard.model_fields)


def test_reply_with_every_block_type_round_trips_through_json():
    reply = Reply(
        status="answer",
        text="I found three cafés within 5 km that may want cakes.",
        keep=["Tumakuru"],
        blocks=[
            Choice(id="b1", prompt="More stories or a general answer?",
                   options=[Option(id="stories", label="More stories"), Option(id="general", label="General answer")]),
            CopyText(id="b2", label="Copy message for the gym", text="Hello, I bake protein cakes.",
                     audience_language="kn"),
            Link(id="b3", label="Open seller sign-up", url="https://example.org/signup"),
            Steps(id="b4", title="Sign up", items=[Step(text="Open the seller page", source_id="o1")]),
            Checklist(id="b5", title="What to agree on", items=[ChecklistItem(text="Price per cake")],
                      note="This is a checklist, not legal advice."),
            SafetyTip(id="b6", text="Take a 50% advance on first bulk orders.", source_id="o1"),
            PlaceCard(id="b7", place_id="ChIJabc123", name="A café", address="1 Main Road",
                      maps_url="https://maps.google.com/?cid=1", reason="Sells coffee but no cakes."),
            MentorCard(id="b8", mentor_id="m-1", first_name="Asha", city="Mysuru",
                       expertise="home food businesses", reason="Started from home like you."),
            ContactCard(id="b9", first_name="Asha", phone="+919845012345"),
        ],
        citations=[official()],
        tomorrow_step="Visit one café with a tasting box.",
        events=["contact_logged"],
    )
    again = Reply.model_validate_json(reply.model_dump_json())
    assert again == reply
    assert [type(b) for b in again.blocks] == BLOCK_MODELS


# --- Handling markers ----------------------------------------------------------------

def _is_text_field(model: type[BaseModel], name: str) -> bool:
    """True if the field holds free text or a URL shown to someone (not an id or a fixed value)."""
    if name in {"id", "keep"} or name.endswith("_id"):
        return False

    def holds_text(tp) -> bool:
        origin = typing.get_origin(tp)
        if origin is typing.Annotated:
            return holds_text(typing.get_args(tp)[0])
        if origin in (typing.Union, types.UnionType):
            return any(holds_text(a) for a in typing.get_args(tp))
        return tp in (str, HttpUrl)

    return holds_text(model.model_fields[name].annotation)


@pytest.mark.parametrize("model", REPLY_SIDE_MODELS, ids=lambda m: m.__name__)
def test_every_text_field_a_feature_returns_says_how_core_handles_it(model):
    # ARCHITECTURE §7: core handles any reply generically, so no text field is unclassified.
    unclassified = [n for n in model.model_fields
                    if _is_text_field(model, n) and not markers(model, n) & {TRANSLATE, KEEP}]
    assert unclassified == []


@pytest.mark.parametrize("model", REPLY_SIDE_MODELS, ids=lambda m: m.__name__)
def test_markers_are_combined_consistently(model):
    for name in model.model_fields:
        m = markers(model, name)
        assert not (SPEAK in m and TRANSLATE not in m), f"{model.__name__}.{name}: spoken but not translated"
        assert not (KEEP in m and m & {TRANSLATE, SPEAK}), f"{model.__name__}.{name}: kept but translated"
        assert not (EPHEMERAL in m and KEEP not in m), f"{model.__name__}.{name}: ephemeral but translated"


def test_only_the_reply_text_tomorrows_step_questions_tips_and_teasers_are_spoken():
    spoken = {(m.__name__, n) for m in REPLY_SIDE_MODELS for n in m.model_fields if SPEAK in markers(m, n)}
    assert spoken == {("Reply", "text"), ("Reply", "tomorrow_step"), ("Choice", "prompt"),
                      ("SafetyTip", "text"), ("Nudge", "teaser")}


def test_only_google_maps_content_is_ephemeral():
    # tech-notes: of a place, only its place_id may be stored.
    ephemeral = {(m.__name__, n) for m in REPLY_SIDE_MODELS for n in m.model_fields if EPHEMERAL in markers(m, n)}
    assert ephemeral == {("PlaceCard", "name"), ("PlaceCard", "address"), ("PlaceCard", "maps_url")}


def test_markers_appear_in_the_json_schema():
    schema = PlaceCard.model_json_schema()
    assert schema["properties"]["name"]["x-handling"] == ["keep", "ephemeral"]
    assert schema["properties"]["reason"]["x-handling"] == ["translate"]


# --- Nudge ---------------------------------------------------------------------------

def test_nudge_needs_an_aware_due_time_and_a_teaser():
    assert Nudge(id="n1", due_at=NOW, teaser="You have a follow-up. Shall I show it?")
    with pytest.raises(ValidationError):
        Nudge(id="n1", due_at=datetime(2026, 12, 9), teaser="x")
    with pytest.raises(ValidationError):
        Nudge(id="n1", due_at=NOW, teaser=" ")


# --- FeatureError --------------------------------------------------------------------

def test_feature_error_carries_code_message_and_retryable():
    err = FeatureError("places_unavailable", "Please try again in a minute.", retryable=True)
    assert isinstance(err, Exception)
    assert (err.code, err.user_message, err.retryable) == (
        "places_unavailable", "Please try again in a minute.", True)


@pytest.mark.parametrize("code, user_message", [("", "Try again."), ("timeout", "  ")])
def test_feature_error_needs_a_code_and_a_message_for_her(code, user_message):
    with pytest.raises(ValueError):
        FeatureError(code, user_message)


# --- Schema snapshot and documentation ----------------------------------------------

def test_contract_matches_the_reviewed_schema_snapshot():
    # A failure here means the contract changed. If both owners agreed, bump
    # CONTRACT_VERSION and run `python -m scripts.dump_contract_schema`.
    assert SNAPSHOT.read_text(encoding="utf-8") == render()


@pytest.mark.parametrize("model", ALL_MODELS, ids=lambda m: m.__name__)
def test_every_class_and_field_is_documented(model):
    assert model.__doc__ and model.__doc__.strip()
    undocumented = [n for n, f in model.model_fields.items() if not f.description]
    assert undocumented == []
