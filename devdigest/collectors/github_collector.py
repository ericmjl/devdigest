"""GitHub collector implementation using gh CLI."""

import json
import subprocess
from datetime import datetime
from typing import List, Optional

from loguru import logger

from ..models import ActivityType, CommentData, IssueData, PRData, QueryIntent


def get_github_username() -> Optional[str]:
    """Get GitHub username from gh CLI.

    Returns:
        GitHub username or None if not found
    """
    try:
        result = subprocess.run(
            ["gh", "api", "user"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            user_data = json.loads(result.stdout)
            return user_data.get("login")
    except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
        pass
    return None


def extract_repo_from_url(url: str) -> str:
    """Extract repository name from GitHub URL.

    Args:
        url: GitHub URL

    Returns:
        Repository name in format 'owner/repo'
    """
    try:
        # URL format: https://github.com/owner/repo/pull/123
        parts = url.split("/")
        if len(parts) >= 5 and parts[2] == "github.com":
            return f"{parts[3]}/{parts[4]}"
    except (IndexError, AttributeError):
        pass
    return "unknown/repo"


def validate_github_auth() -> bool:
    """Validate GitHub authentication.

    Returns:
        True if authenticated, False otherwise
    """
    try:
        result = subprocess.run(
            ["gh", "auth", "status"], capture_output=True, text=True, timeout=10
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def get_user_prs(
    query_intent: QueryIntent, username: str, pr_type: str
) -> List[PRData]:
    """Get PRs created or reviewed by the user.

    Args:
        query_intent: Parsed query intent
        username: GitHub username
        pr_type: 'created' or 'reviewed'

    Returns:
        List of PRData objects
    """
    prs = []

    # Build gh command
    cmd = ["gh", "pr", "list"]

    # Add user filter
    if pr_type == "created":
        cmd.extend(["--author", username])
    elif pr_type == "reviewed":
        cmd.extend(["--reviewed-by", username])

    # Add date filters
    since_str = query_intent.start_date.strftime("%Y-%m-%d")
    until_str = query_intent.end_date.strftime("%Y-%m-%d")
    cmd.extend(["--created", f"{since_str}..{until_str}"])

    # Add JSON output
    cmd.extend(
        [
            "--json",
            "number,title,state,author,createdAt,updatedAt,mergedAt,url,body",
        ]
    )

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            pr_data = json.loads(result.stdout)

            for pr in pr_data:
                try:
                    pr_obj = PRData(
                        number=pr["number"],
                        title=pr["title"],
                        state=pr["state"],
                        author=pr["author"]["login"],
                        created_at=datetime.fromisoformat(
                            pr["createdAt"].replace("Z", "+00:00")
                        ),
                        updated_at=datetime.fromisoformat(
                            pr["updatedAt"].replace("Z", "+00:00")
                        ),
                        merged_at=datetime.fromisoformat(
                            pr["mergedAt"].replace("Z", "+00:00")
                        )
                        if pr["mergedAt"]
                        else None,
                        repository=extract_repo_from_url(pr["url"]),
                        url=pr["url"],
                        body=pr["body"],
                    )
                    prs.append(pr_obj)
                except (KeyError, ValueError) as e:
                    logger.warning(
                        f"Failed to parse PR {pr.get('number', 'unknown')}: {e}"
                    )
                    continue

    except (
        subprocess.TimeoutExpired,
        FileNotFoundError,
        json.JSONDecodeError,
    ) as e:
        logger.warning(f"Failed to fetch PRs: {e}")

    return prs


def collect_pull_requests(query_intent: QueryIntent, username: str) -> List[PRData]:
    """Collect pull requests for the user.

    Args:
        query_intent: Parsed query intent
        username: GitHub username

    Returns:
        List of PRData objects
    """
    prs = []

    # Get PRs created by the user
    created_prs = get_user_prs(query_intent, username, "created")
    prs.extend(created_prs)

    # Get PRs reviewed by the user
    reviewed_prs = get_user_prs(query_intent, username, "reviewed")
    prs.extend(reviewed_prs)

    return prs


def collect_issues(query_intent: QueryIntent, username: str) -> List[IssueData]:
    """Collect issues for the user.

    Args:
        query_intent: Parsed query intent
        username: GitHub username

    Returns:
        List of IssueData objects
    """
    issues = []

    # Build gh command
    cmd = ["gh", "issue", "list"]

    # Add user filter
    cmd.extend(["--author", username])

    # Add date filters
    since_str = query_intent.start_date.strftime("%Y-%m-%d")
    until_str = query_intent.end_date.strftime("%Y-%m-%d")
    cmd.extend(["--created", f"{since_str}..{until_str}"])

    # Add JSON output
    cmd.extend(
        [
            "--json",
            "number,title,state,author,createdAt,updatedAt,closedAt,url,body,labels",
        ]
    )

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            issue_data = json.loads(result.stdout)

            for issue in issue_data:
                try:
                    issue_obj = IssueData(
                        number=issue["number"],
                        title=issue["title"],
                        state=issue["state"],
                        author=issue["author"]["login"],
                        created_at=datetime.fromisoformat(
                            issue["createdAt"].replace("Z", "+00:00")
                        ),
                        updated_at=datetime.fromisoformat(
                            issue["updatedAt"].replace("Z", "+00:00")
                        ),
                        closed_at=datetime.fromisoformat(
                            issue["closedAt"].replace("Z", "+00:00")
                        )
                        if issue["closedAt"]
                        else None,
                        repository=extract_repo_from_url(issue["url"]),
                        url=issue["url"],
                        body=issue["body"],
                        labels=[label["name"] for label in issue["labels"]],
                    )
                    issues.append(issue_obj)
                except (KeyError, ValueError) as e:
                    logger.warning(
                        f"Failed to parse issue {issue.get('number', 'unknown')}: {e}"
                    )
                    continue

    except (
        subprocess.TimeoutExpired,
        FileNotFoundError,
        json.JSONDecodeError,
    ) as e:
        logger.warning(f"Failed to fetch issues: {e}")

    return issues


def get_issue_comments(query_intent: QueryIntent, username: str) -> List[CommentData]:
    """Get comments on issues.

    Args:
        query_intent: Parsed query intent
        username: GitHub username

    Returns:
        List of CommentData objects
    """
    comments = []

    # This is a simplified approach - in practice, you might need to
    # iterate through repositories and issues to get comments
    # For now, we'll use a basic approach with gh api

    try:
        # Get comments from issues
        cmd = [
            "gh",
            "api",
            "search/issues",
            "--jq",
            '.items[] | select(.user.login == "' + username + '") | .comments_url',
            "--field",
            f"q=author:{username} created:{query_intent.start_date.strftime('%Y-%m-%d')}..{query_intent.end_date.strftime('%Y-%m-%d')}",
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            # This is a simplified implementation
            # In practice, you'd need to fetch comments for each issue
            pass

    except (
        subprocess.TimeoutExpired,
        FileNotFoundError,
        json.JSONDecodeError,
    ) as e:
        logger.warning(f"Failed to fetch issue comments: {e}")

    return comments


def get_pr_comments(query_intent: QueryIntent, username: str) -> List[CommentData]:
    """Get comments on PRs.

    Args:
        query_intent: Parsed query intent
        username: GitHub username

    Returns:
        List of CommentData objects
    """
    comments = []

    # Similar to issue comments, this would need to be implemented
    # based on the specific repositories and PRs

    return comments


def collect_comments(query_intent: QueryIntent, username: str) -> List[CommentData]:
    """Collect comments made by the user.

    Args:
        query_intent: Parsed query intent
        username: GitHub username

    Returns:
        List of CommentData objects
    """
    comments = []

    # Get comments on issues
    issue_comments = get_issue_comments(query_intent, username)
    comments.extend(issue_comments)

    # Get comments on PRs
    pr_comments = get_pr_comments(query_intent, username)
    comments.extend(pr_comments)

    return comments


def collect_github_data(
    query_intent: QueryIntent, username: Optional[str] = None
) -> List:
    """Collect GitHub data based on query intent.

    Args:
        query_intent: Parsed query intent
        username: GitHub username. If None, will try to detect from gh CLI.

    Returns:
        List of collected data objects (PRData, IssueData, CommentData)
    """
    if not username:
        username = get_github_username()

    if not username:
        logger.warning("No GitHub username found, skipping GitHub data collection")
        return []

    collected_data = []

    # Collect different types of data based on activity types
    if ActivityType.PRS in query_intent.activity_types:
        prs = collect_pull_requests(query_intent, username)
        collected_data.extend(prs)

    if ActivityType.ISSUES in query_intent.activity_types:
        issues = collect_issues(query_intent, username)
        collected_data.extend(issues)

    if ActivityType.COMMENTS in query_intent.activity_types:
        comments = collect_comments(query_intent, username)
        collected_data.extend(comments)

    return collected_data
