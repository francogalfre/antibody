# github

The GitHub client. It authenticates, collects raw data and publishes branches and pull requests.

## Responsibilities

- Authentication with `GITHUB_TOKEN` or a GitHub App.
- GraphQL collection of review threads, reviews, issue comments and failed check annotations.
- Pagination and rate limit handling with tenacity retries.
- Branches and pull requests for the publish step.
- A `GitHubClient` protocol so other packages and tests use a fake through the same interface.

## Never

- Parse comment bodies. That belongs to `antibody.sources`.
- Decide which paths are writable. That belongs to `antibody.harness`.
- Be imported by `antibody.agent`. Only this package imports githubkit.
- Import any repo package other than `antibody.contracts`.

## Layout

```text
packages/github/
  package.json
  pyproject.toml
  README.md
  src/antibody/github/
    __init__.py
    client/
      __init__.py
      schema.py           GitHubClient protocol
      authenticate.py     token or GitHub App authentication
    collect/
      __init__.py
      schema.py           raw thread, review, comment and annotation models
      threads.py          review threads query
      reviews.py          reviews query
      comments.py         issue comments query
      annotations.py      failed check annotations query
    pagination/
      __init__.py
      limits.py           rate limit and retry constants
      retry.py            tenacity retry policy
    publish/
      __init__.py
      schema.py           branch and pull request inputs
      branch.py           create a branch with the patch
      request.py          open the pull request
  tests/
    client/authenticate.py
    collect/threads.py
    pagination/retry.py
    publish/request.py
```

## Depends on

- `antibody.contracts`.
- githubkit (`client`, `collect`, `publish`), tenacity (`pagination`).

## Done when

Collection works against a real public repo with a token; pagination and rate limits are handled. See [plan.md](../../documentation/plan.md).
