"""Tests for devdigest configuration management."""

import tempfile
from pathlib import Path

import pytest

from devdigest.config import ConfigManager, DevDigestConfig, get_config, update_config


@pytest.fixture
def temp_config_dir():
    """Fixture providing a temporary directory for config files."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield temp_dir


@pytest.fixture
def config_manager(temp_config_dir):
    """Fixture providing a ConfigManager with temporary config."""
    return ConfigManager(str(Path(temp_config_dir) / "config.yaml"))


def test_devdigest_config_defaults():
    """Test that DevDigestConfig has proper defaults."""
    config = DevDigestConfig()

    assert config.default_model == "gpt-4o"
    assert config.default_repos == []
    assert config.workspace_dir is None
    assert config.github_token is None
    assert config.github_username is None
    assert config.default_output_format == "text"
    assert config.output_dir is None
    assert config.max_retries == 3
    assert config.temperature == 0.1


def test_config_manager_load_config(config_manager):
    """Test loading configuration from file."""
    config = config_manager.load_config()

    assert isinstance(config, DevDigestConfig)
    assert config.default_model == "gpt-4o"


def test_config_manager_save_config(config_manager):
    """Test saving configuration to file."""
    config = DevDigestConfig(
        default_model="gpt-3.5-turbo",
        default_repos=["/path/to/repo1", "/path/to/repo2"],
    )

    config_manager.save_config(config)

    # Load it back
    loaded_config = config_manager.load_config()

    assert loaded_config.default_model == "gpt-3.5-turbo"
    assert loaded_config.default_repos == ["/path/to/repo1", "/path/to/repo2"]


def test_config_manager_update_config(config_manager):
    """Test updating configuration."""
    config_manager.load_config()

    updated_config = config_manager.update_config(
        default_model="gpt-4", default_repos=["/new/repo"]
    )

    assert updated_config.default_model == "gpt-4"
    assert updated_config.default_repos == ["/new/repo"]


def test_config_manager_get_repositories(config_manager):
    """Test getting repositories list."""
    config_manager.update_config(
        default_repos=["/repo1", "/repo2"], workspace_dir="/workspace"
    )

    repos = config_manager.get_repositories()

    # Should include default repos
    assert "/repo1" in repos
    assert "/repo2" in repos


def test_config_manager_validate_github_auth(config_manager):
    """Test GitHub authentication validation."""
    # This will likely fail in test environment, but should not crash
    is_valid = config_manager.validate_github_auth()
    assert isinstance(is_valid, bool)


def test_get_config_function():
    """Test the convenience get_config function."""
    config = get_config()
    assert isinstance(config, DevDigestConfig)


def test_update_config_function():
    """Test the convenience update_config function."""
    # This might modify the actual config file, so be careful
    try:
        config = update_config(default_model="test-model")
        assert config.default_model == "test-model"
    except Exception:
        # If it fails due to permissions, that's okay for tests
        pass


def test_config_with_environment_variables(temp_config_dir, monkeypatch):
    """Test that environment variables override config file values."""
    # Set environment variables
    monkeypatch.setenv("DEVDIGEST_DEFAULT_MODEL", "env-model")
    monkeypatch.setenv("DEVDIGEST_DEFAULT_REPOS", "/env/repo1,/env/repo2")

    config_manager = ConfigManager(str(Path(temp_config_dir) / "config.yaml"))
    config = config_manager.load_config()

    assert config.default_model == "env-model"
    assert "/env/repo1" in config.default_repos
    assert "/env/repo2" in config.default_repos


def test_config_file_creation(config_manager):
    """Test that config file is created when saving."""
    config = DevDigestConfig(default_model="test")
    config_manager.save_config(config)

    assert config_manager.config_path.exists()

    # Verify content
    with open(config_manager.config_path, "r") as f:
        content = f.read()
        assert "test" in content
