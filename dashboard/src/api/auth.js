const API_BASE = 'http://localhost:8000';

export async function login(username, password) {
  try {
    console.log('🔐 Dashboard login request:', { username });
    
    const response = await fetch(`${API_BASE}/api-token-auth/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });

    console.log('📡 Response status:', response.status);

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      console.error('❌ Login failed:', error);
      throw new Error(error.non_field_errors?.[0] || error.detail || 'Invalid credentials');
    }

    const data = await response.json();
    console.log('✅ Login successful');
    
    // Store token and username
    localStorage.setItem('token', data.token);
    localStorage.setItem('username', username);
    
    return data;
  } catch (error) {
    console.error('❌ Login error:', error);
    throw error;
  }
}

export function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('username');
  console.log('Logged out from dashboard');
}

export function isAuthenticated() {
  return !!localStorage.getItem('token');
}

export function getToken() {
  return localStorage.getItem('token');
}

export function getUsername() {
  return localStorage.getItem('username');
}