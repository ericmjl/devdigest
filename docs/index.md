# devdigest

**Transform your development activity into intelligent summaries using natural language.**

devdigest is a CLI tool that analyzes your git commits, pull requests, issues, and GitHub activity to generate structured summaries. Ask questions like "what did I do since Monday" or "show me last week's accomplishments" and get intelligent, contextual responses powered by LLMs.

## Why devdigest?

- **Natural Language Queries**: Ask questions in plain English instead of memorizing complex git commands
- **Multiple Data Sources**: Combines local git repositories and GitHub API data for comprehensive insights
- **Intelligent Summaries**: Uses AI to understand context and generate meaningful narratives
- **Multiple Templates**: Get daily digests, weekly summaries, project focus reports, and accomplishment highlights
- **Calendar Aware**: Understands "last week" as Monday-Sunday, not just "last 7 days"

## Prerequisites

Before installing devdigest, ensure you have:

- **Git** - For accessing local repository data
- **GitHub CLI (`gh`)** - For GitHub API access (install from [cli.github.com](https://cli.github.com))

## Quick Installation

```bash
# Install devdigest using uv tool
uv tool install devdigest
```

## Authentication Setup

devdigest needs access to your GitHub data. Set up GitHub CLI authentication:

```bash
# Authenticate with GitHub
gh auth login

# Verify authentication
gh auth status
```

## Your First Query

Try this simple example to see devdigest in action:

```bash
devdigest chat "what did I do today"
```

You should see a summary of your development activity for today, including commits, pull requests, and issues you've worked on.

## Next Steps

- **[Quickstart Guide](quickstart.md)** - Complete step-by-step tutorial
- **[Configuration](configuration.md)** - Set up repositories and customize settings
- **[Templates](templates.md)** - Learn about different summary types
- **[Query Examples](queries.md)** - Discover advanced query patterns

## Example Output

Here's what a typical devdigest response looks like:

```
## Development Activity Summary

**Time Period:** 2024-01-15 to 2024-01-15

### Today's Highlights
- Made 3 commits to improve query parsing
- Created pull request #42: "Add calendar week support"
- Closed issue #15: "Fix date range parsing bug"
- Reviewed 2 pull requests from team members

### Key Repositories
- devdigest (main project)
- llamabot (dependency updates)

### Summary
Today focused on enhancing the query parser with better calendar week awareness and fixing date range parsing issues. Made good progress on natural language query improvements.
```

---

**Ready to get started?** Check out our [Quickstart Guide](quickstart.md) for a complete walkthrough!
