# Configuration Guide

devdigest uses a flexible configuration system that combines YAML configuration files with environment variables. This guide covers all configuration options and common setup patterns.

## Configuration File Location

devdigest stores its configuration in:
```
~/.devdigest/config.yaml
```

The configuration directory is created automatically when you first run devdigest.

## Complete Configuration Example

Here's a complete example configuration file with all available options:

```yaml
# Model configuration
default_model: "gpt-4.1"
api_base: null  # Use default API endpoint

# Repository configuration
default_repos: []
workspace_dir: "/Users/username/workspace"

# GitHub configuration
github_token: null  # Will use GitHub CLI authentication
github_username: null  # Auto-detected from GitHub CLI

# Output configuration
default_output_format: "text"
output_dir: null  # Use current directory

# Query parsing configuration
max_retries: 3
temperature: 0.1
```

## Environment Variables

You can override any configuration option using environment variables:

### Model Configuration
- `DEVDIGEST_DEFAULT_MODEL` - Default LLM model to use
- `DEVDIGEST_API_BASE` - Custom API base URL for LLM provider

### Repository Configuration
- `DEVDIGEST_DEFAULT_REPOS` - Comma-separated list of repository paths
- `DEVDIGEST_WORKSPACE_DIR` - Directory to scan for git repositories

### GitHub Configuration
- `DEVDIGEST_GITHUB_TOKEN` - GitHub token for API access
- `DEVDIGEST_GITHUB_USERNAME` - GitHub username

### Output Configuration
- `DEVDIGEST_OUTPUT_DIR` - Default output directory

## CLI Configuration Commands

Use the `devdigest config` command to manage your configuration:

### View Current Configuration
```bash
devdigest config --show
```

Output:
```
Current configuration:
  Default model: gpt-4.1
  API base: None
  Default repos: []
  Workspace dir: /Users/username/workspace
  GitHub username: username
  Output format: text
  Config file: /Users/username/.devdigest/config.yaml
```

### Set Configuration Options
```bash
# Set default model
devdigest config --set-model gpt-4o

# Set custom API base (for local LLM servers)
devdigest config --set-api-base http://localhost:8000/v1

# Set workspace directory
devdigest config --set-workspace ~/my-projects

# Set default repositories
devdigest config --set-repos ~/project1,~/project2,~/project3

# Set GitHub token
devdigest config --set-github-token ghp_xxxxxxxxxxxx

# Set default output format
devdigest config --set-output-format markdown
```

### Validate Configuration
```bash
devdigest config --validate
```

This command checks:
- Git repository validity
- GitHub authentication status
- Workspace directory existence
- Repository discovery in workspace

## Common Configuration Patterns

### Single Repository Setup
For users working primarily on one project:

```bash
# Set your main project directory
devdigest config --set-workspace ~/my-main-project

# Or set it directly as a default repo
devdigest config --set-repos ~/my-main-project
```

### Multiple Repository Setup
For users working across multiple projects:

```bash
# Set workspace directory to scan for all repos
devdigest config --set-workspace ~/development

# Or specify individual repositories
devdigest config --set-repos ~/project1,~/project2,~/project3
```

### Workspace Discovery
The workspace directory automatically discovers git repositories:

```bash
# Set workspace directory
devdigest config --set-workspace ~/development

# Validate to see discovered repositories
devdigest config --validate
```

Output:
```
Validating configuration...
Valid git repositories: 5
Discovered 5 repositories in workspace
```

### Custom LLM Provider
For users using local or custom LLM providers:

```bash
# Set custom API base
devdigest config --set-api-base http://localhost:8000/v1

# Set model name
devdigest config --set-model llama-3.1-8b
```

### GitHub Authentication
devdigest uses GitHub CLI for authentication by default:

```bash
# Authenticate with GitHub CLI
gh auth login

# Verify authentication
gh auth status
```

If you prefer to use a personal access token:

```bash
# Set GitHub token directly
devdigest config --set-github-token ghp_xxxxxxxxxxxx

# Set GitHub username
devdigest config --set-github-username your-username
```

## Configuration Priority

Configuration options are applied in this order (later options override earlier ones):

1. **Default values** (hardcoded in the application)
2. **Configuration file** (`~/.devdigest/config.yaml`)
3. **Environment variables** (prefixed with `DEVDIGEST_`)

## Troubleshooting Configuration

### Configuration Not Found
If devdigest can't find your configuration:

```bash
# Check if config file exists
ls -la ~/.devdigest/config.yaml

# If it doesn't exist, create it by running any config command
devdigest config --show
```

### Invalid Repository Paths
If you get "repository not found" errors:

```bash
# Validate your configuration
devdigest config --validate

# Check if repositories exist
ls -la ~/your-workspace/*/.git
```

### GitHub Authentication Issues
If GitHub queries fail:

```bash
# Check GitHub CLI authentication
gh auth status

# Re-authenticate if needed
gh auth login

# Or set token manually
devdigest config --set-github-token your-token
```

### Model API Issues
If you get LLM API errors:

```bash
# Check your model configuration
devdigest config --show

# Try a different model
devdigest config --set-model gpt-3.5-turbo

# Check API base URL
devdigest config --set-api-base https://api.openai.com/v1
```

## Advanced Configuration

### Programmatic Configuration
You can also configure devdigest programmatically:

```python
from devdigest.config import update_config

# Update configuration
config = update_config(
    default_model="gpt-4o",
    workspace_dir="/path/to/workspace",
    default_output_format="markdown"
)
```

### Configuration File Editing
You can edit the configuration file directly:

```bash
# Open configuration file in your editor
code ~/.devdigest/config.yaml

# Or use any text editor
nano ~/.devdigest/config.yaml
```

## Best Practices

1. **Use workspace directory** for automatic repository discovery
2. **Set default model** to avoid specifying it in every query
3. **Use GitHub CLI authentication** for easier setup
4. **Validate configuration** regularly to catch issues early
5. **Use environment variables** for sensitive data like tokens
6. **Keep configuration simple** - start with defaults and customize as needed

## Next Steps

- **[Templates Guide](templates.md)** - Learn about different summary types
- **[Query Examples](queries.md)** - Discover advanced query patterns
- **[Troubleshooting](troubleshooting.md)** - Solutions for common issues
