import pytest
from app.services import weather_service


@pytest.mark.asyncio
async def test_forecast_cache(monkeypatch):
    """
        Проверяет, что прогноз кэшируется и повторно не запрашивается с MET API.
    """

# сбросим кэш перед началом теста
    weather_service._CACHE.clear()

    call_count = {"n": 0}

    async def fake_get_raw_weather_data(*args, **kwargs):
        call_count["n"] += 1
        return {
            "properties": {
                "timeseries": [
                    {
                        "time": "2025-10-26T12:00:00Z",
                        "data": {
                            "instant": {
                                "details": {
                                    "air_temperature": 18.0,
                                    "wind_speed": 2.0,
                                    "wind_from_direction": 90
                                }
                            }
                        }
                    }
                ]
            }
        }

    # Подменяем функцию, которая реально ходит к MET API
    monkeypatch.setattr(weather_service, "get_raw_weather_data", fake_get_raw_weather_data)

    # Первый вызов — должен обратиться к API
    _ = await weather_service.get_forecast(14, 0, 44.8, 20.4)
    # Второй вызов — должен взять из кэша (не обращаться к API)
    _ = await weather_service.get_forecast(14, 0, 44.8, 20.4)

    # Проверяем, что запрос к API был сделан только один раз
    assert call_count["n"] == 1, f"Ожидалось 1 обращение к API, но было {call_count['n']}"
