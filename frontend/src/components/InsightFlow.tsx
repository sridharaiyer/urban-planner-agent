"use client";

import { useState } from "react";
import AnalysisCard from "./AnalysisCard";
import {
  analyzeSummary,
  analyzeTemporal,
  analyzeLocation,
  analyzeRecommendations,
} from "@/lib/api";

const PREREQUISITE_KEYS = ["summary", "temporal", "location"] as const;

export default function InsightFlow() {
  const [results, setResults] = useState<Record<string, string | null>>({});
  const [loading, setLoading] = useState<Record<string, boolean>>({});

  const allPrereqsDone = PREREQUISITE_KEYS.every((k) => results[k]);

  const STEPS = [
    {
      key: "summary",
      title: "Data Overview",
      description:
        "Get a high-level summary of all crash data: totals, top factors, and injury breakdown.",
      run: () => analyzeSummary(),
    },
    {
      key: "temporal",
      title: "Temporal Patterns",
      description:
        "Discover when crashes happen — peak hours, seasonal trends, weekend vs weekday, and year-over-year changes.",
      run: () => analyzeTemporal(),
    },
    {
      key: "location",
      title: "Crash Hotspots",
      description:
        "Discover the most dangerous intersections and areas in Monroe County.",
      run: () => analyzeLocation(),
    },
    {
      key: "recommendations",
      title: "Infrastructure Recommendations",
      description:
        "Get AI-powered suggestions for road improvements, signals, and safety measures.",
      run: () =>
        analyzeRecommendations(
          undefined,
          undefined,
          PREREQUISITE_KEYS.map((k) => results[k] ?? "").join("\n\n")
        ),
      requiresPrereqs: true,
    },
  ] as const;

  async function handleRun(key: string, run: () => Promise<{ analysis: string }>) {
    setLoading((prev) => ({ ...prev, [key]: true }));
    try {
      const res = await run();
      setResults((prev) => ({ ...prev, [key]: res.analysis }));
    } catch {
      setResults((prev) => ({ ...prev, [key]: "Error — could not reach the analysis API." }));
    } finally {
      setLoading((prev) => ({ ...prev, [key]: false }));
    }
  }

  return (
    <section>
      <h2 className="mb-1 text-xl font-bold">Insight Flow</h2>
      <p className="mb-6 text-sm text-gray-500">
        Walk through each step to build a complete picture of crash patterns and
        interventions.
      </p>
      <div className="grid gap-6 md:grid-cols-2">
        {STEPS.map((step, i) => (
          <AnalysisCard
            key={step.key}
            stepNumber={i + 1}
            title={step.title}
            description={step.description}
            result={results[step.key] ?? null}
            loading={loading[step.key] ?? false}
            onRun={() => handleRun(step.key, step.run)}
            disabled={
              "requiresPrereqs" in step && step.requiresPrereqs && !allPrereqsDone
            }
            disabledMessage="Please run Data Overview, Temporal Patterns, and Crash Hotspots first so the recommendations can build on their findings."
          />
        ))}
      </div>
    </section>
  );
}
