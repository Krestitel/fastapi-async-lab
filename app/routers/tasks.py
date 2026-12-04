import asyncio
import logging
from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from app.storage import create_task, get_task
from app.tasks import long_running_task, sync_cpu_bound

router = APIRouter(prefix="/notify", tags=["notifications"])
logger = logging.getLogger(__name__)

# --- Наша новая очередь и воркер ---
task_queue = asyncio.Queue()

async def worker():
    while True:
        task_id, input_data, callback_url = await task_queue.get()
        await long_running_task(task_id, input_data, callback_url)
        task_queue.task_done()

# --- Модель для приема данных с callback_url ---
class TaskInput(BaseModel):
    input_data: dict
    callback_url: str | None = None

# --- Существующие функции ---
def send_email(email: str, message: str):
    import time
    time.sleep(2)
    print(f"Email sent to {email}: {message}")

@router.post("/email")
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}

# --- Новая функция с очередью и логированием ---
@router.post("/process")
async def start_processing(payload: TaskInput):
    task_id = create_task()
    logger.info(f"Task {task_id} added to queue")
    # Кладем в очередь: ID, данные, ссылку для callback
    await task_queue.put((task_id, payload.input_data, payload.callback_url))
    return {"task_id": task_id, "status": "queued"}

@router.get("/{task_id}")
async def get_task_status(task_id: str):
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.post("/compute")
async def compute_sync(data: dict):
    result = await asyncio.to_thread(sync_cpu_bound, data)
    return result