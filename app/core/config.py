from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
        Настройки конфигурации приложения.
    """
    DEFAULT_LAT: float = 44.81778
    DEFAULT_LON: float = 20.45694
    WEATHER_API_URL: str = 'https://api.met.no/weatherapi/locationforecast/2.0/compact'
    GEOCODE_API_URL: str = 'https://nominatim.openstreetmap.org/search'
    USER_AGENT: str = 'forecast_api/0.1 (contact@example.com)'
    LOCAL_TZ: str = 'Europe/Belgrade'
    CACHE_TTL_MINUTES: int = 10
    

    class Config:
        env_file = ".env"
    

settings = Settings()
