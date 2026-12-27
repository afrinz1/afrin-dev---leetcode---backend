
import json
from datetime import datetime, timezone as dt_timezone

from django.core.cache import cache

from .client import graphql_request
from .queries import ACTIVITY_QUERY


def get_activity(username, year):
    cache_key = f"leetcode:activity:{username}:{year}"
    cached_activity = cache.get(cache_key)
    if cached_activity is not None:
        return cached_activity

    data = graphql_request(
        ACTIVITY_QUERY,
        {
            "username": username,
            "year": year,
        }
    )

    user = data.get("matchedUser")

    if not user:
        return None

    calendar = user["userCalendar"]

    raw_calendar = json.loads(
        calendar.get("submissionCalendar") or "{}"
    )

    submissions = []

    for timestamp, count in raw_calendar.items():
        date = datetime.fromtimestamp(
            int(timestamp),
            tz=dt_timezone.utc
        ).date().isoformat()

        submissions.append({
            "date": date,
            "count": count,
        })

    submissions.sort(key=lambda item: item["date"])

    activity = {
        "active_years": calendar["activeYears"],
        "streak": calendar["streak"],
        "total_active_days": calendar["totalActiveDays"],
        "total_submissions": sum(
            item["count"] for item in submissions
        ),
        "submissions": submissions,
    }
    cache.set(cache_key, activity)
    return activity
