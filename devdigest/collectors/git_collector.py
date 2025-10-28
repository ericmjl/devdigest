"""Git collector implementation."""

from pathlib import Path
from typing import List, Optional

import git
from loguru import logger

from ..models import CommitData, QueryIntent


def is_git_repository(path: str) -> bool:
    """Check if a path is a git repository.

    Args:
        path: Path to check

    Returns:
        True if path is a git repository
    """
    try:
        git.Repo(path)
        return True
    except (git.InvalidGitRepositoryError, git.NoSuchPathError):
        return False


def discover_repositories(workspace_dir: str) -> List[str]:
    """Discover git repositories in a workspace directory.

    Args:
        workspace_dir: Directory to search for repositories

    Returns:
        List of repository paths found
    """
    workspace_path = Path(workspace_dir)
    if not workspace_path.exists():
        return []

    repositories = []

    # Look for .git directories
    for git_dir in workspace_path.rglob(".git"):
        if git_dir.is_dir():
            repo_path = str(git_dir.parent)
            if is_git_repository(repo_path):
                repositories.append(repo_path)

    return repositories


def get_repositories_to_query(
    query_intent: QueryIntent, default_repos: List[str]
) -> List[str]:
    """Determine which repositories to query.

    Args:
        query_intent: Parsed query intent
        default_repos: Default repository paths

    Returns:
        List of repository paths to query
    """
    if query_intent.repositories:
        # Use specified repositories
        return query_intent.repositories
    else:
        # Use configured repositories
        return default_repos


def collect_commits_from_repository(
    repo_path: str, query_intent: QueryIntent
) -> List[CommitData]:
    """Collect commits from a specific repository.

    Args:
        repo_path: Path to git repository
        query_intent: Parsed query intent

    Returns:
        List of CommitData objects from this repository
    """
    try:
        repo = git.Repo(repo_path)
    except git.InvalidGitRepositoryError:
        raise ValueError(f"Not a valid git repository: {repo_path}")

    commits = []

    # Build git log command
    since_str = query_intent.start_date.strftime("%Y-%m-%d %H:%M:%S")
    until_str = query_intent.end_date.strftime("%Y-%m-%d %H:%M:%S")

    # Get commits in the time range
    commit_list = list(
        repo.iter_commits(
            since=since_str,
            until=until_str,
            all=True,  # Include all branches
        )
    )

    for commit in commit_list:
        try:
            # Get commit stats
            stats = commit.stats.total

            # Get changed files
            changed_files = list(commit.stats.files.keys())

            commit_data = CommitData(
                hash=commit.hexsha,
                message=commit.message.strip(),
                author=commit.author.name,
                email=commit.author.email,
                date=commit.committed_datetime,
                repository=repo_path,
                files_changed=changed_files,
                lines_added=stats["insertions"],
                lines_deleted=stats["deletions"],
            )
            commits.append(commit_data)

        except Exception as e:
            # Skip problematic commits
            logger.warning(f"Failed to process commit {commit.hexsha}: {e}")
            continue

    return commits


def collect_git_commits(
    query_intent: QueryIntent, repository_paths: Optional[List[str]] = None
) -> List[CommitData]:
    """Collect git commits based on query intent.

    Args:
        query_intent: Parsed query intent
        repository_paths: List of repository paths to collect from

    Returns:
        List of CommitData objects
    """
    commits = []
    repos_to_query = get_repositories_to_query(query_intent, repository_paths or [])

    for repo_path in repos_to_query:
        try:
            repo_commits = collect_commits_from_repository(repo_path, query_intent)
            commits.extend(repo_commits)
        except Exception as e:
            # Log error but continue with other repos
            logger.warning(f"Failed to collect from {repo_path}: {e}")
            continue

    return commits
