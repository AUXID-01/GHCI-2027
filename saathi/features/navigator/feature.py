"""Entry point of the navigator feature: the only file core reads."""

from fastapi import APIRouter

from core.contracts import Context, Reply

NAME = "navigator"
TITLE = {"en": "Network Navigator", "kn": "ನೆಟ್‌ವರ್ಕ್ ನ್ಯಾವಿಗೇಟರ್", "hi": "नेटवर्क नेविगेटर"}
ICON = "compass"
CONTRACT = 1  # the core.contracts.CONTRACT_VERSION this feature is written against


async def handle(ctx: Context) -> Reply:
    """Answer one trigger. Stub for now: the real logic will live in graph.py."""
    return Reply(status="question", text=f"Hello from {NAME}. What would you like help with?")


# Optional extra endpoints, mounted by core at /features/<NAME>/. None yet.
router = APIRouter()
