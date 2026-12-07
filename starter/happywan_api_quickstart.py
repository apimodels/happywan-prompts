#!/usr/bin/env python3
"""
Minimal runnable quickstart for Alibaba HappyWan (Wan 4.0 / Black Falcon)
on the unified APIMODELS async video endpoint.

Docs:    https://apimodels.app/docs/happywan
Review:  https://apimodels.app/happywan-review
Compare: https://apimodels.app/happywan-vs-seedance-2-5
"""
import os
import sys
import time
import urllib.request
import json

API_BASE = "https://api.apimodels.app/v1"
API_KEY = os.environ.get("APIMODELS_API_KEY")

if not API_KEY:
    sys.exit("Set APIMODELS_API_KEY first (create one at https://apimodels.app/console/api-keys)")


def api_json(method: str, url: str, payload: dict | None = None) -> dict:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    create = api_json(
        "POST",
        f"{API_BASE}/video/generations",
        {
            "model": "happywan",
            "prompt": (
                "[0-5s] 21:9 anamorphic tracking shot down a rain-soaked neon alley in Tokyo at dusk, "
                "footsteps splashing puddles. [5-10s] Medium cut as a courier in a yellow raincoat turns "
                "toward camera and says: \"Right on schedule.\" Warm lantern reflections and distant train rumble."
            ),
            "resolution": "720P",
            "ratio": "21:9",
            "duration": 10,
            "audio": True,
            "return_last_frame": True,
        },
    )
    task_id = create["data"]["taskId"]
    print(f"Submitted HappyWan task: {task_id}")

    # Poll until completed (use >=900s when running reference_task_type='extend')
    deadline = time.time() + 600
    while time.time() < deadline:
        status = api_json("GET", f"{API_BASE}/video/generations?task_id={task_id}")
        data = status.get("data", {})
        state = data.get("state")
        if state == "completed":
            print("Completed MP4 (retained 30 days):", data.get("resultUrls", [None])[0])
            break
        if state == "failed":
            raise RuntimeError(f"Task failed ($0.00 charged): {data.get('failMsg')}")
        time.sleep(5)


if __name__ == "__main__":
    main()
