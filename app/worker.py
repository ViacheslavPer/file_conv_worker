#!/usr/bin/env python3
import asyncio
from pathlib import Path
import tempfile
import aiofiles
from app.settings import WORKER_ID, OUT_DIR, MODEL_SIZE, DEVICE, COMPUTE_TYPE
from app.download import download_task_file
from app.upload import upload_result
from app.transcribe import transcribe_file
from app.worker_utils import report_failed_file
from faster_whisper import WhisperModel

async def worker_loop():
    model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)

    while True:
        try:
            # 1️⃣ Запрос задачи
            import httpx
            url = f"http://home-server:8000/task"
            headers = {"X-Worker-Id": WORKER_ID}
            async with httpx.AsyncClient(timeout=None) as client:
                response = await client.get(url, headers=headers)
                if response.status_code == 204:
                    print("No tasks. Sleeping...")
                    await asyncio.sleep(10)
                    continue

                task_id = response.headers["X-File-Id"]
                relative_path = response.headers["X-Relative-Path"]
                file_name = response.headers["X-Original-Name"]
                md5_hash = response.headers.get("X-File-MD5")
                if not md5_hash:
                    await report_failed_file(task_id)
                    print(f"[ERROR] File {file_name} failed MD5 get")
                    continue

            print(f"Got task: {task_id}, file: {file_name}")

            # 2️⃣ Скачиваем файл
            tmp_file = Path(tempfile.gettempdir()) / file_name
            success = await download_task_file(task_id, file_name, tmp_file, md5_hash)
            if not success:
                await report_failed_file(task_id)
                print(f"[ERROR] File {file_name} failed MD5 check, will retry")
                continue

            # 3️⃣ Транскрибируем
            text = transcribe_file(model, tmp_file)

            # 4️⃣ Сохраняем результат во временный файл
            result_file = tmp_file.with_suffix(".txt")
            async with aiofiles.open(result_file, "w", encoding="utf-8") as f:
                await f.write(text)

            # 5️⃣ Загружаем результат на домашний сервер
            success = await upload_result(result_file, task_id, relative_path)
            if success:
                print(f"Task {task_id} completed and uploaded")
            else:
                print(f"Failed to upload task {task_id}")

            # 6️⃣ Чистим временные файлы
            tmp_file.unlink(missing_ok=True)
            result_file.unlink(missing_ok=True)

        except Exception as e:
            print(f"[ERROR] Worker loop failed: {e}")
            await asyncio.sleep(5)

        await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(worker_loop())
