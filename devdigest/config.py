"""Configuration management for devdigest."""

import os
from pathlib import Path
from typing import List, Optional

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load environment variables
load_dotenv()


class DevDigestConfig(BaseModel):
    """Configuration model for devdigest."""

    # Model configuration
    default_model: str = Field(
        default="gpt-4.1", description="Default LLM model to use"
    )
    api_base: Optional[str] = Field(
        default=None,
        description="Custom API base URL for LLM provider (None for litellm routing)",
    )

    # Repository configuration
    default_repos: List[str] = Field(
        default=[], description="Default repositories to monitor"
    )
    workspace_dir: Optional[str] = Field(
        default=None, description="Workspace directory to scan for repos"
    )

    # GitHub configuration
    github_token: Optional[str] = Field(
        default=None, description="GitHub token for API access"
    )
    github_username: Optional[str] = Field(default=None, description="GitHub username")

    # Output configuration
    default_output_format: str = Field(
        default="text", description="Default output format (text, markdown)"
    )
    output_dir: Optional[str] = Field(
        default=None, description="Default output directory"
    )

    # Query parsing configuration
    max_retries: int = Field(default=3, description="Maximum retries for query parsing")
    temperature: float = Field(default=0.1, description="Temperature for LLM queries")


class ConfigManager:
    """Manages devdigest configuration.

    Args:
        config_path: Path to config file. If None, uses default location.
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_dir = Path.home() / ".devdigest"
            config_dir.mkdir(exist_ok=True)
            self.config_path = config_dir / "config.yaml"
        else:
            self.config_path = Path(config_path)

        self._config: Optional[DevDigestConfig] = None

    def load_config(self) -> DevDigestConfig:
        """Load configuration from file and environment variables."""
        config_data = {}

        # Load from file if it exists
        if self.config_path.exists():
            with open(self.config_path, "r") as f:
                config_data = yaml.safe_load(f) or {}

        # Override with environment variables
        env_overrides = {
            "default_model": os.getenv("DEVDIGEST_DEFAULT_MODEL"),
            "api_base": os.getenv("DEVDIGEST_API_BASE"),
            "github_token": os.getenv("DEVDIGEST_GITHUB_TOKEN"),
            "github_username": os.getenv("DEVDIGEST_GITHUB_USERNAME"),
            "workspace_dir": os.getenv("DEVDIGEST_WORKSPACE_DIR"),
            "output_dir": os.getenv("DEVDIGEST_OUTPUT_DIR"),
        }

        # Add non-None environment variables
        for key, value in env_overrides.items():
            if value is not None:
                config_data[key] = value

        # Parse default_repos from environment if present
        if "DEVDIGEST_DEFAULT_REPOS" in os.environ:
            repos_str = os.environ["DEVDIGEST_DEFAULT_REPOS"]
            config_data["default_repos"] = [
                repo.strip() for repo in repos_str.split(",") if repo.strip()
            ]

        self._config = DevDigestConfig(**config_data)
        return self._config

    def save_config(self, config: DevDigestConfig) -> None:
        """Save configuration to file."""
        # Ensure config directory exists
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        # Convert to dict and save
        config_dict = config.dict()
        with open(self.config_path, "w") as f:
            yaml.safe_dump(config_dict, f, default_flow_style=False, sort_keys=False)

        self._config = config

    def get_config(self) -> DevDigestConfig:
        """Get current configuration, loading if necessary."""
        if self._config is None:
            return self.load_config()
        return self._config

    def update_config(self, **kwargs) -> DevDigestConfig:
        """Update configuration with new values."""
        current_config = self.get_config()

        # Update with provided values
        config_dict = current_config.dict()
        config_dict.update(kwargs)

        # Create new config and save
        new_config = DevDigestConfig(**config_dict)
        self.save_config(new_config)
        return new_config

    def get_repositories(self) -> List[str]:
        """Get list of repositories to monitor."""
        config = self.get_config()
        repos = config.default_repos.copy()

        # Add repos from workspace directory if specified
        if config.workspace_dir:
            workspace_path = Path(config.workspace_dir)
            if workspace_path.exists():
                # Find all git repositories in workspace
                for item in workspace_path.rglob(".git"):
                    if item.is_dir():
                        repo_path = str(item.parent)
                        if repo_path not in repos:
                            repos.append(repo_path)

        return repos

    def validate_github_auth(self) -> bool:
        """Validate GitHub authentication."""
        config = self.get_config()

        if not config.github_token:
            return False

        # Test GitHub CLI authentication
        import subprocess

        try:
            result = subprocess.run(
                ["gh", "auth", "status"], capture_output=True, text=True, timeout=10
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


# Global config manager instance
config_manager = ConfigManager()


def get_config() -> DevDigestConfig:
    """Get the global configuration."""
    return config_manager.get_config()


def update_config(**kwargs) -> DevDigestConfig:
    """Update the global configuration."""
    return config_manager.update_config(**kwargs)
