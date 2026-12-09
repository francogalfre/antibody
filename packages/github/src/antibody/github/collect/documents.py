from antibody.github.collect.limits import (
    MAXIMUM_CHANGED_FILES_PER_PULL_REQUEST,
    MAXIMUM_COMMITS_PER_PULL_REQUEST,
)

SELECTION_PLACEHOLDER = "__SELECTION__"

PULL_REQUESTS_QUERY_TEMPLATE = """
query($owner: String!, $name: String!, $cursor: String, $pageSize: Int!) {
  repository(owner: $owner, name: $name) {
    pullRequests(
      first: $pageSize, after: $cursor, orderBy: {field: UPDATED_AT, direction: DESC}
    ) {
      pageInfo { hasNextPage endCursor }
      nodes { number url updatedAt author { login __typename } __SELECTION__ }
    }
  }
  rateLimit { remaining cost resetAt }
}
"""

COMMENT_FIELDS = "id author { login __typename } authorAssociation body createdAt url"

THREAD_COMMENT_FIELDS = f"{COMMENT_FIELDS} diffHunk"

THREADS_SELECTION = f"""
reviewThreads(first: 50) {{
  nodes {{
    id isResolved isOutdated path line
    comments(first: 20) {{ nodes {{ {THREAD_COMMENT_FIELDS} }} }}
  }}
}}
"""

REVIEWS_SELECTION = """
reviews(first: 50) {
  nodes {
    id author { login __typename } authorAssociation body state submittedAt url
  }
}
"""

ISSUE_COMMENTS_SELECTION = f"""
comments(first: 50) {{ nodes {{ {COMMENT_FIELDS} }} }}
"""

CHECK_RUNS_SELECTION = """
commits(last: 1) {
  nodes {
    commit {
      checkSuites(first: 10) {
        nodes {
          workflowRun { workflow { name } }
          checkRuns(first: 20, filterBy: {conclusions: [FAILURE, TIMED_OUT, STARTUP_FAILURE]}) {
            nodes {
              id name conclusion detailsUrl summary text completedAt
              steps(first: 30) { nodes { name number conclusion } }
              annotations(first: 20) {
                nodes {
                  path message title annotationLevel rawDetails location { start { line } }
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

AUTHORSHIP_SELECTION = f"""
commits(last: {MAXIMUM_COMMITS_PER_PULL_REQUEST}) {{ nodes {{ commit {{ message }} }} }}
files(first: {MAXIMUM_CHANGED_FILES_PER_PULL_REQUEST}) {{ nodes {{ path }} }}
"""
