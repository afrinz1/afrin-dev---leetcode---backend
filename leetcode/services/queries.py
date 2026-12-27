PROFILE_QUERY = """
query userProfile($username: String!) {
    matchedUser(username: $username) {
        username
        profile {
            ranking
        }
        submitStats {
            acSubmissionNum {
                difficulty
                count
            }
        }
    }
}
"""


ACTIVITY_QUERY = """
query userProfileCalendar($username: String!, $year: Int) {
    matchedUser(username: $username) {
        userCalendar(year: $year) {
            activeYears
            streak
            totalActiveDays
            submissionCalendar
        }
    }
}
"""


RECENT_SUBMISSIONS_QUERY = """
query recentAccepted($username: String!) {
    recentAcSubmissionList(username: $username, limit: 20) {
        id
        title
        titleSlug
        timestamp
    }
}
"""
