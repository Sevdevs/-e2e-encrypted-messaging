# System Architecture

## Overview

This application implements end-to-end encrypted messaging with a zero-trust server architecture. The server is treated as untrusted and never has access to plaintext messages or private keys.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Client (Browser)                       │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   Web Crypto API (All Crypto Operations)             │   │
│  │   • Keypair Generation (RSA-OAEP 2048-bit)          │   │
│  │   • Private Key Encryption (AES-GCM + PBKDF2)       │   │
│  │   • Message Encryption (RSA-OAEP)                   │   │
│  │   • Message Decryption (RSA-OAEP)                   │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   React Application                                   │   │
│  │   • User Interface                                    │   │
│  │   • Session Management                                │   │
│  │   • Message Display                                   │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬──────────────────────────────────────────┘
                     │ HTTPS (Encrypted Data Only)
                     │
┌────────────────────▼──────────────────────────────────────────┐
│                      Server (Untrusted)                        │
│                                                                │
│  ┌──────────────────────────────────────────────────────┐    │
│  │   FastAPI Backend                                     │    │
│  │   • Auth Endpoints (Argon2 password hashing)         │    │
│  │   • Message Routing (stores encrypted data)          │    │
│  │   • User Management                                   │    │
│  │   • Session Management (JWT)                         │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                                │
│  ┌──────────────────────────────────────────────────────┐    │
│  │   PostgreSQL Database                                 │    │
│  │   • Users (encrypted_private_key, public_key)        │    │
│  │   • Messages (encrypted_content only)                │    │
│  │   • Sessions (token hashes)                          │    │
│  └──────────────────────────────────────────────────────┘    │
└────────────────────────────────────────────────────────────────┘
```

## Key Components

### Client-Side

**Web Crypto API Layer**
- Generates RSA-OAEP keypairs (2048-bit)
- Encrypts private keys with password-derived AES-GCM keys
- Encrypts/decrypts messages using RSA-OAEP
- All cryptography happens in the browser - server never sees plaintext

**React Application**
- User registration and login
- Message composition and display
- User search and selection
- Session management (JWT storage)

### Server-Side

**FastAPI Backend**
- Authentication endpoints (register, login, MFA)
- Message routing (stores and retrieves encrypted data)
- User management (search, profiles)
- Session management and validation

**PostgreSQL Database**
- Users table: stores encrypted private keys and public keys
- Messages table: stores encrypted message content
- Sessions table: tracks active sessions for token revocation

## Security Properties

### Zero-Trust Server

The server is designed as an untrusted entity:

1. **Never sees plaintext passwords** - Only Argon2 hashes stored
2. **Never sees private keys** - Client encrypts before transmission
3. **Never sees message content** - Only encrypted ciphertext stored
4. **Cannot decrypt messages** - No access to private keys
5. **Cannot impersonate users** - No access to signing keys

### Cryptographic Guarantees

**Confidentiality**
- Messages encrypted with recipient's public key (RSA-OAEP)
- Only recipient's private key can decrypt
- Server cannot read message content

**Authenticity**
- Sender known by association with sender's public key
- Message encrypted with specific recipient's public key
- Note: No digital signatures in v1 (future enhancement)

**Integrity**
- RSA-OAEP provides integrity of encrypted data
- Database ensures message immutability once stored

### Key Management

**Key Generation**
1. User enters password during registration
2. Client generates RSA-OAEP keypair (2048-bit) in browser
3. Public key exported for sharing
4. Private key exported and encrypted with password-derived key
5. Encrypted private key sent to server for storage

**Key Derivation**
- PBKDF2 with 100,000 iterations
- SHA-256 hash function
- Random 16-byte salt
- Produces AES-GCM 256-bit key

**Private Key Encryption**
- AES-GCM with password-derived key
- Random 12-byte IV per encryption
- Encrypted private key stored on server
- Can only be decrypted with correct password

**Key Recovery**
- No key recovery mechanism (by design)
- Lost password = lost access to messages
- Trade-off: security over convenience

## Data Flow

### Registration

```
1. User enters username, email, password
2. Client generates RSA keypair
3. Client encrypts private key with password
4. Client sends: username, email, password_hash, encrypted_private_key, public_key
5. Server hashes password with Argon2
6. Server stores user with encrypted keys
7. Server returns JWT token
```

### Login

```
1. User enters username, password
2. Client sends credentials
3. Server verifies password hash (Argon2)
4. Server checks MFA if enabled
5. Server returns JWT token + encrypted_private_key
6. Client stores encrypted_private_key locally
7. User prompted for password to decrypt private key
```

### Sending Message

```
1. User selects recipient
2. User types message
3. Client fetches recipient's public_key
4. Client encrypts message with recipient's public_key (RSA-OAEP)
5. Client sends encrypted_content to server
6. Server stores encrypted message
7. Server cannot decrypt content
```

### Receiving Message

```
1. Client requests messages from server
2. Server returns encrypted_content
3. Client decrypts using user's private_key (RSA-OAEP)
4. Client displays plaintext message
5. Server never sees plaintext
```

## Limitations and Trade-offs

### Current Limitations

1. **No forward secrecy** - Uses static RSA keys, not ephemeral keys
2. **No perfect forward secrecy** - Compromised private key reveals all past messages
3. **No deniability** - Messages provably encrypted for specific recipient
4. **No group messaging** - Only 1-to-1 messaging supported
5. **No attachments** - Text messages only
6. **No search** - Cannot search encrypted messages server-side
7. **Password-based encryption** - Private key security depends on password strength
8. **No key rotation** - Static keypairs per user

### Design Trade-offs

**Security vs Convenience**
- Chose security: No password reset (would enable server to forge keys)
- Chose security: No server-side search (would require plaintext access)
- Chose security: Password-based key encryption (simple, no additional secrets)

**Performance vs Security**
- RSA-OAEP: Slower than symmetric, but simpler key exchange
- PBKDF2: 100k iterations balances security and UX
- Client-side crypto: More latency, but zero server trust

**Scalability vs Security**
- No optimizations for search, indexing (would require plaintext)
- Simple key management (no complex key agreement protocols)
- Suitable for personal use, not large-scale deployment

## Deployment Considerations

### Local Development

- Docker Compose for easy setup
- Development secrets (must change for any real deployment)
- Hot reload for both frontend and backend

### Security Hardening (If Deploying)

1. **HTTPS Only** - Enforce TLS for all connections
2. **Strong SECRET_KEY** - Generate cryptographically random key
3. **Database Security** - Strong passwords, network isolation
4. **Rate Limiting** - Prevent brute force attacks
5. **Input Validation** - Strict validation on all inputs
6. **CORS Configuration** - Whitelist only trusted origins
7. **Session Management** - Short token expiration, secure cookies
8. **Monitoring** - Log authentication attempts, errors

### Known Vulnerabilities

1. **Password Brute Force** - No rate limiting in v1
2. **Session Fixation** - No session rotation on privilege change
3. **XSS Risk** - Standard React protections, but review needed
4. **Timing Attacks** - Password verification may leak timing info
5. **User Enumeration** - Username/email existence can be checked

## Future Enhancements

1. **Signal Protocol** - Double Ratchet for forward secrecy
2. **Key Rotation** - Periodic key updates
3. **Digital Signatures** - Verify message authenticity
4. **Sealed Sender** - Hide sender identity from server
5. **Disappearing Messages** - Auto-delete after time period
6. **Multi-device Support** - Sync keys across devices
7. **Backup Keys** - Optional recovery mechanism
8. **Rate Limiting** - Protect against brute force

## References

- Web Crypto API: https://developer.mozilla.org/en-US/docs/Web/API/Web_Crypto_API
- RSA-OAEP: RFC 8017
- PBKDF2: RFC 8018
- Argon2: RFC 9106
- JWT: RFC 7519
- TOTP: RFC 6238
