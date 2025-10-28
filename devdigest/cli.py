"""CLI for devdigest - development activity summarization tool."""

from pathlib import Path
from typing import Optional

import typer
from loguru import logger

from .agent import create_devdigest_bot
from .collectors import validate_github_auth
from .config import config_manager, get_config, update_config

app = typer.Typer()


@app.command()
def chat(
    query: str = typer.Argument(
        ..., help="Natural language query about your development activity"
    ),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="LLM model to use"),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose output"
    ),
):
    """Chat with DevDigest about your development activity.

    Examples:
        devdigest chat "what did I do last week"
        devdigest chat "show me my recent commits in llamabot"
        devdigest chat "what PRs did I review this month"
        devdigest chat "summarize my activity in the devdigest project"
    """
    try:
        if verbose:
            typer.echo("Initializing DevDigest AgentBot...")

        # Create the AgentBot
        bot = create_devdigest_bot(model)

        if verbose:
            typer.echo("Processing your query...")

        # Get response from the bot
        response = bot(query)

        # Display the response
        typer.echo(response.content if hasattr(response, "content") else str(response))

    except Exception as e:
        logger.error(f"CLI error: {e}")
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def summarize(
    query: str = typer.Argument(
        ..., help="Natural language query for development activity"
    ),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output file path"
    ),
    format: str = typer.Option(
        "text", "--format", "-f", help="Output format: text or markdown"
    ),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="LLM model to use"),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose output"
    ),
):
    """Generate a summary of development activity (legacy command - use 'chat' instead).

    This command is kept for backward compatibility but 'chat' is recommended.
    """
    try:
        if verbose:
            typer.echo("Initializing DevDigest AgentBot...")

        # Create the AgentBot
        bot = create_devdigest_bot(model)

        if verbose:
            typer.echo("Processing your query...")

        # Get response from the bot
        response = bot(query)

        # Format the response
        if format == "markdown":
            content = (
                response.content if hasattr(response, "content") else str(response)
            )
            output_text = f"# Development Activity Summary\n\n{content}"
        else:
            output_text = (
                response.content if hasattr(response, "content") else str(response)
            )

        if output:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w") as f:
                f.write(output_text)
            typer.echo(f"Summary saved to {output_path}")
        else:
            typer.echo(output_text)

    except Exception as e:
        logger.error(f"CLI error: {e}")
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def config(
    show: bool = typer.Option(False, "--show", "-s", help="Show current configuration"),
    set_model: Optional[str] = typer.Option(
        None, "--set-model", help="Set default LLM model"
    ),
    set_api_base: Optional[str] = typer.Option(
        None, "--set-api-base", help="Set custom API base URL for LLM provider"
    ),
    set_repos: Optional[str] = typer.Option(
        None, "--set-repos", help="Set default repositories (comma-separated)"
    ),
    set_workspace: Optional[str] = typer.Option(
        None, "--set-workspace", help="Set workspace directory"
    ),
    set_github_token: Optional[str] = typer.Option(
        None, "--set-github-token", help="Set GitHub token"
    ),
    set_output_format: Optional[str] = typer.Option(
        None, "--set-output-format", help="Set default output format"
    ),
    validate: bool = typer.Option(False, "--validate", help="Validate configuration"),
):
    """Manage devdigest configuration.

    Examples:
        devdigest config --show
        devdigest config --set-model gpt-4o
        devdigest config --set-repos ~/project1,~/project2
        devdigest config --set-workspace ~/workspace
    """
    try:
        if show:
            config = get_config()
            typer.echo("Current configuration:")
            typer.echo(f"  Default model: {config.default_model}")
            typer.echo(f"  API base: {config.api_base}")
            typer.echo(f"  Default repos: {config.default_repos}")
            typer.echo(f"  Workspace dir: {config.workspace_dir}")
            typer.echo(f"  GitHub username: {config.github_username}")
            typer.echo(f"  Output format: {config.default_output_format}")
            typer.echo(f"  Config file: {config_manager.config_path}")

        # Update configuration
        updates = {}
        if set_model:
            updates["default_model"] = set_model
        if set_api_base:
            updates["api_base"] = set_api_base
        if set_repos:
            repo_list = [repo.strip() for repo in set_repos.split(",") if repo.strip()]
            updates["default_repos"] = repo_list
        if set_workspace:
            updates["workspace_dir"] = set_workspace
        if set_github_token:
            updates["github_token"] = set_github_token
        if set_output_format:
            updates["default_output_format"] = set_output_format

        if updates:
            update_config(**updates)
            typer.echo("Configuration updated successfully")

        if validate:
            config = get_config()
            typer.echo("Validating configuration...")

            # Validate git repositories
            from .collectors import discover_repositories, is_git_repository

            valid_repos = []
            for repo in config.default_repos:
                if is_git_repository(repo):
                    valid_repos.append(repo)
                else:
                    typer.echo(f"Warning: {repo} is not a valid git repository")

            if valid_repos:
                typer.echo(f"Valid git repositories: {len(valid_repos)}")

            # Validate GitHub authentication
            if validate_github_auth():
                typer.echo("GitHub authentication: OK")
            else:
                typer.echo("GitHub authentication: Failed")

            # Validate workspace
            if config.workspace_dir:
                workspace_path = Path(config.workspace_dir)
                if workspace_path.exists():
                    discovered_repos = discover_repositories(config.workspace_dir)
                    typer.echo(
                        f"Discovered {len(discovered_repos)} repositories in workspace"
                    )
                else:
                    typer.echo(
                        f"Warning: Workspace directory {config.workspace_dir} "
                        f"does not exist"
                    )

            typer.echo("Configuration validation complete")

    except Exception as e:
        logger.error(f"CLI error: {e}")
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
