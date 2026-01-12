from pathlib import Path
import socket
import uuid

HOME_SERVER_URL = "http://home-server:8000"
WORKER_ID = f"{socket.gethostname()}_{uuid.uuid4().hex[:6]}"
OUT_DIR = Path("/home/worker/processed")
MODEL_SIZE = "large"
DEVICE = "cpu"
COMPUTE_TYPE = "float32"
SEGMENT_SECONDS = 1800 # 30 минут

OUT_DIR.mkdir(parents=True, exist_ok=True)
