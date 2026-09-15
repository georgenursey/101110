import re

from config import CTO_KEYWORDS, ENGAGEMENT_KEYWORDS, REMOTE_KEYWORDS

COMP_PATTERN = re.compile(
    r"([£$€]\s?\d[\d,]*(?:\.\d+)?\s?(?:k|K)?(?:\s?[-–to]{1,3}\s?[£$€]?\s?\d[\d,]*(?:\.\d+)?\s?(?:k|K)?)?"
    r"(?:\s?/\s?(?:day|month|year|annum|hr|hour))?)"
)

LOCATION_HINT_RE = re.compile(r"^(location|based in|based)\s*[:\-]\s*(.+)$", re.IGNORECASE)


def _find_keyword_match(text: str, keyword_map: dict[str, list[str]], default: str) -> str:
    lowered = text.lower()
    for label, keywords in keyword_map.items():
        for kw in keywords:
            if kw in lowered:
                return label
    return default


def parse_job_text(raw_text: str) -> dict:
    lines = [l.strip() for l in raw_text.splitlines() if l.strip()]
    lowered = raw_text.lower()

    title = lines[0] if lines else ""
    company = ""
    location = ""

    at_match = re.search(r"\bat\s+([A-Z][\w&.,' -]{1,60})", lines[0]) if lines else None
    if at_match:
        company = at_match.group(1).strip()
        title = lines[0][: at_match.start()].strip(" -|")
    elif len(lines) > 1:
        company = lines[1]

    for line in lines:
        loc_match = LOCATION_HINT_RE.match(line)
        if loc_match:
            location = loc_match.group(2).strip()
            break

    comp_match = COMP_PATTERN.search(raw_text)
    day_rate = comp_match.group(1).strip() if comp_match else ""

    engagement_type = _find_keyword_match(lowered, ENGAGEMENT_KEYWORDS, "unknown")
    remote_type = _find_keyword_match(lowered, REMOTE_KEYWORDS, "unknown")
    is_cto_title = any(kw in title.lower() for kw in CTO_KEYWORDS)

    return {
        "title": title,
        "company": company,
        "location": location,
        "remote_type": remote_type,
        "engagement_type": engagement_type,
        "day_rate": day_rate,
        "is_cto_title": is_cto_title,
    }
