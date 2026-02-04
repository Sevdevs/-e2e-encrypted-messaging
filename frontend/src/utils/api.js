/**
 * API client for backend communication.
 * 
 * Security notes:
 * - All requests include JWT token in Authorization header
 * - Passwords never sent after registration/login
 * - All message content is encrypted before sending
 */

import axios from 'axios';

const API_BASE_URL = '/api';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle auth errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Clear auth data on 401
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ============ Auth API ============

export async function register(username, email, password, encryptedPrivateKey, publicKey) {
  const response = await apiClient.post('/auth/register', {
    username,
    email,
    password,
    encrypted_private_key: encryptedPrivateKey,
    public_key: publicKey,
  });
  return response.data;
}

export async function login(username, password, mfaToken = null) {
  const response = await apiClient.post('/auth/login', {
    username,
    password,
    mfa_token: mfaToken,
  });
  return response.data;
}

export async function logout() {
  try {
    await apiClient.post('/auth/logout');
  } finally {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    localStorage.removeItem('encrypted_private_key');
  }
}

export async function setupMFA() {
  const response = await apiClient.post('/auth/mfa/setup');
  return response.data;
}

export async function enableMFA(token) {
  const response = await apiClient.post('/auth/mfa/enable', { token });
  return response.data;
}

// ============ User API ============

export async function getCurrentUser() {
  const response = await apiClient.get('/users/me');
  return response.data;
}

export async function searchUsers(query) {
  const response = await apiClient.get('/users/search', {
    params: { query },
  });
  return response.data;
}

export async function getUserByUsername(username) {
  const response = await apiClient.get(`/users/${username}`);
  return response.data;
}

// ============ Message API ============

export async function sendMessage(recipientId, encryptedContent) {
  const response = await apiClient.post('/messages/', {
    recipient_id: recipientId,
    encrypted_content: encryptedContent,
  });
  return response.data;
}

export async function getMessages(skip = 0, limit = 50) {
  const response = await apiClient.get('/messages/', {
    params: { skip, limit },
  });
  return response.data;
}

export async function getConversation(userId, skip = 0, limit = 50) {
  const response = await apiClient.get(`/messages/conversation/${userId}`, {
    params: { skip, limit },
  });
  return response.data;
}

export async function markMessageRead(messageId) {
  const response = await apiClient.put(`/messages/${messageId}/read`);
  return response.data;
}

export default apiClient;
