from app.services.weather_service import get_forecast
from app.schemas.weather_schema import WeatherItemSch
from fastapi import APIRouter, HTTPException, Query
from app.core.config import settings


weather_router = APIRouter(
    prefix='/weather', tags=['Weather']
)


@weather_router.get('/', response_model=list[WeatherItemSch])
async def temperatures(
    hour: int = Query(14, ge=0, le=23, description='Час местного времени (0–23)'),
    minute: int = Query(0, ge=0, le=59, description='Минута местного времени (0–59)'),
    lat: float = Query(settings.DEFAULT_LAT, description="Широта (по умолчанию Белград)"),
    lon: float = Query(settings.DEFAULT_LON, description="Долгота (по умолчанию Белград)"),
):
    """
        Возвращает прогноз температуры в Белграде на ближайшие дни по указанному времени.

    Returns:
        list[WeatherItemSch]: Список объектов с датой, временем и температурой.
    """
    try:
        return await get_forecast(hour, minute, lat, lon)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
