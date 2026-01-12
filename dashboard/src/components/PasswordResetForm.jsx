import React, { useState } from 'react';
import { resetPassword } from '../api';

export default function PasswordResetForm({ onReset }) {
  const [email, setEmail] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(false);
    try {
      await resetPassword(email);
      setSuccess(true);
      onReset && onReset();
    } catch {
      setError('Password reset failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} style={{maxWidth: 320, margin: '60px auto', padding: 24, border: '1px solid #ccc', borderRadius: 8}}>
      <h2>Reset Password</h2>
      <div style={{marginBottom: 12}}>
        <input type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} required style={{width: '100%', padding: 8}} />
      </div>
      {error && <div style={{color:'red', marginBottom: 12}}>{error}</div>}
      {success && <div style={{color:'green', marginBottom: 12}}>Check your email for reset instructions.</div>}
      <button type="submit" disabled={loading} style={{width: '100%', padding: 10}}>
        {loading ? 'Sending...' : 'Send Reset Link'}
      </button>
    </form>
  );
}
