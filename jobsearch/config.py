STAGES = ["sourced", "applied", "networking", "interviewing", "offer", "rejected", "withdrawn"]
SOURCES = ["linkedin", "ctox", "chief", "other"]
ENGAGEMENT_TYPES = ["fractional", "advisory", "contract", "full_time", "unknown"]
REMOTE_TYPES = ["remote", "hybrid", "onsite", "unknown"]

# Base location — used for timezone-overlap scoring.
BASE_LOCATION_KEYWORDS = ["dublin", "ireland", "gmt", "utc", "uk", "britain", "cet", "cest", "europe", "eu ", "emea"]

ENGAGEMENT_WEIGHTS = {
    "fractional": 40,
    "advisory": 25,
    "contract": 15,
    "full_time": 5,
    "unknown": 0,
}

REMOTE_WEIGHTS = {
    "remote": 25,
    "hybrid": 10,
    "onsite": 0,
    "unknown": 5,
}

TIMEZONE_OVERLAP_BONUS = 15
CTO_TITLE_BONUS = 10
COMP_LISTED_BONUS = 5

RED_FLAG_KEYWORDS = [
    "must be based in the us",
    "must be located in the us",
    "5 days a week onsite",
    "5 days a week in office",
    "relocation required",
    "no remote",
    "on-site only",
    "onsite only",
]
RED_FLAG_PENALTY = 20

ENGAGEMENT_KEYWORDS = {
    "fractional": ["fractional"],
    "advisory": ["advisory", "advisor"],
    "contract": ["contract", "contractor", "interim", "consulting", "day rate"],
    "full_time": ["full-time", "full time", "permanent", "fte"],
}

REMOTE_KEYWORDS = {
    "remote": ["fully remote", "100% remote", "remote-first", "remote first", "remote"],
    "hybrid": ["hybrid"],
    "onsite": ["on-site", "onsite", "in office", "in-office"],
}

CTO_KEYWORDS = ["cto", "chief technology officer", "chief technical officer", "vp of engineering", "head of engineering"]
