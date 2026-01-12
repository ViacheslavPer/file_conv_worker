import hashlib
from pathlib import Path
import httpx
from app.settings import HOME_SERVER_URL

#хэш md5
def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

async def report_failed_file(task_id: str):
    """Сообщаем серверу, что файл пришёл повреждённым"""
    url = f"{HOME_SERVER_URL}/fail"
    headers = {"X-File-Id": task_id}
    async with httpx.AsyncClient() as client:
        await client.post(url, headers=headers)