# github

The GitHub client. It authenticates, collects raw data and publishes branches and pull requests.

## Responsibilities

- Authentication with `GITHUB_TOKEN`, or as a GitHub App: `GITHUB_APP_ID` and `GITHUB_APP_PRIVATE_KEY` (a `SecretStr`, never in repr or logs) are exchanged for an installation token limited to one repository. Credentials come from an injected environment mapping.
- Pull request state: open Antibody pull requests (head branch prefix `antibody/` or label `antibody`), those closed without merge since a date, and merged ones with their merge date.
- Labels: add `antibody` or `antibody: sensitive` to a pull request, creating the label when missing. Dry run by default.
- Repository reading without a checkout: file paths of the default branch tree and the text of one file, for the free diagnosis.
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
      authenticate.py     load_settings, load_app_settings, authenticate, authenticate_as_app
      app.py              issue_installation_token
      service.py          TransportGitHubClient, the protocol implementation
    transport/
      schema.py           GraphQLTransport and RestTransport protocols
      adapter.py          githubkit graphql and git data transport
      pulls.py            githubkit pull request and label transport
      files.py            githubkit tree and content transport
      app.py              githubkit GitHub App transport
      factory.py          the three transports over one client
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
    pullrequests/
      schema.py           PullRequestSummary and the page request
      enums.py            PullRequestState
      limits.py           branch prefix, page size, page cap
      identify.py         is_antibody_pull_request
      pages.py            page through pull requests until the window ends
      list.py             open, rejected and merged Antibody pull requests
    labels/
      names.py            antibody and antibody: sensitive
      defaults.py         colors and descriptions
      schema.py           label request, creation and attachment
      ensure.py           create the label when missing
      add.py              add_label, dry run by default
    files/
      tree.py             file paths of the default branch
      read.py             text of one file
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

- githubkit (`transport/adapter.py` only), tenacity (`pagination`), structlog.

## Done when

Collection works against a real public repo with a token; pagination and rate limits are handled. See [plan.md](../../documentation/plan.md).
