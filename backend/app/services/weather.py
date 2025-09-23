import httpx
from app.core.config import get_settings


class WeatherService:
    def __init__(self):
        self.base = get_settings().open_meteo_base

    async def get_current(self, location: str):
        # If lat,lon provided
        lat, lon = None, None
        if "," in location:
            try:
                lat_str, lon_str = location.split(",", 1)
                lat, lon = float(lat_str.strip()), float(lon_str.strip())
            except Exception:
                pass
        # Simple fallback coordinates for Thiruvananthapuram if parsing fails
        if lat is None or lon is None:
            lat, lon = 8.5241, 76.9366
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": ["temperature_2m", "precipitation", "weather_code"],
        }
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(self.base, params=params)
            r.raise_for_status()
            data = r.json()
            cur = data.get("current", {})
            return {
                "temperature": cur.get("temperature_2m"),
                "rain": cur.get("precipitation"),
                "code": cur.get("weather_code"),
                "summary": f"code {cur.get('weather_code')}"
            }

