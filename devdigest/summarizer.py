"""Summary generator using StructuredBot to create structured summaries."""

from typing import List, Optional

import llamabot as lmb

from .config import get_config
from .models import (
    Accomplishments,
    ActivityBreakdown,
    CommentData,
    CommitData,
    DailyDigest,
    IssueData,
    PRData,
    ProjectFocus,
    QueryIntent,
    SummaryOutput,
    WeeklySummary,
)


@lmb.prompt("system")
def daily_summary_prompt():
    """System prompt for daily digest generation."""
    return """You are generating a daily development digest. Focus on:
- Specific activities completed today
- Commits made and their impact
- Pull requests created or reviewed
- Issues addressed or closed
- Key repositories worked on

Keep it concise and highlight the most important activities."""


@lmb.prompt("system")
def weekly_summary_prompt():
    """System prompt for weekly summary generation."""
    return """You are generating a weekly development summary. Focus on:
- Overall progress and achievements
- Key milestones reached
- Major features or fixes completed
- Collaboration activities (reviews, discussions)
- Repository activity patterns

Provide a high-level overview of the week's development work."""


@lmb.prompt("system")
def project_focus_prompt():
    """System prompt for project-focused summary generation."""
    return """You are generating a project-focused summary. Focus on:
- Progress made on the specific project
- Features implemented or bugs fixed
- Technical decisions and architecture changes
- Code quality improvements
- Project milestones reached

Emphasize the project's development trajectory and impact."""


@lmb.prompt("system")
def activity_breakdown_prompt():
    """System prompt for activity breakdown generation."""
    return """You are generating an activity breakdown summary. Focus on:
- Distribution of different types of activities
- Patterns in commit behavior
- Review and collaboration metrics
- Issue resolution patterns
- Overall productivity insights

Provide insights into the developer's work patterns and focus areas."""


@lmb.prompt("system")
def accomplishments_prompt():
    """System prompt for accomplishments summary generation."""
    return """You are generating an accomplishments summary. Focus on:
- Major achievements and milestones
- Projects completed or significantly advanced
- Skills developed or demonstrated
- Technical challenges overcome
- Impact and value delivered

Highlight the most significant accomplishments and their importance."""


def create_summary_bot(
    template_type: str, model_name: Optional[str] = None
) -> lmb.SimpleBot:
    """Create a SimpleBot for summary generation.

    Args:
        template_type: Type of summary template
        model_name: LLM model to use. If None, uses config default.

    Returns:
        Configured SimpleBot instance
    """
    config = get_config()
    model = model_name or config.default_model

    prompts = {
        "daily": daily_summary_prompt(),
        "weekly": weekly_summary_prompt(),
        "project_focus": project_focus_prompt(),
        "activity_breakdown": activity_breakdown_prompt(),
        "accomplishments": accomplishments_prompt(),
    }

    system_prompt = prompts.get(template_type, activity_breakdown_prompt())

    return lmb.SimpleBot(
        system_prompt=system_prompt,
        model_name=model,
        api_base=config.api_base,
    )


def detect_template_type(query_intent: QueryIntent) -> str:
    """Detect appropriate template type from query intent.

    Args:
        query_intent: Parsed query intent

    Returns:
        Template type string
    """
    if query_intent.summary_template:
        return query_intent.summary_template

    # Auto-detect based on time range
    time_diff = query_intent.end_date - query_intent.start_date

    if time_diff.days <= 1:
        return "daily"
    elif time_diff.days <= 7:
        return "weekly"
    else:
        return "activity_breakdown"


def prepare_data_summary(
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
) -> str:
    """Prepare a text summary of the collected data."""

    summary_parts = []

    if commits:
        summary_parts.append(f"Commits ({len(commits)}):")
        for commit in commits[:5]:  # Show first 5 commits
            summary_parts.append(f"  - {commit.message[:100]}...")
        if len(commits) > 5:
            summary_parts.append(f"  ... and {len(commits) - 5} more commits")

    if prs:
        summary_parts.append(f"Pull Requests ({len(prs)}):")
        for pr in prs[:5]:  # Show first 5 PRs
            summary_parts.append(f"  - {pr.title}")
        if len(prs) > 5:
            summary_parts.append(f"  ... and {len(prs) - 5} more PRs")

    if issues:
        summary_parts.append(f"Issues ({len(issues)}):")
        for issue in issues[:5]:  # Show first 5 issues
            summary_parts.append(f"  - {issue.title}")
        if len(issues) > 5:
            summary_parts.append(f"  ... and {len(issues) - 5} more issues")

    if comments:
        summary_parts.append(f"Comments ({len(comments)}):")
        summary_parts.append(f"  - Made {len(comments)} comments across issues and PRs")

    return "\n".join(summary_parts)


def generate_summary_text(
    template_type: str,
    query_intent: QueryIntent,
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
    model_name: Optional[str] = None,
) -> str:
    """Generate natural language summary text using SimpleBot."""

    bot = create_summary_bot(template_type, model_name)
    data_summary = prepare_data_summary(commits, prs, issues, comments)

    prompt = f"""
Time period: {query_intent.start_date.strftime("%Y-%m-%d")} to {query_intent.end_date.strftime("%Y-%m-%d")}

Activity data:
{data_summary}

Please provide a natural language summary of this development activity.
"""

    return bot(prompt).content


def extract_key_achievements(
    commits: List[CommitData], prs: List[PRData], issues: List[IssueData]
) -> List[str]:
    """Extract key achievements from the data."""
    achievements = []

    # Count merged PRs
    merged_prs = [pr for pr in prs if pr.state == "merged"]
    if merged_prs:
        achievements.append(f"Merged {len(merged_prs)} pull requests")

    # Count closed issues
    closed_issues = [issue for issue in issues if issue.state == "closed"]
    if closed_issues:
        achievements.append(f"Closed {len(closed_issues)} issues")

    # Look for significant commits (large changes)
    significant_commits = [c for c in commits if c.lines_added + c.lines_deleted > 100]
    if significant_commits:
        achievements.append(f"Made {len(significant_commits)} significant code changes")

    return achievements


def extract_skills_developed(commits: List[CommitData], prs: List[PRData]) -> List[str]:
    """Extract skills developed from commit messages and PR descriptions."""
    skills = []

    # Look for common skill indicators in commit messages
    skill_keywords = {
        "python": ["python", "py", "django", "flask", "fastapi"],
        "javascript": ["js", "javascript", "node", "react", "vue", "angular"],
        "testing": ["test", "testing", "pytest", "jest", "unit test"],
        "devops": ["docker", "kubernetes", "ci", "cd", "deploy"],
        "database": ["sql", "database", "postgres", "mysql", "mongodb"],
        "api": ["api", "rest", "graphql", "endpoint"],
    }

    all_text = " ".join([c.message for c in commits] + [pr.body or "" for pr in prs])
    all_text_lower = all_text.lower()

    for skill, keywords in skill_keywords.items():
        if any(keyword in all_text_lower for keyword in keywords):
            skills.append(skill.title())

    return list(set(skills))


def get_current_user() -> str:
    """Get current user identifier."""
    # This would ideally come from configuration or git config
    return "current_user"  # Placeholder


def generate_daily_digest(
    query_intent: QueryIntent,
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
    model_name: Optional[str] = None,
) -> DailyDigest:
    """Generate daily digest summary."""

    # Separate PRs by type
    prs_created = [pr for pr in prs if pr.author == get_current_user()]
    prs_reviewed = [pr for pr in prs if pr.author != get_current_user()]

    # Get repositories touched
    repositories_touched = list(
        set(
            [commit.repository for commit in commits]
            + [pr.repository for pr in prs]
            + [issue.repository for issue in issues]
        )
    )

    # Generate summary text
    summary_text = generate_summary_text(
        template_type="daily",
        query_intent=query_intent,
        commits=commits,
        prs=prs,
        issues=issues,
        comments=comments,
        model_name=model_name,
    )

    return DailyDigest(
        date=query_intent.start_date,
        commits=commits,
        prs_created=prs_created,
        prs_reviewed=prs_reviewed,
        issues_addressed=issues,
        comments_made=comments,
        repositories_touched=repositories_touched,
        summary_text=summary_text,
    )


def generate_weekly_summary(
    query_intent: QueryIntent,
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
    model_name: Optional[str] = None,
) -> WeeklySummary:
    """Generate weekly summary."""

    # Calculate statistics
    total_commits = len(commits)
    total_prs = len(prs)
    total_issues = len(issues)

    # Get repositories worked on
    repositories_worked = list(
        set(
            [commit.repository for commit in commits]
            + [pr.repository for pr in prs]
            + [issue.repository for issue in issues]
        )
    )

    # Generate key achievements
    key_achievements = extract_key_achievements(commits, prs, issues)

    # Generate summary text
    summary_text = generate_summary_text(
        template_type="weekly",
        query_intent=query_intent,
        commits=commits,
        prs=prs,
        issues=issues,
        comments=comments,
        model_name=model_name,
    )

    return WeeklySummary(
        week_start=query_intent.start_date,
        week_end=query_intent.end_date,
        total_commits=total_commits,
        total_prs=total_prs,
        total_issues=total_issues,
        repositories_worked=repositories_worked,
        key_achievements=key_achievements,
        summary_text=summary_text,
    )


def generate_project_focus(
    query_intent: QueryIntent,
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
    model_name: Optional[str] = None,
) -> ProjectFocus:
    """Generate project-focused summary."""

    # Group by repository
    repo_commits = {}
    repo_prs = {}
    repo_issues = {}

    for commit in commits:
        repo = commit.repository
        if repo not in repo_commits:
            repo_commits[repo] = []
        repo_commits[repo].append(commit)

    for pr in prs:
        repo = pr.repository
        if repo not in repo_prs:
            repo_prs[repo] = []
        repo_prs[repo].append(pr)

    for issue in issues:
        repo = issue.repository
        if repo not in repo_issues:
            repo_issues[repo] = []
        repo_issues[repo].append(issue)

    # For now, focus on the most active repository
    all_repos = set(
        list(repo_commits.keys()) + list(repo_prs.keys()) + list(repo_issues.keys())
    )
    if not all_repos:
        project_name = "No repositories"
        project_commits = []
        project_prs = []
        project_issues = []
    else:
        repo_activity = {}
        for repo in all_repos:
            activity = (
                len(repo_commits.get(repo, []))
                + len(repo_prs.get(repo, []))
                + len(repo_issues.get(repo, []))
            )
            repo_activity[repo] = activity

        project_name = max(repo_activity.keys(), key=lambda k: repo_activity[k])
        project_commits = repo_commits.get(project_name, [])
        project_prs = repo_prs.get(project_name, [])
        project_issues = repo_issues.get(project_name, [])

    # Generate progress summary
    progress_summary = generate_summary_text(
        template_type="project_focus",
        query_intent=query_intent,
        commits=project_commits,
        prs=project_prs,
        issues=project_issues,
        comments=comments,
        model_name=model_name,
    )

    return ProjectFocus(
        project_name=project_name,
        time_period=f"{query_intent.start_date.strftime('%Y-%m-%d')} to {query_intent.end_date.strftime('%Y-%m-%d')}",
        commits=project_commits,
        prs=project_prs,
        issues=project_issues,
        progress_summary=progress_summary,
    )


def generate_activity_breakdown(
    query_intent: QueryIntent,
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
    model_name: Optional[str] = None,
) -> ActivityBreakdown:
    """Generate activity breakdown summary."""

    # Calculate activity statistics
    activity_stats = {
        "commits": len(commits),
        "pull_requests": len(prs),
        "issues": len(issues),
        "comments": len(comments),
        "total_activities": len(commits) + len(prs) + len(issues) + len(comments),
    }

    # Generate summary text
    summary_text = generate_summary_text(
        template_type="activity_breakdown",
        query_intent=query_intent,
        commits=commits,
        prs=prs,
        issues=issues,
        comments=comments,
        model_name=model_name,
    )

    return ActivityBreakdown(
        time_period=f"{query_intent.start_date.strftime('%Y-%m-%d')} to {query_intent.end_date.strftime('%Y-%m-%d')}",
        commits=commits,
        prs=prs,
        issues=issues,
        comments=comments,
        activity_stats=activity_stats,
        summary_text=summary_text,
    )


def generate_accomplishments(
    query_intent: QueryIntent,
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
    model_name: Optional[str] = None,
) -> Accomplishments:
    """Generate accomplishments summary."""

    # Extract accomplishments
    major_accomplishments = extract_key_achievements(commits, prs, issues)

    # Find completed projects (repositories with merged PRs)
    projects_completed = []
    for pr in prs:
        if pr.state == "merged":
            projects_completed.append(pr.repository)
    projects_completed = list(set(projects_completed))

    # Extract skills developed (from commit messages and PR descriptions)
    skills_developed = extract_skills_developed(commits, prs)

    # Extract challenges overcome (from issue closures)
    challenges_overcome = []
    for issue in issues:
        if issue.state == "closed":
            challenges_overcome.append(f"Resolved issue: {issue.title}")

    # Generate summary text
    summary_text = generate_summary_text(
        template_type="accomplishments",
        query_intent=query_intent,
        commits=commits,
        prs=prs,
        issues=issues,
        comments=comments,
        model_name=model_name,
    )

    return Accomplishments(
        time_period=f"{query_intent.start_date.strftime('%Y-%m-%d')} to {query_intent.end_date.strftime('%Y-%m-%d')}",
        major_accomplishments=major_accomplishments,
        projects_completed=projects_completed,
        skills_developed=skills_developed,
        challenges_overcome=challenges_overcome,
        summary_text=summary_text,
    )


def generate_summary(
    query_intent: QueryIntent,
    commits: List[CommitData],
    prs: List[PRData],
    issues: List[IssueData],
    comments: List[CommentData],
    template_type: Optional[str] = None,
    model_name: Optional[str] = None,
) -> SummaryOutput:
    """Generate a structured summary from collected data.

    Args:
        query_intent: Original query intent
        commits: List of commits
        prs: List of pull requests
        issues: List of issues
        comments: List of comments
        template_type: Specific template to use. If None, auto-detects.
        model_name: LLM model to use. If None, uses config default.

    Returns:
        SummaryOutput containing the generated summary
    """
    # Determine template type
    if template_type is None:
        template_type = detect_template_type(query_intent)

    # Generate summary based on template type
    if template_type == "daily":
        summary_data = generate_daily_digest(
            query_intent, commits, prs, issues, comments, model_name
        )
    elif template_type == "weekly":
        summary_data = generate_weekly_summary(
            query_intent, commits, prs, issues, comments, model_name
        )
    elif template_type == "project_focus":
        summary_data = generate_project_focus(
            query_intent, commits, prs, issues, comments, model_name
        )
    elif template_type == "activity_breakdown":
        summary_data = generate_activity_breakdown(
            query_intent, commits, prs, issues, comments, model_name
        )
    elif template_type == "accomplishments":
        summary_data = generate_accomplishments(
            query_intent, commits, prs, issues, comments, model_name
        )
    else:
        # Default to activity breakdown
        summary_data = generate_activity_breakdown(
            query_intent, commits, prs, issues, comments, model_name
        )

    return SummaryOutput(
        template_type=template_type,
        data=summary_data.dict(),
        query_intent=query_intent,
    )
