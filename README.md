# devdigest

Summarize your dev log with LLMs (local and remote).

Made with ❤️ by Eric Ma (@ericmjl).

## Overview

devdigest is a CLI tool powered by llamabot that allows you to query your development activity using natural language. It parses queries like "what did I do since Monday" and generates structured summaries of your commits, pull requests, issues, and other development activities.

## Features

- **Natural Language Queries**: Ask questions like "what did I do since the beginning of the week"
- **Multiple Data Sources**: Collects data from local git repositories and GitHub API via `gh` CLI
- **Structured Summaries**: Uses llamabot's StructuredBot to generate consistent, structured output
- **Multiple Templates**: Daily digest, weekly summary, project focus, activity breakdown, and accomplishments
- **Flexible Configuration**: YAML config files with environment variable overrides
- **Multiple Output Formats**: Plain text and markdown output

## Installation

To get started:

```bash
# Install devdigest using uv tool
uv tool install devdigest
```

## Usage

### Basic Usage

```bash
# Generate a summary of activity since Monday
devdigest chat "what did I do since Monday"

# Show yesterday's commits
devdigest chat "show me yesterday's commits"

# Get last week's activity in markdown format
devdigest chat "last week's activity" --format markdown --output summary.md
```

### Configuration

```bash
# Show current configuration
devdigest config --show

# Set default model
devdigest config --set-model gpt-4o

# Set default repositories
devdigest config --set-repos ~/project1,~/project2

# Set workspace directory (will auto-discover git repos)
devdigest config --set-workspace ~/workspace

# Validate configuration
devdigest config --validate
```

### Advanced Usage

```bash
# Use specific template
devdigest chat "this week's work" --template weekly

# Query specific repositories
devdigest chat "recent activity" --repos ~/project1,~/project2

# Use different model
devdigest chat "what did I accomplish" --model gpt-3.5-turbo --template accomplishments
```

## Configuration

devdigest uses a YAML configuration file located at `~/.devdigest/config.yaml`. You can also use environment variables:

- `DEVDIGEST_DEFAULT_MODEL`: Default LLM model
- `DEVDIGEST_DEFAULT_REPOS`: Comma-separated list of repository paths
- `DEVDIGEST_WORKSPACE_DIR`: Directory to scan for git repositories
- `DEVDIGEST_GITHUB_TOKEN`: GitHub token for API access
- `DEVDIGEST_OUTPUT_DIR`: Default output directory

## Requirements

- Git repositories (local)
- GitHub CLI (`gh`) for GitHub data collection
- llamabot for LLM integration

## Architecture

The tool consists of several key components:

1. **Query Parser**: Uses StructuredBot to parse natural language into structured QueryIntent objects
2. **Data Collectors**:
   - GitCollector: Fetches local commit data using GitPython
   - GitHubCollector: Fetches GitHub data using `gh` CLI
3. **Summary Generator**: Uses StructuredBot to generate structured summaries
4. **CLI Interface**: Typer-based command-line interface

## Summary Templates

- **Daily Digest**: Commits, PRs reviewed/created, issues addressed today
- **Weekly Summary**: Aggregated stats, key achievements, repositories touched
- **Project Focus**: Activity grouped by repository/project
- **Activity Breakdown**: Categorized by type (commits, reviews, issues, comments)
- **Accomplishments**: High-level narrative of what was achieved

## Documentation

For comprehensive documentation, visit our [documentation site](https://ericmjl.github.io/devdigest):

- **[Getting Started](https://ericmjl.github.io/devdigest/quickstart/)** - Step-by-step tutorial
- **[Configuration](https://ericmjl.github.io/devdigest/configuration/)** - All configuration options
- **[Templates](https://ericmjl.github.io/devdigest/templates/)** - Understanding summary types
- **[Query Examples](https://ericmjl.github.io/devdigest/queries/)** - Advanced query patterns
- **[Troubleshooting](https://ericmjl.github.io/devdigest/troubleshooting/)** - Common issues and solutions

## Future Enhancements

- Support for GitLab, Bitbucket APIs
- Caching layer for API responses
- Interactive mode for query refinement
- Export to different formats (JSON, HTML)
- Scheduled digest emails
