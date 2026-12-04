from fastapi import APIRouter, BackgroundTasks

router = APIRouter(prefix="/notify", tags=["notifications"])

def send_email(email: str, message: str):
    # Имитация отправки email (синхронная операция)
    import time
    time.sleep(2)  # Симуляция работы SMTP (сервер "зависнет" на 2 секунды, но только в фоне)
    print(f"Email sent to {email}: {message}")

@router.post("/email")
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    # Добавляем функцию в фон. Сервер не будет ждать её выполнения
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}