<a id="readme-top"></a>

[![Python][python-shield]][python-url]
[![Pydantic][pydantic-shield]][pydantic-url]
[![TypeScript][typescript-shield]][typescript-url]
[![Bun][bun-shield]][bun-url]
[![GitHub Actions][actions-shield]][actions-url]

<br />
<div align="center">
  <img src="branding/banner/banner.webp" alt="A giant stone antibody Y rising over a red field of smaller Ys" width="100%">

  <p align="center">
    <br />
    <br />
    <a href="documentation">Explore the documentation »</a>
  </p>
</div>

## The problem

The same review comments keep coming back. A bot flags the same mistake on every PR, a reviewer repeats the same advice every week, CI fails the same way on three branches. The code gets fixed each time, but the rules your AI coding agents read never change.

## The solution

**antibody** is a web app and a GitHub Action that improve your repository's AI harness. It reads the review comments and CI failures your repository keeps getting, groups the ones that repeat, and opens small pull requests so the same comments stop coming back. It never merges and never touches product code.

The harness is everything around the model: types and structure, lint rules, verification commands, hooks and CI checks, repository skills, instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursor`, `.pi`), and reviewer bot configuration. Antibody prefers the strongest fix that works: a lint rule beats a skill, a skill beats a line in `AGENTS.md`.

## How it works

1. Sign in with GitHub, see your repositories with the tools Antibody detects, and get a free diagnosis.
2. Press "Add Antibody". A setup pull request adds the workflow and `.antibody/config.yml`, and the first run builds the initial harness.
3. Every few days the engine runs in your CI. A cheap model reads new comments, local embeddings group what repeats, and a stronger engineer agent picks the smallest fix with your repository checked out.
4. A reviewer from another model family reviews the patch. An optional trial runs your own coding agent before and after.
5. One pull request per topic, with the original comments linked as evidence. Later runs measure whether the comment stopped.

Your source code never leaves your CI. Models run with your own OpenRouter or Vercel AI Gateway key.

Read more in [context](documentation/context.md), [agent](documentation/agent.md) and [security](documentation/security.md).

## License

[MIT](LICENSE). Contributions: [CONTRIBUTING.md](CONTRIBUTING.md).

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
