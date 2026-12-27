from unittest.mock import patch

import requests
from django.core.cache import cache
from django.test import TestCase

from .services.activity import get_activity
from .services.client import (
    LeetCodeAPIError,
    LeetCodeGraphQLError,
    LeetCodeHTTPError,
    LeetCodeTimeoutError,
    graphql_request,
)
from .services.profile import get_profile
from .services.submissions import get_recent_submissions


class LeetCodeClientErrorTests(TestCase):
    @patch("leetcode.services.client.requests.post")
    def test_timeout_raises_timeout_error(self, post):
        post.side_effect = requests.Timeout("timed out")

        with self.assertRaises(LeetCodeTimeoutError):
            graphql_request("query")

    @patch("leetcode.services.client.requests.post")
    def test_http_failure_raises_http_error(self, post):
        response = post.return_value
        response.raise_for_status.side_effect = requests.HTTPError("503")

        with self.assertRaises(LeetCodeHTTPError):
            graphql_request("query")

    @patch("leetcode.services.client.requests.post")
    def test_graphql_errors_raise_graphql_error(self, post):
        post.return_value.json.return_value = {
            "errors": [{"message": "Invalid query"}],
        }

        with self.assertRaises(LeetCodeGraphQLError):
            graphql_request("query")

    @patch("leetcode.services.client.requests.post")
    def test_other_request_failures_raise_base_api_error(self, post):
        post.side_effect = requests.ConnectionError("offline")

        with self.assertRaises(LeetCodeAPIError) as error:
            graphql_request("query")

        self.assertNotIsInstance(error.exception, LeetCodeTimeoutError)


class LeetCodeServiceCacheTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    @patch("leetcode.services.profile.graphql_request")
    def test_profile_is_cached(self, graphql_request):
        graphql_request.return_value = {
            "matchedUser": {
                "username": "afrinz",
                "profile": {"ranking": 123},
                "submitStats": {
                    "acSubmissionNum": [
                        {"difficulty": "All", "count": 10},
                    ],
                },
            },
        }

        first_result = get_profile("afrinz")
        second_result = get_profile("afrinz")

        self.assertEqual(first_result, second_result)
        self.assertEqual(graphql_request.call_count, 1)
        self.assertEqual(cache.get("leetcode:profile:afrinz"), first_result)

    @patch("leetcode.services.activity.graphql_request")
    def test_activity_cache_key_includes_year(self, graphql_request):
        graphql_request.return_value = {
            "matchedUser": {
                "userCalendar": {
                    "activeYears": [2025, 2026],
                    "streak": 2,
                    "totalActiveDays": 2,
                    "submissionCalendar": "{}",
                },
            },
        }

        first_result = get_activity("afrinz", 2025)
        cached_result = get_activity("afrinz", 2025)
        other_year_result = get_activity("afrinz", 2026)

        self.assertEqual(first_result, cached_result)
        self.assertEqual(first_result, other_year_result)
        self.assertEqual(graphql_request.call_count, 2)
        self.assertIsNotNone(cache.get("leetcode:activity:afrinz:2025"))
        self.assertIsNotNone(cache.get("leetcode:activity:afrinz:2026"))

    @patch("leetcode.services.submissions.graphql_request")
    def test_empty_recent_submissions_are_cached(self, graphql_request):
        graphql_request.return_value = {"recentAcSubmissionList": []}

        first_result = get_recent_submissions("afrinz")
        second_result = get_recent_submissions("afrinz")

        self.assertEqual(first_result, [])
        self.assertEqual(second_result, [])
        self.assertEqual(graphql_request.call_count, 1)
        self.assertEqual(cache.get("leetcode:submissions:afrinz"), [])

    @patch("leetcode.services.profile.graphql_request")
    def test_missing_profile_is_not_cached(self, graphql_request):
        graphql_request.return_value = {"matchedUser": None}

        self.assertIsNone(get_profile("afrinz"))
        self.assertIsNone(get_profile("afrinz"))

        self.assertEqual(graphql_request.call_count, 2)
        self.assertIsNone(cache.get("leetcode:profile:afrinz"))

    @patch("leetcode.services.profile.graphql_request")
    def test_profile_api_failure_is_not_cached(self, graphql_request):
        graphql_request.side_effect = LeetCodeAPIError("upstream failure")

        with self.assertRaises(LeetCodeAPIError):
            get_profile("afrinz")
        with self.assertRaises(LeetCodeAPIError):
            get_profile("afrinz")

        self.assertEqual(graphql_request.call_count, 2)
        self.assertIsNone(cache.get("leetcode:profile:afrinz"))
