
// API utility for connecting to Django REST backend
const API_BASE = 'http://localhost:8000/api';

export function authHeaders(extra = {}) {
  const token = localStorage.getItem('token');
  return token
    ? { ...extra, Authorization: `Token ${token}` }
    : extra;
}

export async function login(username, password) {
  const response = await fetch('http://localhost:8000/api-token-auth/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.non_field_errors ? data.non_field_errors[0] : 'Login failed.');
  }
  localStorage.setItem('token', data.token);
  localStorage.setItem('loggedIn', '1');
  localStorage.setItem('username', username);
  
  // Fetch user profile to check permissions
  const profile = await fetchUserProfile();
  if (!profile.can_access_dashboard) {
    logout(); // Clear tokens if no dashboard access
    throw new Error('Access denied: You do not have permission to access the dashboard.');
  }
  
  localStorage.setItem('userProfile', JSON.stringify(profile));
  return data;
}

export async function fetchUserProfile() {
  try {
    const response = await fetch(`${API_BASE}/profile/`, {
      headers: authHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch user profile');
    return response.json();
  } catch (e) {
    throw new Error('Network error: ' + e.message);
  }
}

export async function logout() {
  // Optionally call backend logout, but always clear all tokens
  try {
    await fetch('http://localhost:8000/api-auth/logout/', {
      method: 'POST',
      credentials: 'include',
    });
  } catch {
    // Intentionally left blank: ignore logout errors
  }
  localStorage.removeItem('loggedIn');
  localStorage.removeItem('token');
  localStorage.removeItem('username');
  localStorage.removeItem('userProfile');
}

export async function register(username, email, password) {
  // You must implement a registration endpoint in Django for this to work
  const response = await fetch(`${API_BASE}/register/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, email, password }),
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error('Registration failed: ' + text);
  }
  return response.json();
}

export async function resetPassword(email) {
  // You must implement a password reset endpoint in Django for this to work
  const response = await fetch(`${API_BASE}/password-reset/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email }),
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error('Password reset failed: ' + text);
  }
  return response.json();
}


export async function fetchAlerts() {
  try {
    const response = await fetch(`${API_BASE}/alerts/`, {
      headers: authHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch alerts');
    return response.json();
  } catch (e) {
    throw new Error('Network error: ' + e.message);
  }
}


export async function createAlert(data) {
  try {
    const response = await fetch(`${API_BASE}/alerts/`, {
      method: 'POST',
      headers: authHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to create alert');
    return response.json();
  } catch (e) {
    throw new Error('Network error: ' + e.message);
  }
}


export async function fetchUsers() {
  try {
    const response = await fetch(`${API_BASE}/users/`, {
      headers: authHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch users');
    return response.json();
  } catch (e) {
    throw new Error('Network error: ' + e.message);
  }
}

export async function fetchNotifications() {
  try {
    const response = await fetch(`${API_BASE}/notifications/`, {
      headers: authHeaders(),
    });
    if (!response.ok) throw new Error('Failed to fetch notifications');
    return response.json();
  } catch (e) {
    throw new Error('Network error: ' + e.message);
  }
}
