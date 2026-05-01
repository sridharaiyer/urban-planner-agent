"use client";

import React from "react";
import ReactMarkdown, { Components } from "react-markdown";
import remarkGfm from "remark-gfm";

interface Props {
  title: string;
  description: string;
  result: string | null;
  loading: boolean;
  onRun: () => void;
  stepNumber: number;
  disabled?: boolean;
  disabledMessage?: string;
}

/* Wrap every <table> in a scrollable container so wide tables don't overflow */
const mdComponents: Components = {
  table: ({ children, ...props }) => (
    <div className="overflow-x-auto -mx-1 px-1">
      <table {...props}>{children}</table>
    </div>
  ),
};

export default function AnalysisCard({
  title,
  description,
  result,
  loading,
  onRun,
  stepNumber,
  disabled = false,
  disabledMessage,
}: Props) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
      <div className="mb-3 flex items-center gap-3">
        <span className="flex h-8 w-8 items-center justify-center rounded-full bg-blue-600 text-sm font-bold text-white">
          {stepNumber}
        </span>
        <h3 className="text-lg font-semibold">{title}</h3>
      </div>
      <p className="mb-4 text-sm text-gray-500">{description}</p>

      {result ? (
        <div className="analysis-content prose prose-sm max-w-none rounded-md bg-gradient-to-br from-gray-50 to-slate-50 p-5 leading-relaxed border border-gray-100 overflow-hidden">
          <ReactMarkdown remarkPlugins={[remarkGfm]} components={mdComponents}>{result}</ReactMarkdown>
        </div>
      ) : loading ? (
        <div className="flex items-center gap-2 text-sm text-gray-400">
          <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-blue-500 border-t-transparent" />
          Analyzing…
        </div>
      ) : disabled ? (
        <div className="rounded-md bg-amber-50 border border-amber-200 p-3 text-sm text-amber-700">
          {disabledMessage || "Complete the previous steps first."}
        </div>
      ) : (
        <button
          onClick={onRun}
          className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
        >
          Run Analysis
        </button>
      )}
    </div>
  );
}
