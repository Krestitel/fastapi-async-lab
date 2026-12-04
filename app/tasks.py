import asyncio
import time
import httpx
from app.storage import update_task


async def long_running_task(task_id: str, input_data: dict, callback_url: str = None):
    try:
        total_steps = 10
        for step in range(1, total_steps + 1):
            await asyncio.sleep(1)
            update_task(task_id, "running", {"progress": step, "total": total_steps})

        result = {"output": f"Processed {input_data.get('name', 'unknown')}"}
        update_task(task_id, "completed", result)

        if callback_url:
            async with httpx.AsyncClient() as client:
                try:
                    await client.post(callback_url, json=result)
                    print(f"Callback sent to {callback_url}")
                except Exception as e:
                    print(f"Callback failed: {e}")

    except Exception as e:
        update_task(task_id, "error", {"error": str(e)})


def sync_cpu_bound(data: dict) -> dict:
    time.sleep(3)
    return {"computed": data.get("value", 0) * 2}