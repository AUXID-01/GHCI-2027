"""Tests for this feature's feature.py against the contract (docs/ARCHITECTURE.md §6-7).

Written so the file works unchanged after copying the template: it reads the
feature's name from the folder it lives in. Rename the file to
test_<name>_feature.py when copying (pytest needs unique test file names).

Run from inside saathi/:  python -m pytest
"""

import ast
import asyncio
import importlib
import inspect
import typing
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi import APIRouter

from core.contracts import CONTRACT_VERSION, Context, Language, Nudge, Profile, Reply

FEATURE_DIR = Path(__file__).resolve().parents[1]
FOLDER = FEATURE_DIR.name
feature = importlib.import_module(f"features.{FOLDER}.feature")

NOW = datetime(2026, 12, 9, 10, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))

# docs/ARCHITECTURE.md §7 rule 2: features import only core.contracts and
# core.services (plus third-party libraries and the standard library).
ALLOWED_CORE = {"core.contracts", "core.services"}


def make_context(**overrides) -> Context:
    fields = {
        "user_id": "user-1",
        "conversation_id": "conv-1",
        "turn_id": "turn-1",
        "request_id": "req-1",
        "now": NOW,
        "profile": Profile(),
        "trigger": {"kind": "message", "text": "Hello", "original_text": "Hello", "language": "en"},
    }
    fields.update(overrides)
    return Context(**fields)


def test_name_matches_the_feature_folder():
    assert feature.NAME == FOLDER


def test_title_is_given_in_every_supported_language():
    assert set(feature.TITLE) == set(typing.get_args(Language))
    assert all(isinstance(t, str) and t.strip() for t in feature.TITLE.values())


def test_icon_is_a_non_empty_name():
    assert isinstance(feature.ICON, str) and feature.ICON.strip()


def test_feature_targets_the_current_contract_version():
    # Core refuses to load a feature whose CONTRACT differs (core/contracts.py).
    assert feature.CONTRACT == CONTRACT_VERSION


def test_handle_is_async():
    assert inspect.iscoroutinefunction(feature.handle)


def test_handle_returns_a_hello_question_naming_the_feature():
    # Stub behaviour (ARCHITECTURE §9 step 10): the tab says hello and asks what she needs.
    reply = asyncio.run(feature.handle(make_context()))
    assert isinstance(reply, Reply)
    assert reply.status == "question"
    assert reply.text.startswith(f"Hello from {FOLDER}")
    assert reply.blocks == [] and reply.citations == [] and reply.tomorrow_step is None


def test_pending_is_either_absent_or_an_async_function_returning_nudges():
    # pending() is optional (core/contracts.py); when present it must follow the contract.
    pending = getattr(feature, "pending", None)
    assert pending is None or inspect.iscoroutinefunction(pending)
    if pending is not None:
        nudges = asyncio.run(pending("user-1", NOW))
        assert isinstance(nudges, list) and all(isinstance(n, Nudge) for n in nudges)


def test_router_is_an_empty_optional_router():
    assert isinstance(feature.router, APIRouter)
    assert feature.router.routes == []


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
    return found


@pytest.mark.parametrize("path", sorted(FEATURE_DIR.rglob("*.py")), ids=lambda p: p.name)
def test_feature_code_imports_only_allowed_core_modules_and_no_other_feature(path):
    for module in _imported_modules(path):
        if module.startswith("features."):
            assert module.startswith(f"features.{FOLDER}."), f"{path.name} imports {module}"
        if module == "core" or module.startswith("core."):
            assert any(module == a or module.startswith(a + ".") for a in ALLOWED_CORE), (
                f"{path.name} imports {module}"
            )
