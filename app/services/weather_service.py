import httpx
from zoneinfo import ZoneInfo
from app.schemas.weather_schema import WeatherItemSch
from datetime import date, datetime, time, timedelta
from app.core.config import settings
from app.utils.wind import degrees_to_direction


# кэш для защиты от перегрузки
_CACHE: dict = dict()
# временной интервал, через который можно делать новый запрос к api
_CACHE_TTL = timedelta(minutes=settings.CACHE_TTL_MINUTES)



async def get_raw_weather_data(url: str, params: dict, headers: dict) -> list[dict]:
    """ 
        Возвращает json с данными погоды.
        
    Raises:
        httpx.HTTPError: Если не удалось получить ответ от API. 
    """
    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
    
    return data

def _make_cache_key(lat: float, lon: float, hour: int, minute: int) -> str:
    """
        Создаёт уникальный ключ кэша на основе координат и времени.
    """
    return f'{lat:.4f},{lon:.4f},{hour:02d}:{minute:02d}'

def _get_from_cache(key: str):
    """
        Возвращает данные из кэша, если они ещё актуальны.
    """
    record = _CACHE.get(key)
    # если нет по ключу, то возвращать нечего
    if not record:
        result = None
     # проверим срок действия кэша, если истёк — удаляем
    elif datetime.now() - record['timestamp'] > _CACHE_TTL:
        del _CACHE[key]
        result = None
    else:
        # иначе значение есть и вернём его
        result = record['data']

    return result

def _save_to_cache(key: str, data):
    """
        Сохраняет данные в кэш с текущим временем.
    """
    _CACHE[key] = {'data': data, 'timestamp': datetime.now()}
        

async def get_forecast(target_hour: int, target_minute: int, lat: float, lon: float) -> list[WeatherItemSch]:
    """ 
        Возвращает прогноз температуры по местному времени.
    Отправляет запрос к API met.no и выбирает по одному ближайшему значению времени на каждый день.

    Returns:
        list[WeatherItemSch]: Отсортированный список прогнозов по датам.
    """
    # собираем ключ для получения данных из кэша
    cache_key = _make_cache_key(lat, lon, target_hour, target_minute)

    # Проверяем кэш
    cached = _get_from_cache(cache_key)
    if cached is not None:
        return cached
    
    # таймзона
    timezone = ZoneInfo(settings.LOCAL_TZ)
    # сформируем заголовок и параметры
    headers: dict = {'User-Agent': settings.USER_AGENT}
    params: dict = {'lat': f'{lat:.4f}', 'lon': f'{lon:.4f}'}
    # получим основные данные
    data: dict = await get_raw_weather_data(url=settings.WEATHER_API_URL, params=params, headers=headers)

    timeseries: list[dict] = data.get('properties', {}).get('timeseries', [])
    found : dict[date, dict] = dict()

    for entry in timeseries:
        # получим секцию времени, если нет, то пропускаем
        time_iso = entry.get('time')
        if not time_iso:
            continue
        
        # получим время utc
        time_utc = datetime.fromisoformat(time_iso.replace('Z', '+00:00'))
        # преобразуем время в локальную зону
        time_local = time_utc.astimezone(timezone)
        # получим дату локальной зоны
        date_local = time_local.date()
        target_dt = datetime.combine(date_local, time(target_hour, target_minute), tzinfo=timezone)
        diff = abs((time_local - target_dt).total_seconds()) / 60.0
        # получим истанс с данными прогноза
        forecast_inst = entry.get('data', {}).get('instant', {}).get('details', {})
        # получим температуру
        temp = forecast_inst.get('air_temperature')
        # получим скорость ветра
        wind_speed = forecast_inst.get('wind_speed')
        # получим направление ветра
        wind_dir = forecast_inst.get('wind_from_direction')
        # получим температуру из блока данных
        if temp is not None and ((date_local not in found) or (diff < found[date_local]['diff_minutes'])):
            found[date_local] = {
                'diff_minutes': diff,
                'time_local': time_local.isoformat(),
                'temp': float(temp),
                'wind_speed_mps': float(wind_speed) if wind_speed is not None else None,
                'wind_direction_deg': float(wind_dir) if wind_dir is not None else None,
                'wind_direction_compass': degrees_to_direction(wind_dir) if wind_dir is not None else None,
            }

    # преобразуем словарь в список моделей WeatherItemSch
    weather_items = [ 
        WeatherItemSch(
            forecast_date=forecast_date.isoformat(),
            requested_time_local=f'{target_hour:02d}:{target_minute:02d}',
            temperature_celsius=info.get('temp'),
            wind_speed_mps=info.get('wind_speed_mps'),
            wind_direction_deg=info.get('wind_direction_deg'),
            wind_direction_compass=info.get('wind_direction_compass'),
        )
        for forecast_date, info in sorted(found.items())
    ]

    # Сохраняем в кэш
    _save_to_cache(cache_key, weather_items)

    return weather_items
