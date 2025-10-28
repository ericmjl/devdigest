"""Tests for devdigest models."""

from datetime import datetime

from devdigest.models import (
    ActivityBreakdown,
    ActivityType,
    CommitData,
    DailyDigest,
    IssueData,
    PRData,
    QueryIntent,
    SummaryOutput,
    WeeklySummary,
)


def test_activity_type_enum():
    """Test ActivityType enum values."""
    assert ActivityType.COMMITS == "commits"
    assert ActivityType.PRS == "prs"
    assert ActivityType.ISSUES == "issues"
    assert ActivityType.COMMENTS == "comments"
    assert ActivityType.REVIEWS == "reviews"


def test_query_intent_creation():
    """Test QueryIntent model creation."""
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 1, 2)

    intent = QueryIntent(
        start_date=start_date,
        end_date=end_date,
        repositories=["/repo1", "/repo2"],
        activity_types=[ActivityType.COMMITS, ActivityType.PRS],
        summary_template="daily",
    )

    assert intent.start_date == start_date
    assert intent.end_date == end_date
    assert intent.repositories == ["/repo1", "/repo2"]
    assert intent.activity_types == [ActivityType.COMMITS, ActivityType.PRS]
    assert intent.summary_template == "daily"


def test_query_intent_defaults():
    """Test QueryIntent default values."""
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 1, 2)

    intent = QueryIntent(start_date=start_date, end_date=end_date)

    assert intent.repositories is None
    assert intent.activity_types == [
        ActivityType.COMMITS,
        ActivityType.PRS,
        ActivityType.ISSUES,
    ]
    assert intent.summary_template is None


def test_commit_data_creation():
    """Test CommitData model creation."""
    commit = CommitData(
        hash="abc123",
        message="Test commit",
        author="Test Author",
        email="test@example.com",
        date=datetime(2024, 1, 1),
        repository="/test/repo",
        files_changed=["file1.py", "file2.py"],
        lines_added=10,
        lines_deleted=5,
    )

    assert commit.hash == "abc123"
    assert commit.message == "Test commit"
    assert commit.author == "Test Author"
    assert commit.email == "test@example.com"
    assert commit.repository == "/test/repo"
    assert commit.files_changed == ["file1.py", "file2.py"]
    assert commit.lines_added == 10
    assert commit.lines_deleted == 5


def test_commit_data_defaults():
    """Test CommitData default values."""
    commit = CommitData(
        hash="abc123",
        message="Test commit",
        author="Test Author",
        email="test@example.com",
        date=datetime(2024, 1, 1),
        repository="/test/repo",
    )

    assert commit.files_changed == []
    assert commit.lines_added == 0
    assert commit.lines_deleted == 0


def test_pr_data_creation():
    """Test PRData model creation."""
    pr = PRData(
        number=123,
        title="Test PR",
        state="open",
        author="testuser",
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 2),
        merged_at=None,
        repository="owner/repo",
        url="https://github.com/owner/repo/pull/123",
        body="Test PR description",
    )

    assert pr.number == 123
    assert pr.title == "Test PR"
    assert pr.state == "open"
    assert pr.author == "testuser"
    assert pr.repository == "owner/repo"
    assert pr.url == "https://github.com/owner/repo/pull/123"
    assert pr.body == "Test PR description"


def test_issue_data_creation():
    """Test IssueData model creation."""
    issue = IssueData(
        number=456,
        title="Test Issue",
        state="open",
        author="testuser",
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 2),
        closed_at=None,
        repository="owner/repo",
        url="https://github.com/owner/repo/issues/456",
        body="Test issue description",
        labels=["bug", "enhancement"],
    )

    assert issue.number == 456
    assert issue.title == "Test Issue"
    assert issue.state == "open"
    assert issue.author == "testuser"
    assert issue.repository == "owner/repo"
    assert issue.url == "https://github.com/owner/repo/issues/456"
    assert issue.body == "Test issue description"
    assert issue.labels == ["bug", "enhancement"]


def test_daily_digest_creation():
    """Test DailyDigest model creation."""
    date = datetime(2024, 1, 1)
    commits = [
        CommitData(
            hash="abc123",
            message="Test commit",
            author="Test Author",
            email="test@example.com",
            date=date,
            repository="/test/repo",
        )
    ]

    digest = DailyDigest(
        date=date,
        commits=commits,
        prs_created=[],
        prs_reviewed=[],
        issues_addressed=[],
        comments_made=[],
        repositories_touched=["/test/repo"],
        summary_text="Test summary",
    )

    assert digest.date == date
    assert len(digest.commits) == 1
    assert digest.commits[0].hash == "abc123"
    assert digest.repositories_touched == ["/test/repo"]
    assert digest.summary_text == "Test summary"


def test_weekly_summary_creation():
    """Test WeeklySummary model creation."""
    week_start = datetime(2024, 1, 1)
    week_end = datetime(2024, 1, 7)

    summary = WeeklySummary(
        week_start=week_start,
        week_end=week_end,
        total_commits=10,
        total_prs=5,
        total_issues=3,
        repositories_worked=["repo1", "repo2"],
        key_achievements=["Achievement 1", "Achievement 2"],
        summary_text="Weekly summary",
    )

    assert summary.week_start == week_start
    assert summary.week_end == week_end
    assert summary.total_commits == 10
    assert summary.total_prs == 5
    assert summary.total_issues == 3
    assert summary.repositories_worked == ["repo1", "repo2"]
    assert len(summary.key_achievements) == 2
    assert summary.summary_text == "Weekly summary"


def test_activity_breakdown_creation():
    """Test ActivityBreakdown model creation."""
    breakdown = ActivityBreakdown(
        time_period="2024-01-01 to 2024-01-07",
        commits=[],
        prs=[],
        issues=[],
        comments=[],
        activity_stats={
            "commits": 10,
            "pull_requests": 5,
            "issues": 3,
            "comments": 2,
            "total_activities": 20,
        },
        summary_text="Activity breakdown",
    )

    assert breakdown.time_period == "2024-01-01 to 2024-01-07"
    assert breakdown.activity_stats["commits"] == 10
    assert breakdown.activity_stats["total_activities"] == 20
    assert breakdown.summary_text == "Activity breakdown"


def test_summary_output_creation():
    """Test SummaryOutput model creation."""
    query_intent = QueryIntent(
        start_date=datetime(2024, 1, 1), end_date=datetime(2024, 1, 2)
    )

    output = SummaryOutput(
        template_type="daily", data={"test": "data"}, query_intent=query_intent
    )

    assert output.template_type == "daily"
    assert output.data == {"test": "data"}
    assert output.query_intent == query_intent
    assert isinstance(output.generated_at, datetime)


def test_model_serialization():
    """Test that models can be serialized to dict."""
    commit = CommitData(
        hash="abc123",
        message="Test commit",
        author="Test Author",
        email="test@example.com",
        date=datetime(2024, 1, 1),
        repository="/test/repo",
    )

    commit_dict = commit.dict()

    assert commit_dict["hash"] == "abc123"
    assert commit_dict["message"] == "Test commit"
    assert commit_dict["author"] == "Test Author"
    assert commit_dict["lines_added"] == 0  # default value


def test_model_json_serialization():
    """Test that models can be serialized to JSON."""
    commit = CommitData(
        hash="abc123",
        message="Test commit",
        author="Test Author",
        email="test@example.com",
        date=datetime(2024, 1, 1),
        repository="/test/repo",
    )

    json_str = commit.json()

    assert "abc123" in json_str
    assert "Test commit" in json_str
    assert "Test Author" in json_str
