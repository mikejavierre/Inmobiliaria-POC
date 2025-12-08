from datetime import datetime, timezone
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, Query

from app.models.auth import Role, User
from app.services.auth import require_role

router = APIRouter(prefix="/properties", tags=["properties"])


@router.get("/search")
async def search_properties(
    q: str | None = Query(None, description="texto libre para búsqueda"),
    location: str | None = Query(None),
    current_user: User = Depends(require_role(Role.buyer, Role.admin)),
) -> dict[str, Any]:
    return {
        "query": {"q": q, "location": location},
        "results": [],
        "note": "Placeholder de búsqueda RAG/SQL",
    }


@router.post("/ingest")
async def ingest_property(
    payload: dict[str, Any],
    current_user: User = Depends(require_role(Role.admin)),
) -> dict[str, Any]:
    return {
        "ingested": payload,
        "by": current_user.username,
        "role": current_user.role,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
    }
