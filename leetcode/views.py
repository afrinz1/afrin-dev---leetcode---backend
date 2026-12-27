from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import date

from .services.activity import get_activity
from .services.submissions import get_recent_submissions

from .services.profile import get_profile


@api_view(["GET"])
def health_check(request):
    return Response({
        "status": "healthy",
        "service": "leetcode-dashboard-api",
        "message": "Backend is running!"
    })


@api_view(["GET"])
def profile_view(request):
    try:
        profile = get_profile("afrinz")

        if profile is None:
            return Response(
                {"error": "LeetCode user not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(profile)

    except Exception:
        return Response(
            {"error": "Unable to fetch LeetCode profile"},
            status=status.HTTP_502_BAD_GATEWAY
        )

@api_view(["GET"])
def activity_view(request):
    try:
        activity = get_activity("afrinz", date.today().year)

        if activity is None:
            return Response(
                {"error": "LeetCode user not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(activity)

    except Exception:
        return Response(
            {"error": "Unable to fetch LeetCode activity"},
            status=status.HTTP_502_BAD_GATEWAY
        )


@api_view(["GET"])
def submissions_view(request):
    try:
        submissions = get_recent_submissions("afrinz")

        if submissions is None:
            return Response(
                {"error": "LeetCode user not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({
            "count": len(submissions),
            "results": submissions,
        })

    except Exception:
        return Response(
            {"error": "Unable to fetch recent submissions"},
            status=status.HTTP_502_BAD_GATEWAY
        )