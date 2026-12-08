# Job Feed API

A small Python job feed built around 325 fictional job posts. It normalizes city
names, filters fresher-friendly roles, removes duplicate posts, and exposes a
JSON API using only the Python standard library.

## Run locally

Python 3.10+ is recommended.

```bash
python -m jobfeed.feed
```

The API listens on `http://localhost:8000` by default. The host and port can be
configured with `HOST` and `PORT` environment variables.

Example request:

```text
GET http://localhost:8000/jobs?city=Pune&q=analyst
```

Fresher-only results are the default. Add `fresher_only=false` to include all
experience levels. Results are returned as JSON, sorted by `posted_on` newest
first. The endpoint supports browser CORS requests.

## Tests

```bash
python -m pip install pytest
python -m pytest -q
```

## Deploy on Render

1. Push this folder to a public GitHub repository.
2. In Render, create a **New Web Service** and connect the repository.
3. Set the root directory to the repository root (or `job-feed-starter` if the
   project is nested in a monorepo).
4. Use `pip install -r requirements.txt` as the build command.
5. Use `python -m jobfeed.feed` as the start command.
6. Render supplies `PORT` automatically; the app binds to `0.0.0.0`.

After deployment, test `/jobs` and `/jobs?city=Pune&q=analyst` on the assigned
service URL.

## DONE BY : 
KARAN RAJ ( NIT AGARTALA)
