// src/api/suggestions.js
import { authHeaders } from '../api';
const API_BASE = 'http://localhost:8000/api';

export async function saveSuggestionToBackend(alertId, suggestion) {
  const response = await fetch(`${API_BASE}/alerts/${alertId}/suggestion/`, {
    method: 'POST',
    headers: { ...authHeaders({ 'Content-Type': 'application/json' }) },
    body: JSON.stringify({ suggestion }),
  });
  if (!response.ok) throw new Error('Failed to save suggestion');
  return response.json();
}

export async function fetchSuggestionsFromBackend() {
  const response = await fetch(`${API_BASE}/suggestions/`, {
    headers: authHeaders(),
  });
  if (!response.ok) throw new Error('Failed to fetch suggestions');
  return response.json();
}
