from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends

from app.models.auth import Role, User
from app.services.auth import require_role

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("")
async def list_leads(current_user: User = Depends(require_role(Role.admin))) -> dict[str, Any]:
    return {"items": [], "requested_by": current_user.username}


@router.post("")
async def create_lead(
    lead: dict[str, Any],
    current_user: User = Depends(require_role(Role.admin)),
) -> dict[str, Any]:
    return {
        "lead": lead,
        "created_by": current_user.username,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
