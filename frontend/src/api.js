// src/api.js
export const API_BASE_URL = import.meta.env.VITE_API_URL;

export async function runQuery(question) {
  const res = await fetch(`${API_BASE_URL}/api/query`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ query: question }),   // backend expects { "query": "..." }
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API error ${res.status}: ${text}`);
  }

  return res.json();
}

export async function getHealth() {
  const res = await fetch(`${API_BASE_URL}/api/health`);
  return res.json();
}
