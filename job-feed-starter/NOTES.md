# Notes

- **What broke:** `normalize_city` missed capitalized aliases (`Bangalore` vs `bangalore`); `min_years` took `nums[-1]` (max years) instead of the smallest number, dropping `0-2 yrs` and `1-3 years` jobs; `dedupe` compared raw case-sensitive strings and unnormalized city names.
- **What changed:** Lowercased input in `normalize_city`, used `min(...)` in `min_years`, and deduped on lowercased/trimmed `(company, title, normalize_city(city))` without including tracking-parameterized URLs.
- **Track implemented:** Added `search(jobs, city=None, role_contains=None, fresher_only=True)` sorted newest-first in `jobfeed/feed.py` and exposed `GET /jobs` via FastAPI in `app.py`.
- **What was thrown away / limits:** Skipped database storage, pagination, and auth to stay within 60–90 minutes; JSON is loaded from disk per request, and `search` uses substring matching rather than fuzzy search.