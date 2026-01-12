import aiofiles
import httpx
from app.worker_utils import md5_file
from pathlib import Path
from app.settings import HOME_SERVER_URL, WORKER_ID

async def download_task_file(task_id: str, file_name: str, dest_path: Path, expected_md5: str) -> bool:
    url = f"{HOME_SERVER_URL}/task"
    headers = {"X-Worker-Id": WORKER_ID}

    async with httpx.AsyncClient(timeout=None) as client:
        try:
            async with client.stream("GET", url, headers=headers) as response:
                if response.status_code != 200:
                    return False
                async with aiofiles.open(dest_path, "wb") as f:
                    async for chunk in response.aiter_bytes(1024*1024):
                        await f.write(chunk)
        except httpx.RequestError as e:
            print(f"[ERROR] Request failed: {e}")
            return False
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            return False

    # проверяем MD5
    if md5_file(dest_path) != expected_md5:
        print(f"[ERROR] MD5 mismatch for {file_name}")
        return False

    return True
