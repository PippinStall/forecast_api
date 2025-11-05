from typing import Optional
from fastapi.responses import HTMLResponse
from fastapi import APIRouter, Request, Query
from app.services.weather_service import get_forecast
from fastapi.templating import Jinja2Templates
from app.utils.wind import degrees_to_direction
from app.services.geocode_service import get_coordinates_by_city
from app.core.config import settings


web_router = APIRouter(tags=['Web'])

templates = Jinja2Templates(directory="app/templates")
#  добавим фильтр для шаблона, чтобы возвращал буквенное отображение направления ветра
templates.env.filters["wind_dir"] = degrees_to_direction


@web_router.get('/', response_class=HTMLResponse)
async def index(
    request: Request,
    city: Optional[str] = Query(None, description='Название города'),
    lat: Optional[float] = Query(None, description='Широта'),
    lon: Optional[float] = Query(None, description='Долгота'),
    hour: Optional[int] = Query(None, ge=0, le=23, description='Час (0–23)'),
    minute: Optional[int] = Query(None, ge=0, le=59, description='Минута (0–59)'),
):
    """
        Веб-страница с формой и результатами прогноза.
    """
    forecasts = None
    resolved_lat, resolved_lon = lat, lon

    # если указан город — ищем координаты
    if city:
        try:
            resolved_lat, resolved_lon = await get_coordinates_by_city(city)
        except Exception:
            forecasts = []

    # только если пользователь нажал кнопку и передал параметры — запрашиваем прогноз
    if all((hour is not None, minute is not None, lat is not None, lon is not None)):
        forecasts = await get_forecast(hour, minute, resolved_lat, resolved_lon)

    return templates.TemplateResponse(
        "index.html",
        {
            'request': request,
            'forecasts': forecasts,
            'city': city or '',
            'lat': resolved_lat or settings.DEFAULT_LAT,
            'lon': resolved_lon or settings.DEFAULT_LON,
            'hour': hour or 14,
            'minute': minute or 0,
        },
    )
