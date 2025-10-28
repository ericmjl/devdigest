# Quickstart Guide

This guide will walk you through setting up devdigest and running your first query. By the end, you'll have successfully generated a summary of your development activity.

## Prerequisites Check

Before we start, make sure you have the required tools installed:

```bash
# Check if Git is installed
git --version

# Check if GitHub CLI is installed
gh --version
```

If any of these commands fail, install the missing tools:
- **Git**: Download from [git-scm.com](https://git-scm.com)
- **GitHub CLI**: Download from [cli.github.com](https://cli.github.com)

## Step 1: Install devdigest

```bash
# Install devdigest using uv tool
uv tool install devdigest
```

## Step 2: Set Up GitHub Authentication

devdigest needs access to your GitHub data. Authenticate with GitHub CLI:

```bash
# Authenticate with GitHub (follow the prompts)
gh auth login

# Verify authentication is working
gh auth status
```

You should see output like:
```
github.com
  ✓ Logged in to github.com as your-username (oauth_token)
  ✓ Git operations for github.com configured to use https protocol.
```

## Step 3: Configure devdigest

Set up your workspace directory (where your git repositories are located):

```bash
# Set your workspace directory
devdigest config --set-workspace ~/your-workspace

# Show current configuration
devdigest config --show
```

You should see output like:
```
Current configuration:
  Default model: gpt-4.1
  API base: None
  Default repos: []
  Workspace dir: /Users/your-username/your-workspace
  GitHub username: your-username
  Output format: text
  Config file: /Users/your-username/.devdigest/config.yaml
```

## Step 4: Run Your First Query

Now let's try your first query:

```bash
devdigest chat "what did I do today"
```

### What to Expect

You should see output similar to this:

```
## Development Activity Summary

**Time Period:** 2024-01-15 to 2024-01-15

### Today's Highlights
- Made 2 commits to improve documentation
- Created pull request #15: "Add quickstart guide"
- Closed issue #8: "Fix installation instructions"

### Key Repositories
- devdigest (documentation improvements)
- my-project (feature development)

### Summary
Today focused on improving project documentation, with significant progress on the quickstart guide and resolving installation issues.
```

## Step 5: Try Different Time Ranges

Now that you have devdigest working, try different time ranges:

```bash
# Yesterday's activity
devdigest chat "what did I do yesterday"

# This week's work
devdigest chat "show me this week's activity"

# Last week's accomplishments
devdigest chat "what did I accomplish last week"

# Since Monday
devdigest chat "what have I done since Monday"
```

## Step 6: Explore Different Templates

devdigest automatically selects templates based on time range, but you can also specify them:

```bash
# Force a daily template
devdigest chat "today's work" --template daily

# Force a weekly template
devdigest chat "this week's progress" --template weekly

# Get an accomplishments summary
devdigest chat "what did I achieve this month" --template accomplishments
```

## Step 7: Query Specific Repositories

If you have multiple repositories, you can focus on specific ones:

```bash
# Activity in a specific repository
devdigest chat "what did I do in the devdigest project today"

# Activity across multiple repositories
devdigest chat "show me commits in my-project and other-project this week"
```

## Troubleshooting Common Issues

### "No activity found"
This usually means:
- No commits/PRs/issues in the specified time range
- Repository not found in your workspace
- GitHub authentication issues

Try:
```bash
# Check your configuration
devdigest config --show

# Validate your setup
devdigest config --validate

# Try a broader time range
devdigest chat "what did I do this month"
```

### "GitHub authentication failed"
```bash
# Re-authenticate with GitHub
gh auth login

# Check authentication status
gh auth status
```

### "Repository not found"
Make sure your workspace directory contains git repositories:
```bash
# Check if your workspace has git repos
ls -la ~/your-workspace/*/.git

# Or discover repositories in your workspace
devdigest config --validate
```

## Next Steps

Congratulations! You've successfully set up devdigest and run your first queries. Here's what to explore next:

- **[Configuration Guide](configuration.md)** - Learn about all configuration options
- **[Templates Guide](templates.md)** - Understand the different summary types
- **[Query Examples](queries.md)** - Discover advanced query patterns
- **[Troubleshooting](troubleshooting.md)** - Solutions for common issues

## Quick Reference

Here are the most common commands you'll use:

```bash
# Basic queries
devdigest chat "what did I do today"
devdigest chat "show me yesterday's commits"
devdigest chat "this week's activity"

# With specific templates
devdigest chat "today's work" --template daily
devdigest chat "accomplishments" --template accomplishments

# Configuration
devdigest config --show
devdigest config --set-workspace ~/my-workspace
devdigest config --validate
```

You're now ready to use devdigest effectively! 🎉
