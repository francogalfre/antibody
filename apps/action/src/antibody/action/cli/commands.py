import asyncio
import sys
from pathlib import Path
from typing import Annotated

import structlog
import typer
from pydantic import SecretStr

from antibody.action.cli.context import build_step_context
from antibody.action.cli.directory import build_default_output_directory
from antibody.action.cli.documents import build_dry_run_documents
from antibody.action.cli.render import render_outcome
from antibody.action.cli.save import save_dry_run_documents
from antibody.action.connection.connect import connect_with_token
from antibody.action.diagnosis.run import diagnose_repository
from antibody.action.oidc.transport import HttpxTransport
from antibody.action.pipeline import run_pipeline
from antibody.action.scan.render import render_scan_report
from antibody.action.scan.run import scan_repository
from antibody.action.steps.clock import read_current_time
from antibody.action.steps.dispatch import execute_step
from antibody.action.steps.enums import StepName
from antibody.action.steps.publish.identity.connect import connect_for_publish
from antibody.action.steps.publish.schema import PublishOutcome
from antibody.action.steps.schema import PipelineTools
from antibody.sources.grouping.embed import FastEmbedEmbedder

RepositoryOption = Annotated[str, typer.Option(help="Repository as owner/name.")]
TokenOption = Annotated[str, typer.Option(envvar="GITHUB_TOKEN", help="GitHub token.")]
OutputDirectoryOption = Annotated[
    Path | None,
    typer.Option(
        envvar="ANTIBODY_DRYRUN_DIRECTORY",
        help="Where a dry run saves pull-request.md. Default: next to the checkout.",
    ),
]

logger = structlog.get_logger()


def scan(repository: RepositoryOption, token: TokenOption) -> None:
    """Print the ranked recurring problems of a repository. No model is called."""
    client = connect_with_token(SecretStr(token))
    groups = asyncio.run(
        scan_repository(client, repository, read_current_time(), FastEmbedEmbedder())
    )

    typer.echo(render_scan_report(repository, groups))


def diagnose(repository: RepositoryOption, token: TokenOption) -> None:
    """Print the harness audit and the top problems as Diagnosis JSON. No model is called."""
    client = connect_with_token(SecretStr(token))
    diagnosis = asyncio.run(
        diagnose_repository(client, repository, read_current_time(), FastEmbedEmbedder())
    )

    typer.echo(diagnosis.model_dump_json(indent=2))


async def run_locally(*, is_dry_run: bool, output_directory: Path | None = None) -> PublishOutcome:
    """Run the pipeline with the read token, and the app token for the writes of a real run.

    A dry run also saves every proposed pull request as a pull-request.md with its diff.
    """
    context = build_step_context()
    transport = HttpxTransport()
    client = connect_with_token(context.environment.github_token)
    publish_client = (
        None if is_dry_run else await connect_for_publish(context, transport, sys.stdout)
    )
    tools = PipelineTools(client, transport, FastEmbedEmbedder(), publish_client=publish_client)

    outcome = await run_pipeline(context, tools, is_dry_run=is_dry_run)

    if is_dry_run:
        directory = output_directory or build_default_output_directory(context.environment)
        paths = save_dry_run_documents(
            build_dry_run_documents(outcome), context.checkout_directory, directory
        )
        logger.info("dry_run.saved", directory=str(directory), files=[str(path) for path in paths])

    return outcome


def run(
    *,
    dry_run: Annotated[bool, typer.Option(help="Never write to GitHub.")] = True,
    output_directory: OutputDirectoryOption = None,
) -> None:
    """Run the whole pipeline locally. A dry run prints the patches and saves them with diffs."""
    outcome = asyncio.run(run_locally(is_dry_run=dry_run, output_directory=output_directory))

    typer.echo(render_outcome(outcome))


def step(name: Annotated[StepName, typer.Argument(help="The workflow job to run.")]) -> None:
    """Run one job of the workflow. Used by the Docker action."""
    asyncio.run(execute_step(name, build_step_context()))
