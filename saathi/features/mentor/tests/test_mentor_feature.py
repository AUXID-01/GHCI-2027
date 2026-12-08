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
from pathlib import Path

import pytest
from fastapi import APIRouter

from core.contracts import Context, Profile, Reply

FEATURE_DIR = Path(__file__).resolve().parents[1]
FOLDER = FEATURE_DIR.name
feature = importlib.import_module(f"features.{FOLDER}.feature")

# docs/ARCHITECTURE.md §7 rule 2: features import only core.contracts and
# core.services (plus third-party libraries and the standard library).
ALLOWED_CORE = {"core.contracts", "core.services"}


def make_context(**overrides) -> Context:
    fields = {"user_id": "user-1", "consented": True, "profile": Profile(), "text": "Hello"}
    fields.update(overrides)
    return Context(**fields)


def test_name_matches_the_feature_folder():
    assert feature.NAME == FOLDER


def test_title_is_given_in_english_kannada_and_hindi():
    assert set(feature.TITLE) == {"en", "kn", "hi"}
    assert all(isinstance(t, str) and t.strip() for t in feature.TITLE.values())


def test_icon_is_a_non_empty_name():
    assert isinstance(feature.ICON, str) and feature.ICON.strip()


def test_handle_is_async():
    assert inspect.iscoroutinefunction(feature.handle)


def test_handle_returns_a_hello_reply_naming_the_feature():
    # Task spec for the stub: a simple Reply "Hello from <name>".
    reply = asyncio.run(feature.handle(make_context()))
    assert isinstance(reply, Reply)
    assert reply.text == f"Hello from {FOLDER}"
    assert reply.citations == [] and reply.actions == [] and reply.tomorrow_step is None


def test_handle_still_answers_when_consent_is_declined():
    # Concept doc §4: if she says no she can still use Saathi.
    reply = asyncio.run(feature.handle(make_context(consented=False)))
    assert isinstance(reply, Reply) and reply.text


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
