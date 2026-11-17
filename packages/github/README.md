# github

The GitHub client. It authenticates, collects raw data and publishes branches and pull requests.

## Responsibilities

- Authentication with `GITHUB_TOKEN`, read through pydantic-settings.
- GraphQL collection of review threads, reviews, issue comments and failed check runs with annotations, paged by pull request and bounded by a `since` datetime.
- Rate limit backoff (reads `rateLimit` from every response) and tenacity retries of transient errors.
- Branches, commits and pull requests for the publish step, dry-run by default.
- A `GitHubClient` protocol so other packages and tests use a fake through the same interface.
- Typed models for the raw GitHub shapes. They are not `Finding` objects: this package knows GitHub, not Antibody.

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
    client/
      schema.py           GitHubClient protocol and GitHubSettings
      authenticate.py     load_settings and authenticate
      service.py          TransportGitHubClient, the protocol implementation
    transport/
      schema.py           GraphQLTransport and RestTransport protocols
      adapter.py          the only githubkit import
      translate.py        githubkit exceptions to transient or permanent errors
      errors.py           TransientGitHubError, GitHubRequestError
      limits.py           status codes worth retrying
      repository.py       owner/name splitting
    collect/
      schema.py           raw thread, review, comment and check run models
      documents.py        GraphQL query text
      query.py            query and variables builders
      pages.py            cursor pagination over pull requests
      threads.py          review threads
      reviews.py          reviews
      comments.py         issue comments
      annotations.py      failed check runs with annotations
      conclusions.py      conclusions that count as failed
    pagination/
      schema.py           RateLimit, RetryPolicy, Sleeper and Clock protocols
      limits.py           retry and rate limit constants
      retry.py            tenacity retry policy
      ratelimit.py        read the rate limit, compute the wait
      execute.py          BudgetedTransport: backoff plus retry in front of any transport
      system.py           real clock and asyncio sleeper
    publish/
      schema.py           branch, commit and pull request inputs
      branch.py           create a branch from the base head
      commit.py           commit file changes through the git data API
      request.py          open the pull request
    testing/
      fake.py             fake transports, sleeper and clock for tests in any package
  tests/                  mirrors src, JSON fixtures next to the tests
```

## Depends on

- githubkit (`transport/adapter.py` only), tenacity (`pagination`), pydantic-settings (`client`), structlog.

## Done when

Collection works against a real public repo with a token; pagination and rate limits are handled. See [plan.md](../../documentation/plan.md).
