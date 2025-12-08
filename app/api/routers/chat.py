from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends

from app.models.auth import Role, User
from app.services.auth import require_role

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/messages")
async def post_message(
    message: dict[str, Any],
    current_user: User = Depends(require_role(Role.buyer, Role.admin)),
) -> dict[str, Any]:
    return {
        "echo": message,
        "user": current_user.username,
        "role": current_user.role,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "accepted",
    }
