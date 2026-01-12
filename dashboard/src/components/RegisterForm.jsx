import React, { useState } from 'react';
import { register } from '../api';

export default function RegisterForm({ onRegister }) {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await register(username, email, password);
      onRegister();
    } catch (err) {
      setError(err.message || 'Registration failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} style={{maxWidth: 320, margin: '60px auto', padding: 24, border: '1px solid #ccc', borderRadius: 8}}>
      <h2>Register</h2>
      <div style={{marginBottom: 12}}>
        <input type="text" placeholder="Username" value={username} onChange={e => setUsername(e.target.value)} required style={{width: '100%', padding: 8}} />
      </div>
      <div style={{marginBottom: 12}}>
        <input type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} required style={{width: '100%', padding: 8}} />
      </div>
      <div style={{marginBottom: 12}}>
        <input type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} required style={{width: '100%', padding: 8}} />
      </div>
      {error && <div style={{color:'red', marginBottom: 12}}>{error}</div>}
      <button type="submit" disabled={loading} style={{width: '100%', padding: 10}}>
        {loading ? 'Registering...' : 'Register'}
      </button>
    </form>
  );
}
