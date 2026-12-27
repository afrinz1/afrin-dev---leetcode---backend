from django.urls import path
from . import views

urlpatterns = [
    path("health/", views.health_check),
    path("leetcode/profile/", views.profile_view),
    path("leetcode/activity/", views.activity_view),
    path("leetcode/submissions/", views.submissions_view),
]