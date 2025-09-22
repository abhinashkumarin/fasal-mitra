from fastapi import APIRouter
from . import api_router as _api


router = APIRouter()
router.include_router(_api)

