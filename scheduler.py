import logging
import os
import time
from datetime import datetime

from dotenv import load_dotenv

from db import get_due_posts, init_db, update_post
from instagram_api import InstagramAPI, InstagramAPIError

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)


def _build_api() -> InstagramAPI:
    token = os.environ["INSTAGRAM_ACCESS_TOKEN"]
    user_id = os.environ["INSTAGRAM_USER_ID"]
    return InstagramAPI(token, user_id)


def _publish(api: InstagramAPI, post: dict):
    pid = post["id"]
    preview = post["caption"][:50].replace("\n", " ")
    log.info(f"[post {pid}] Publishing: {preview!r}")
    try:
        creation_id = api.create_image_container(post["image_url"], post["caption"])
        api.wait_for_container(creation_id)
        media_id = api.publish_container(creation_id)
        update_post(pid, status="published", creation_id=creation_id, post_id=media_id)
        log.info(f"[post {pid}] Published — media_id={media_id}")
    except InstagramAPIError as exc:
        update_post(pid, status="failed", error_message=str(exc))
        log.error(f"[post {pid}] Failed: {exc}")


def run(interval: int = 60):
    """Check for due posts every `interval` seconds and publish them."""
    init_db()
    api = _build_api()
    log.info(f"Scheduler running — check interval: {interval}s  (Ctrl-C to stop)")
    while True:
        now = datetime.utcnow()
        due = get_due_posts(before=now)
        if due:
            log.info(f"Found {len(due)} due post(s)")
            for post in due:
                _publish(api, post)
        time.sleep(interval)


if __name__ == "__main__":
    run()
