"""Entry point of the navigator feature: the only file core reads."""

from fastapi import APIRouter

from core.contracts import Context, Reply

NAME = "navigator"
TITLE = {"en": "Network Navigator", "kn": "ನೆಟ್‌ವರ್ಕ್ ನ್ಯಾವಿಗೇಟರ್", "hi": "नेटवर्क नेविगेटर"}
ICON = "compass"


async def handle(ctx: Context) -> Reply:
    """Answer one message. Stub for now: the real logic will live in graph.py."""
    return Reply(text=f"Hello from {NAME}")


# Optional extra endpoints, mounted by core at /features/<NAME>/. None yet.
router = APIRouter()
