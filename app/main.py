from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.routers.web_router import web_router
from app.api.routers.weather_router import weather_router

app = FastAPI(
    title='forecast_api', 
    summary='Сервис парсинга прогноза температуры в Белграде на ближайшие дни по указанному времени.',
)

# статика (CSS, картинки и т.д.)
app.mount('/static', StaticFiles(directory='app/static'), name='static')

# коллекция роутеров, которые будут задействованы в проекте
INCLUDED_ROUTERS = (
    weather_router,
    web_router,
)

# регистрируем все роутеры из коллекции
for _router in INCLUDED_ROUTERS:
    app.include_router(_router)
