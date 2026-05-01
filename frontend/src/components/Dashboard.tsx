"use client";

import InsightFlow from "./InsightFlow";
import ChatBot from "./ChatBot";

export default function Dashboard() {
  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="border-b border-gray-200 bg-white">
        <div className="mx-auto max-w-5xl px-6 py-6">
          <h1 className="text-2xl font-bold tracking-tight">
            Monroe County Crash Analysis
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            AI-powered geographic analysis &amp; infrastructure recommendations
            &bull; 2003–2015 data
          </p>
        </div>
      </header>

      {/* Main content */}
      <main className="mx-auto max-w-5xl px-6 py-10">
        <InsightFlow />
      </main>

      {/* Floating chatbot */}
      <ChatBot />
    </div>
  );
}
