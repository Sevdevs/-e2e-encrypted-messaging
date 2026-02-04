import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { login } from '../utils/api';
import './Auth.css';

function Login() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    mfaToken: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [mfaRequired, setMfaRequired] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await login(
        formData.username,
        formData.password,
        formData.mfaToken || null
      );

      // Store auth data
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('user', JSON.stringify(response.user));
      localStorage.setItem('encrypted_private_key', response.user.encrypted_private_key);

      // Navigate to messages
      navigate('/messages');
    } catch (err) {
      console.error('Login error:', err);
      const errorDetail = err.response?.data?.detail;

      if (errorDetail === 'MFA token required') {
        setMfaRequired(true);
        setError('Please enter your MFA code');
      } else if (errorDetail === 'Invalid MFA token') {
        setError('Invalid MFA code');
      } else {
        setError(errorDetail || 'Login failed');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>Login</h1>
        <p className="auth-subtitle">End-to-End Encrypted Messaging</p>

        {error && <div className="error-message">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              type="text"
              id="username"
              name="username"
              value={formData.username}
              onChange={handleChange}
              required
              autoComplete="username"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              required
              autoComplete="current-password"
            />
          </div>

          {mfaRequired && (
            <div className="form-group">
              <label htmlFor="mfaToken">MFA Code</label>
              <input
                type="text"
                id="mfaToken"
                name="mfaToken"
                value={formData.mfaToken}
                onChange={handleChange}
                placeholder="6-digit code"
                maxLength={6}
                pattern="[0-9]{6}"
                autoComplete="one-time-code"
              />
            </div>
          )}

          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <p className="auth-link">
          Don't have an account? <a href="/register">Register</a>
        </p>
      </div>
    </div>
  );
}

export default Login;
