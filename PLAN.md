# BEEP Hiring Task — Analysis & Implementation Plan

> **Scope note:** This document is a complete analysis and step-by-step plan based on inspecting the repository files. No project code has been modified.

---

## 1. What Is This?

`job-feed-starter` (located at `d:\Study\Coding\Beep\job-feed-starter\`) is a small Python job-feed package for a fictional company (**Pehla Kadam**) containing **325 fictional job posts** in JSON format. Its job is to load raw posts, normalize city names, deduplicate repeated listings, and filter for fresher-friendly roles (0–1 years of minimum experience).

### Current File Inventory

| File | Lines | Purpose & Current State |
| --- | --- | --- |
| `job-feed-starter/README.md` | 1–4 | Setup & test instructions (`pip install pytest && pytest -q`). |
| `job-feed-starter/ISSUE.md` | 1–8 | Task specification: fix 3 failing tests, complete **one** track (Backend or Frontend), write `NOTES.md` (max 10 lines), keep function names for hidden tests. |
| `job-feed-starter/jobfeed/__init__.py` | empty | Package marker for `jobfeed`. |
| `job-feed-starter/jobfeed/feed.py` | 1–38 | Core feed logic (`CITY_ALIASES`, `load`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`). Contains 3 bugs. |
| `job-feed-starter/tests/test_feed.py` | 1–16 | 3 unit tests (`test_city_aliases_ignore_case`, `test_min_years_takes_the_lowest_number`, `test_dedupe_ignores_case_and_tracking_params`). **Must NOT be edited.** |
| `job-feed-starter/data/jobs.json` | 1–2927 | 325 job objects (`id`, `title`, `company`, `city`, `experience`, `posted_on`, `url`). |

### Dataset Findings (`data/jobs.json`)

- **Total entries:** 325 (`J001`–`J300` primary records + `J301`–`J325` duplicate records with `?utm_source=feed` appended to `url` and mixed/uppercase `title` values).
- **Raw `city` values (12):** `Bengaluru`, `Delhi`, `Gurgaon`, `Gurugram`, `Hyderabad`, `Mumbai`, `Navi Mumbai`, `New Delhi`, `PUNE`, `Pune`, `Remote`, `bangalore`.
- **Raw `experience` values (10):** `0 to 1 year`, `0-1 years`, `0-2 yrs`, `1-3 years`, `2+ years`, `3-5 years`, `5+ years`, `Fresher`, `Freshers welcome`, `Internship`.
- **`posted_on` range:** `2026-11-01` to `2026-11-30` (ISO `YYYY-MM-DD`).
- **Expected counts after fixing the bugs:**
  - `dedupe(jobs)` → **231** unique `(company, title, normalized_city)` posts.
  - `fresher_feed(jobs)` → **164** fresher posts across **7** normalized cities (`Bengaluru`, `Gurugram`, `Hyderabad`, `Mumbai`, `New Delhi`, `Pune`, `Remote`).

### Environment Check

- Python `3.14.0` is installed, but `pytest` is **not** installed yet (`python -m pytest -q` returned `No module named pytest`).
- Git is initialized in `d:\Study\Coding\Beep\` (branch `main`, no commits, no remote).

---

## 2. How to Fix the 3 Failing Tests

> **Rule:** Do **not** modify `job-feed-starter/tests/test_feed.py`, and keep all existing function names (`load`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`) unchanged for hidden grading tests.

### Step 0: Install `pytest` and Verify Baseline Failures

Run inside `d:\Study\Coding\Beep\job-feed-starter`:

```powershell
pip install pytest
python -m pytest -q
```

All 3 tests in `tests/test_feed.py` currently fail for the reasons below.

---

### Bug 1: Case-sensitive city alias lookup

- **File:** `job-feed-starter/jobfeed/feed.py`
- **Lines:** `10–12` (with `CITY_ALIASES` on line `4`)
- **Why it breaks:**
  - Line `4` defines `CITY_ALIASES` with lowercase keys (`"bangalore"`, `"gurgaon"`, `"delhi"`, `"navi mumbai"`).
  - Line `11` (`c = city.strip()`) preserves uppercase/mixed case, so `normalize_city("Bangalore")` fails to match `"bangalore"` and returns `"Bangalore"` instead of `"Bengaluru"`, failing `test_city_aliases_ignore_case` (`tests/test_feed.py`, line `5`).

**Current code (`jobfeed/feed.py`, lines `10–12`):**

```python
def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c, c.title())
```

**Code to update (`jobfeed/feed.py`, lines `10–12`):**

```python
def normalize_city(city):
    c = city.strip().lower()
    return CITY_ALIASES.get(c, c.title())
```

---

### Bug 2: Wrong number selected in `min_years`

- **File:** `job-feed-starter/jobfeed/feed.py`
- **Lines:** `14–20` (specifically line `20`)
- **Why it breaks:**
  - Line `19` extracts all integers from `experience` (e.g. `"0-2 yrs"` → `["0", "2"]`, `"1-3 years"` → `["1", "3"]`).
  - Line `20` returns `int(nums[-1])` (the **last/highest** number) instead of the **lowest** number, so `"0-2 yrs"` returns `2` and `"1-3 years"` returns `3`. This fails `test_min_years_takes_the_lowest_number` (`tests/test_feed.py`, lines `9–10`) and causes `is_fresher()` (lines `22–25`, `y <= 1`) to drop valid fresher jobs.

**Current code (`jobfeed/feed.py`, lines `14–20`):**

```python
def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[-1]) if nums else None
```

**Code to update (`jobfeed/feed.py`, line `20`):**

```python
    return min(int(n) for n in nums) if nums else None
```

*(Using `min(...)` instead of `nums[0]` ensures the smallest number is returned even if a phrase orders numbers unusually.)*

---

### Bug 3: Case-sensitive & alias-unaware deduplication

- **File:** `job-feed-starter/jobfeed/feed.py`
- **Lines:** `27–35` (specifically line `31`)
- **Why it breaks:**
  - Line `31` builds the dedupe key from raw strings `(j["company"], j["title"], j["city"])`.
  - In `test_dedupe_ignores_case_and_tracking_params` (`tests/test_feed.py`, lines `13–16`), post `a` has `"Data Analyst"` / `"Pune"` while post `b` has `"DATA ANALYST"` / `"pune"` (plus `?utm_source=feed` on `url`). Because case is not normalized, `dedupe([a, b])` returns 2 items instead of 1.
  - Raw `j["city"]` also fails to collapse city aliases like `"bangalore"` vs `"Bengaluru"`.
  - **Note on URL tracking params:** Do **not** put `j["url"]` into the dedupe key, because `utm_source=feed` (like on `J301`–`J325` in `data/jobs.json`) would make duplicates look distinct. Normalizing `(company, title, normalize_city(city))` matches the docstring (`"same company + title + city"`) and passes the test cleanly without falsely merging different roles that happen to share a placeholder URL in unit tests.

**Current code (`jobfeed/feed.py`, lines `27–35`):**

```python
def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"], j["title"], j["city"])
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out
```

**Code to update (`jobfeed/feed.py`, lines `27–35`):**

```python
def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().lower(),
            j["title"].strip().lower(),
            normalize_city(j["city"]).lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out
```

---

## 3. What to Implement & How to Implement (Choose ONE Track)

`ISSUE.md` asks you to complete **one** track (Backend **or** Frontend) within 60–90 minutes. Both options are detailed below; **Backend** is recommended if you want the cleanest alignment with `jobfeed/feed.py` and Python hidden tests.

---

### Option A: Backend Track (Recommended)

#### A1. Add `search()` to `jobfeed/feed.py`

- **File:** `job-feed-starter/jobfeed/feed.py`
- **Where:** Append after line `38` (`fresher_feed`).
- **Required signature (`ISSUE.md`, line 4):**
  `search(jobs, city=None, role_contains=None, fresher_only=True)`
- **Behavior to implement:**
  1. If `fresher_only` is `True`, start from `fresher_feed(jobs)` (deduped, cities normalized, `is_fresher` filtered). If `False`, dedupe and normalize `city` on all jobs without filtering by experience.
  2. If `city` is provided and non-empty (after `.strip()`), normalize it via `normalize_city(city)` and match case-insensitively (`j["city"].lower() == target_city.lower()`), so `city="bangalore"` matches `"Bengaluru"`.
  3. If `role_contains` is provided and non-empty (after `.strip()`), filter by case-insensitive substring match in `j["title"]` (`q in j["title"].lower()`).
  4. Sort results **newest first** (`key=lambda j: j.get("posted_on", ""), reverse=True`).

**Code to add (`jobfeed/feed.py`, after line `38`):**

```python
def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter and sort jobs newest-first by city, role substring, and fresher flag."""
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

    if city and city.strip():
        target_city = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == target_city]

    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        results = [j for j in results if needle in j["title"].lower()]

    return sorted(results, key=lambda j: j.get("posted_on", ""), reverse=True)
```

#### A2. Expose `GET /jobs?city=Pune&q=analyst`

- **New file:** `job-feed-starter/app.py`
- **Framework choice:** **FastAPI** + **Uvicorn** (cleanest for JSON APIs, easy to deploy to Render/Railway/Fly.io), or Python stdlib `http.server` if avoiding extra dependencies.
- **Recommended `app.py` (FastAPI):**

```python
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
```

*(Note: Verify if returning a JSON list vs `{"count": ..., "jobs": ...}` matters. `ISSUE.md` line 4 says "Return JSON sorted newest first." Returning the JSON list directly—or confirming with a quick note—avoids any ambiguity if an automated check expects a top-level array `return search(...)`.)*

- **New file:** `job-feed-starter/requirements.txt`:

```text
fastapi
uvicorn
pytest
```

#### A3. Add Search & Endpoint Tests (New Test File)

- **New file:** `job-feed-starter/tests/test_search.py` (do **not** edit `tests/test_feed.py`).
- **What to test:**
  - `search(jobs, city="bangalore")` returns only `"Bengaluru"` fresher jobs, sorted by `posted_on` descending.
  - `search(jobs, city="Pune", role_contains="analyst")` returns matching Pune fresher analyst roles.
  - `search(jobs, fresher_only=False)` includes `"5+ years"` roles while still deduping and normalizing cities.
  - HTTP `GET /jobs?city=Pune&q=analyst` returns HTTP `200` and newest-first JSON.

#### A4. Deploy Backend

- Push `job-feed-starter` to a public GitHub repo.
- Deploy on **Render** (Web Service, Build: `pip install -r requirements.txt`, Start: `uvicorn app:app --host 0.0.0.0 --port $PORT`) or **Railway** / **Fly.io**.
- Verify live URL: `<deployed-url>/jobs?city=Pune&q=analyst`.

---

### Option B: Frontend Track (Alternative if Choosing Frontend Instead of Backend)

If you choose the Frontend track instead of Backend:

1. **New file:** `job-feed-starter/index.html` (single self-contained mobile-first page using HTML + CSS + vanilla JS, no build step needed).
2. **What to implement in `index.html`:**
   - Fetch `./data/jobs.json` on load.
   - Apply the **exact same fixed cleaning rules** in JS before rendering (otherwise raw `jobs.json` will show duplicates, unnormalized cities, and 5+ year roles):
     - `normalizeCity()`: map `bangalore` → `Bengaluru`, `gurgaon` → `Gurugram`, `delhi` → `New Delhi`, `navi mumbai` → `Mumbai`, else Title Case.
     - `isFresher()`: `"fresher"` / `"intern"` → `0`; otherwise minimum integer in `experience` `<= 1`.
     - `dedupe()`: unique by `(company.trim().toLowerCase(), title.trim().toLowerCase(), normalizeCity(city).toLowerCase())`.
     - Sort newest first by `posted_on` descending.
   - **Mobile-first UI:**
     - Viewport meta tag (`width=device-width, initial-scale=1`), single-column layout (`max-width: 640px`), `>= 44px` tap targets.
     - City `<select>` filter (`All Cities` + the 7 normalized cities).
     - Role search `<input type="search">` filtering `title` (and optionally `company`) live.
     - Result count badge, clean job cards (title, company, normalized city pill, experience tag, `posted_on` date, "Apply" link), and an empty-state message when no jobs match.
3. **Deploy Frontend:**
   - Enable **GitHub Pages** on the `main` branch root (or drag-and-drop / connect repo to **Netlify** or **Vercel**).
   - Verify on mobile viewport (`375px` width) that `./data/jobs.json` loads over HTTPS without relative-path issues.

---

## 4. `NOTES.md`, GitHub Push & Submission Checklist

### 4.1 Create `job-feed-starter/NOTES.md` (Max 10 Lines)

`ISSUE.md` (line 6) requires a concise summary of **what broke, what you changed, and what you threw away** in **at most 10 lines**. Example structure:

```markdown
# Notes

- **What broke:** `normalize_city` missed capitalized aliases (`Bangalore` vs `bangalore`); `min_years` took `nums[-1]` (max years) instead of the smallest number, dropping `0-2 yrs` and `1-3 years` jobs; `dedupe` compared raw case-sensitive strings and unnormalized city names.
- **What changed:** Lowercased input in `normalize_city`, used `min(...)` in `min_years`, and deduped on lowercased/trimmed `(company, title, normalize_city(city))` without including tracking-parameterized URLs.
- **Track implemented:** Added `search(jobs, city=None, role_contains=None, fresher_only=True)` sorted newest-first in `jobfeed/feed.py` and exposed `GET /jobs` via FastAPI in `app.py`.
- **What was thrown away / limits:** Skipped database storage, pagination, and auth to stay within 60–90 minutes; JSON is loaded from disk per request, and `search` uses substring matching rather than fuzzy search.
```

### 4.2 Repository Structure & GitHub Push

- **Important:** Currently `.git` sits in `d:\Study\Coding\Beep\`, while the code sits in `d:\Study\Coding\Beep\job-feed-starter\`.
- Because `jobfeed/feed.py` defaults to `load(path="data/jobs.json")` and `tests/test_feed.py` imports `from jobfeed.feed import ...`, **the GitHub repository root should be the contents of `job-feed-starter/`** (so `jobfeed/`, `data/`, `tests/`, `ISSUE.md`, `NOTES.md`, `app.py` sit at the repo root). That ensures `pytest -q`, hidden grading scripts, and cloud deploys work out of the box.
- Push to a **public** GitHub repository and verify `git status` is clean.

### 4.3 Form Submission Checklist

Prepare these items for the Beep submission form:
1. **Public GitHub repo link** (and live deployed URL if Backend/Frontend deployed).
2. **What broke and what you threw away** (consistent with `NOTES.md`).
3. **Prompts used** (save the exact prompts you used with AI tools as required by the rules).
4. **Personal details:** Joining date, commute plan to **Baner, Pune** (in-person full-time), 12-month goal, and expected CTC.

---

## 5. Recommended Execution Order (60–90 Min Budget)

1. **0–15 min:** Install `pytest`, run `python -m pytest -q` (confirm 3 failures), apply the 3 fixes in `jobfeed/feed.py`, re-run `python -m pytest -q` (confirm 3 passed).
2. **15–50 min:** Implement **one** track (Backend: `search()` in `jobfeed/feed.py` + `app.py` + `tests/test_search.py`; *or* Frontend: `index.html`).
3. **50–70 min:** Deploy the chosen track (Render/Railway for Backend, or GitHub Pages/Vercel/Netlify for Frontend) and test the live URL.
4. **70–85 min:** Write `NOTES.md` (≤ 10 lines), organize repo root, commit, and push to a public GitHub repo.
5. **85–90 min:** Verify repo is public, re-test deployed link, and fill out the submission form with prompts and honest limits.
