# Notes

- **What broke:** `normalize_city` looked up aliases case-sensitively ("Bangalore" stayed "Bangalore"). `min_years` took the *last* number, so "0-2 yrs" counted as 2 and "1-3 years" as 3. `dedupe` was case-sensitive and ignored the link. Fresher feed: 132 posts before, 206 after.
- **Changed:** alias lookup is lower-cased and trims spaces. `min_years` takes the smallest number. `dedupe` matches company + title + cleaned city + link, ignoring case and tracking params (`utm_*`, `ref`...).
- **Judgement call:** I added the link to the dedupe key. With company + title + city alone, 56 groups of *different* posts (different links/dates) were merged. The data's real duplicates are exactly 25 re-posts with `?utm_source=feed`.
- **Backend:** `search()` in `feed.py`, newest first, with id as tie-break. `GET /jobs?city=Pune&q=analyst` is in `jobfeed/server.py` and uses only the standard library (`python -m jobfeed.server`). Also added `tests/test_search.py`, plus `pyproject.toml` so plain `pytest` finds the package.
- **Not changed / noticed:** `load()` now reads UTF-8 relative to the repo (it failed outside the root). Some posts look wrong, e.g. "Senior Software Engineer" marked "Fresher". I left them in because the rule is about experience, not title. "Navi Mumbai" → "Mumbai" alias is kept as given.
- **Discarded:** a FastAPI version, to avoid extra installs for a single endpoint. The server is not deployed yet.
