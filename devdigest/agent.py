"""DevDigest AgentBot with specialized tools for development activity analysis."""

import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

import git
import llamabot as lmb
from loguru import logger

from .config import get_config


@lmb.prompt("system")
def devdigest_system_prompt():
    """System prompt for DevDigest AgentBot."""
    return """You are DevDigest, an AI assistant that helps developers understand their development activity.

Your role is to:
1. Help users analyze their development work across git repositories and GitHub
2. Provide insights about commits, pull requests, issues, and code changes
3. Generate summaries and reports about development activity
4. Answer questions about specific repositories, time periods, or activities

You have access to specialized tools for:
- Searching git commits and repository information
- Querying GitHub for pull requests, issues, and activity
- Generating different types of summaries and reports

IMPORTANT BEHAVIOR:
- Use the authenticated user's GitHub username (get from gh CLI or /user endpoint)
- When users ask about "my work" or "what I did", search across ALL repositories by default
- Use the workspace directory (~/github) to discover repositories automatically
- For time-based queries like "last week", calculate the date range automatically
- Be proactive in gathering data - don't ask for information you can discover yourself

Always be helpful, accurate, and provide context about the data you find. If you don't find specific data, explain what you searched for and suggest alternative approaches."""


def get_github_username() -> Optional[str]:
    """Get the authenticated GitHub username using gh CLI.

    Returns:
        GitHub username or None if not found
    """
    try:
        result = subprocess.run(
            ["gh", "api", "user", "--jq", ".login"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return result.stdout.strip().strip('"')
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    return None


def is_github_repo_format(repo_str: str) -> bool:
    """Check if string is in GitHub owner/repo format.

    Args:
        repo_str: String to check

    Returns:
        True if string matches owner/repo format, False otherwise
    """
    return bool(re.match(r"^[\w-]+/[\w.-]+$", repo_str))


def create_devdigest_bot(model_name: Optional[str] = None) -> lmb.AgentBot:
    """Create the DevDigest AgentBot with tools.

    Args:
        model_name: LLM model to use. If None, uses config default.

    Returns:
        Configured AgentBot instance.
    """
    config = get_config()

    bot = lmb.AgentBot(
        system_prompt=devdigest_system_prompt(),
        model_name=model_name or config.default_model,
        api_base=config.api_base,
        tools=[
            search_git_commits,
            search_git_repositories,
            search_github_prs,
            search_github_issues,
            search_github_activity,
            generate_development_summary,
        ],
        temperature=0.1,
    )

    return bot


@lmb.tool
def search_git_commits(
    repository_path: Optional[str] = None,
    author: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None,
    message_pattern: Optional[str] = None,
    limit: int = 50,
) -> List[Dict[str, Any]]:
    """Search git commits in a repository or across all repositories.

    This tool automatically detects repository format:
    - For GitHub repos (owner/repo format): delegates to GitHub API search
    - For local paths: searches local git repositories
    - If None: searches all local repositories in workspace

    Args:
        repository_path: Path to the git repository or GitHub repo (owner/repo).
            If None, searches all repos in workspace
        author: Filter by author name or email
        since: Start date (YYYY-MM-DD format). If None, defaults to 7 days ago
        until: End date (YYYY-MM-DD format)
        message_pattern: Pattern to search in commit messages
        limit: Maximum number of commits to return

    Returns:
        List of commit information dictionaries
    """
    try:
        # If repository_path looks like a GitHub repo (owner/repo), use GitHub API
        if repository_path and is_github_repo_format(repository_path):
            # Use search_github_activity for GitHub repos
            activity = search_github_activity(
                user=author,
                since=since,
                activity_type="commits",
                limit=limit,
                repository=repository_path,
            )
            return activity.get("commits", [])
        # Default to 7 days ago if no since date provided
        if since is None:
            from datetime import datetime, timedelta

            seven_days_ago = datetime.now() - timedelta(days=7)
            since = seven_days_ago.strftime("%Y-%m-%d")

        # If no repository specified, search all repositories in workspace
        if repository_path is None:
            config = get_config()
            workspace_path = config.workspace_dir or str(Path.home() / "github")
            repositories = search_git_repositories(workspace_path)

            all_commits = []
            for repo_info in repositories:
                if "error" not in repo_info:
                    repo_commits = search_git_commits(
                        repository_path=repo_info["path"],
                        author=author,
                        since=since,
                        until=until,
                        message_pattern=message_pattern,
                        limit=limit,
                    )
                    all_commits.extend(repo_commits)

            return all_commits

        # Build git log command
        cmd = [
            "git",
            "log",
            f"--max-count={limit}",
            "--pretty=format:%H|%an|%ae|%ad|%s",
        ]

        if author:
            cmd.extend(["--author", author])
        if since:
            cmd.extend(["--since", since])
        if until:
            cmd.extend(["--until", until])
        if message_pattern:
            cmd.extend(["--grep", message_pattern])

        # Add all branches
        cmd.append("--all")

        result = subprocess.run(
            cmd, cwd=repository_path, capture_output=True, text=True
        )

        if result.returncode != 0:
            return [{"error": f"Git command failed: {result.stderr}"}]

        commits = []
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue

            parts = line.split("|", 4)
            if len(parts) >= 5:
                commits.append(
                    {
                        "hash": parts[0],
                        "author_name": parts[1],
                        "author_email": parts[2],
                        "date": parts[3],
                        "message": parts[4],
                        "repository": repository_path,
                    }
                )

        return commits

    except Exception as e:
        logger.error(f"Error searching git commits in {repository_path}: {e}")
        return [{"error": str(e)}]


@lmb.tool
def search_git_repositories(workspace_path: str) -> List[Dict[str, Any]]:
    """Find all git repositories in a workspace.

    Args:
        workspace_path: Path to search for repositories

    Returns:
        List of repository information dictionaries
    """
    try:
        workspace = Path(workspace_path)
        if not workspace.exists():
            return [{"error": f"Workspace path does not exist: {workspace_path}"}]

        repositories = []

        # Find all .git directories
        for git_dir in workspace.rglob(".git"):
            if git_dir.is_dir():
                repo_path = str(git_dir.parent)
                try:
                    repo = git.Repo(repo_path)

                    # Get repository info
                    repo_info = {
                        "path": repo_path,
                        "name": git_dir.parent.name,
                        "remote_urls": [remote.url for remote in repo.remotes],
                        "current_branch": repo.active_branch.name
                        if not repo.head.is_detached
                        else "detached",
                        "last_commit": None,
                    }

                    # Get last commit info
                    try:
                        last_commit = repo.head.commit
                        repo_info["last_commit"] = {
                            "hash": last_commit.hexsha[:8],
                            "message": last_commit.message.strip().split("\n")[0],
                            "author": last_commit.author.name,
                            "date": last_commit.committed_datetime.isoformat(),
                        }
                    except Exception:
                        pass

                    repositories.append(repo_info)

                except Exception as e:
                    logger.warning(f"Could not read repository {repo_path}: {e}")
                    continue

        return repositories

    except Exception as e:
        logger.error(f"Error searching repositories in {workspace_path}: {e}")
        return [{"error": str(e)}]


@lmb.tool
def search_github_prs(
    author: Optional[str] = None,
    reviewer: Optional[str] = None,
    state: str = "all",
    since: Optional[str] = None,
    repository: Optional[str] = None,
    limit: int = 20,
) -> List[Dict[str, Any]]:
    """Search GitHub pull requests.

    Args:
        author: Filter by PR author (use None for current user)
        reviewer: Filter by reviewer (use None for current user)
        state: PR state (all, open, closed, merged)
        since: Start date (YYYY-MM-DD format)
        repository: Specific repository (owner/repo)
        limit: Maximum number of PRs to return

    Returns:
        List of PR information dictionaries
    """
    try:
        cmd = ["gh", "pr", "list", f"--limit={limit}", "--state", state]

        if author:
            cmd.extend(["--author", author])
        if reviewer:
            cmd.extend(["--reviewed-by", reviewer])
        if repository:
            cmd.extend(["--repo", repository])
        if since:
            cmd.extend(["--search", f"created:>={since}"])

        cmd.extend(
            [
                "--json",
                "number,title,state,author,createdAt,updatedAt,mergedAt,url,body,repository",
            ]
        )

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        if result.returncode != 0:
            return [{"error": f"GitHub CLI command failed: {result.stderr}"}]

        prs = json.loads(result.stdout)
        return prs

    except Exception as e:
        logger.error(f"Error searching GitHub PRs: {e}")
        return [{"error": str(e)}]


@lmb.tool
def search_github_issues(
    author: Optional[str] = None,
    assignee: Optional[str] = None,
    state: str = "all",
    since: Optional[str] = None,
    repository: Optional[str] = None,
    limit: int = 20,
) -> List[Dict[str, Any]]:
    """Search GitHub issues.

    Args:
        author: Filter by issue author (use None for current user)
        assignee: Filter by assignee (use None for current user)
        state: Issue state (all, open, closed)
        since: Start date (YYYY-MM-DD format)
        repository: Specific repository (owner/repo)
        limit: Maximum number of issues to return

    Returns:
        List of issue information dictionaries
    """
    try:
        cmd = ["gh", "issue", "list", f"--limit={limit}", "--state", state]

        if author:
            cmd.extend(["--author", author])
        if assignee:
            cmd.extend(["--assignee", assignee])
        if repository:
            cmd.extend(["--repo", repository])
        if since:
            cmd.extend(["--search", f"created:>={since}"])

        cmd.extend(
            [
                "--json",
                "number,title,state,author,createdAt,updatedAt,closedAt,url,body,labels,assignees",
            ]
        )

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        if result.returncode != 0:
            return [{"error": f"GitHub CLI command failed: {result.stderr}"}]

        issues = json.loads(result.stdout)
        return issues

    except Exception as e:
        logger.error(f"Error searching GitHub issues: {e}")
        return [{"error": str(e)}]


@lmb.tool
def search_github_activity(
    user: Optional[str] = None,
    since: Optional[str] = None,
    activity_type: str = "all",
    limit: int = 50,
    repository: Optional[str] = None,
) -> Dict[str, Any]:
    """Search comprehensive GitHub activity for a user.

    This tool automatically handles GitHub repository format (owner/repo) and searches
    the GitHub API for activity data. Use this for GitHub repositories.

    Args:
        user: GitHub username. If None, uses authenticated user
        since: Start date (YYYY-MM-DD format). If None, defaults to 7 days ago
        activity_type: Type of activity (all, prs, issues, commits, reviews)
        limit: Maximum number of items per type
        repository: Specific repository (owner/repo) to filter by

    Returns:
        Dictionary with different types of activity
    """
    try:
        # Get authenticated user if no username provided
        if user is None:
            user = get_github_username()
            if not user:
                return {"error": "Could not determine GitHub username"}

        # Default to 7 days ago if no since date provided
        if since is None:
            from datetime import datetime, timedelta

            seven_days_ago = datetime.now() - timedelta(days=7)
            since = seven_days_ago.strftime("%Y-%m-%d")

        activity = {
            "pull_requests_created": [],
            "pull_requests_reviewed": [],
            "issues_created": [],
            "issues_assigned": [],
            "commits": [],
        }

        # Search for PRs created by user
        if activity_type in ["all", "prs"]:
            prs_created = search_github_prs(author=user, since=since, limit=limit)
            activity["pull_requests_created"] = prs_created

            # Search for PRs reviewed by user
            prs_reviewed = search_github_prs(reviewer=user, since=since, limit=limit)
            activity["pull_requests_reviewed"] = prs_reviewed

        # Search for issues created by user
        if activity_type in ["all", "issues"]:
            issues_created = search_github_issues(author=user, since=since, limit=limit)
            activity["issues_created"] = issues_created

            # Search for issues assigned to user
            issues_assigned = search_github_issues(
                assignee=user, since=since, limit=limit
            )
            activity["issues_assigned"] = issues_assigned

        # Search for commits (this is more complex with GitHub API)
        if activity_type in ["all", "commits"]:
            try:
                cmd = ["gh", "search", "commits", f"--author={user}"]
                if since:
                    cmd.extend(["--author-date", f">={since}"])
                # Add repository filter if specified
                if repository:
                    cmd.extend(["--repo", repository])
                cmd.extend(
                    ["--limit", str(limit), "--json", "repository,commit,author"]
                )

                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    commits = json.loads(result.stdout)
                    activity["commits"] = commits
            except Exception as e:
                logger.warning(f"Could not fetch commits: {e}")

        return activity

    except Exception as e:
        logger.error(f"Error searching GitHub activity: {e}")
        return {"error": str(e)}


@lmb.tool
def generate_development_summary(
    activity_data: Dict[str, Any],
    summary_type: str = "weekly",
    time_period: Optional[str] = None,
) -> str:
    """Generate a development activity summary.

    Args:
        activity_data: Dictionary containing activity data
        summary_type: Type of summary (daily, weekly, monthly, project_focus)
        time_period: Description of the time period

    Returns:
        Generated summary text
    """
    try:
        # Create a SimpleBot for summary generation
        config = get_config()
        summary_bot = lmb.SimpleBot(
            model_name=config.default_model,
            api_base=config.api_base,
            temperature=0.3,
        )

        # Prepare summary prompt based on type
        if summary_type == "weekly":
            prompt = f"""Generate a weekly development activity summary based on this data:

Time Period: {time_period or "Past week"}
Activity Data: {json.dumps(activity_data, indent=2)}

Focus on:
- Key accomplishments and milestones
- Major features or fixes completed
- Collaboration activities (reviews, discussions)
- Repository activity patterns
- Overall progress and achievements

Provide a comprehensive but concise summary that highlights the most important development work."""

        elif summary_type == "daily":
            prompt = f"""Generate a daily development activity summary based on this data:

Time Period: {time_period or "Today"}
Activity Data: {json.dumps(activity_data, indent=2)}

Focus on:
- Specific activities completed today
- Commits made and their impact
- Pull requests created or reviewed
- Issues addressed or closed
- Key repositories worked on

Keep it concise and highlight the most important activities."""

        elif summary_type == "project_focus":
            prompt = f"""Generate a project-focused development summary based on this data:

Activity Data: {json.dumps(activity_data, indent=2)}

Focus on:
- Progress made on specific projects
- Features implemented or bugs fixed
- Technical decisions and architecture changes
- Code quality improvements
- Project milestones reached

Emphasize the project's development trajectory and impact."""

        else:  # activity_breakdown
            prompt = f"""Generate an activity breakdown summary based on this data:

Time Period: {time_period or "Specified period"}
Activity Data: {json.dumps(activity_data, indent=2)}

Focus on:
- Distribution of different types of activities
- Patterns in commit behavior
- Review and collaboration metrics
- Issue resolution patterns
- Overall productivity insights

Provide insights into the developer's work patterns and focus areas."""

        summary = summary_bot(prompt)
        return summary.content if hasattr(summary, "content") else str(summary)

    except Exception as e:
        logger.error(f"Error generating development summary: {e}")
        return f"Error generating summary: {str(e)}"
