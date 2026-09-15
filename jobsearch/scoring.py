import config


def score_job(job: dict) -> tuple[int, list[str]]:
    score = 0
    reasons = []

    engagement = job.get("engagement_type", "unknown")
    w = config.ENGAGEMENT_WEIGHTS.get(engagement, 0)
    if w:
        score += w
        reasons.append(f"+{w} engagement type '{engagement}'")

    remote = job.get("remote_type", "unknown")
    w = config.REMOTE_WEIGHTS.get(remote, 0)
    if w:
        score += w
        reasons.append(f"+{w} remote type '{remote}'")

    haystack = " ".join([
        job.get("location", ""),
        job.get("raw_text", ""),
    ]).lower()

    if any(kw in haystack for kw in config.BASE_LOCATION_KEYWORDS):
        score += config.TIMEZONE_OVERLAP_BONUS
        reasons.append(f"+{config.TIMEZONE_OVERLAP_BONUS} timezone overlap with Dublin/EU")

    title = job.get("title", "").lower()
    if any(kw in title for kw in config.CTO_KEYWORDS):
        score += config.CTO_TITLE_BONUS
        reasons.append(f"+{config.CTO_TITLE_BONUS} CTO-level title")

    if job.get("day_rate"):
        score += config.COMP_LISTED_BONUS
        reasons.append(f"+{config.COMP_LISTED_BONUS} compensation listed")

    full_text = (job.get("raw_text", "") + " " + job.get("location", "")).lower()
    if any(flag in full_text for flag in config.RED_FLAG_KEYWORDS):
        score -= config.RED_FLAG_PENALTY
        reasons.append(f"-{config.RED_FLAG_PENALTY} red flag keyword found")

    score = max(0, min(100, score))
    return score, reasons
