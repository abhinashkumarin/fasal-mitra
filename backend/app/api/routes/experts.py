from fastapi import APIRouter


router = APIRouter()


@router.get("")
async def list_experts():
    # Placeholder static list for dev
    return [
        {"id": 1, "name": "Dr. Nair", "specialties": ["Paddy", "Coconut"], "languages": ["ml", "en"]},
        {"id": 2, "name": "Ms. Sharma", "specialties": ["Horticulture"], "languages": ["hi", "en"]},
    ]

