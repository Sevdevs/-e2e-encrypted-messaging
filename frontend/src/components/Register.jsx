import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { register } from '../utils/api';
import {
  generateKeypair,
  exportPublicKey,
  exportPrivateKey,
  encryptPrivateKey,
} from '../utils/crypto';
import './Auth.css';

function Register() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validation
    if (formData.password.length < 12) {
      setError('Password must be at least 12 characters');
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    setLoading(true);

    try {
      // Generate keypair client-side
      console.log('Generating keypair...');
      const keypair = await generateKeypair();

      // Export keys
      const publicKey = await exportPublicKey(keypair.publicKey);
      const privateKeyRaw = await exportPrivateKey(keypair.privateKey);

      // Encrypt private key with password
      console.log('Encrypting private key...');
      const encryptedPrivateKey = await encryptPrivateKey(privateKeyRaw, formData.password);

      // Register user
      console.log('Registering user...');
      const response = await register(
        formData.username,
        formData.email,
        formData.password,
        encryptedPrivateKey,
        publicKey
      );

      // Store auth data
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('user', JSON.stringify(response.user));
      localStorage.setItem('encrypted_private_key', encryptedPrivateKey);

      // Navigate to messages
      navigate('/messages');
    } catch (err) {
      console.error('Registration error:', err);
      setError(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h1>Create Account</h1>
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
              minLength={3}
              maxLength={50}
              autoComplete="username"
            />
          </div>

          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              type="email"
              id="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              required
              autoComplete="email"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password (min 12 characters)</label>
            <input
              type="password"
              id="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              required
              minLength={12}
              autoComplete="new-password"
            />
          </div>

          <div className="form-group">
            <label htmlFor="confirmPassword">Confirm Password</label>
            <input
              type="password"
              id="confirmPassword"
              name="confirmPassword"
              value={formData.confirmPassword}
              onChange={handleChange}
              required
              minLength={12}
              autoComplete="new-password"
            />
          </div>

          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Creating Account...' : 'Register'}
          </button>
        </form>

        <p className="auth-link">
          Already have an account? <a href="/login">Login</a>
        </p>

        <div className="security-note">
          <p>🔒 Security Notes:</p>
          <ul>
            <li>Your encryption keys are generated in your browser</li>
            <li>Your private key is encrypted with your password</li>
            <li>The server never sees your plaintext private key</li>
            <li>Keep your password safe - it cannot be recovered</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default Register;
