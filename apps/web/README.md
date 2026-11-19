# web

The product's front door and control room. Landing, GitHub sign in, repository diagnosis, guided setup and the dashboard. Deployed on Vercel. It is not a workspace yet: no `package.json` exists until phase 5 of [plan.md](../../documentation/plan.md).

## Responsibilities

- Landing page that explains the product, with the dark cinematic mood of [design.md](../../documentation/design.md).
- GitHub sign in with Better Auth. A user sees a repository only while GitHub says they can read it.
- Repository list with detected tools and the free diagnosis from the harness audit.
- The "Add Antibody" button: opens the setup pull request with the workflow and `.antibody/config.yml`.
- Settings: model key (OpenRouter or Vercel AI Gateway), spending advice, frequency, trial on or off, the opt-in for anonymous aggregate statistics.
- Dashboard: recurring problems and whether they stopped, the reasoning behind each fix, links to the pull requests and original comments, cost per run.
- The API the Action reports to: validates `RunReport` against the contract, authenticated with GitHub OIDC.

## Never

- Hold source code or full comment text by default.
- Show a number without a link to its source: a pull request, a comment or a run.
- Write to a repository other than through the setup pull request.
- Import Python code. The only bridge is the generated Zod types.

## Layout

```text
apps/web/
  package.json            created when phase 5 starts
  README.md
  src/
    app/                  App Router routes: landing, repositories, settings, dashboard, api
    components/           shadcn/ui based components
    authentication/       Better Auth setup
    github/               installation and setup pull request
    reports/              RunReport intake and validation
```

## Depends on

- Next.js App Router, Tailwind v4, shadcn/ui, Better Auth.
- `@antibody/database`, `@antibody/contracts` and `@antibody/configuration`.

## Done when

A user can sign in, see a diagnosis, install Antibody and see the first run on the dashboard.
