import { QueryResponse, SearchResponse, SourcesResponse, LLMStatus, ChatResponse } from '../types';

const API_BASE = '/api';

export async function submitLegalQuery(
  query: string,
  query_date?: string,
  retrieval_mode: string = 'proposed',
  top_k: number = 5,
  llm_provider: string = 'ollama',
  model_name?: string
): Promise<QueryResponse> {
  const res = await fetch(`${API_BASE}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query,
      query_date: query_date || null,
      retrieval_mode,
      top_k,
      llm_provider,
      model_name: model_name || null
    })
  });
  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(`API Error: ${res.status} - ${errorText}`);
  }
  return res.json();
}

export async function getLLMStatus(): Promise<LLMStatus> {
  const res = await fetch(`${API_BASE}/llm/status`);
  if (!res.ok) {
    throw new Error('Failed to fetch LLM status');
  }
  return res.json();
}

export async function searchEvidence(
  query: string,
  mode: string = 'hybrid',
  top_k: number = 10,
  scope: string = 'all'
): Promise<SearchResponse> {
  const res = await fetch(`${API_BASE}/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, mode, top_k, scope })
  });
  if (!res.ok) throw new Error('Search failed');
  return res.json();
}

export async function getSources(): Promise<SourcesResponse> {
  const res = await fetch(`${API_BASE}/sources`);
  if (!res.ok) throw new Error('Failed to load sources');
  return res.json();
}

export async function getEvaluationSummary(): Promise<any> {
  const res = await fetch(`${API_BASE}/evaluation/summary`);
  if (!res.ok) throw new Error('Failed to load evaluation summary');
  return res.json();
}

export async function runEvaluation(): Promise<any> {
  const res = await fetch(`${API_BASE}/evaluate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' }
  });
  if (!res.ok) throw new Error('Failed to trigger evaluation');
  return res.json();
}


export async function sendChatMessage(
  messages: { role: string; content: string }[],
  top_k: number = 4,
  model_name?: string
): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      messages,
      top_k,
      model_name: model_name || null
    })
  });
  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(`Chat API Error: ${res.status} - ${errorText}`);
  }
  return res.json();
}
