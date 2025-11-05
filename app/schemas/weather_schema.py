from typing import Optional
from pydantic import BaseModel


class WeatherItemSch(BaseModel):
    """ 
        Модель данных прогноза температуры.

    Attributes:
        forecast_date (str): Дата прогноза в формате ISO.
        requested_time_local (str): Локальное время, для которого выбирается прогноз (например, 14:00).
        temperature_celsius (float): Температура воздуха в градусах Цельсия.
        wind_speed_mps (Optional[float]): Скорость ветра в метрах в секунду.
        wind_direction_deg (Optional[float]): Направление ветра в градусах.
        wind_direction_compass (Optional[str]): Направление ветра в компасном формате.
    """
    forecast_date: str
    requested_time_local: str
    temperature_celsius: float
    wind_speed_mps: Optional[float] = None
    wind_direction_deg: Optional[float] = None
    wind_direction_compass: Optional[str] = None
