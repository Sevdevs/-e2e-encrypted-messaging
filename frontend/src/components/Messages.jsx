import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getMessages, sendMessage, searchUsers, logout } from '../utils/api';
import {
  decryptPrivateKey,
  importPrivateKey,
  encryptMessage,
  decryptMessage,
} from '../utils/crypto';
import './Messages.css';

function Messages() {
  const navigate = useNavigate();
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [selectedUser, setSelectedUser] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [privateKey, setPrivateKey] = useState(null);
  const [currentUser, setCurrentUser] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    loadCurrentUser();
    loadPrivateKey();
    loadMessages();
  }, []);

  const loadCurrentUser = () => {
    const userJson = localStorage.getItem('user');
    if (userJson) {
      setCurrentUser(JSON.parse(userJson));
    }
  };

  const loadPrivateKey = async () => {
    try {
      const encryptedPrivateKeyJson = localStorage.getItem('encrypted_private_key');
      if (!encryptedPrivateKeyJson) {
        setError('Private key not found. Please login again.');
        return;
      }

      // Prompt for password to decrypt private key
      const password = prompt('Enter your password to decrypt messages:');
      if (!password) {
        setError('Password required to decrypt messages');
        return;
      }

      const privateKeyBase64 = await decryptPrivateKey(encryptedPrivateKeyJson, password);
      const key = await importPrivateKey(privateKeyBase64);
      setPrivateKey(key);
    } catch (err) {
      console.error('Failed to decrypt private key:', err);
      setError('Failed to decrypt private key. Incorrect password?');
    }
  };

  const loadMessages = async () => {
    try {
      const response = await getMessages();
      setMessages(response.messages);
    } catch (err) {
      console.error('Failed to load messages:', err);
      setError('Failed to load messages');
    }
  };

  const handleSearch = async (query) => {
    setSearchQuery(query);
    if (query.length < 2) {
      setSearchResults([]);
      return;
    }

    try {
      const results = await searchUsers(query);
      setSearchResults(results);
    } catch (err) {
      console.error('Search failed:', err);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!newMessage.trim() || !selectedUser) return;

    setLoading(true);
    try {
      const plaintextMessage = newMessage;
      
      // Encrypt message with recipient's public key
      const encrypted = await encryptMessage(plaintextMessage, selectedUser.public_key);

      // Send encrypted message
      const sentMessage = await sendMessage(selectedUser.id, encrypted);
      console.log('Sent message response:', sentMessage);
      
      // Store plaintext locally so we can display our sent messages
      const sentMessagesCache = JSON.parse(localStorage.getItem('sent_messages') || '{}');
      sentMessagesCache[sentMessage.id] = plaintextMessage;
      localStorage.setItem('sent_messages', JSON.stringify(sentMessagesCache));
      console.log('Cached sent message:', sentMessage.id, plaintextMessage);

      // Reload messages
      await loadMessages();
      setNewMessage('');
    } catch (err) {
      console.error('Failed to send message:', err);
      setError('Failed to send message');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const decryptMessageContent = async (message) => {
    // Make sure we have current user info
    if (!currentUser) {
      return '[Loading...]';
    }
    
    // IMPORTANT: Check sent messages FIRST before trying to decrypt
    // Sent messages are encrypted for the recipient, not for us!
    if (message.sender_id === currentUser.id) {
      const sentMessagesCache = JSON.parse(localStorage.getItem('sent_messages') || '{}');
      if (sentMessagesCache[message.id]) {
        return sentMessagesCache[message.id];
      }
      // Cannot decrypt our own sent messages - they're encrypted for recipient
      return '[Sent message]';
    }
    
    // For received messages, decrypt with our private key
    if (message.recipient_id === currentUser.id) {
      if (!privateKey) {
        return '[Encrypted - Enter password to decrypt]';
      }
      
      try {
        const decrypted = await decryptMessage(message.encrypted_content, privateKey);
        return decrypted;
      } catch (err) {
        console.error('Failed to decrypt received message:', err);
        return '[Failed to decrypt]';
      }
    }
    
    return '[Unknown message]';
  };

  return (
    <div className="messages-container">
      <div className="messages-header">
        <h1>E2E Encrypted Messages</h1>
        <div className="header-actions">
          <span className="user-info">
            {currentUser?.username}
          </span>
          <button onClick={handleLogout} className="btn-secondary">
            Logout
          </button>
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="messages-layout">
        <div className="sidebar">
          <h2>Users</h2>
          <input
            type="text"
            placeholder="Search users..."
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
            className="search-input"
          />
          <div className="user-list">
            {searchResults.map((user) => (
              <div
                key={user.id}
                className={`user-item ${selectedUser?.id === user.id ? 'active' : ''}`}
                onClick={() => setSelectedUser(user)}
              >
                {user.username}
              </div>
            ))}
          </div>
        </div>

        <div className="chat-area">
          {selectedUser ? (
            <>
              <div className="chat-header">
                <h2>Chat with {selectedUser.username}</h2>
              </div>

              <div className="messages-list">
                {messages
                  .filter(
                    (msg) =>
                      (msg.sender_id === selectedUser.id && msg.recipient_id === currentUser?.id) ||
                      (msg.sender_id === currentUser?.id && msg.recipient_id === selectedUser.id)
                  )
                  .map((msg) => (
                    <MessageItem
                      key={msg.id}
                      message={msg}
                      isOwn={msg.sender_id === currentUser?.id}
                      decryptContent={decryptMessageContent}
                    />
                  ))}
              </div>

              <form onSubmit={handleSendMessage} className="message-form">
                <input
                  type="text"
                  placeholder="Type a message..."
                  value={newMessage}
                  onChange={(e) => setNewMessage(e.target.value)}
                  disabled={loading}
                />
                <button type="submit" disabled={loading || !newMessage.trim()}>
                  Send
                </button>
              </form>
            </>
          ) : (
            <div className="no-chat-selected">
              <p>Select a user to start messaging</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function MessageItem({ message, isOwn, decryptContent }) {
  const [decrypted, setDecrypted] = useState('');

  useEffect(() => {
    decryptContent(message).then(setDecrypted);
  }, [message]);

  return (
    <div className={`message-item ${isOwn ? 'own' : 'other'}`}>
      <div className="message-content">{decrypted}</div>
      <div className="message-time">
        {new Date(message.created_at).toLocaleString()}
      </div>
    </div>
  );
}

export default Messages;
