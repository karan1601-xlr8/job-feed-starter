"""Tiny job feed for freshers.

Run the HTTP API from the project root with:
    python -m jobfeed.feed
"""
import json
import os
import re
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
TRACKING_QUERY_KEYS = {
    "fbclid", "gclid", "dclid", "msclkid", "igshid", "mc_cid", "mc_eid",
    "ref_src", "ref_url", "vero_id", "oly_anon_id", "oly_enc_id",
}


def load(path=None):
    """Load the job dataset; default path is independent of the working directory."""
    source = Path(path) if path is not None else DATA_FILE
    with source.open(encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city names and aliases without depending on input casing."""
    c = str(city).strip()
    if not c:
        return c
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _canonical_url(url):
    """Normalize a job URL and remove common analytics/tracking parameters."""
    raw = str(url or "").strip()
    if not raw:
        return ""
    parts = urlsplit(raw)
    # Keep relative URLs usable, while normalizing absolute URL hosts.
    scheme = parts.scheme.casefold()
    netloc = parts.netloc.casefold()
    if netloc.endswith(":80") and scheme == "http":
        netloc = netloc[:-3]
    elif netloc.endswith(":443") and scheme == "https":
        netloc = netloc[:-4]
    path = parts.path.rstrip("/") or ("/" if netloc else "")
    kept = []
    for pair in parts.query.split("&") if parts.query else []:
        key = pair.split("=", 1)[0]
        decoded_key = key.replace("+", " ").casefold()
        if decoded_key.startswith("utm_") or decoded_key in TRACKING_QUERY_KEYS:
            continue
        kept.append(pair)
    query = "&".join(sorted(kept))
    return urlunsplit((scheme, netloc, path, query, ""))


def dedupe(jobs):
    """Remove repeated posts, ignoring case and URL tracking parameters."""
    seen, out = set(), []
    for job in jobs:
        key = (
            str(job.get("company", "")).strip().casefold(),
            str(job.get("title", "")).strip().casefold(),
            normalize_city(job.get("city", "")).casefold(),
            _canonical_url(job.get("url", "")),
        )
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    return [
        dict(job, city=normalize_city(job["city"]))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def _posted_sort_key(job):
    """Return an ISO-date-friendly key; undated/invalid posts sort last."""
    value = str(job.get("posted_on", ""))
    try:
        return date.fromisoformat(value[:10]).toordinal()
    except (TypeError, ValueError):
        return 0


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs and return newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job["city"])) for job in dedupe(jobs)
    ]
    if city and str(city).strip():
        wanted_city = normalize_city(city).casefold()
        results = [job for job in results if job["city"].casefold() == wanted_city]
    if role_contains and str(role_contains).strip():
        term = str(role_contains).strip().casefold()
        results = [
            job for job in results
            if term in str(job.get("title", "")).casefold()
        ]
    return sorted(results, key=_posted_sort_key, reverse=True)


class JobFeedHandler(BaseHTTPRequestHandler):
    """Minimal standard-library JSON endpoint."""

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlsplit(self.path)
        if parsed.path != "/jobs":
            self.send_error(404, "Not found")
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]
        fresher_param = params.get("fresher_only", ["true"])[0].casefold()
        fresher_only = fresher_param not in {"false", "0", "no"}

        try:
            results = search(
                load(), city=city, role_contains=role,
                fresher_only=fresher_only,
            )
            payload = json.dumps(results, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(payload)
        except (OSError, ValueError, KeyError) as exc:
            self.send_error(500, str(exc))

    def log_message(self, format, *args):
        # Keep local development output quiet.
        return


def main():
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), JobFeedHandler)
    print(f"Job feed API running on {host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
