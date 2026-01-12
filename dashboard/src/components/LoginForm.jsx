import React, { useState } from 'react';
import { login } from '../api/auth';  // Import from auth.js instead of api
import styles from './LoginForm.module.css';

export default function LoginForm({ onLogin }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    
    console.log('Dashboard login attempt:', username);
    
    try {
      const data = await login(username, password);
      console.log('Login successful:', data);
      onLogin();
    } catch (err) {
      console.error('Login failed:', err);
      setError(err.message || 'Login failed. Check credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className={styles.loginCard}>
      <img src="/assets/emergency_logo.svg" alt="Logo" className={styles.loginLogo} />
      <div className={styles.loginTitle}>Admin Dashboard Login</div>
      <p style={{textAlign:'center', color:'#666', fontSize:'14px', marginBottom:'20px'}}>
        Teachers, Caregivers & Administrators Only
      </p>
      <input
        type="text"
        placeholder="Username (not email)"
        value={username}
        onChange={e => setUsername(e.target.value)}
        required
        className={styles.loginInput}
        autoFocus
      />
      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={e => setPassword(e.target.value)}
        required
        className={styles.loginInput}
      />
      {error && <div className={styles.loginError}>{error}</div>}
      <button type="submit" disabled={loading} className={styles.loginButton}>
        {loading ? 'Logging in...' : 'Login'}
      </button>
      <div style={{marginTop: '15px', fontSize: '12px', color: '#999', textAlign: 'center'}}>
        <strong>For testing:</strong> username: <code>student1</code> / password: <code>student123</code>
      </div>
    </form>
  );
}
