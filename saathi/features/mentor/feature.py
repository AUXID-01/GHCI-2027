"""Entry point of the mentor feature: the only file core reads."""

from fastapi import APIRouter

from core.contracts import Context, Reply

NAME = "mentor"
TITLE = {"en": "Mentor", "kn": "ಮಾರ್ಗದರ್ಶಕ", "hi": "मार्गदर्शक"}
ICON = "users"


async def handle(ctx: Context) -> Reply:
    """Answer one message. Stub for now: the real logic will live in graph.py."""
    return Reply(text=f"Hello from {NAME}")


# Optional extra endpoints, mounted by core at /features/<NAME>/. None yet.
router = APIRouter()
