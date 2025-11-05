import pytest
from app.services import geocode_service


@pytest.mark.asyncio
async def test_geocode_uses_cache(monkeypatch):
    call_counter = {"count": 0}

    class FakeResponse:
        status_code = 200
        def raise_for_status(self): pass
        def json(self): return [{"lat": "44.8", "lon": "20.4"}]

    async def fake_get(self, *args, **kwargs):
        call_counter["count"] += 1
        return FakeResponse()

    # Патчим метод get экземпляра AsyncClient
    monkeypatch.setattr("httpx.AsyncClient.get", fake_get)

    lat1, lon1 = await geocode_service.get_coordinates_by_city("Belgrade")
    lat2, lon2 = await geocode_service.get_coordinates_by_city("Belgrade")

    assert (lat1, lon1) == (44.8, 20.4)
    assert call_counter["count"] == 1  # второй раз использован кэш
