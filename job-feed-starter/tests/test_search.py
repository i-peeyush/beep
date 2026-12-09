from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import load, search

SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "DATA ANALYST",
        "company": "Acme Labs",
        "city": "Bengaluru",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1?utm_source=feed",
    },
    {
        "id": "3",
        "title": "Backend Intern",
        "company": "Beta Tech",
        "city": "Bangalore",
        "experience": "Internship",
        "posted_on": "2026-11-25",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Senior Data Analyst",
        "company": "Gamma Corp",
        "city": "Pune",
        "experience": "5+ years",
        "posted_on": "2026-11-28",
        "url": "https://x/4",
    },
    {
        "id": "5",
        "title": "Junior Data Analyst",
        "company": "Delta AI",
        "city": "PUNE",
        "experience": "1-3 years",
        "posted_on": "2026-11-20",
        "url": "https://x/5",
    },
]


def test_search_city_alias_dedupe_and_newest_first():
    results = search(SAMPLE_JOBS, city="bangalore")
    assert [j["id"] for j in results] == ["3", "1"]
    assert all(j["city"] == "Bengaluru" for j in results)


def test_search_role_contains_ignores_case():
    results = search(SAMPLE_JOBS, city="pune", role_contains="ANALYST")
    assert [j["id"] for j in results] == ["5"]


def test_search_fresher_only_false_includes_senior_roles():
    results = search(SAMPLE_JOBS, city="Pune", role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in results] == ["4", "5"]


def test_search_on_dataset():
    jobs = load()
    results = search(jobs, city="Pune", role_contains="analyst")
    assert len(results) > 0
    assert all(j["city"] == "Pune" for j in results)
    assert all("analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)


def test_get_jobs_endpoint():
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    res = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert res.status_code == 200
    payload = res.json()
    assert payload["count"] == len(payload["jobs"])
    assert payload["count"] > 0
    assert all(j["city"] == "Pune" for j in payload["jobs"])
    assert all("analyst" in j["title"].lower() for j in payload["jobs"])
    dates = [j["posted_on"] for j in payload["jobs"]]
    assert dates == sorted(dates, reverse=True)