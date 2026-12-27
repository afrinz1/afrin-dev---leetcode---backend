
import requests


LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"

HEADERS = {
    "Content-Type": "application/json",
    "Referer": "https://leetcode.com",
    "User-Agent": "Mozilla/5.0",
}


class LeetCodeAPIError(Exception):
    pass


class LeetCodeTimeoutError(LeetCodeAPIError):
    pass


class LeetCodeHTTPError(LeetCodeAPIError):
    pass


class LeetCodeGraphQLError(LeetCodeAPIError):
    pass


def graphql_request(query, variables=None):
    try:
        response = requests.post(
            LEETCODE_GRAPHQL_URL,
            json={
                "query": query,
                "variables": variables or {},
            },
            headers=HEADERS,
            timeout=15,
        )

        response.raise_for_status()
        data = response.json()

        if data.get("errors"):
            raise LeetCodeGraphQLError(str(data["errors"]))

        return data.get("data", {})

    except requests.Timeout as exc:
        raise LeetCodeTimeoutError(
            f"LeetCode request timed out: {exc}"
        ) from exc
    except requests.HTTPError as exc:
        raise LeetCodeHTTPError(
            f"LeetCode returned an HTTP error: {exc}"
        ) from exc
    except requests.RequestException as exc:
        raise LeetCodeAPIError(
            f"LeetCode request failed: {exc}"
        ) from exc
