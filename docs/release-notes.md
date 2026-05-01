# Release Notes

## v0.2.0 — Weather-Enriched Analysis & Agent Orchestration Improvements

_Release date: May 2026_

### Highlights

This release adds **weather-condition analysis** to the crash dataset, improves **agent orchestration** so the Recommendation agent builds on prior findings, and introduces **end-to-end tests** in CI.

---

### New Features

#### Weather Data Enrichment
- The crash CSV has been **pre-enriched** with historical hourly weather from the [Open-Meteo Archive API](https://open-meteo.com/), adding four new columns:
  - `Weather_Temperature_C` — temperature at the crash hour
  - `Weather_Precipitation_mm` — precipitation at the crash hour
  - `Weather_Code` — WMO weather code
  - `Weather_Condition` — human-readable condition label (Clear, Cloudy, Rain, Snow, Fog, Thunderstorm, etc.)
- **New tool `get_weather_analysis`** — aggregates weather conditions, temperature distribution, and precipitation stats for any filtered set of crashes.
- Weather analysis is now available in the **Temporal**, **Recommendation**, and **Chat** agents.
- The **Data Overview** (`get_summary_stats`) now includes a `weather_conditions` breakdown.

#### Improved Agent Orchestration
- The **Recommendation agent** now receives prior analysis output (Data Overview, Temporal Patterns, Crash Hotspots) as context, enabling it to synthesize findings from earlier agents rather than re-running tools independently.
- A new `context` field on `AnalysisRequest` carries the prior analysis text to the backend.
- The Recommendation agent's system prompt has been redesigned with a **Key Findings Summary** section that references specific data from the prior analyses.

#### Temporal Analysis Enhancements
- **Peak-hour sliding windows** — the `get_temporal_analysis` tool now pre-computes 2-hour sliding windows and returns a ranked `peak_hour_windows_top5` array, ensuring consistent and accurate peak-hour tables.

#### Frontend UX Improvements
- **Step gating** — the Infrastructure Recommendations card is disabled until Data Overview, Temporal Patterns, and Crash Hotspots have all been run, ensuring the recommendation agent has full context.
- Disabled state shows an amber notice: _"Please run Data Overview, Temporal Patterns, and Crash Hotspots first so the recommendations can build on their findings."_

---

### CI / Testing

- **E2E test job** added to `.github/workflows/tests.yml` — installs Node.js, Playwright, and runs frontend end-to-end tests on every push and PR.
- **New test file `tests/test_weather.py`** — unit tests for `get_weather_analysis` covering unfiltered queries, year filtering, weather condition filtering, and temperature distribution.

---

### Backend Changes

| File | Change |
|------|--------|
| `backend/agents.py` | Added `get_weather_analysis` tool; updated Temporal, Recommendation, and Chat agent tool lists and system prompts; added peak-hour sliding-window logic. |
| `backend/data_loader.py` | Parses new weather columns (`Weather_Temperature_C`, `Weather_Precipitation_mm`, `Weather_Code`, `Weather_Condition`); added `weather_conditions` to summary stats. |
| `backend/main.py` | Injects prior-analysis context into the Recommendation agent query. |
| `backend/models.py` | Added optional `context` field to `AnalysisRequest`. |

### Frontend Changes

| File | Change |
|------|--------|
| `frontend/src/components/AnalysisCard.tsx` | Added `disabled` and `disabledMessage` props for step gating. |
| `frontend/src/components/InsightFlow.tsx` | Tracks prerequisite completion; passes accumulated analysis context to `analyzeRecommendations`; gates the Recommendations card. |
| `frontend/src/lib/api.ts` | `analyzeRecommendations()` now accepts an optional `context` parameter. |

### Data

- `data/monroe_county_car_crach_2003-2015.csv` — enriched with weather columns for all ~108K crash records.

---

### Removals

- **`hello.py`** — removed placeholder script (served no purpose).
- **`scripts/enrich_weather.py`** — removed one-time weather enrichment script; the CSV is already enriched and the script is no longer needed.

---

### Upgrade Notes

- Run `uv sync` to pick up any dependency changes.
- The enriched CSV is included in the repository — no additional data-preparation step is required.
- No breaking API changes — the new `context` field on `/api/analyze/recommendations` is optional.
