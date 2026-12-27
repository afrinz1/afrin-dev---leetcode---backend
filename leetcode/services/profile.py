from django.core.cache import cache

from .client import graphql_request
from .queries import PROFILE_QUERY


def get_profile(username):
    cache_key = f"leetcode:profile:{username}"
    cached_profile = cache.get(cache_key)
    if cached_profile is not None:
        return cached_profile

    data = graphql_request(
        PROFILE_QUERY,
        {"username": username}
    )

    user = data.get("matchedUser")

    if not user:
        return None

    stats = user["submitStats"]["acSubmissionNum"]

    solved = {
        item["difficulty"]: item["count"]
        for item in stats
    }

    profile = {
        "username": user["username"],
        "ranking": user["profile"]["ranking"],
        "solved": solved,
    }
    cache.set(cache_key, profile)
    return profile