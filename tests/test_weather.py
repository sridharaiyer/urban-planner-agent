"""Unit tests for the get_weather_analysis tool in backend.agents."""

import json
from unittest.mock import patch

import pandas as pd
import pytest

from backend.agents import get_weather_analysis

# ---------------------------------------------------------------------------
# Fixture — small synthetic DataFrame with weather columns
# ---------------------------------------------------------------------------


@pytest.fixture()
def weather_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Year": [2015, 2015, 2015, 2014, 2014],
            "Month": [1, 1, 6, 10, 12],
            "Day": [5, 5, 15, 2, 4],
            "Weekend?": ["Weekday", "Weekday", "Weekend", "Weekday", "Weekday"],
            "Hour": [0, 800, 1500, 900, 1100],
            "Collision Type": [
                "2-Car", "Pedestrian", "2-Car", "Cyclist", "2-Car",
            ],
            "Injury Type": [
                "No injury/unknown", "Fatal", "Non-incapacitating",
                "Incapacitating", "No injury/unknown",
            ],
            "Primary Factor": [
                "FOLLOWING TOO CLOSELY",
                "UNSAFE SPEED",
                "OTHER (DRIVER) - EXPLAIN IN NARRATIVE",
                "FAILURE TO YIELD RIGHT OF WAY",
                "FOLLOWING TOO CLOSELY",
            ],
            "Reported_Location": [
                "1ST & FESS", "3RD & COLLEGE AVE", "S COLLEGE MALL RD",
                "10TH & WALNUT", "GATES & JACOBS",
            ],
            "Latitude": [39.159, 39.161, 39.165, 39.150, 39.166],
            "Longitude": [-86.526, -86.535, -86.576, -86.558, -86.576],
            "Weather_Temperature_C": [-4.0, 2.0, 28.0, 12.0, -1.5],
            "Weather_Precipitation_mm": [0.0, 1.2, 0.0, 0.5, 3.0],
            "Weather_Code": [3, 63, 0, 61, 71],
            "Weather_Condition": [
                "Cloudy", "Rain/Freezing rain", "Clear", "Rain/Freezing rain", "Snow",
            ],
        }
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestGetWeatherAnalysis:
    @patch("backend.agents.load_data")
    def test_all_crashes(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({})
        data = json.loads(raw)

        assert data["total_crashes"] == 5
        assert data["crashes_with_weather_data"] == 5
        # 2 rain + 1 snow = 3 with precipitation
        assert data["crashes_with_precipitation"] == 3
        assert "Rain/Freezing rain" in data["weather_conditions"]
        assert data["weather_conditions"]["Rain/Freezing rain"]["count"] == 2

    @patch("backend.agents.load_data")
    def test_filter_by_year(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({"year": 2015})
        data = json.loads(raw)
        assert data["total_crashes"] == 3

    @patch("backend.agents.load_data")
    def test_filter_by_weather_condition(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({"weather_condition": "Rain"})
        data = json.loads(raw)
        assert data["total_crashes"] == 2
        assert data["crashes_with_precipitation"] == 2

    @patch("backend.agents.load_data")
    def test_filter_by_snow(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({"weather_condition": "Snow"})
        data = json.loads(raw)
        assert data["total_crashes"] == 1

    @patch("backend.agents.load_data")
    def test_temperature_bins(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({})
        data = json.loads(raw)
        bins = data["temperature_distribution"]
        assert bins["below_freezing (<0°C)"] == 2   # -4.0, -1.5
        assert bins["cold (0-10°C)"] == 1            # 2.0
        assert bins["cool (10-20°C)"] == 1           # 12.0
        assert bins["warm (20-30°C)"] == 1           # 28.0
        assert bins["hot (>30°C)"] == 0

    @patch("backend.agents.load_data")
    def test_no_matching_crashes(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({"year": 2020})
        data = json.loads(raw)
        assert "error" in data

    @patch("backend.agents.load_data")
    def test_combined_filters(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({"year": 2015, "month": 1})
        data = json.loads(raw)
        assert data["total_crashes"] == 2
        bins = data["temperature_distribution"]
        assert bins["below_freezing (<0°C)"] == 1
        assert bins["cold (0-10°C)"] == 1

    @patch("backend.agents.load_data")
    def test_precipitation_percentage(self, mock_load, weather_df):
        mock_load.return_value = weather_df
        raw = get_weather_analysis.invoke({})
        data = json.loads(raw)
        # 3/5 = 60.0%
        assert data["precipitation_pct"] == "60.0%"
