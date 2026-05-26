import aiohttp
import time
from typing import Optional

class AIMeshGenerator:
    CREATE_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation"
    TASK_URL = "https://dashscope.aliyuncs.com/api/v1/tasks"

    def __init__(self):
        self.api_key: Optional[str] = None

    def set_api_key(self, key: str):
        self.api_key = key

    def is_configured(self) -> bool:
        return bool(self.api_key)

    async def create_task(self, prompt: str, model: str = "Tripo/Tripo-P1.0") -> dict:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "X-DashScope-Async": "enable"
        }
        payload = {
            "model": model,
            "input": {
                "prompt": prompt
            },
            "parameters": {
                "texture_quality": "detailed"
            }
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(self.CREATE_URL, headers=headers, json=payload) as resp:
                data = await resp.json()
                if resp.status not in (200, 201):
                    msg = data.get("message", "")
                    code = data.get("code", "")
                    return {"success": False, "error": f"API错误({resp.status}) {code}: {msg}"}
                output = data.get("output", {})
                task_id = output.get("task_id")
                if not task_id:
                    return {"success": False, "error": "未获取到任务ID"}
                return {"success": True, "task_id": task_id}

    async def get_progress(self, task_id: str) -> dict:
        url = f"{self.TASK_URL}/{task_id}"
        headers = {"Authorization": f"Bearer {self.api_key}"}

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as resp:
                data = await resp.json()
                if resp.status != 200:
                    msg = data.get("message", "")
                    return {"success": False, "error": f"API错误({resp.status}): {msg}"}
                output = data.get("output", {})
                status = output.get("task_status", "UNKNOWN")
                results = output.get("results", [])
                model_urls = {}
                thumbnail_url = ""
                if results:
                    first = results[0]
                    glb_url = first.get("pbr_model_url", "")
                    if glb_url:
                        model_urls["glb"] = glb_url
                    thumbnail_url = first.get("rendered_image_url", "")
                return {
                    "success": True,
                    "status": status,
                    "progress": self._estimate_progress(status),
                    "model_urls": model_urls,
                    "thumbnail_url": thumbnail_url
                }

    def _estimate_progress(self, status: str) -> int:
        return {
            "PENDING": 10,
            "RUNNING": 60,
            "SUCCEEDED": 100,
            "FAILED": 0,
            "CANCELED": 0
        }.get(status, 0)

    async def download_model(self, model_url: str) -> Optional[str]:
        async with aiohttp.ClientSession() as session:
            async with session.get(model_url) as resp:
                if resp.status != 200:
                    return None
                content = await resp.read()
                import tempfile, os
                suffix = ".glb"
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                tmp.write(content)
                tmp.close()
                return tmp.name

ai_generator = AIMeshGenerator()
