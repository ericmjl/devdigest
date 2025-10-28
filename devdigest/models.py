"""Pydantic models for devdigest."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ActivityType(str, Enum):
    """Types of development activities to track."""

    COMMITS = "commits"
    PRS = "prs"
    ISSUES = "issues"
    COMMENTS = "comments"
    REVIEWS = "reviews"


class QueryIntent(BaseModel):
    """Parsed intent from natural language query."""

    start_date: datetime = Field(description="Start date for the query")
    end_date: datetime = Field(description="End date for the query")
    repositories: Optional[List[str]] = Field(
        default=None,
        description="Specific repositories to query (None means all configured repos)",
    )
    activity_types: List[ActivityType] = Field(
        default=[ActivityType.COMMITS, ActivityType.PRS, ActivityType.ISSUES],
        description="Types of activities to include",
    )
    summary_template: Optional[str] = Field(
        default=None,
        description="Summary template to use (daily, weekly, project_focus, etc.)",
    )


class CommitData(BaseModel):
    """Data model for git commits."""

    hash: str = Field(description="Commit hash")
    message: str = Field(description="Commit message")
    author: str = Field(description="Author name")
    email: str = Field(description="Author email")
    date: datetime = Field(description="Commit date")
    repository: str = Field(description="Repository path")
    files_changed: List[str] = Field(default=[], description="Files changed in commit")
    lines_added: int = Field(default=0, description="Lines added")
    lines_deleted: int = Field(default=0, description="Lines deleted")


class PRData(BaseModel):
    """Data model for GitHub pull requests."""

    number: int = Field(description="PR number")
    title: str = Field(description="PR title")
    state: str = Field(description="PR state (open, closed, merged)")
    author: str = Field(description="PR author")
    created_at: datetime = Field(description="Creation date")
    updated_at: datetime = Field(description="Last update date")
    merged_at: Optional[datetime] = Field(
        default=None, description="Merge date if merged"
    )
    repository: str = Field(description="Repository name")
    url: str = Field(description="PR URL")
    body: Optional[str] = Field(default=None, description="PR description")


class IssueData(BaseModel):
    """Data model for GitHub issues."""

    number: int = Field(description="Issue number")
    title: str = Field(description="Issue title")
    state: str = Field(description="Issue state (open, closed)")
    author: str = Field(description="Issue author")
    created_at: datetime = Field(description="Creation date")
    updated_at: datetime = Field(description="Last update date")
    closed_at: Optional[datetime] = Field(
        default=None, description="Close date if closed"
    )
    repository: str = Field(description="Repository name")
    url: str = Field(description="Issue URL")
    body: Optional[str] = Field(default=None, description="Issue description")
    labels: List[str] = Field(default=[], description="Issue labels")


class CommentData(BaseModel):
    """Data model for GitHub comments."""

    id: int = Field(description="Comment ID")
    body: str = Field(description="Comment body")
    author: str = Field(description="Comment author")
    created_at: datetime = Field(description="Creation date")
    updated_at: datetime = Field(description="Last update date")
    repository: str = Field(description="Repository name")
    url: str = Field(description="Comment URL")
    issue_number: Optional[int] = Field(
        default=None, description="Associated issue number"
    )
    pr_number: Optional[int] = Field(default=None, description="Associated PR number")


class DailyDigest(BaseModel):
    """Daily digest summary template."""

    date: datetime = Field(description="Date of the digest")
    commits: List[CommitData] = Field(default=[], description="Commits made")
    prs_created: List[PRData] = Field(default=[], description="PRs created")
    prs_reviewed: List[PRData] = Field(default=[], description="PRs reviewed")
    issues_addressed: List[IssueData] = Field(
        default=[], description="Issues addressed"
    )
    comments_made: List[CommentData] = Field(default=[], description="Comments made")
    repositories_touched: List[str] = Field(
        default=[], description="Repositories worked on"
    )
    summary_text: str = Field(description="Natural language summary")


class WeeklySummary(BaseModel):
    """Weekly summary template."""

    week_start: datetime = Field(description="Start of the week")
    week_end: datetime = Field(description="End of the week")
    total_commits: int = Field(description="Total commits made")
    total_prs: int = Field(description="Total PRs created")
    total_issues: int = Field(description="Total issues addressed")
    repositories_worked: List[str] = Field(
        default=[], description="Repositories worked on"
    )
    key_achievements: List[str] = Field(default=[], description="Key achievements")
    summary_text: str = Field(description="Natural language summary")


class ProjectFocus(BaseModel):
    """Project-focused summary template."""

    project_name: str = Field(description="Project/repository name")
    time_period: str = Field(description="Time period description")
    commits: List[CommitData] = Field(
        default=[], description="Commits for this project"
    )
    prs: List[PRData] = Field(default=[], description="PRs for this project")
    issues: List[IssueData] = Field(default=[], description="Issues for this project")
    progress_summary: str = Field(description="Progress summary for this project")


class ActivityBreakdown(BaseModel):
    """Activity breakdown by type."""

    time_period: str = Field(description="Time period description")
    commits: List[CommitData] = Field(default=[], description="All commits")
    prs: List[PRData] = Field(default=[], description="All PRs")
    issues: List[IssueData] = Field(default=[], description="All issues")
    comments: List[CommentData] = Field(default=[], description="All comments")
    activity_stats: Dict[str, int] = Field(
        default={}, description="Activity statistics"
    )
    summary_text: str = Field(description="Natural language summary")


class Accomplishments(BaseModel):
    """High-level accomplishments summary."""

    time_period: str = Field(description="Time period description")
    major_accomplishments: List[str] = Field(
        default=[], description="Major accomplishments"
    )
    projects_completed: List[str] = Field(default=[], description="Projects completed")
    skills_developed: List[str] = Field(default=[], description="Skills developed")
    challenges_overcome: List[str] = Field(
        default=[], description="Challenges overcome"
    )
    summary_text: str = Field(description="Natural language summary")


class SummaryOutput(BaseModel):
    """Generic summary output container."""

    template_type: str = Field(description="Type of summary template used")
    data: Dict[str, Any] = Field(description="Summary data")
    generated_at: datetime = Field(
        default_factory=datetime.now, description="When summary was generated"
    )
    query_intent: QueryIntent = Field(description="Original query intent")
