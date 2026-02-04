# E2E Encrypted Messaging App

> **Security Notice:** This is a portfolio demonstration project, **not production-ready**. Do not use for sensitive communications.

## Overview

A local-first, end-to-end encrypted messaging application that demonstrates secure system design principles. Built for cybersecurity portfolio demonstration and technical review.

**Key Security Properties:**
- ✅ Server is treated as untrusted (zero-knowledge architecture)
- ✅ Client-side key generation (browser never shares private keys)
- ✅ End-to-end encrypted messages (server cannot decrypt)
- ✅ Argon2id password hashing
- ✅ Optional TOTP-based MFA
- ✅ Uses only established cryptographic libraries

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Run Locally

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd e2e-messaging-app
   ```

2. **Create environment file**
   ```bash
   cp backend/.env.example backend/.env
   # Edit backend/.env and set a strong SECRET_KEY for local testing
   ```

3. **Start with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

5. **Create an account and start messaging**
   - Register a new user (generates keys in your browser)
   - Login with another account (different browser/incognito)
   - Search for users and send encrypted messages

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client (Browser)                         │
│  • Web Crypto API for all cryptography                      │
│  • RSA-OAEP keypair generation (2048-bit)                   │
│  • Private key encrypted with password (AES-GCM + PBKDF2)   │
│  • Message encryption/decryption (RSA-OAEP)                 │
└─────────────────┬───────────────────────────────────────────┘
                  │ HTTPS (encrypted data only)
┌─────────────────▼───────────────────────────────────────────┐
│                  Server (Untrusted)                          │
│  • FastAPI backend (Python 3.11)                            │
│  • PostgreSQL database                                       │
│  • Argon2id password hashing                                │
│  • JWT session management                                    │
│  • Stores encrypted messages (cannot decrypt)               │
└─────────────────────────────────────────────────────────────┘
```

**Server never sees:**
- ❌ Plaintext passwords (only Argon2 hashes)
- ❌ Private keys (encrypted client-side before transmission)
- ❌ Message content (only encrypted ciphertext)

**See:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed system design

## Security Model

### Threat Model Summary

**Protection Against:**
- ✅ Network eavesdropping (TLS + E2E encryption)
- ✅ Database breach (messages and keys are encrypted)
- ✅ Malicious server operator (cannot decrypt messages)
- ✅ Password brute force (Argon2id + optional MFA)

**Known Limitations:**
- ⚠️ No forward secrecy (static RSA keys)
- ⚠️ No key verification (server can MITM by substituting public keys)
- ⚠️ Metadata exposed (server sees who messages whom, when)
- ⚠️ Password-dependent security (weak password = weak private key encryption)
- ⚠️ No rate limiting (vulnerable to brute force)
- ⚠️ localStorage used (vulnerable to XSS)

**See:** [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) for STRIDE analysis

## Cryptography

### Client-Side (Web Crypto API)

- **Asymmetric Encryption:** RSA-OAEP (2048-bit, SHA-256)
- **Symmetric Encryption:** AES-GCM (256-bit)
- **Key Derivation:** PBKDF2 (100,000 iterations, SHA-256)

### Server-Side

- **Password Hashing:** Argon2id (64MB, 2 iterations)
- **Session Tokens:** JWT with HMAC-SHA256
- **MFA:** TOTP (RFC 6238)

**Why these choices?**
- All algorithms are industry-standard and well-studied
- Built into established libraries (Web Crypto API, argon2-cffi)
- Balances security and performance for demonstration
- No custom cryptography

**See:** [docs/CRYPTOGRAPHY.md](docs/CRYPTOGRAPHY.md) for detailed analysis

## Tech Stack

### Backend
- Python 3.11
- FastAPI (async web framework)
- SQLAlchemy (ORM)
- PostgreSQL (database)
- argon2-cffi (password hashing)
- pyotp (TOTP MFA)
- PyJWT (session tokens)

### Frontend
- React 18
- Vite (build tool)
- Web Crypto API (all cryptography)
- Axios (HTTP client)

### DevOps
- Docker & Docker Compose
- PostgreSQL 16

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── config.py         # Configuration
│   │   ├── database.py       # Database setup
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── security.py       # Crypto utilities (Argon2, JWT, TOTP)
│   │   ├── dependencies.py   # Auth dependencies
│   │   └── routes/
│   │       ├── auth.py       # Authentication endpoints
│   │       ├── users.py      # User management
│   │       └── messages.py   # Messaging endpoints
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   └── Messages.jsx
│   │   ├── utils/
│   │   │   ├── crypto.js     # Web Crypto API wrapper
│   │   │   └── api.js        # Backend API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── Dockerfile
│   └── package.json
│
├── docs/
│   ├── ARCHITECTURE.md       # System design
│   ├── THREAT_MODEL.md       # STRIDE analysis
│   └── CRYPTOGRAPHY.md       # Crypto choices
│
├── docker-compose.yml
└── README.md
```

## API Endpoints

### Authentication
- `POST /auth/register` - Create new user account
- `POST /auth/login` - Authenticate user
- `POST /auth/logout` - Revoke session
- `POST /auth/mfa/setup` - Generate TOTP secret
- `POST /auth/mfa/enable` - Enable MFA

### Users
- `GET /users/me` - Get current user info
- `GET /users/search?query=` - Search users
- `GET /users/{username}` - Get user public key

### Messages
- `POST /messages/` - Send encrypted message
- `GET /messages/` - Get all messages
- `GET /messages/conversation/{user_id}` - Get conversation
- `PUT /messages/{message_id}/read` - Mark as read

**Full API Docs:** http://localhost:8000/docs (when running)

## Development

### Running Tests (Not Implemented)

This is an MVP for portfolio demonstration. Production apps should include:
- Unit tests (pytest for backend, Jest for frontend)
- Integration tests
- E2E tests (Playwright/Cypress)
- Security tests (OWASP ZAP, dependency scanning)

### Code Quality

Security-focused code comments throughout:
- Explains cryptographic choices
- Documents security assumptions
- Highlights limitations
- References RFCs and standards

## Limitations & Disclaimers

### ⚠️ NOT Production-Ready

This project is for **demonstration purposes only**. Do NOT use for:
- Sensitive communications
- Production applications
- Real user data
- Commercial purposes

### Why Not Production-Ready?

1. **No key verification** - Server can MITM by replacing public keys
2. **No forward secrecy** - Compromised key reveals all past messages
3. **No rate limiting** - Vulnerable to brute force attacks
4. **localStorage used** - Vulnerable to XSS attacks
5. **Metadata exposed** - Server sees communication patterns
6. **Development secrets** - SECRET_KEY must be changed
7. **No monitoring** - No logging, alerting, or incident response
8. **No testing** - No automated tests
9. **Simple permission model** - No granular access control
10. **No compliance** - Not GDPR/HIPAA/SOC2 compliant

### What This Demonstrates

✅ **Secure system design principles**
- Zero-trust server architecture
- Client-side key generation
- Proper use of cryptographic libraries
- Defense in depth

✅ **Understanding of cryptography**
- When to use symmetric vs asymmetric encryption
- Password hashing vs key derivation
- Session management
- Multi-factor authentication

✅ **Security documentation**
- Threat modeling (STRIDE)
- Architecture documentation
- Honest assessment of limitations

## For Recruiters

### Skills Demonstrated

**Security Engineering:**
- End-to-end encryption design
- Threat modeling
- Cryptography selection
- Zero-trust architecture

**Backend Development:**
- FastAPI (Python async)
- SQLAlchemy ORM
- JWT authentication
- PostgreSQL database

**Frontend Development:**
- React with hooks
- Web Crypto API
- Async JavaScript
- Client-side security

**DevOps:**
- Docker containerization
- Docker Compose orchestration
- Environment configuration

### Questions I Can Answer

1. Why did you choose RSA-OAEP over ECDH?
2. How would you add forward secrecy?
3. What's the STRIDE threat model for this app?
4. How does the server stay untrusted?
5. What are the trade-offs of password-based encryption?
6. How would you verify public keys?
7. What would you change for production?

## License

MIT License - Free for educational and portfolio use.

## Contact

[Your Name]
[Your Email]
[Your LinkedIn]
[Your GitHub]

---

**Built with security in mind, documented with honesty.**
