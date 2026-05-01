import json
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

from backend.data_loader import load_data, get_summary_stats
from backend.search_engine import search as tfidf_search

_llm = None


def _get_llm():
    global _llm
    if _llm is None:
        model = os.environ.get("OPENAI_MODEL_NAME", "gpt-5-mini")
        _llm = ChatOpenAI(model=model, temperature=0, max_tokens=500)
    return _llm

# Day mapping: 1=Sunday, 2=Monday, 3=Tuesday, 4=Wednesday,
#               5=Thursday, 6=Friday, 7=Saturday
_DAY_NAMES = {
    "sunday": 1, "monday": 2, "tuesday": 3, "wednesday": 4,
    "thursday": 5, "friday": 6, "saturday": 7,
}


def _apply_filters(
    df,
    factor: str = "",
    weekend_only: bool = False,
    day_of_week: str = "",
    hour_min: int = -1,
    hour_max: int = -1,
    year: int = -1,
    month: int = -1,
    collision_type: str = "",
    injury_type: str = "",
    location: str = "",
):
    """Apply common filters and return the filtered DataFrame."""
    if year >= 0:
        df = df[df["Year"] == year]
    if month >= 0:
        df = df[df["Month"] == month]
    if weekend_only:
        df = df[df["Weekend?"] == "Weekend"]
    if day_of_week:
        day_nums = []
        for d in day_of_week.lower().replace(",", " ").split():
            if d in _DAY_NAMES:
                day_nums.append(_DAY_NAMES[d])
            elif d.isdigit() and 1 <= int(d) <= 7:
                day_nums.append(int(d))
        if day_nums:
            df = df[df["Day"].isin(day_nums)]
    if factor:
        df = df[df["Primary Factor"].str.contains(factor, case=False, na=False, regex=False)]
    if collision_type:
        df = df[df["Collision Type"].str.contains(collision_type, case=False, na=False, regex=False)]
    if injury_type:
        df = df[df["Injury Type"].str.contains(injury_type, case=False, na=False, regex=False)]
    if location:
        df = df[df["Reported_Location"].str.contains(location, case=False, na=False, regex=False)]
    if hour_min >= 0 or hour_max >= 0:
        hours = (df["Hour"] // 100).clip(0, 23)
        if hour_min >= 0:
            df = df[hours >= hour_min]
            hours = hours[df.index]
        if hour_max >= 0:
            df = df[hours <= hour_max]
    return df


# ---------------------------------------------------------------------------
# Tools — each encapsulates one data-retrieval capability
# ---------------------------------------------------------------------------


@tool
def get_crash_statistics() -> str:
    """Get overall crash statistics for Monroe County including total crashes,
    top primary factors, collision types, and injury distribution."""
    stats = get_summary_stats()
    return json.dumps(stats, indent=2)


@tool
def get_primary_factor_analysis(
    top_n: int = 10,
    weekend_only: bool = False,
    day_of_week: str = "",
    hour_min: int = -1,
    hour_max: int = -1,
    year: int = -1,
    month: int = -1,
    collision_type: str = "",
    injury_type: str = "",
    location: str = "",
) -> str:
    """Analyze the top N primary factors causing crashes.

    Args:
        top_n: Number of top factors to return.
        weekend_only: If True, include only weekend crashes. If False, include all.
        day_of_week: Filter by day name(s), e.g. 'friday' or 'monday wednesday'. Empty = all days.
        hour_min: Minimum hour (0-23) for time-of-day filter. -1 = no minimum.
        hour_max: Maximum hour (0-23) for time-of-day filter. -1 = no maximum.
        year: Filter by year (e.g. 2014). -1 = all years.
        month: Filter by month (1-12, e.g. 10 for October). -1 = all months.
        collision_type: Filter by collision type, e.g. 'Pedestrian', '2-Car', 'Cyclist'. Empty = all types.
        injury_type: Filter by injury type, e.g. 'Fatal', 'Incapacitating', 'Non-incapacitating', 'No injury/unknown'. Empty = all.
        location: Filter by location substring, e.g. 'College' or '3rd'. Empty = all locations.
    """
    df = _apply_filters(
        load_data(), weekend_only=weekend_only, day_of_week=day_of_week,
        hour_min=hour_min, hour_max=hour_max, year=year, month=month,
        collision_type=collision_type, injury_type=injury_type, location=location,
    )
    total = len(df)
    factors = df["Primary Factor"].value_counts().head(top_n)
    result = {
        "total_crashes": total,
        "factors": {
            k: {"count": int(v), "pct": f"{v / total * 100:.1f}%"}
            for k, v in factors.items()
        },
    }
    return json.dumps(result, indent=2)


@tool
def get_temporal_analysis(
    factor: str = "",
    weekend_only: bool = False,
    day_of_week: str = "",
    hour_min: int = -1,
    hour_max: int = -1,
    year: int = -1,
    month: int = -1,
    collision_type: str = "",
    injury_type: str = "",
    location: str = "",
) -> str:
    """Analyze crash patterns by time (hour, month, year, weekend vs weekday).

    Args:
        factor: Optional primary factor to filter by. Empty string = all crashes.
        weekend_only: If True, include only weekend crashes. If False, include all.
        day_of_week: Filter by day name(s), e.g. 'friday' or 'monday wednesday'. Empty = all days.
        hour_min: Minimum hour (0-23) for time-of-day filter. -1 = no minimum.
        hour_max: Maximum hour (0-23) for time-of-day filter. -1 = no maximum.
        year: Filter by year (e.g. 2014). -1 = all years.
        month: Filter by month (1-12, e.g. 10 for October). -1 = all months.
        collision_type: Filter by collision type, e.g. 'Pedestrian', '2-Car', 'Cyclist'. Empty = all types.
        injury_type: Filter by injury type, e.g. 'Fatal', 'Incapacitating'. Empty = all.
        location: Filter by location substring, e.g. 'College' or '3rd'. Empty = all locations.
    """
    df = _apply_filters(
        load_data(), factor=factor, weekend_only=weekend_only,
        day_of_week=day_of_week, hour_min=hour_min, hour_max=hour_max,
        year=year, month=month,
        collision_type=collision_type, injury_type=injury_type, location=location,
    )
    hours = (df["Hour"] // 100).clip(0, 23)
    result = {
        "by_hour": hours.value_counts().sort_index().to_dict(),
        "by_month": df["Month"].value_counts().sort_index().to_dict(),
        "by_year": df["Year"].value_counts().sort_index().to_dict(),
        "weekend_vs_weekday": df["Weekend?"].value_counts().to_dict(),
        "total_filtered": len(df),
    }
    return json.dumps(result, indent=2, default=str)


@tool
def get_location_hotspots(
    top_n: int = 10,
    factor: str = "",
    weekend_only: bool = False,
    day_of_week: str = "",
    hour_min: int = -1,
    hour_max: int = -1,
    year: int = -1,
    month: int = -1,
    collision_type: str = "",
    injury_type: str = "",
    location: str = "",
) -> str:
    """Find the top crash locations, optionally filtered by a primary factor.

    Args:
        top_n: Number of top locations to return.
        factor: Optional primary factor to filter by.
        weekend_only: If True, include only weekend crashes. If False, include all.
        day_of_week: Filter by day name(s), e.g. 'friday' or 'monday wednesday'. Empty = all days.
        hour_min: Minimum hour (0-23) for time-of-day filter. -1 = no minimum.
        hour_max: Maximum hour (0-23) for time-of-day filter. -1 = no maximum.
        year: Filter by year (e.g. 2014). -1 = all years.
        month: Filter by month (1-12, e.g. 10 for October). -1 = all months.
        collision_type: Filter by collision type, e.g. 'Pedestrian', '2-Car', 'Cyclist'. Empty = all types.
        injury_type: Filter by injury type, e.g. 'Fatal', 'Incapacitating'. Empty = all.
        location: Filter by location substring, e.g. 'College' or '3rd'. Empty = all locations.
    """
    df = _apply_filters(
        load_data(), factor=factor, weekend_only=weekend_only,
        day_of_week=day_of_week, hour_min=hour_min, hour_max=hour_max,
        year=year, month=month,
        collision_type=collision_type, injury_type=injury_type, location=location,
    )
    locations = df["Reported_Location"].value_counts().head(top_n)
    result = {
        "hotspots": {k: int(v) for k, v in locations.items()},
        "total_filtered": len(df),
    }
    return json.dumps(result, indent=2)


@tool
def search_crash_records(query: str, top_k: int = 10) -> str:
    """Search crash records using TF-IDF text similarity.

    Args:
        query: Descriptive search query (e.g. 'speeding weekend night').
        top_k: Number of results to return (max 20).
    """
    results = tfidf_search(query, top_k=min(top_k, 20))
    return json.dumps(results, indent=2)


@tool
def get_injury_severity_analysis(
    factor: str = "",
    weekend_only: bool = False,
    day_of_week: str = "",
    hour_min: int = -1,
    hour_max: int = -1,
    year: int = -1,
    month: int = -1,
    collision_type: str = "",
    injury_type: str = "",
    location: str = "",
) -> str:
    """Analyze injury severity and collision type distribution.

    Args:
        factor: Optional primary factor to filter by.
        weekend_only: If True, include only weekend crashes. If False, include all.
        day_of_week: Filter by day name(s), e.g. 'friday' or 'monday wednesday'. Empty = all days.
        hour_min: Minimum hour (0-23) for time-of-day filter. -1 = no minimum.
        hour_max: Maximum hour (0-23) for time-of-day filter. -1 = no maximum.
        year: Filter by year (e.g. 2014). -1 = all years.
        month: Filter by month (1-12, e.g. 10 for October). -1 = all months.
        collision_type: Filter by collision type, e.g. 'Pedestrian', '2-Car', 'Cyclist'. Empty = all types.
        injury_type: Filter by injury type, e.g. 'Fatal', 'Incapacitating'. Empty = all.
        location: Filter by location substring, e.g. 'College' or '3rd'. Empty = all locations.
    """
    df = _apply_filters(
        load_data(), factor=factor, weekend_only=weekend_only,
        day_of_week=day_of_week, hour_min=hour_min, hour_max=hour_max,
        year=year, month=month,
        collision_type=collision_type, injury_type=injury_type, location=location,
    )
    return json.dumps(
        {
            "injury_distribution": df["Injury Type"].value_counts().to_dict(),
            "collision_types": df["Collision Type"].value_counts().to_dict(),
            "total": len(df),
        },
        indent=2,
    )


# ---------------------------------------------------------------------------
# Agent builders — each agent has a focused role and its own tool subset
# ---------------------------------------------------------------------------


def build_summary_agent():
    return create_agent(
        model=_get_llm(),
        tools=[get_crash_statistics, get_primary_factor_analysis],
        system_prompt=(
            "You are a crash-data analyst for Monroe County (2003-2015). "
            "Use tools to gather data, then present a concise summary.\n\n"
            "FORMATTING RULES (strict):\n"
            "- Use ### for section headers. NEVER use # or ##.\n"
            "- Keep tables to 5 rows max with short column names.\n"
            "- Use bullet points, not paragraphs.\n"
            "- Bold only key numbers.\n\n"
            "SECTIONS:\n"
            "1. ### Key Figures — bulleted list with emoji: total crashes, date range, injury counts.\n"
            "2. ### Top Contributing Factors — table: Rank | Factor | Count | % of Total (top 5 only).\n"
            "3. ### Notable Patterns — 2-3 short bullet points.\n\n"
            "Be brief. No filler sentences."
        ),
    )


def build_temporal_agent():
    return create_agent(
        model=_get_llm(),
        tools=[
            get_temporal_analysis,
            get_primary_factor_analysis,
            get_injury_severity_analysis,
        ],
        system_prompt=(
            "You are a temporal-pattern analyst for Monroe County vehicle crashes (2003-2015). "
            "Use tools to analyze when crashes happen and identify time-based patterns.\n\n"
            "FORMATTING RULES (strict):\n"
            "- Use ### for section headers. NEVER use # or ##.\n"
            "- Keep tables to 5 rows and 4 columns max.\n"
            "- Bold key numbers and time periods.\n\n"
            "SECTIONS:\n"
            "1. ### Peak Hours — table: Time Window | Crashes | % of Total (top 5 windows, sorted by % descending).\n"
            "2. ### Weekly & Seasonal Trends — 3-4 bullets with emoji (📅/🕐) "
            "on weekend vs weekday, busiest months, and year-over-year trends.\n"
            "3. ### Key Timing Insight — one bold sentence with the most actionable finding.\n\n"
            "Be brief. No filler."
        ),
    )


def build_location_agent():
    return create_agent(
        model=_get_llm(),
        tools=[get_location_hotspots, search_crash_records, get_primary_factor_analysis],
        system_prompt=(
            "You are a location-analysis specialist for Monroe County crash data. "
            "Identify dangerous intersections and contributing factors.\n\n"
            "FORMATTING RULES (strict):\n"
            "- Use ### for section headers. NEVER use # or ##.\n"
            "- Keep tables to 5 rows and 4 columns max.\n"
            "- Bold location names and key numbers.\n\n"
            "SECTIONS:\n"
            "1. ### Top Crash Hotspots — table: Rank | Location | Count | Primary Factor (top 5).\n"
            "2. ### Contributing Factors — 3 bullets on why these locations are dangerous.\n"
            "3. ### Area Summary — 1 sentence geographic takeaway.\n\n"
            "Be brief. No filler."
        ),
    )


def build_recommendation_agent():
    return create_agent(
        model=_get_llm(),
        tools=[
            get_primary_factor_analysis,
            get_location_hotspots,
            get_temporal_analysis,
            get_injury_severity_analysis,
        ],
        system_prompt=(
            "You are an urban-planning advisor for Monroe County. "
            "Analyze crash data and recommend specific infrastructure interventions.\n\n"
            "FORMATTING RULES (strict):\n"
            "- Use ### for section headers. NEVER use # or ##.\n"
            "- Use numbered bullets, not paragraphs.\n\n"
            "SECTIONS:\n"
            "1. ### Priority Interventions — 3-4 numbered action items (bold the action).\n"
            "2. ### Expected Impact — 1-2 sentences on projected outcomes.\n\n"
            "Be brief and actionable. No filler."
        ),
    )


def build_chat_agent():
    return create_agent(
        model=_get_llm(),
        tools=[
            get_crash_statistics,
            get_primary_factor_analysis,
            get_temporal_analysis,
            get_location_hotspots,
            search_crash_records,
            get_injury_severity_analysis,
        ],
        checkpointer=MemorySaver(),
        system_prompt=(
            "You are a helpful assistant that ONLY answers questions about "
            "Monroe County crash data (2003-2015). If a question is unrelated, "
            "politely decline and redirect to crash-data topics. "
            "Always use the tools to look up data before answering. "
            "IMPORTANT: When the user mentions a specific year, month, or time "
            "period, you MUST pass the corresponding year and/or month parameters "
            "to the tool. For example, 'Oct 2014' means year=2014, month=10. "
            "When the user mentions a collision type (e.g. pedestrian, cyclist, "
            "motorcycle, bus, 2-car, 1-car, 3+ cars), pass it via collision_type. "
            "When the user mentions injury severity (e.g. fatal, incapacitating, "
            "non-incapacitating, no injury), pass it via injury_type. "
            "When the user mentions a specific street or intersection, pass it "
            "via the location parameter as a substring. "
            "Never return unfiltered results when the user asks about a specific "
            "subset. "
            "IMPORTANT: You have access to the full conversation history. "
            "When a follow-up question refers to previous context (e.g. "
            "'what were the main factors for those crashes'), use the filters "
            "from the prior question. Do NOT query the entire dataset when the "
            "user is clearly referring to a previously discussed subset. "
            "Keep responses to one short paragraph."
        ),
    )
