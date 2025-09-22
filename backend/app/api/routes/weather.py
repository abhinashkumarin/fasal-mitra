from fastapi import APIRouter, HTTPException, Query as Q
from app.services.weather import WeatherService


router = APIRouter()
service = WeatherService()


@router.get("")
async def current(location: str = Q(..., description="Location name or lat,lon")):
    data = await service.get_current(location)
    if not data:
        raise HTTPException(status_code=404, detail="Weather not found")
    return data

