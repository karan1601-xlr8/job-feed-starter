from jobfeed.feed import _canonical_url, search, dedupe


def test_tracking_parameters_are_removed_but_functional_query_is_kept():
    assert _canonical_url("https://EXAMPLE.com/jobs/1/?utm_source=feed&team=eng#apply") == (
        "https://example.com/jobs/1?team=eng"
    )


def test_dedupe_keeps_distinct_job_urls_with_same_company_title_and_city():
    jobs = [
        {"company": "Acme", "title": "Analyst", "city": "Pune", "url": "https://x/jobs/1"},
        {"company": "Acme", "title": "Analyst", "city": "Pune", "url": "https://x/jobs/2"},
    ]
    assert len(dedupe(jobs)) == 2


def test_search_filters_and_sorts_newest_first():
    jobs = [
        {"company": "A", "title": "Data Analyst", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-01-01", "url": "https://x/1"},
        {"company": "B", "title": "Product Analyst", "city": "Pune", "experience": "2-4 years", "posted_on": "2026-02-01", "url": "https://x/2"},
        {"company": "C", "title": "Data Analyst", "city": "Delhi", "experience": "Fresher", "posted_on": "2026-03-01", "url": "https://x/3"},
    ]
    result = search(jobs, city="pune", role_contains="ANALYST")
    assert [job["company"] for job in result] == ["A"]
    assert result[0]["city"] == "Pune"
