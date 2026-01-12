import aiofiles
import httpx
from pathlib import Path
from app.settings import WORKER_ID, HOME_SERVER_URL
from app.worker_utils import md5_file
import asyncio

async def upload_result(task_id: str, relative_path: str, local_file: Path, max_retries: int = 3) -> bool:
    md5_hash = md5_file(local_file)

    for attempt in range(1, max_retries + 1):
        try:
            async with httpx.AsyncClient(timeout=None) as client:
                async with aiofiles.open(local_file, "rb") as f:
                    async def file_iterator():
                        chunk = await f.read(1024 * 1024)
                        while chunk:
                            yield chunk
                            chunk = await f.read(1024 * 1024)

                    headers = {
                        "X-File-Id": task_id,
                        "X-Relative-Path": relative_path,
                        "X-Worker-Id": WORKER_ID,
                        "X-File-MD5": md5_hash
                    }

                    response = await client.post(f"{HOME_SERVER_URL}/result", headers=headers, content=file_iterator())

                    if response.status_code == 200:
                        return True
                    else:
                        print(f"[WARN] Attempt {attempt} failed for {local_file.name}, status {response.status_code}")

        except httpx.RequestError as e:
            print(f"[ERROR] Request failed: {e}")
            await asyncio.sleep(2)
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            await asyncio.sleep(2)

    return False
