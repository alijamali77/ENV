import os
import json
import time
import requests
from typing import List, Optional
CONFIG_PATH = "config.json"

if not os.path.exists(CONFIG_PATH):
    raise FileNotFoundError(f"[uploader] فایل {CONFIG_PATH} پیدا نشد.")

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

API_URL = config.get("API_URL")
if not API_URL:
    raise ValueError("[uploader] مقدار 'API_URL' در config.json تعریف نشده است.")

def _post_with_retry(payload: dict, max_retries: int = 3, timeout: int = 20) -> bool:
    for attempt in range(1, max_retries + 1):
        try:
            r = requests.post(API_URL, json=payload, timeout=timeout)
            if r.status_code == 200:
                return True
            else:
                print(f"[uploader] HTTP {r.status_code}: {r.text}")
        except Exception as e:
            print(f"[uploader] POST failed (attempt {attempt}): {e}")
        time.sleep(2 ** (attempt - 1))
    return False

def send_person(
    *,
    name: str,
    resource: str,
    photos: List[str],
    gender: Optional[str] = None,
    height: Optional[float] = None,  # می‌تواند float باشد
    hair: Optional[str] = None,
    eyes: Optional[str] = None,
    dress: Optional[str] = None,
    shoe: Optional[float] = None,  # می‌تواند float باشد
) -> bool:

    payload = {
        "name": name,
        "resource": resource,
        "photos": photos,
        "gender": gender,
        "height": str(height) if height is not None else None,  # تبدیل float به str
        "hair": hair,
        "eyes": eyes,
        "dress":str(dress) if dress is not None else None,
        "shoe": str(shoe) if shoe is not None else None,  # تبدیل float به str
    }
    return _post_with_retry(payload)
