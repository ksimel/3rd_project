import json
import os
from copy import deepcopy
from datetime import datetime
from uuid import uuid4

from core.constants import DATA_DIR, DATA_FILE, DEFAULT_STATE, UPLOAD_DIR


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(UPLOAD_DIR, exist_ok=True)


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load_state() -> dict:
    ensure_dirs()

    if not os.path.exists(DATA_FILE):
        data = deepcopy(DEFAULT_STATE)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return data

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except Exception:
        data = deepcopy(DEFAULT_STATE)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return data


def save_state(state: dict) -> None:
    ensure_dirs()
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def save_uploaded_file(uploaded_file) -> dict:
    ensure_dirs()

    file_id = str(uuid4())
    ext = os.path.splitext(uploaded_file.name)[1]
    stored_name = f"{file_id}{ext}"
    path = os.path.join(UPLOAD_DIR, stored_name)

    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return {
        "id": file_id,
        "name": uploaded_file.name,
        "stored_name": stored_name,
        "path": path,
        "size": int(uploaded_file.size),
        "uploaded_at": now_str(),
    }


def delete_file(path: str) -> None:
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


