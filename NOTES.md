Fixed experience-range parsing to use the minimum accepted years, so 0-2 and 1-3 year roles qualify.
Made city aliases and normalization case-insensitive.
Made duplicate keys case-insensitive and canonicalized URLs by removing analytics/tracking parameters.
Preserved distinct job URLs when company, title and city are otherwise identical.
Added search(jobs, city=None, role_contains=None, fresher_only=True), sorted newest first.
Exposed GET /jobs with city, q and fresher_only query parameters using the standard library.
Made the dataset path independent of the working directory and the server port configurable via PORT.
Added CORS preflight support and backend regression tests; kept the original hiring tests unchanged.
No web framework or third-party runtime dependency was added.
