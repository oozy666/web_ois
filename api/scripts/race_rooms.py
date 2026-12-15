"""Проверка гонки за аудиторию (BR-1): три одновременных POST /api/events."""
import json
import os
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API_URL = os.environ.get("API_URL", "http://localhost:8000")
WORKERS = 3
barrier = threading.Barrier(WORKERS)


def create_same_room_event(worker_id: int) -> tuple[int, int, str]:
    payload = json.dumps({
        "title": f"Гонка за аудиторию #{worker_id}",
        "description": "Тест одновременного бронирования аудитории",
        "club_id": 1,
        "room_id": 3,
        "starts_at": "2026-12-10T18:00:00+07:00",
        "ends_at": "2026-12-10T20:00:00+07:00",
        "capacity": 15,
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{API_URL}/api/events",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    barrier.wait()
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return worker_id, resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return worker_id, exc.code, exc.read().decode("utf-8")


def main() -> None:
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(create_same_room_event, range(1, WORKERS + 1)))

    for worker_id, status_code, body in results:
        print(f"Поток {worker_id}: HTTP {status_code} -> {body}")


if __name__ == "__main__":
    main()
