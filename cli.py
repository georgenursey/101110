import os
import sys
from datetime import datetime

import click
from dotenv import load_dotenv
from tabulate import tabulate

from db import add_post, init_db, list_posts, remove_post
from instagram_api import InstagramAPI, InstagramAPIError

load_dotenv()

TIME_FMT = "%Y-%m-%d %H:%M"


def _require_api() -> InstagramAPI:
    token = os.environ.get("INSTAGRAM_ACCESS_TOKEN", "")
    user_id = os.environ.get("INSTAGRAM_USER_ID", "")
    if not token or not user_id:
        click.echo(
            "Error: set INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_USER_ID in your .env file.",
            err=True,
        )
        sys.exit(1)
    return InstagramAPI(token, user_id)


@click.group()
def cli():
    """Instagram post scheduler — queue posts and publish them on a schedule."""
    init_db()


# ---------------------------------------------------------------------------
# schedule
# ---------------------------------------------------------------------------

@cli.command()
@click.option("--image", required=True, metavar="URL",
              help="Publicly accessible URL of the image.")
@click.option("--caption", required=True,
              help="Post caption (hashtags included).")
@click.option("--time", "scheduled_time", required=True, metavar="'YYYY-MM-DD HH:MM'",
              help="UTC time to publish, e.g. '2024-06-01 14:30'.")
def schedule(image, caption, scheduled_time):
    """Add a post to the schedule queue."""
    try:
        t = datetime.strptime(scheduled_time, TIME_FMT)
    except ValueError:
        click.echo(f"Error: --time must be in format '{TIME_FMT}'", err=True)
        sys.exit(1)

    if t < datetime.utcnow():
        click.echo("Warning: scheduled time is in the past — it will publish on the next scheduler tick.")

    post_id = add_post(image, caption, t)
    click.echo(f"Scheduled post #{post_id} for {t.strftime(TIME_FMT)} UTC.")


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------

@cli.command(name="list")
@click.option("--status", default=None,
              type=click.Choice(["pending", "published", "failed"]),
              help="Filter by status.")
def list_cmd(status):
    """Show all scheduled posts."""
    posts = list_posts()
    if status:
        posts = [p for p in posts if p["status"] == status]

    if not posts:
        click.echo("No posts found.")
        return

    rows = [
        [
            p["id"],
            p["status"],
            p["scheduled_time"],
            p["caption"][:45] + ("…" if len(p["caption"]) > 45 else ""),
            p["image_url"][:40] + ("…" if len(p["image_url"]) > 40 else ""),
        ]
        for p in posts
    ]
    click.echo(
        tabulate(rows, headers=["ID", "Status", "Scheduled (UTC)", "Caption", "Image URL"],
                 tablefmt="simple")
    )


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

@cli.command()
@click.argument("post_id", type=int)
def remove(post_id):
    """Remove a post from the queue by ID."""
    if remove_post(post_id):
        click.echo(f"Removed post #{post_id}.")
    else:
        click.echo(f"No post with ID {post_id}.", err=True)
        sys.exit(1)


# ---------------------------------------------------------------------------
# account
# ---------------------------------------------------------------------------

@cli.command()
def account():
    """Display Instagram account info."""
    api = _require_api()
    try:
        info = api.get_account_info()
    except InstagramAPIError as exc:
        click.echo(f"API error: {exc}", err=True)
        sys.exit(1)

    click.echo(f"Username:  @{info.get('username', 'N/A')}")
    click.echo(f"Followers: {info.get('followers_count', 'N/A')}")
    click.echo(f"Posts:     {info.get('media_count', 'N/A')}")
    bio = info.get("biography", "")
    if bio:
        click.echo(f"Bio:       {bio}")


# ---------------------------------------------------------------------------
# posts
# ---------------------------------------------------------------------------

@cli.command()
@click.option("--limit", default=10, show_default=True,
              help="Number of recent posts to fetch.")
def posts(limit):
    """List recent posts from your Instagram account."""
    api = _require_api()
    try:
        items = api.get_recent_posts(limit=limit)
    except InstagramAPIError as exc:
        click.echo(f"API error: {exc}", err=True)
        sys.exit(1)

    if not items:
        click.echo("No posts found.")
        return

    rows = [
        [
            p["id"],
            p.get("media_type", ""),
            p.get("timestamp", "")[:16],
            (p.get("caption") or "")[:50],
            p.get("permalink", ""),
        ]
        for p in items
    ]
    click.echo(
        tabulate(rows, headers=["ID", "Type", "Posted (UTC)", "Caption", "Link"],
                 tablefmt="simple")
    )


# ---------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------

@cli.command()
@click.option("--interval", default=60, show_default=True,
              help="Seconds between checks.")
def run(interval):
    """Start the scheduler daemon (runs until Ctrl-C)."""
    from scheduler import run as run_scheduler
    run_scheduler(interval=interval)


if __name__ == "__main__":
    cli()
