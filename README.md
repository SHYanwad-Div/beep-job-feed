# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.

## Run the tests
```
pip install pytest
pytest -q
```

## Run the API (Python 3.9+, no extra installs)
```
python -m jobfeed.server
```
Then open http://localhost:8000/jobs?city=Pune&q=analyst

| Param | Meaning |
|---|---|
| `city` | City name, any case or alias (`bangalore` → Bengaluru) |
| `q` | Text the job title must contain (case-insensitive) |
| `fresher_only` | `true` (default) or `false` |

Returns a JSON list sorted newest first. See `NOTES.md` for what was fixed.
