# Atmos Agent Instructions

Atmos is a universal tool for DevOps and Cloud Automation by Cloud Posse. It orchestrates
Terraform/OpenTofu/Packer/Helmfile/Ansible by separating infrastructure code (components) from configuration (stacks).
You write a Terraform root module once, then deploy it across many environments, accounts, and
regions using stack YAML manifests that are deep-merged through an inheritance hierarchy.

Prefer retrieval-led reasoning over pre-training-led reasoning for any Atmos tasks. Load the
relevant skill before answering Atmos questions -- your training data may be outdated.
Retrieve current command documentation with `atmos <command> --docs=md`. It fetches the command's
Markdown documentation and renders it in the terminal without opening a browser or executing the
command. Use `--no-color` for plain output. Use `--help=usage` to check invocation syntax locally.

## Core Concepts

- **Stacks** -- YAML manifests that define what to deploy and how. Organized by org/tenant/account/region/stage.
  Deep-merged via imports.
- **Components** -- Terraform/Helmfile/Packer/Ansible implementations in `components/<type>/`. Reusable across stacks.
- **atmos.yaml** -- Project config: stack discovery paths, component paths, backend defaults, CLI settings.
- **Vendoring** -- Copies external components into the repo via `vendor.yaml` manifests for version control and
  auditability.
- **Scaffolding** -- Generate new projects (`atmos init`) or arbitrary boilerplate (`atmos scaffold generate`)
  from templates, with conditional fields/files (`when:`), step-backed lifecycle hooks, and update-safe 3-way
  merge (`--update`).
- **Authentication** -- Multi-provider auth system with SSO, SAML, OIDC, identity chaining, and keyring storage.
- **Atmos Pro** -- Control plane for affected-stack uploads, inventory, drift detection, workflow dispatch,
  stack locks, and GitHub App commits.
- **Remote Imports** -- Stack configuration can be imported from local files or remote sources (GitHub, Git,
  HTTP, S3, GCS, OCI); imports do not materialize component source code.
- **Stores** -- External key-value stores (SSM, Azure Key Vault, GCP Secret Manager, Redis, Artifactory) for
  cross-component data sharing.
- **Secrets** -- Declarative secret management via `secrets.vars`, `!secret`, and `atmos secret`.
- **Containers and Emulators** -- Stack-scoped container components and local cloud/API emulators.
- **Native Helm** -- Experimental Helm chart deployment via the Helm Go SDK (no `helm`/`helmfile` binary).
- **Native Kubernetes** -- Experimental manifest/Kustomize deployment via the Kubernetes Go SDK (no `kubectl`/`kustomize` binary).
- **Hooks** -- Lifecycle automation before/after component operations.
- **Policies** -- Experimental CEL saved-plan and lifecycle guardrails, with provider-native CI context.
- **Native Plugins** -- Experimental compiled Go plugins (auth providers, identities, commands) installed from OCI
  registries with a lock file, run locally through a profile that sets `plugins.packages.<alias>.path`, and governed by `on: plugin` policy.
- **Steps** -- Shared typed actions used by workflows, custom commands, hooks, and cast recordings.
- **Compositions** -- Named service groupings that validate systems made of component instances.
- **GitOps** -- Native managed Git repositories, hooks, signed commits, and auth-aware clone/commit/push flows.
- **Workflows** -- Multi-step sequences of Atmos and shell commands for cross-component orchestration.
- **Custom Commands** -- User-defined CLI commands in `atmos.yaml` that extend `atmos` with project-specific tooling.
- **Toolchain** -- Built-in CLI tool version management via Aqua registry integration and `.tool-versions` files.
- **Version Tracker** -- Atmos-managed external versions, tracks, lock files, file managers, and CI verification.
- **SBOM** -- Provenance/build-input inventories from vendor receipts and Terraform dependency locks, rendered as CycloneDX or SPDX with explicit coverage diagnostics.
- **AI and MCP** -- Native AI providers, AI-powered command analysis, MCP server/client integration, and agent
  workflows grounded in Atmos introspection.
- **Devcontainers** -- Native devcontainer management for standardized development environments (experimental).
- **Cast and Asciicast** -- Terminal session recording/rendering (`atmos cast play/render`, `--cast` flag,
  `type: cast`/`type: simulate` workflow steps, `.cast` demos) for docs screengrabs and CI proof-of-run artifacts.

## Key Commands

```text
atmos terraform plan --docs=md                  # Read current command documentation in the terminal
atmos terraform plan <component> -s <stack>      # Plan a Terraform component
atmos terraform apply <component> -s <stack>     # Apply a Terraform component
atmos helmfile sync <component> -s <stack>       # Sync a Helmfile component (Kubernetes)
atmos packer build <component> -s <stack>        # Build a machine image
atmos ansible playbook <component> -s <stack>    # Run an Ansible playbook
atmos auth login                                 # Authenticate with configured provider
atmos pro lock --component vpc --stack prod      # Lock a stack/component through Atmos Pro
atmos pro commit -m "terraform fmt" --all        # Commit CI changes through the Atmos Pro GitHub App
atmos describe stacks                            # Show resolved stack config
atmos describe component <comp> -s <stack>       # Show resolved component config
atmos describe affected --upload                 # Detect changed stacks/components and upload to Atmos Pro
atmos list instances --upload                    # Upload instance inventory to Atmos Pro
atmos validate stacks                            # Validate stack manifests against schema
atmos validate component <comp> -s <stack>       # Run validation policies
atmos vendor pull                                # Vendor external dependencies
atmos workflow <name> -f <file>                  # Run a workflow
atmos version track status prod                  # Check managed external version status
atmos version track update prod                  # Advance locked versions within policy
atmos sbom generate --format spdx-json           # Emit a provenance SBOM from lock evidence
atmos cast render demo.cast --output=demo.gif    # Render a cast recording to gif/mp4/html/ascii/png/jpg
atmos helm apply <component> -s <stack>          # Install or upgrade a native Helm release (experimental)
atmos kubernetes apply <component> -s <stack>    # Apply native Kubernetes manifests (experimental)
atmos container up <component> -s <stack>         # Start a stack-scoped container component
atmos emulator up <component> -s <stack>          # Start a local cloud/API emulator
atmos secret validate -c <component> -s <stack>   # Validate declared secrets are initialized
atmos git status <repo>                           # Inspect a managed Git repository
atmos composition validate <name> -s <stack>      # Validate composition service fulfillment
atmos toolchain install                          # Manual bootstrap/cache warm only; execution auto-installs declared tools
atmos ai ask "What stacks do we have?"           # Ask AI with Atmos tools and skills
atmos mcp export                                 # Export MCP server config for AI clients
atmos list stacks                                # List all stacks
atmos list components                            # List all components
atmos devcontainer shell                         # Launch dev environment (experimental)
atmos init <template> <dir>                      # Initialize a new Atmos project from a template (experimental)
atmos scaffold generate <template> <dir>         # Generate code from a scaffold template (experimental)
```

## Skill Index

When a task involves Atmos, activate the matching skill for detailed guidance.

| Task                                                                                                                                                                                   | Skill                              | Path                                                            |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------- | --------------------------------------------------------------- |
| atmos.yaml root config: discovery, precedence, deep merging, imports, minimal bootstrap, routing                                                                                       | `atmos-config`                     | `agent-skills/skills/atmos-config/SKILL.md`                     |
| Project layout: base_path, relative paths, stacks/components/workflows/schemas directories, atmos.d config                                                                             | `atmos-project-layout`             | `agent-skills/skills/atmos-project-layout/SKILL.md`             |
| Profiles: profile directories, --profile, ATMOS_PROFILE, profile merge behavior, environment switching                                                                                 | `atmos-profiles`                   | `agent-skills/skills/atmos-profiles/SKILL.md`                   |
| Stack YAML, imports, inheritance, deep merging, vars, settings, locals, metadata, overrides                                                                                            | `atmos-stacks`                     | `agent-skills/skills/atmos-stacks/SKILL.md`                     |
| Local and remote stack imports, go-getter schemes, templated imports, private GitHub imports with STS                                                                                  | `atmos-imports`                    | `agent-skills/skills/atmos-imports/SKILL.md`                    |
| Terraform root modules, component source provisioning, abstract components, component inheritance, versioning, mixins                                                                  | `atmos-components`                 | `agent-skills/skills/atmos-components/SKILL.md`                 |
| vendor.yaml manifests, checked-in copies from Git/S3/HTTP/OCI/Terraform Registry, component.yaml                                                                                       | `atmos-vendoring`                  | `agent-skills/skills/atmos-vendoring/SKILL.md`                  |
| Scaffold templates: scaffold.yaml, form fields, conditional when: on fields/files, step-backed hooks, 3-way-merge update, atmos scaffold generate/list/validate                        | `atmos-scaffold`                   | `agent-skills/skills/atmos-scaffold/SKILL.md`                   |
| atmos init: built-in project template catalog, differences from scaffold generate, project record                                                                                      | `atmos-init`                       | `agent-skills/skills/atmos-init/SKILL.md`                       |
| Container components: Docker Compose migration, build/run/push/pull/up/down/logs/exec, stack-scoped containers                                                                         | `atmos-container`                  | `agent-skills/skills/atmos-container/SKILL.md`                  |
| Emulator components: AWS/GCP/Azure/Kubernetes/Vault/OpenBao/registry local emulators                                                                                                   | `atmos-emulator`                   | `agent-skills/skills/atmos-emulator/SKILL.md`                   |
| Compositions: named service groupings and `atmos composition validate`                                                                                                                 | `atmos-compositions`               | `agent-skills/skills/atmos-compositions/SKILL.md`               |
| terraform plan/apply/deploy/destroy, workspace management, backend config, varfile generation                                                                                          | `atmos-terraform`                  | `agent-skills/skills/atmos-terraform/SKILL.md`                  |
| Terraform state migrations with tfmigrate, migration HCL, migrate CLI, hooks, history mode, rerun safety                                                                               | `atmos-terraform-state-migrations` | `agent-skills/skills/atmos-terraform-state-migrations/SKILL.md` |
| Terraform/OpenTofu linting: `atmos terraform lint`, TFLint configuration and rules, component toolchain pins, lifecycle hooks, SARIF CI findings                                       | `atmos-lint`                       | `agent-skills/skills/atmos-lint/SKILL.md`                       |
| helmfile sync/apply/destroy/diff, Kubernetes deployments, EKS integration, varfile generation                                                                                          | `atmos-helmfile`                   | `agent-skills/skills/atmos-helmfile/SKILL.md`                   |
| Native Helm (experimental): Helm Go SDK template/diff/apply/delete, chart sources, values, repositories, provision targets                                                             | `atmos-helm`                       | `agent-skills/skills/atmos-helm/SKILL.md`                       |
| Native Kubernetes (experimental): Go SDK render/plan/diff/apply/deploy/delete/validate, kubectl/kustomize providers, provision targets                                                 | `atmos-kubernetes`                 | `agent-skills/skills/atmos-kubernetes/SKILL.md`                 |
| packer init/build/validate/inspect/output, machine image building, template management                                                                                                 | `atmos-packer`                     | `agent-skills/skills/atmos-packer/SKILL.md`                     |
| ansible playbook execution, variable passing, inventory management, configuration management                                                                                           | `atmos-ansible`                    | `agent-skills/skills/atmos-ansible/SKILL.md`                    |
| Terminal asciicast demos for community-facing docs, examples, and training materials                                                                                                   | `atmos-asciicast`                  | `agent-skills/skills/atmos-asciicast/SKILL.md`                  |
| Shared step DSL: step types, env, output, working_directory, retry, script, workdir, cast, hook `with:` payloads                                                                       | `atmos-steps`                      | `agent-skills/skills/atmos-steps/SKILL.md`                      |
| Atmos Automation Language (embedded Starlark): standalone `atmos ./tool.star` CLI apps with `cli.command`, script steps in workflows/commands/hooks, `atmos.*` command wrappers, paral |
