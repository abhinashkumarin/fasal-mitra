from fastapi import APIRouter, Depends
from app.services.gov import GovService
from app.core.security import require_roles
from app.models.user import UserRole


router = APIRouter()
gov = GovService()


@router.post("/sync")
async def sync(_: None = Depends(require_roles(UserRole.admin))):
    result = await gov.sync_all()
    return {"ok": True, "result": result}

