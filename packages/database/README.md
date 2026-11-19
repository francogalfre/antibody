# database

Web phase. The Drizzle schema, migrations and row level security for the dashboard database (Postgres with pgvector).

## Responsibilities

- Users, organizations, memberships, installations, repositories, runs, problems, problem evidence links, pull requests, measurements, embeddings (`vector(384)`), settings and the encrypted model keys.
- Row level security by organization on every tenant table, enabled and forced, tested in CI.
- Envelope encryption of keys: a fresh AES-256-GCM data key per key, wrapped by a KMS key behind the `KeyWrapper` interface (AWS KMS in production, a local root key in development and tests). Every wrap and unwrap carries an `EncryptionContext` (organization id and provider), sent to KMS as its encryption context, so a wrapped key cannot be unwrapped for another organization. `KEY_WRAPPER=local` is refused when `NODE_ENV` is `production`.
- A mirror of what lives in the repository. The repository is the source of truth and the database can be rebuilt from it.

## Never

- Store source code or full comment text. Problems keep a label written by the agent, counts, and evidence as comment ids and URLs only.
- Hold a plain model key, or expose more than its last 4 characters.
- Be reachable from the Action. The Action talks to the web app API only.
- Redefine a contract type. Enum values and the detected tools shape come from `@antibody/contracts`.

## Layout

```text
packages/database/
  drizzle.config.ts
  migrations/         0000 pgvector, 0001 tables and policies (generated), 0002 FORCE ROW LEVEL SECURITY, 0003 authentication tables, 0004 repository default branch
  src/
    environment/      the only reader of process.env: DATABASE_URL and the key wrapper settings
    schema/           one file per table, enums.ts builds Postgres enums from the contracts Zod
    policies/         the organization isolation policy
    client/           connectDatabase and runWithinOrganization
    keys/             encryptApiKey, decryptApiKey, local and AWS KMS wrappers
    tools/            parseDetectedTools, validates stored tools with the contracts Zod
  tests/              bun test against PGlite, no Docker
```

## Row level security

Every tenant table carries `organization_id` and a policy comparing it with `current_setting('app.organization_id')`. `organizations` compares its own `id`. Run every query through `runWithinOrganization(database, organizationId, callback)`: it opens a transaction, sets the setting locally and runs the callback. Without the setting a query sees no rows. Deleting an organization cascades to every row it owns.

The application must connect as a role that is neither superuser nor `BYPASSRLS`. Migrations create no roles: grant `SELECT, INSERT, UPDATE, DELETE` on the tables to the application role. `users` has no organization and no policy.

The Better Auth tables (`users`, `sessions`, `accounts`, `verifications`) are not tenant tables and carry no RLS. A person signs in before any organization is known and can belong to several, so these rows have no `organization_id` to compare. The application is their only reader and writer, and the OAuth tokens in `accounts` are encrypted at rest by Better Auth (`account.encryptOAuthTokens`).

## Environment

| variable                       | when                        |
| ------------------------------ | --------------------------- |
| `DATABASE_URL`                 | always                      |
| `KEY_WRAPPER`                  | `local` or `aws`            |
| `LOCAL_ROOT_KEY`               | `local`: 32 bytes as base64 |
| `AWS_REGION`, `AWS_KMS_KEY_ID` | `aws`                       |

## Commands

- `bun run migration:generate` creates a migration from the schema (needs `DATABASE_URL` for the config only).
- `bun run migration:migrate` applies migrations.
- `bun run test` runs the suite on PGlite with its pgvector extension.

## Depends on

- Drizzle, postgres.js, `@aws-sdk/client-kms`, zod, `@antibody/contracts` and `@antibody/configuration`.

## Done when

Migrations apply cleanly, isolation between organizations is tested, and keys round trip through encryption. See phase 5 in [plan.md](../../documentation/plan.md).
