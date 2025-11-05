import pytest

from app.services import weather_service as ws


@pytest.mark.asyncio
async def test_make_cache_key_format():
    key = ws._make_cache_key(44.81778, 20.45694, 14, 0)
    assert key == "44.8178,20.4569,14:00"


@pytest.mark.asyncio
async def test_save_and_get_cache_roundtrip():
    ws._CACHE.clear()
    payload = {"temp": 12.3}
    ws._save_to_cache("k1", payload)
    got = ws._get_from_cache("k1")
    assert got == payload


@pytest.mark.asyncio
async def test_get_forecast_caches_result(monkeypatch):
    ws._CACHE.clear()
    calls = []

    async def fake_get_raw_weather_data(url: str, params: dict, headers: dict):
        # простая минимальная структура, чтобы get_forecast не падал
        calls.append((url, params))
        return {"properties": {"timeseries": []}}

    monkeypatch.setattr(ws, "get_raw_weather_data", fake_get_raw_weather_data)

    res1 = await ws.get_forecast(14, 0, 44.81778, 20.45694)
    res2 = await ws.get_forecast(14, 0, 44.81778, 20.45694)

    # внешний вызов должен быть выполнен только один раз, второй вызов — из кэша
    assert len(calls) == 1
    assert res1 == res2
    assert isinstance(res1, list)


@pytest.mark.asyncio
async def test_get_forecast_handles_minimal_timeseries(monkeypatch):
    ws._CACHE.clear()

    async def fake_get_raw_weather_data(url: str, params: dict, headers: dict):
        # один корректный таймстемп рядом с целевым временем
        return {
            "properties": {
                "timeseries": [
                    {
                        "time": "2025-10-26T14:00:00Z",
                        "data": {
                            "instant": {
                                "details": {
                                    "air_temperature": 11.5,
                                    "wind_speed": 3.2,
                                    "wind_from_direction": 180,
                                }
                            }
                        },
                    }
                ]
            }
        }

    monkeypatch.setattr(ws, "get_raw_weather_data", fake_get_raw_weather_data)

    result = await ws.get_forecast(14, 0, 44.81778, 20.45694)
    assert isinstance(result, list)
    # ожидаем хотя бы один результат и поля модели присутствуют
    assert len(result) >= 1
    item = result[0]
    assert hasattr(item, "temperature_celsius")
    assert hasattr(item, "requested_time_local")