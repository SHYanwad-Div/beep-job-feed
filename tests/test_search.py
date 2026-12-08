import json, threading, urllib.request

from jobfeed.feed import load, search, dedupe
from jobfeed.server import make_server

JOBS = load()

def test_search_city_alias_and_query_case_insensitive():
    res = search(JOBS, city="bangalore", role_contains="ANALYST")
    assert res and all(j["city"] == "Bengaluru" and "analyst" in j["title"].lower() for j in res)

def test_search_fresher_only_and_newest_first():
    res = search(JOBS)
    assert all(j["experience"] in {"Fresher", "Freshers welcome", "Internship", "0-1 years", "0-2 yrs", "1-3 years", "0 to 1 year"} for j in res)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)
    assert len(search(JOBS, fresher_only=False)) > len(res)

def test_dedupe_keeps_different_posts_with_same_title():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/2"}
    assert len(dedupe([a, b])) == 2

def test_dataset_has_25_tracking_duplicates():
    assert len(JOBS) - len(dedupe(JOBS)) == 25

def test_http_endpoint():
    srv = make_server(0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        port = srv.server_address[1]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/jobs?city=pune&q=analyst") as r:
            data = json.load(r)
        assert data == search(JOBS, city="Pune", role_contains="analyst")
        assert data and all(j["city"] == "Pune" for j in data)
    finally:
        srv.shutdown()
