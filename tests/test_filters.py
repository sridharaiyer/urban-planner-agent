"""Unit tests for _apply_filters in backend.agents."""

import pandas as pd
import pytest

from backend.agents import _apply_filters

# ---------------------------------------------------------------------------
# Fixture — small synthetic DataFrame that covers every filter dimension
# ---------------------------------------------------------------------------

@pytest.fixture()
def sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Year": [2013, 2014, 2014, 2014, 2015],
            "Month": [6, 10, 10, 12, 3],
            "Day": [6, 2, 7, 4, 1],          # Fri, Mon, Sat, Wed, Sun
            "Weekend?": ["Weekday", "Weekday", "Weekend", "Weekday", "Weekend"],
            "Hour": [800, 1500, 2300, 900, 1100],
            "Collision Type": [
                "2-Car",
                "Pedestrian",
                "Cyclist",
                "2-Car",
                "Moped/Motorcycle",
            ],
            "Injury Type": [
                "No injury/unknown",
                "Fatal",
                "Incapacitating",
                "Non-incapacitating",
                "No injury/unknown",
            ],
            "Primary Factor": [
                "FOLLOWING TOO CLOSELY",
                "FAILURE TO YIELD RIGHT OF WAY",
                "UNSAFE SPEED",
                "FOLLOWING TOO CLOSELY",
                "OTHER (DRIVER) - EXPLAIN IN NARRATIVE",
            ],
            "Reported_Location": [
                "1ST & FESS",
                "3RD & COLLEGE AVE",
                "S COLLEGE MALL RD",
                "10TH & WALNUT",
                "GATES & JACOBS",
            ],
        }
    )


# ---------------------------------------------------------------------------
# Year filter
# ---------------------------------------------------------------------------

class TestYearFilter:
    def test_specific_year(self, sample_df):
        result = _apply_filters(sample_df, year=2014)
        assert list(result["Year"]) == [2014, 2014, 2014]

    def test_year_no_match(self, sample_df):
        result = _apply_filters(sample_df, year=2010)
        assert len(result) == 0

    def test_year_disabled(self, sample_df):
        result = _apply_filters(sample_df, year=-1)
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Month filter
# ---------------------------------------------------------------------------

class TestMonthFilter:
    def test_specific_month(self, sample_df):
        result = _apply_filters(sample_df, month=10)
        assert len(result) == 2
        assert all(result["Month"] == 10)

    def test_month_no_match(self, sample_df):
        result = _apply_filters(sample_df, month=1)
        assert len(result) == 0

    def test_month_disabled(self, sample_df):
        result = _apply_filters(sample_df, month=-1)
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Year + month combined
# ---------------------------------------------------------------------------

class TestYearMonthCombined:
    def test_oct_2014(self, sample_df):
        result = _apply_filters(sample_df, year=2014, month=10)
        assert len(result) == 2

    def test_dec_2013_empty(self, sample_df):
        result = _apply_filters(sample_df, year=2013, month=12)
        assert len(result) == 0


# ---------------------------------------------------------------------------
# Weekend filter
# ---------------------------------------------------------------------------

class TestWeekendFilter:
    def test_weekend_only(self, sample_df):
        result = _apply_filters(sample_df, weekend_only=True)
        assert len(result) == 2
        assert all(result["Weekend?"] == "Weekend")

    def test_weekend_false_returns_all(self, sample_df):
        result = _apply_filters(sample_df, weekend_only=False)
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Day-of-week filter
# ---------------------------------------------------------------------------

class TestDayOfWeekFilter:
    def test_single_day_name(self, sample_df):
        result = _apply_filters(sample_df, day_of_week="friday")
        assert len(result) == 1
        assert result.iloc[0]["Day"] == 6

    def test_multiple_day_names(self, sample_df):
        result = _apply_filters(sample_df, day_of_week="monday saturday")
        assert len(result) == 2

    def test_numeric_day(self, sample_df):
        # Day 1 = Sunday
        result = _apply_filters(sample_df, day_of_week="1")
        assert len(result) == 1

    def test_comma_separated(self, sample_df):
        result = _apply_filters(sample_df, day_of_week="friday, saturday")
        assert len(result) == 2

    def test_empty_returns_all(self, sample_df):
        result = _apply_filters(sample_df, day_of_week="")
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Hour range filter
# ---------------------------------------------------------------------------

class TestHourFilter:
    def test_hour_min(self, sample_df):
        # Hours (raw -> mapped): 800->8, 1500->15, 2300->23, 900->9, 1100->11
        result = _apply_filters(sample_df, hour_min=15)
        assert len(result) == 2  # 1500 and 2300

    def test_hour_max(self, sample_df):
        result = _apply_filters(sample_df, hour_max=9)
        assert len(result) == 2  # 800 and 900

    def test_hour_range(self, sample_df):
        result = _apply_filters(sample_df, hour_min=9, hour_max=15)
        assert len(result) == 3  # 900, 1100, 1500

    def test_hour_disabled(self, sample_df):
        result = _apply_filters(sample_df, hour_min=-1, hour_max=-1)
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Primary factor filter
# ---------------------------------------------------------------------------

class TestFactorFilter:
    def test_exact_substring(self, sample_df):
        result = _apply_filters(sample_df, factor="FOLLOWING TOO CLOSELY")
        assert len(result) == 2

    def test_case_insensitive(self, sample_df):
        result = _apply_filters(sample_df, factor="unsafe speed")
        assert len(result) == 1

    def test_partial_match(self, sample_df):
        result = _apply_filters(sample_df, factor="YIELD")
        assert len(result) == 1

    def test_no_match(self, sample_df):
        result = _apply_filters(sample_df, factor="NONEXISTENT")
        assert len(result) == 0

    def test_empty_returns_all(self, sample_df):
        result = _apply_filters(sample_df, factor="")
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Collision type filter
# ---------------------------------------------------------------------------

class TestCollisionTypeFilter:
    def test_pedestrian(self, sample_df):
        result = _apply_filters(sample_df, collision_type="Pedestrian")
        assert len(result) == 1
        assert result.iloc[0]["Collision Type"] == "Pedestrian"

    def test_case_insensitive(self, sample_df):
        result = _apply_filters(sample_df, collision_type="cyclist")
        assert len(result) == 1

    def test_partial_match(self, sample_df):
        result = _apply_filters(sample_df, collision_type="Car")
        assert len(result) == 2  # "2-Car" x2

    def test_no_match(self, sample_df):
        result = _apply_filters(sample_df, collision_type="Bus")
        assert len(result) == 0

    def test_empty_returns_all(self, sample_df):
        result = _apply_filters(sample_df, collision_type="")
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Injury type filter
# ---------------------------------------------------------------------------

class TestInjuryTypeFilter:
    def test_fatal(self, sample_df):
        result = _apply_filters(sample_df, injury_type="Fatal")
        assert len(result) == 1

    def test_case_insensitive(self, sample_df):
        result = _apply_filters(sample_df, injury_type="fatal")
        assert len(result) == 1

    def test_partial_match(self, sample_df):
        result = _apply_filters(sample_df, injury_type="incapacitating")
        # Matches both "Incapacitating" and "Non-incapacitating"
        assert len(result) == 2

    def test_no_match(self, sample_df):
        result = _apply_filters(sample_df, injury_type="NONEXISTENT")
        assert len(result) == 0

    def test_empty_returns_all(self, sample_df):
        result = _apply_filters(sample_df, injury_type="")
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Location filter
# ---------------------------------------------------------------------------

class TestLocationFilter:
    def test_exact_location(self, sample_df):
        result = _apply_filters(sample_df, location="1ST & FESS")
        assert len(result) == 1

    def test_substring(self, sample_df):
        result = _apply_filters(sample_df, location="COLLEGE")
        assert len(result) == 2  # "3RD & COLLEGE AVE" and "S COLLEGE MALL RD"

    def test_case_insensitive(self, sample_df):
        result = _apply_filters(sample_df, location="walnut")
        assert len(result) == 1

    def test_no_match(self, sample_df):
        result = _apply_filters(sample_df, location="NOWHERE")
        assert len(result) == 0

    def test_empty_returns_all(self, sample_df):
        result = _apply_filters(sample_df, location="")
        assert len(result) == len(sample_df)


# ---------------------------------------------------------------------------
# Combined filters
# ---------------------------------------------------------------------------

class TestCombinedFilters:
    def test_year_month_collision(self, sample_df):
        result = _apply_filters(
            sample_df, year=2014, month=10, collision_type="Pedestrian"
        )
        assert len(result) == 1
        assert result.iloc[0]["Injury Type"] == "Fatal"

    def test_weekend_hour_factor(self, sample_df):
        result = _apply_filters(
            sample_df, weekend_only=True, hour_min=20, factor="UNSAFE SPEED"
        )
        assert len(result) == 1
        assert result.iloc[0]["Hour"] == 2300

    def test_all_filters_narrow_to_one(self, sample_df):
        result = _apply_filters(
            sample_df,
            year=2014,
            month=10,
            weekend_only=False,
            day_of_week="monday",
            hour_min=10,
            hour_max=20,
            factor="YIELD",
            collision_type="Pedestrian",
            injury_type="Fatal",
            location="COLLEGE",
        )
        assert len(result) == 1

    def test_all_filters_empty_result(self, sample_df):
        result = _apply_filters(
            sample_df,
            year=2014,
            month=10,
            collision_type="Pedestrian",
            injury_type="No injury",
        )
        assert len(result) == 0


# ---------------------------------------------------------------------------
# No filters = identity
# ---------------------------------------------------------------------------

class TestNoFilters:
    def test_no_filters_returns_all(self, sample_df):
        result = _apply_filters(sample_df)
        assert len(result) == len(sample_df)

    def test_all_defaults_returns_all(self, sample_df):
        result = _apply_filters(
            sample_df,
            factor="",
            weekend_only=False,
            day_of_week="",
            hour_min=-1,
            hour_max=-1,
            year=-1,
            month=-1,
            collision_type="",
            injury_type="",
            location="",
        )
        assert len(result) == len(sample_df)
