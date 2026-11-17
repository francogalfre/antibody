# Security policy

## Supported versions

Antibody is pre-release. Only the latest commit on `main` is supported. Once versions are tagged, the latest minor release will be supported.

## Reporting a vulnerability

Do not open a public issue or pull request.

Report privately through GitHub: open the repository's **Security** tab, then **Report a vulnerability** (private vulnerability reporting, also reachable as security advisories). Only the maintainers can see the report.

## What to include

- A description of the issue and its impact.
- Steps to reproduce, or a proof of concept.
- The affected commit, version or workflow.
- Any suggested fix, if you have one.

Do not include real secrets. If you found a leaked credential, say where, and revoke it.

## What to expect

- Acknowledgement within 3 business days.
- An initial assessment within 7 days.
- Updates at least every 14 days until resolved.
- Credit in the advisory if you want it.

Please give us a reasonable time to fix the issue before any public disclosure.

## Scope

In scope: the Antibody Action, its workflows, the write allowlist, the three-job split, and anything that lets untrusted PR text reach a secret or a write. The threat model is in [documentation/security.md](./documentation/security.md).

Out of scope: vulnerabilities in third-party services or in a repository that uses Antibody and is not caused by Antibody.
