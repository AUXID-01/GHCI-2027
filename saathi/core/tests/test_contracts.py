"""Tests for core/contracts.py: the shapes agreed in docs/ARCHITECTURE.md §6.

Run from inside saathi/:  python -m pytest
"""

import pytest
from pydantic import ValidationError

from core.contracts import Action, Context, Profile, Reply


def make_context(**overrides) -> Context:
    fields = {
        "user_id": "user-1",
        "consented": True,
        "profile": Profile(),
        "text": "How do I find my first customers?",
    }
    fields.update(overrides)
    return Context(**fields)


# --- Profile -----------------------------------------------------------------

def test_empty_profile_is_valid_because_profile_fills_in_gradually():
    # Docs: profile is built from the onboarding conversation and stays empty
    # if consent is declined, so every field must be optional.
    profile = Profile()
    assert profile.business is None
    assert profile.city is None
    assert profile.stage is None
    assert profile.goal is None
    assert profile.main_problem is None
    assert profile.constraints == []


def test_profile_language_defaults_to_english():
    # Docs sketch: language: str = "en".
    assert Profile().language == "en"


def test_profile_has_exactly_the_draft_fields_from_the_docs():
    # Concept doc §4: business, city, stage, language, goal, main problem, constraints.
    assert set(Profile.model_fields) == {
        "business", "city", "stage", "language", "goal", "main_problem", "constraints",
    }


def test_profile_lists_are_not_shared_between_instances():
    a, b = Profile(), Profile()
    a.constraints.append("works from home")
    assert b.constraints == []


def test_profile_rejects_constraints_that_are_not_a_list():
    with pytest.raises(ValidationError):
        Profile(constraints="works from home")


# --- Context -----------------------------------------------------------------

def test_context_carries_consent_profile_and_english_text():
    ctx = make_context(consented=False, profile=Profile(city="Mysuru"))
    assert ctx.consented is False
    assert ctx.profile.city == "Mysuru"
    assert ctx.text == "How do I find my first customers?"
    assert ctx.history == []


def test_context_without_consent_flag_is_rejected_so_consent_is_never_assumed():
    with pytest.raises(ValidationError) as err:
        Context(user_id="user-1", profile=Profile(), text="hi")
    assert any(e["loc"] == ("consented",) for e in err.value.errors())


@pytest.mark.parametrize("missing", ["user_id", "profile", "text"])
def test_context_requires_user_profile_and_text(missing):
    fields = {"user_id": "u", "consented": True, "profile": Profile(), "text": "hi"}
    del fields[missing]
    with pytest.raises(ValidationError):
        Context(**fields)


def test_context_history_is_not_shared_between_instances():
    a, b = make_context(), make_context()
    a.history.append({"role": "user", "text": "hi"})
    assert b.history == []


def test_context_profile_accepts_a_plain_dict():
    ctx = make_context(profile={"business": "home bakery", "constraints": ["evenings only"]})
    assert isinstance(ctx.profile, Profile)
    assert ctx.profile.business == "home bakery"
    assert ctx.profile.constraints == ["evenings only"]


# --- Action ------------------------------------------------------------------

def test_action_payload_defaults_to_empty_dict():
    action = Action(type="link", label="Open source")
    assert action.payload == {}


@pytest.mark.parametrize("missing", ["type", "label"])
def test_action_requires_type_and_label(missing):
    fields = {"type": "copy_text", "label": "Copy message"}
    del fields[missing]
    with pytest.raises(ValidationError):
        Action(**fields)


# --- Reply -------------------------------------------------------------------

def test_reply_with_only_text_has_empty_extras():
    reply = Reply(text="Hello")
    assert reply.citations == []
    assert reply.actions == []
    assert reply.tomorrow_step is None


def test_reply_round_trips_through_json_with_actions():
    reply = Reply(
        text="Here is a draft message.",
        citations=[{"title": "Seller help", "url": "https://example.org/help"}],
        actions=[Action(type="copy_text", label="Copy", payload={"text": "Hi"})],
        tomorrow_step="Send the message to one café.",
    )
    again = Reply.model_validate_json(reply.model_dump_json())
    assert again == reply
    assert isinstance(again.actions[0], Action)


def test_reply_without_text_is_rejected():
    with pytest.raises(ValidationError):
        Reply()


def test_reply_rejects_an_action_without_a_label():
    with pytest.raises(ValidationError):
        Reply(text="x", actions=[{"type": "link"}])


# --- Documentation -------------------------------------------------------------

@pytest.mark.parametrize("model", [Profile, Context, Action, Reply])
def test_every_class_and_field_is_documented(model):
    assert model.__doc__ and model.__doc__.strip()
    undocumented = [n for n, f in model.model_fields.items() if not f.description]
    assert undocumented == []


def test_profile_fields_are_marked_as_draft():
    assert all(f.description.startswith("Draft.") for f in Profile.model_fields.values())
