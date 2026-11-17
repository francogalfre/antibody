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

The same review comments keep coming back. A bot flags the same mistake on every PR, a reviewer repeats the same advice every week, CI fails the same way on three branches. The code gets fixed each time, but the rules your AI coding agents read never change.

## The solution

**antibody** is a GitHub Action that runs every few days and opens pull requests that improve your repository's AI harness: `AGENTS.md`, `CLAUDE.md`, rules, skills and reviewer bot configs. It reads comments from bots, humans and CI, finds what repeats, and proposes the smallest fix with the original comments linked as evidence. It never merges and never touches source code.

## How it works

1. Collect new reviews, comments and CI failures since the last run, with no LLM.
2. Group repeated problems with local embeddings, with no LLM.
3. An agent picks the smallest fix per group and a critic reviews it.
4. Open one pull request per topic. Later runs measure if the comment stopped.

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
