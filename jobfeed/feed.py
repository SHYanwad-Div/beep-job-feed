"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
TRACKING_PARAMS = ("utm_", "ref", "fbclid", "gclid")

def load(path=DEFAULT_DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())  # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def canonical_url(url):
    """Lower-case the host and drop tracking params (utm_*, ref, ...) and #fragments."""
    parts = urlsplit((url or "").strip())
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith(TRACKING_PARAMS)]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(query), ""))

def _key(job):
    norm = lambda s: " ".join((s or "").split()).casefold()
    return (norm(job["company"]), norm(job["title"]), normalize_city(job["city"]), canonical_url(job.get("url")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link,
    ignoring case, spacing, city aliases and tracking params). Keeps the first copy."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean + filter jobs. city matches after alias/case cleanup ('bangalore' finds Bengaluru);
    role_contains is a case-insensitive substring of the title. Newest first."""
    pool = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).casefold()
        pool = [j for j in pool if q in " ".join(j["title"].split()).casefold()]
    pool.sort(key=lambda j: j.get("id", ""))                      # stable tie-break
    pool.sort(key=lambda j: j.get("posted_on", ""), reverse=True)  # ISO dates sort as text
    return pool
