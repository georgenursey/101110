import time
import requests

GRAPH_API_BASE = "https://graph.facebook.com/v19.0"


class InstagramAPIError(Exception):
    pass


class InstagramAPI:
    def __init__(self, access_token: str, user_id: str):
        self.access_token = access_token
        self.user_id = user_id

    def _get(self, endpoint: str, params: dict = None) -> dict:
        params = params or {}
        params["access_token"] = self.access_token
        r = requests.get(f"{GRAPH_API_BASE}/{endpoint}", params=params, timeout=30)
        self._raise_for_error(r)
        return r.json()

    def _post(self, endpoint: str, data: dict = None) -> dict:
        data = data or {}
        data["access_token"] = self.access_token
        r = requests.post(f"{GRAPH_API_BASE}/{endpoint}", data=data, timeout=30)
        self._raise_for_error(r)
        return r.json()

    @staticmethod
    def _raise_for_error(response: requests.Response):
        if not response.ok:
            try:
                msg = response.json().get("error", {}).get("message", response.text)
            except Exception:
                msg = response.text
            raise InstagramAPIError(f"HTTP {response.status_code}: {msg}")

    def get_account_info(self) -> dict:
        return self._get(
            self.user_id,
            {"fields": "id,username,followers_count,media_count,biography"},
        )

    def create_image_container(self, image_url: str, caption: str) -> str:
        """Step 1 of two-step publish: create a media container."""
        result = self._post(
            f"{self.user_id}/media",
            {"image_url": image_url, "caption": caption},
        )
        return result["id"]

    def wait_for_container(self, creation_id: str, max_wait: int = 30):
        """Poll until the container status is FINISHED."""
        deadline = time.time() + max_wait
        while time.time() < deadline:
            status = self._get(
                creation_id,
                {"fields": "status_code"},
            ).get("status_code", "")
            if status == "FINISHED":
                return
            if status == "ERROR":
                raise InstagramAPIError(f"Container {creation_id} errored during processing")
            time.sleep(3)
        raise InstagramAPIError(f"Container {creation_id} not ready after {max_wait}s")

    def publish_container(self, creation_id: str) -> str:
        """Step 2 of two-step publish: publish the container."""
        result = self._post(
            f"{self.user_id}/media_publish",
            {"creation_id": creation_id},
        )
        return result["id"]

    def get_recent_posts(self, limit: int = 10) -> list[dict]:
        result = self._get(
            f"{self.user_id}/media",
            {"fields": "id,caption,media_type,timestamp,permalink", "limit": limit},
        )
        return result.get("data", [])
