"""Query parser using StructuredBot to parse natural language queries."""

from datetime import datetime, timedelta
from typing import Optional

import llamabot as lmb
from loguru import logger

from .config import get_config
from .models import ActivityType, QueryIntent


@lmb.prompt("system")
def query_parser_system_prompt():
    """System prompt for query parsing."""
    return """You are a query parser for a development activity summarization tool.

Your job is to parse natural language queries about development activity into structured data.

IMPORTANT RULES:
1. Always provide start_date and end_date as datetime objects
2. If no specific time is mentioned, assume reasonable defaults:
   - "today" = today 00:00 to now
   - "yesterday" = yesterday 00:00 to yesterday 23:59
   - "this week" = Monday 00:00 of current week to now
   - "last week" = Monday 00:00 to Sunday 23:59 of previous week
   - "since Monday" = Monday 00:00 of current week to now
   - "since beginning of week" = Monday 00:00 of current week to now
   - "this month" = 1st of current month 00:00 to now
   - "last month" = 1st to last day of previous month
3. For repositories, extract any mentioned repo paths or names
4. For activity_types, infer from context:
   - "commits" = commits
   - "pull requests" or "PRs" = prs
   - "issues" = issues
   - "reviews" = reviews
   - "comments" = comments
5. For summary_template, infer from context:
   - "daily" or "today" = daily
   - "weekly" or "this week" = weekly
   - "project" or specific repo = project_focus
   - "breakdown" or "by type" = activity_breakdown
   - "accomplishments" = accomplishments

Examples:
- "what did I do since Monday" → start_date: Monday 00:00, end_date: now, activity_types: [commits, prs, issues]
- "show me yesterday's commits" → start_date: yesterday 00:00, end_date: yesterday 23:59, activity_types: [commits]
- "last week's pull requests" → start_date: Monday of last week, end_date: Sunday of last week, activity_types: [prs]
- "this month's activity in my-project repo" → start_date: 1st of month, end_date: now, repositories: ["my-project"], activity_types: [commits, prs, issues]

Always be precise with dates and comprehensive with activity types unless specifically limited."""


def create_query_bot(model_name: Optional[str] = None) -> lmb.StructuredBot:
    """Create a StructuredBot for query parsing.

    Args:
        model_name: LLM model to use. If None, uses config default.

    Returns:
        Configured StructuredBot instance
    """
    config = get_config()
    model = model_name or config.default_model

    return lmb.StructuredBot(
        system_prompt=query_parser_system_prompt(),
        pydantic_model=QueryIntent,
        model_name=model,
        api_base=config.api_base,
        max_retries=config.max_retries,
        temperature=config.temperature,
    )


def parse_query_with_llm(query: str, model_name: Optional[str] = None) -> QueryIntent:
    """Parse a natural language query using StructuredBot.

    Args:
        query: Natural language query string
        model_name: LLM model to use. If None, uses config default.

    Returns:
        Parsed QueryIntent object

    Raises:
        ValueError: If query cannot be parsed
    """
    bot = create_query_bot(model_name)

    try:
        current_time = datetime.now()
        context_query = f"""
Current time: {current_time.strftime("%Y-%m-%d %H:%M:%S")}
Current day of week: {current_time.strftime("%A")}

Query: {query}
"""

        intent = bot(context_query)
        return intent

    except Exception as e:
        raise ValueError(f"Failed to parse query '{query}': {str(e)}")


def fallback_parse(query: str) -> QueryIntent:
    """Fallback parser using simple keyword matching.

    Args:
        query: Natural language query string

    Returns:
        QueryIntent with basic parsing
    """
    query_lower = query.lower()
    now = datetime.now()

    # Determine time range
    if "today" in query_lower:
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif "yesterday" in query_lower:
        yesterday = now - timedelta(days=1)
        start_date = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
    elif "this week" in query_lower or "since monday" in query_lower:
        # Get Monday of current week
        days_since_monday = now.weekday()
        monday = now - timedelta(days=days_since_monday)
        start_date = monday.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif "last week" in query_lower:
        # Get Monday of last week
        days_since_monday = now.weekday()
        last_monday = now - timedelta(days=days_since_monday + 7)
        start_date = last_monday.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=6, hours=23, minutes=59, seconds=59)
    elif "this month" in query_lower:
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif "last month" in query_lower:
        # First day of last month
        if now.month == 1:
            start_date = now.replace(
                year=now.year - 1,
                month=12,
                day=1,
                hour=0,
                minute=0,
                second=0,
                microsecond=0,
            )
        else:
            start_date = now.replace(
                month=now.month - 1,
                day=1,
                hour=0,
                minute=0,
                second=0,
                microsecond=0,
            )
        # Last day of last month
        if now.month == 1:
            end_date = now.replace(
                year=now.year - 1,
                month=12,
                day=31,
                hour=23,
                minute=59,
                second=59,
                microsecond=999999,
            )
        else:
            # Get last day of previous month
            prev_month = now.replace(month=now.month - 1, day=1)
            if prev_month.month in [1, 3, 5, 7, 8, 10, 12]:
                last_day = 31
            elif prev_month.month in [4, 6, 9, 11]:
                last_day = 30
            else:  # February
                last_day = 29 if prev_month.year % 4 == 0 else 28
            end_date = prev_month.replace(
                day=last_day, hour=23, minute=59, second=59, microsecond=999999
            )
    else:
        # Default to last week
        days_since_monday = now.weekday()
        last_monday = now - timedelta(days=days_since_monday + 7)
        start_date = last_monday.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=6, hours=23, minutes=59, seconds=59)

    # Determine activity types
    activity_types = [ActivityType.COMMITS, ActivityType.PRS, ActivityType.ISSUES]
    if "commit" in query_lower:
        activity_types = [ActivityType.COMMITS]
    elif "pull request" in query_lower or "pr" in query_lower:
        activity_types = [ActivityType.PRS]
    elif "issue" in query_lower:
        activity_types = [ActivityType.ISSUES]
    elif "review" in query_lower:
        activity_types = [ActivityType.REVIEWS]
    elif "comment" in query_lower:
        activity_types = [ActivityType.COMMENTS]

    # Determine summary template
    summary_template = None
    if "daily" in query_lower or "today" in query_lower:
        summary_template = "daily"
    elif "weekly" in query_lower or "week" in query_lower:
        summary_template = "weekly"
    elif "project" in query_lower:
        summary_template = "project_focus"
    elif "breakdown" in query_lower:
        summary_template = "activity_breakdown"
    elif "accomplishment" in query_lower:
        summary_template = "accomplishments"

    return QueryIntent(
        start_date=start_date,
        end_date=end_date,
        repositories=None,
        activity_types=activity_types,
        summary_template=summary_template,
    )


def parse_query(query: str, model_name: Optional[str] = None) -> QueryIntent:
    """Parse a natural language query into QueryIntent with fallback.

    Args:
        query: Natural language query string
        model_name: LLM model to use. If None, uses config default.

    Returns:
        Parsed QueryIntent object
    """
    try:
        return parse_query_with_llm(query, model_name)
    except ValueError as e:
        # Log the fallback and the reason
        logger.warning(f"StructuredBot parsing failed for query '{query}': {e}")
        logger.info("Falling back to simple keyword-based parsing")
        return fallback_parse(query)
