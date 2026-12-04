from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.routers import tasks, websocket
import asyncio
import logging

# Настройка логирования должна быть здесь, наверху!
logging.basicConfig(level=logging.INFO)

# Современный способ запуска фоновых процессов при старте
@asynccontextmanager
async def lifespan(app: FastAPI):
    asyncio.create_task(tasks.worker())
    yield

app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.include_router(tasks.router)
app.include_router(websocket.router)

@app.get("/")
async def root():
    return {"message": "Hello, Async FastAPI!"}