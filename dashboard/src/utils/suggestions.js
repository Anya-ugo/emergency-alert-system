// src/utils/suggestions.js
// Save and load alert suggestions in localStorage

export function saveSuggestion(alertId, value) {
  const all = JSON.parse(localStorage.getItem('alertSuggestions') || '{}');
  all[alertId] = value;
  localStorage.setItem('alertSuggestions', JSON.stringify(all));
}

export function loadSuggestions() {
  return JSON.parse(localStorage.getItem('alertSuggestions') || '{}');
}
