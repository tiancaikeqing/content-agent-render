import json
import os
from datetime import datetime

DATA_DIR = "data"
OUTPUT_FILE = os.path.join(DATA_DIR, "outputs.json")


def ensure_storage():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)


def get_all_results():
    ensure_storage()
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_result(result):
    ensure_storage()
    data = get_all_results()

    record = {
        "id": str(int(datetime.utcnow().timestamp() * 1000)),
        "created_at": datetime.utcnow().isoformat() + "Z",
        **result,
    }

    data.insert(0, record)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return record
