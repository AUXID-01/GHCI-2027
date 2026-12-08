"""Entry point of the mentor feature: the only file core reads."""

from fastapi import APIRouter

from core.contracts import Context, Reply

NAME = "mentor"
TITLE = {"en": "Mentor", "kn": "ಮಾರ್ಗದರ್ಶಕ", "hi": "मार्गदर्शक"}
ICON = "users"
CONTRACT = 1  # the core.contracts.CONTRACT_VERSION this feature is written against


async def handle(ctx: Context) -> Reply:
    """Answer one trigger. Stub for now: the real logic will live in graph.py."""
    return Reply(status="question", text=f"Hello from {NAME}. What would you like help with?")


# Optional extra endpoints, mounted by core at /features/<NAME>/. None yet.
router = APIRouter()
