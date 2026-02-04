# Threat Model

## Scope

This threat model analyzes security risks for a local-first, end-to-end encrypted messaging application designed for portfolio demonstration, not production use.

**In Scope:**
- User authentication and session management
- End-to-end encryption of messages
- Key generation and management
- Client-server communication
- Data storage (database)

**Out of Scope:**
- Physical security of devices
- Browser security vulnerabilities
- Network infrastructure attacks
- Social engineering attacks
- Denial of Service (DDoS)
- Compliance (GDPR, HIPAA, etc.)

## Assets

1. **User Messages (Critical)** - Plaintext message content
2. **Private Keys (Critical)** - User's private decryption keys
3. **Passwords (High)** - User account credentials
4. **Session Tokens (High)** - JWT tokens for authentication
5. **User Metadata (Medium)** - Usernames, email addresses
6. **Public Keys (Low)** - Public encryption keys

## Actors

### Legitimate Users
- Create accounts, send/receive messages
- Trust level: Authenticated, limited privileges

### Attackers

**External Attacker**
- No system access
- Can intercept network traffic
- Can attempt authentication
- Skill: Variable (script kiddie to advanced)

**Malicious Server Operator**
- Full control of server and database
- Cannot break cryptography
- Skill: Advanced

**Malicious User**
- Valid account on system
- Attempts to access other users' data
- Skill: Intermediate

## STRIDE Analysis

### Spoofing (Identity)

**T1: Credential Theft**
- **Description:** Attacker steals username/password via phishing or keylogging
- **Impact:** Access to user account, encrypted messages, encrypted private key
- **Likelihood:** Medium (common attack vector)
- **Mitigation:**
  - MFA (TOTP) support
  - Strong password requirements (min 12 chars)
  - Password strength indicators (not implemented)
- **Residual Risk:** High (MFA optional, no rate limiting)

**T2: Session Hijacking**
- **Description:** Attacker steals JWT token from storage or network
- **Impact:** Impersonate user until token expiry
- **Likelihood:** Low (requires client compromise or network access)
- **Mitigation:**
  - JWT with short expiration (60 minutes)
  - Session revocation in database
  - HttpOnly cookies (not implemented - uses localStorage)
- **Residual Risk:** Medium (localStorage vulnerable to XSS)

**T3: User Enumeration**
- **Description:** Attacker determines valid usernames/emails
- **Impact:** Information gathering for targeted attacks
- **Likelihood:** High (registration errors reveal existence)
- **Mitigation:** None implemented
- **Residual Risk:** High (by design for MVP)

### Tampering (Data Integrity)

**T4: Message Tampering in Transit**
- **Description:** Attacker modifies encrypted messages during transmission
- **Impact:** Corrupted messages, denial of service
- **Likelihood:** Low (requires MITM position)
- **Mitigation:**
  - HTTPS/TLS for transport security
  - RSA-OAEP includes integrity check
  - Database constraints prevent modification
- **Residual Risk:** Low

**T5: Database Tampering**
- **Description:** Malicious server operator modifies stored data
- **Impact:** Message deletion, user account modification
- **Likelihood:** High (server has full DB access)
- **Mitigation:**
  - Encryption prevents message content tampering
  - Digital signatures (not implemented) would detect tampering
- **Residual Risk:** High for metadata, Low for message content

**T6: Key Substitution**
- **Description:** Server replaces user's public key with attacker's key
- **Impact:** MITM attack, attacker can decrypt messages
- **Likelihood:** High (server controls key storage)
- **Mitigation:**
  - Key fingerprint verification (not implemented)
  - Out-of-band key verification (not implemented)
- **Residual Risk:** Critical (known limitation)

### Repudiation (Non-repudiation)

**T7: Message Sender Repudiation**
- **Description:** User denies sending a message
- **Impact:** Disputes, lack of accountability
- **Likelihood:** Medium
- **Mitigation:**
  - Messages associated with sender_id in DB
  - Digital signatures (not implemented)
- **Residual Risk:** High (no signatures)

**T8: Logging Insufficient**
- **Description:** Security events not logged for audit
- **Impact:** Cannot investigate incidents
- **Likelihood:** High (minimal logging)
- **Mitigation:** None implemented
- **Residual Risk:** High (by design for MVP)

### Information Disclosure (Confidentiality)

**T9: Message Content Disclosure to Server**
- **Description:** Server operator reads message plaintext
- **Impact:** Complete loss of confidentiality
- **Likelihood:** Mitigated (E2E encryption)
- **Mitigation:**
  - RSA-OAEP encryption client-side
  - Server never receives plaintext
  - Encryption keys never shared with server
- **Residual Risk:** Low (core design goal)

**T10: Private Key Disclosure**
- **Description:** Attacker obtains user's private key
- **Impact:** Can decrypt all messages to that user
- **Likelihood:** Low (encrypted at rest)
- **Mitigation:**
  - Private key encrypted with password-derived key
  - PBKDF2 with 100k iterations
  - AES-GCM encryption
- **Residual Risk:** Medium (weak password = weak encryption)

**T11: Metadata Leakage**
- **Description:** Server observes communication patterns
- **Impact:** Reveals who talks to whom, when, how often
- **Likelihood:** High (server sees all metadata)
- **Mitigation:** None implemented
- **Residual Risk:** High (known limitation)

**T12: Memory/Storage Exposure**
- **Description:** Plaintext keys/messages in browser memory or storage
- **Impact:** Compromise if device is hacked
- **Likelihood:** Medium (depends on client security)
- **Mitigation:**
  - Private keys only in memory during use
  - localStorage used (vulnerable to XSS)
  - Should use sessionStorage or in-memory only
- **Residual Risk:** High (localStorage persistent)

**T13: Network Eavesdropping**
- **Description:** Attacker intercepts network traffic
- **Impact:** Observes encrypted data, metadata
- **Likelihood:** Medium (depends on network)
- **Mitigation:**
  - HTTPS/TLS required
  - Data already encrypted (defense in depth)
- **Residual Risk:** Low for content, High for metadata

### Denial of Service (Availability)

**T14: Authentication Brute Force**
- **Description:** Attacker attempts many password guesses
- **Impact:** Account lockout, resource exhaustion
- **Likelihood:** High (no rate limiting)
- **Mitigation:**
  - Argon2 slows down hash verification
  - Rate limiting (not implemented)
  - Account lockout (not implemented)
- **Residual Risk:** High

**T15: Database Resource Exhaustion**
- **Description:** Attacker floods with messages
- **Impact:** Database fills up, service unavailable
- **Likelihood:** Medium
- **Mitigation:**
  - Input size limits (not implemented)
  - Rate limiting (not implemented)
  - Pagination on queries
- **Residual Risk:** High

**T16: Client-Side Crypto DoS**
- **Description:** Force client to perform many crypto operations
- **Impact:** Browser becomes unresponsive
- **Likelihood:** Low (requires many messages)
- **Mitigation:**
  - RSA is slow by design
  - Pagination limits messages loaded
- **Residual Risk:** Medium

### Elevation of Privilege (Authorization)

**T17: Privilege Escalation**
- **Description:** User gains admin or other user privileges
- **Impact:** Unauthorized access to data
- **Likelihood:** Low (simple permission model)
- **Mitigation:**
  - JWT contains only user_id
  - Database checks sender/recipient on all queries
  - No admin role implemented
- **Residual Risk:** Low

**T18: SQL Injection**
- **Description:** Attacker injects SQL via inputs
- **Impact:** Database compromise, data exfiltration
- **Likelihood:** Low (SQLAlchemy ORM)
- **Mitigation:**
  - SQLAlchemy uses parameterized queries
  - Input validation on all fields
- **Residual Risk:** Low

**T19: JWT Manipulation**
- **Description:** Attacker modifies JWT claims
- **Impact:** Impersonate other users
- **Likelihood:** Low (JWT signature verification)
- **Mitigation:**
  - HMAC-SHA256 signature
  - Signature verified on every request
  - Algorithm fixed (prevents alg=none attack)
- **Residual Risk:** Low

## Critical Threats Summary

### Highest Risk

1. **T6: Key Substitution** - Server can MITM by replacing public keys
2. **T10: Private Key Disclosure** - Weak passwords compromise encryption
3. **T11: Metadata Leakage** - Server knows communication patterns
4. **T12: Memory/Storage Exposure** - localStorage vulnerable to XSS
5. **T14: Authentication Brute Force** - No rate limiting

### Accepted Risks (Design Limitations)

- **No key verification** - Users cannot verify public key fingerprints
- **No forward secrecy** - Static RSA keys, no ephemeral keys
- **Password-dependent security** - Private key security depends on password strength
- **Metadata exposure** - Server sees sender, recipient, timestamps
- **No rate limiting** - MVP does not implement DoS protections

## Security Recommendations

### For Production Use (Not Implemented in MVP)

1. **Key Fingerprint Verification**
   - Display public key fingerprints
   - Allow out-of-band verification (QR codes)
   - Warn on key changes

2. **Forward Secrecy**
   - Implement Signal Protocol (Double Ratchet)
   - Use ephemeral keys per message
   - Regularly rotate keys

3. **Rate Limiting**
   - Limit login attempts per IP/account
   - Limit message send rate
   - Limit registration rate

4. **Enhanced Key Storage**
   - Use sessionStorage instead of localStorage
   - Clear keys on logout
   - Optional: Use hardware security modules

5. **Digital Signatures**
   - Sign messages with sender's private key
   - Prevents key substitution attacks
   - Provides non-repudiation

6. **Security Headers**
   - Content Security Policy (CSP)
   - X-Frame-Options
   - Strict-Transport-Security

7. **Audit Logging**
   - Log authentication events
   - Log key changes
   - Monitor for anomalies

## Threat Model Validation

### Assumptions

1. **Browser is trusted** - Client-side crypto depends on browser security
2. **TLS is secure** - Network encryption relies on TLS
3. **User chooses strong password** - No enforcement beyond length
4. **User device is not compromised** - Malware can steal plaintext
5. **Argon2 implementation is correct** - Trust in library
6. **Web Crypto API is correct** - Trust in browser implementation

### Out of Scope Threats

- **Supply chain attacks** - Compromised dependencies
- **Zero-day vulnerabilities** - Unknown browser/library bugs
- **Side-channel attacks** - Timing, power analysis
- **Physical access attacks** - Stolen device with logged-in session
- **Insider threats** - Malicious developers
- **Advanced persistent threats** - Nation-state actors

## Conclusion

This application demonstrates secure architecture principles for E2E encrypted messaging but is **not production-ready**. Key limitations include:

- No key verification (vulnerable to MITM by server)
- No forward secrecy (key compromise reveals all messages)
- No rate limiting (vulnerable to brute force)
- Metadata exposed to server
- localStorage (vulnerable to XSS)

For a portfolio demonstration, the application successfully shows:
- Client-side key generation
- E2E encryption using Web Crypto API
- Zero-trust server design
- Proper use of established cryptographic libraries

**Do not use for sensitive communications without addressing critical threats.**
