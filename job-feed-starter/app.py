from pathlib import Path
from fastapi import FastAPI, Query
from jobfeed.feed import load, search

app = FastAPI(title="Pehla Kadam Job Feed")
DATA_PATH = Path(__file__).parent / "data" / "jobs.json"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None),
    fresher_only: bool = Query(default=True),
):
    jobs = load(DATA_PATH)
    results = search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}