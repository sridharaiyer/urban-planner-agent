const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface AnalysisResponse {
  analysis: string;
}

export interface ChatResponse {
  reply: string;
  session_id: string;
}

async function post<T>(path: string, body: Record<string, unknown>): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    throw new Error(`API error: ${res.status}`);
  }
  return res.json();
}

export function analyzeSummary(query?: string) {
  return post<AnalysisResponse>("/api/analyze/summary", { query });
}

export function analyzeTemporal(query?: string) {
  return post<AnalysisResponse>("/api/analyze/temporal", { query });
}

export function analyzeLocation(query?: string, location?: string) {
  return post<AnalysisResponse>("/api/analyze/location", { query, location });
}

export function analyzeRecommendations(query?: string, factor?: string, context?: string) {
  return post<AnalysisResponse>("/api/analyze/recommendations", { query, factor, context });
}

export function chatMessage(message: string, sessionId?: string) {
  return post<ChatResponse>("/api/chat", { message, session_id: sessionId });
}
