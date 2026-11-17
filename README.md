<a id="readme-top"></a>

[![Python][python-shield]][python-url]
[![Pydantic][pydantic-shield]][pydantic-url]
[![TypeScript][typescript-shield]][typescript-url]
[![Bun][bun-shield]][bun-url]
[![GitHub Actions][actions-shield]][actions-url]

<br />
<div align="center">
  <img src="branding/banner.svg" alt="antibody banner" width="100%">

  <p align="center">
    <br />
    <br />
    <a href="documentation">Explore the documentation »</a>
  </p>
</div>

## The problem

The same review comments keep coming back. A bot flags the same mistake on every PR, a reviewer repeats the same advice every week, CI fails the same way on three branches. The code gets fixed each time, but the rules your AI coding agents read never change, so the next PR makes the same mistake.

## The solution

**antibody** is a GitHub Action that runs every few days and opens pull requests that improve your repository's AI harness: `AGENTS.md`, `CLAUDE.md`, rules, skills and reviewer bot configs. It reads the comments from bots, humans and CI, finds what repeats, and proposes the smallest fix, with the original comments linked as evidence. It never merges, never touches source code, and later checks whether the comment stopped.

## How it works

1. Collect new reviews, comments and CI failures since the last run. No LLM.
2. Group repeated problems with local embeddings. No LLM.
3. Read the current harness and the repo memory.
4. An agent picks the smallest fix per group, and a critic reviews it.
5. Open one pull request per topic with linked evidence.
6. In later runs, measure whether the comment stopped.

See [documentation/context.md](documentation/context.md) and [documentation/agent.md](documentation/agent.md).

## Quick start

Coming in the next phase:

```sh
uvx antibody scan --repository owner/name
uvx antibody run --dry-run
```

## Repository layout

```text
apps/            GitHub Action and CLI (Python), web app (TypeScript, later)
packages/        agent, sources, harness, memory, github, contracts, configuration
skills/          the setup-antibody skill
documentation/   the single source of truth
```

Full layout in [documentation/engineering.md](documentation/engineering.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [documentation](documentation) first.

## License

[MIT](LICENSE)

<!-- MARKDOWN LINKS & IMAGES -->

[python-shield]: https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/
[pydantic-shield]: https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white
[pydantic-url]: https://ai.pydantic.dev/
[typescript-shield]: https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white
[typescript-url]: https://www.typescriptlang.org/
[bun-shield]: https://img.shields.io/badge/Bun-000000?style=for-the-badge&logo=bun&logoColor=white
[bun-url]: https://bun.sh/
[actions-shield]: https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white
[actions-url]: https://github.com/features/actions
