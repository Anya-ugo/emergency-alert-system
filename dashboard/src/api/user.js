// src/api.js (add getCurrentUser)

// Define API_BASE or import it from your config
const API_BASE = 'http://localhost:8000/api'; // Replace with your actual API base URL

// Use Token authentication (not Bearer)
function authHeaders() {
  const token = localStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    ...(token ? { 'Authorization': `Token ${token}` } : {}),
  };
}

export async function getCurrentUser() {
  try {
    // Fetch user profile endpoint
    const response = await fetch(`${API_BASE}/user-profile/`, {
      headers: authHeaders(),
    });
    
    if (!response.ok) {
      throw new Error(`Failed to fetch user: ${response.status}`);
    }
    
    const user = await response.json();
    console.log('✅ Current user:', user);
    return user;
  } catch (error) {
    console.error('❌ Error fetching user:', error);
    throw error;
  }
}

export async function getAlerts() {
  try {
    const response = await fetch(`${API_BASE}/alerts/`, {
      headers: authHeaders(),
    });
    
    if (!response.ok) {
      throw new Error(`Failed to fetch alerts: ${response.status}`);
    }
    
    const alerts = await response.json();
    console.log('✅ Fetched alerts:', alerts.length);
    return alerts;
  } catch (error) {
    console.error('❌ Error fetching alerts:', error);
    throw error;
  }
}

export async function acknowledgeAlert(alertId) {
  try {
    const response = await fetch(`${API_BASE}/alerts/${alertId}/`, {
      method: 'PATCH',
      headers: authHeaders(),
      body: JSON.stringify({ acknowledged: true }),
    });
    
    if (!response.ok) {
      throw new Error(`Failed to acknowledge: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('❌ Error acknowledging alert:', error);
    throw error;
  }
}
