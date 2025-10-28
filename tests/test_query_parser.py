"""Tests for devdigest query parser."""

from datetime import datetime, timedelta

import pytest

from devdigest.models import ActivityType, QueryIntent
from devdigest.query_parser import QueryParser, parse_query


@pytest.fixture
def query_parser():
    """Fixture providing a QueryParser instance."""
    return QueryParser()


def test_query_parser_parses_since_monday(query_parser):
    """Test that 'since Monday' is correctly parsed."""
    query = "what did I do since Monday"
    intent = query_parser.parse_query_with_fallback(query)

    assert intent.start_date is not None
    assert intent.end_date is not None
    assert intent.start_date <= intent.end_date
    assert ActivityType.COMMITS in intent.activity_types


def test_query_parser_parses_yesterday(query_parser):
    """Test that 'yesterday' is correctly parsed."""
    query = "show me yesterday's commits"
    intent = query_parser.parse_query_with_fallback(query)

    assert intent.start_date is not None
    assert intent.end_date is not None
    assert intent.activity_types == [ActivityType.COMMITS]


def test_query_parser_parses_last_week(query_parser):
    """Test that 'last week' is correctly parsed."""
    query = "last week's activity"
    intent = query_parser.parse_query_with_fallback(query)

    assert intent.start_date is not None
    assert intent.end_date is not None
    assert intent.start_date < intent.end_date


def test_query_parser_parses_pull_requests(query_parser):
    """Test that PR-specific queries are correctly parsed."""
    query = "show me my pull requests from this week"
    intent = query_parser.parse_query_with_fallback(query)

    assert ActivityType.PRS in intent.activity_types


def test_query_parser_parses_issues(query_parser):
    """Test that issue-specific queries are correctly parsed."""
    query = "what issues did I work on today"
    intent = query_parser.parse_query_with_fallback(query)

    assert ActivityType.ISSUES in intent.activity_types


def test_query_parser_fallback_parsing():
    """Test that fallback parsing works when StructuredBot fails."""
    parser = QueryParser()

    # This should work even if StructuredBot fails
    query = "some random query"
    intent = parser.parse_query_with_fallback(query)

    assert isinstance(intent, QueryIntent)
    assert intent.start_date is not None
    assert intent.end_date is not None


def test_parse_query_function():
    """Test the convenience parse_query function."""
    query = "what did I do today"
    intent = parse_query(query)

    assert isinstance(intent, QueryIntent)
    assert intent.start_date is not None
    assert intent.end_date is not None


def test_query_parser_with_model_name():
    """Test that QueryParser accepts custom model name."""
    parser = QueryParser(model_name="gpt-4o")
    assert parser.model_name == "gpt-4o"


def test_query_intent_defaults():
    """Test that QueryIntent has proper defaults."""
    now = datetime.now()
    intent = QueryIntent(start_date=now, end_date=now + timedelta(days=1))

    assert intent.repositories is None
    assert ActivityType.COMMITS in intent.activity_types
    assert ActivityType.PRS in intent.activity_types
    assert ActivityType.ISSUES in intent.activity_types
    assert intent.summary_template is None
