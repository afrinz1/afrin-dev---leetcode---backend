
from leetcode.services.client import graphql_request

QUERY = """
query userProfile($username: String!) {
    matchedUser(username: $username) {
        username
        profile {
            ranking
        }
    }
}
"""

result = graphql_request(
    QUERY,
    {"username": "afrinz"}
)

print(result)
