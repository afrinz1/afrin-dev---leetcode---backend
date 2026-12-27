
from datetime import datetime, timezone as dt_timezone

from django.core.cache import cache

from .client import graphql_request
from .queries import RECENT_SUBMISSIONS_QUERY


def get_recent_submissions(username):
    cache_key = f"leetcode:submissions:{username}"
    cached_submissions = cache.get(cache_key)
    if cached_submissions is not None:
        return cached_submissions

    data = graphql_request(
        RECENT_SUBMISSIONS_QUERY,
        {"username": username}
    )

    submissions = data.get("recentAcSubmissionList")

    if submissions is None:
        return None

    results = []

    for submission in submissions:
        timestamp = int(submission["timestamp"])

        submitted_at = datetime.fromtimestamp(
            timestamp,
            tz=dt_timezone.utc
        )

        results.append({
            "id": submission["id"],
            "title": submission["title"],
            "title_slug": submission["titleSlug"],
            "submitted_at": submitted_at.isoformat(),
            "date": submitted_at.date().isoformat(),
            "url": (
                "https://leetcode.com/problems/"
                f"{submission['titleSlug']}/"
            ),
        })

    cache.set(cache_key, results)
    return results
