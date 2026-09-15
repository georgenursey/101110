import csv
import sys

import click
from tabulate import tabulate

import config
from db import add_job, delete_job, get_job, init_db, list_jobs, update_job
from parser import parse_job_text
from scoring import score_job


@click.group()
def cli():
    """Fractional CTO job search tracker — score and pipeline job leads."""
    init_db()


# ---------------------------------------------------------------------------
# add
# ---------------------------------------------------------------------------

@cli.command()
@click.option("--source", type=click.Choice(config.SOURCES), required=True,
              help="Where this lead came from.")
@click.option("--url", default="", help="Link to the posting (optional).")
@click.option("--file", "file_path", type=click.Path(exists=True), default=None,
              help="Read the pasted job text from a file instead of stdin.")
def add(source, url, file_path):
    """Paste a job posting's text and score it. Reads from stdin (Ctrl-D to end) unless --file is given."""
    if file_path:
        with open(file_path, encoding="utf-8") as f:
            raw_text = f.read()
    else:
        click.echo("Paste the job posting text, then press Ctrl-D (Ctrl-Z on Windows):")
        raw_text = sys.stdin.read()

    if not raw_text.strip():
        click.echo("Error: no text provided.", err=True)
        sys.exit(1)

    parsed = parse_job_text(raw_text)
    job = {
        "source": source,
        "url": url,
        "title": parsed["title"],
        "company": parsed["company"],
        "location": parsed["location"],
        "remote_type": parsed["remote_type"],
        "engagement_type": parsed["engagement_type"],
        "day_rate": parsed["day_rate"],
        "raw_text": raw_text,
    }
    score, reasons = score_job(job)
    job["score"] = score
    job["score_reasons"] = "; ".join(reasons)

    job_id = add_job(**job)
    click.echo(f"Added job #{job_id}: {job['title']} @ {job['company']} — score {score}/100")
    click.echo("Run 'python cli.py show {}' to review, or 'edit' to fix any misparsed fields.".format(job_id))


# ---------------------------------------------------------------------------
# list
# ---------------------------------------------------------------------------

@cli.command(name="list")
@click.option("--stage", type=click.Choice(config.STAGES), default=None)
@click.option("--source", type=click.Choice(config.SOURCES), default=None)
@click.option("--min-score", type=int, default=None)
def list_cmd(stage, source, min_score):
    """List tracked jobs, best score first."""
    jobs = list_jobs(stage=stage, source=source, min_score=min_score)
    if not jobs:
        click.echo("No jobs found.")
        return

    rows = [
        [
            j["id"],
            j["score"],
            j["stage"],
            j["source"],
            j["title"][:35],
            j["company"][:20],
            j["engagement_type"],
            j["remote_type"],
        ]
        for j in jobs
    ]
    click.echo(tabulate(
        rows,
        headers=["ID", "Score", "Stage", "Source", "Title", "Company", "Engagement", "Remote"],
        tablefmt="simple",
    ))


# ---------------------------------------------------------------------------
# show
# ---------------------------------------------------------------------------

@cli.command()
@click.argument("job_id", type=int)
def show(job_id):
    """Show full detail for one job."""
    job = get_job(job_id)
    if not job:
        click.echo(f"No job with ID {job_id}.", err=True)
        sys.exit(1)

    click.echo(f"#{job['id']} {job['title']} @ {job['company']}")
    click.echo(f"Source:     {job['source']}   URL: {job['url']}")
    click.echo(f"Location:   {job['location']}")
    click.echo(f"Engagement: {job['engagement_type']}   Remote: {job['remote_type']}   Rate: {job['day_rate']}")
    click.echo(f"Stage:      {job['stage']}")
    click.echo(f"Score:      {job['score']}/100")
    if job["score_reasons"]:
        click.echo("Reasons:")
        for r in job["score_reasons"].split("; "):
            click.echo(f"  - {r}")
    if job["notes"]:
        click.echo(f"Notes:      {job['notes']}")
    click.echo(f"Added:      {job['added_at']}   Updated: {job['updated_at']}")


# ---------------------------------------------------------------------------
# edit
# ---------------------------------------------------------------------------

@cli.command()
@click.argument("job_id", type=int)
@click.option("--title", default=None)
@click.option("--company", default=None)
@click.option("--location", default=None)
@click.option("--remote", "remote_type", type=click.Choice(config.REMOTE_TYPES), default=None)
@click.option("--engagement", "engagement_type", type=click.Choice(config.ENGAGEMENT_TYPES), default=None)
@click.option("--day-rate", default=None)
@click.option("--notes", default=None)
def edit(job_id, **fields):
    """Correct misparsed fields and rescore."""
    job = get_job(job_id)
    if not job:
        click.echo(f"No job with ID {job_id}.", err=True)
        sys.exit(1)

    updates = {k: v for k, v in fields.items() if v is not None}
    if not updates:
        click.echo("No fields given.", err=True)
        sys.exit(1)

    job.update(updates)
    score, reasons = score_job(job)
    updates["score"] = score
    updates["score_reasons"] = "; ".join(reasons)

    update_job(job_id, **updates)
    click.echo(f"Updated job #{job_id}. New score: {score}/100")


# ---------------------------------------------------------------------------
# stage
# ---------------------------------------------------------------------------

@cli.command()
@click.argument("job_id", type=int)
@click.argument("new_stage", type=click.Choice(config.STAGES))
def stage(job_id, new_stage):
    """Move a job to a new pipeline stage."""
    if update_job(job_id, stage=new_stage):
        click.echo(f"Job #{job_id} moved to '{new_stage}'.")
    else:
        click.echo(f"No job with ID {job_id}.", err=True)
        sys.exit(1)


# ---------------------------------------------------------------------------
# remove
# ---------------------------------------------------------------------------

@cli.command()
@click.argument("job_id", type=int)
def remove(job_id):
    """Delete a job from the tracker."""
    if delete_job(job_id):
        click.echo(f"Removed job #{job_id}.")
    else:
        click.echo(f"No job with ID {job_id}.", err=True)
        sys.exit(1)


# ---------------------------------------------------------------------------
# stats
# ---------------------------------------------------------------------------

@cli.command()
def stats():
    """Pipeline funnel and average score by source."""
    jobs = list_jobs()
    if not jobs:
        click.echo("No jobs found.")
        return

    stage_counts = {s: 0 for s in config.STAGES}
    for j in jobs:
        stage_counts[j["stage"]] = stage_counts.get(j["stage"], 0) + 1

    click.echo("Pipeline:")
    click.echo(tabulate(
        [[s, c] for s, c in stage_counts.items() if c],
        headers=["Stage", "Count"], tablefmt="simple",
    ))

    by_source: dict[str, list[int]] = {}
    for j in jobs:
        by_source.setdefault(j["source"], []).append(j["score"])

    click.echo("\nAverage score by source:")
    click.echo(tabulate(
        [[src, len(scores), round(sum(scores) / len(scores), 1)] for src, scores in by_source.items()],
        headers=["Source", "Count", "Avg score"], tablefmt="simple",
    ))


# ---------------------------------------------------------------------------
# export
# ---------------------------------------------------------------------------

@cli.command()
@click.option("--out", "out_path", type=click.Path(), required=True)
def export(out_path):
    """Export all tracked jobs to a CSV file."""
    jobs = list_jobs()
    if not jobs:
        click.echo("No jobs found.")
        return

    fieldnames = [k for k in jobs[0].keys() if k != "raw_text"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for j in jobs:
            writer.writerow({k: j[k] for k in fieldnames})
    click.echo(f"Exported {len(jobs)} jobs to {out_path}.")


if __name__ == "__main__":
    cli()
