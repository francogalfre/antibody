import asyncio
import os
from pathlib import Path
from typing import Annotated

import typer

from antibody.action.steps.agent.key import export_model_key
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider
from antibody.evals.cli.roles import select_roles_from_environment
from antibody.evals.fixture.limits import FIXTURES_DIRECTORY
from antibody.evals.fixture.names import list_fixture_directories
from antibody.evals.report.render import render_agent_table, render_grouping_table
from antibody.evals.report.write import write_report_json
from antibody.evals.run.fixtures import run_agent_on_fixtures, run_grouping_on_fixtures
from antibody.evals.run.limits import DEFAULT_GROUPS_PER_FIXTURE
from antibody.evals.run.schema import AgentReport, AgentRunRequest
from antibody.sources.grouping.embed import FastEmbedEmbedder

MODEL_KEY_VARIABLE = "ANTIBODY_MODEL_KEY"

FixturesOption = Annotated[Path, typer.Option(help="Folder with one folder per fixture.")]
OutputOption = Annotated[Path | None, typer.Option(help="Write the report as JSON here.")]


def grouping(
    fixtures_directory: FixturesOption = FIXTURES_DIRECTORY, output: OutputOption = None
) -> None:
    """Measure the grouping against the expected problems. No model is called."""
    directories = list_fixture_directories(fixtures_directory)
    report = run_grouping_on_fixtures(directories, FastEmbedEmbedder())

    if output is not None:
        write_report_json(report, output)

    typer.echo(render_grouping_table(report))


def agent(
    budget_in_dollars: Annotated[
        float, typer.Option("--budget-in-dollars", min=0.01, help="Dollars each fixture may spend.")
    ],
    model_key: Annotated[str, typer.Option(envvar=MODEL_KEY_VARIABLE, help="Model gateway key.")],
    model_provider: Annotated[
        ModelProvider, typer.Option(envvar="ANTIBODY_MODEL_PROVIDER")
    ] = ModelProvider.OPENROUTER,
    model_preset: Annotated[
        ModelPreset, typer.Option(envvar="ANTIBODY_MODEL_PRESET")
    ] = ModelPreset.ECONOMY,
    output: OutputOption = None,
) -> None:
    """Run the engineer and the reviewer with a real model. This spends money, up to the budget."""
    export_model_key(model_provider, model_key, os.environ)

    request = AgentRunRequest(
        embedder=FastEmbedEmbedder(),
        roles=select_roles_from_environment(model_provider, model_preset),
        budget_in_dollars=budget_in_dollars,
        groups_per_fixture=DEFAULT_GROUPS_PER_FIXTURE,
    )
    directories = list_fixture_directories(FIXTURES_DIRECTORY)
    results = asyncio.run(run_agent_on_fixtures(directories, request))

    report = AgentReport(
        model_provider=model_provider,
        model_preset=model_preset,
        budget_in_dollars_per_fixture=budget_in_dollars,
        results=results,
    )

    if output is not None:
        write_report_json(report, output)

    typer.echo(render_agent_table(report))
