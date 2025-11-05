import httpx
from fastapi import HTTPException, status
from app.core.config import settings


# кэш координат городов для защиты от перегрузки
_CITY_CACHE: dict = {}


async def get_coordinates_by_city(city: str) -> tuple[float, float]:
    """
        Получает координаты города по названию.
    
    Args:
        city: Название города.
    
    Returns:
        (lat, lon): координаты.

    Raises:
        httpx.HTTPError: Если не удалось получить ответ от API. 
    """
    city_key = city.strip().lower()
    # проверим кэш, в случае, если город уже запрашивали, вернём координаты
    if city_key in _CITY_CACHE:
        lat, lon = _CITY_CACHE[city_key]
    else:
        params: dict = {'q': city, 'format': 'json', 'limit': 1}
        headers: dict = {'User-Agent': settings.USER_AGENT}

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(settings.GEOCODE_API_URL, params=params, headers=headers)
                if response.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail='Геокодер отклонил запрос: превышен лимит обращений. Попробуйте позже.'
                    )
                response.raise_for_status()
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f'Ошибка соединения с геокодером: {e}'
            )
        
        data = response.json()
        if not data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'Город "{city}" не найден!')

        lat = float(data[0]['lat'])
        lon = float(data[0]['lon'])

        _CITY_CACHE[city_key] = (lat, lon)

    return lat, lon
