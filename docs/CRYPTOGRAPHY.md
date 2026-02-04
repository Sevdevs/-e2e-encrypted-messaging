# Cryptography Design Document

## Overview

This document explains all cryptographic choices, algorithms, and their trade-offs in the E2E encrypted messaging application.

## Design Principles

1. **Use established libraries only** - No custom cryptography
2. **Client-side key generation** - Server never sees private keys
3. **Defense in depth** - Multiple layers of encryption
4. **Simplicity over complexity** - Prefer simple, well-understood algorithms
5. **Fail secure** - Errors should preserve security

## Cryptographic Primitives

### Client-Side Cryptography (Web Crypto API)

#### 1. Asymmetric Encryption: RSA-OAEP

**Purpose:** End-to-end message encryption

**Algorithm:** RSA-OAEP (Optimal Asymmetric Encryption Padding)

**Parameters:**
- Key size: 2048 bits
- Hash function: SHA-256
- Padding: OAEP

**Usage:**
```javascript
// Key generation
crypto.subtle.generateKey({
  name: 'RSA-OAEP',
  modulusLength: 2048,
  publicExponent: new Uint8Array([1, 0, 1]),
  hash: 'SHA-256'
}, true, ['encrypt', 'decrypt'])

// Encryption (with recipient's public key)
crypto.subtle.encrypt({ name: 'RSA-OAEP' }, publicKey, plaintext)

// Decryption (with own private key)
crypto.subtle.decrypt({ name: 'RSA-OAEP' }, privateKey, ciphertext)
```

**Why RSA-OAEP?**

*Advantages:*
- Well-established, widely understood
- Built into Web Crypto API
- Provides both confidentiality and integrity
- Simple key exchange (just share public key)
- No need for shared secret negotiation

*Disadvantages:*
- Slower than symmetric encryption
- Message size limited to key size (2048 bits = 256 bytes max)
- No forward secrecy
- Static keys vulnerable to compromise

*Alternatives Considered:*

- **ECDH + AES:** More efficient, provides forward secrecy, but more complex key management
- **NaCl/libsodium:** Better security properties, but not available in Web Crypto API
- **Signal Protocol:** Best security, but significant complexity for MVP

**Why 2048 bits?**
- NIST recommended until 2030
- Balance between security and performance
- Widely supported
- 4096 bits: Slower, minimal security benefit for demo
- 1024 bits: Deprecated, not secure

#### 2. Symmetric Encryption: AES-GCM

**Purpose:** Encrypt private key before storage

**Algorithm:** AES-GCM (Galois/Counter Mode)

**Parameters:**
- Key size: 256 bits
- IV size: 12 bytes (96 bits)
- Tag length: 128 bits (default)

**Usage:**
```javascript
// Derive key from password (see PBKDF2)
const key = await deriveKeyFromPassword(password, salt)

// Encryption
crypto.subtle.encrypt({
  name: 'AES-GCM',
  iv: randomIV
}, key, privateKeyData)

// Decryption
crypto.subtle.decrypt({
  name: 'AES-GCM',
  iv: storedIV
}, key, encryptedData)
```

**Why AES-GCM?**

*Advantages:*
- Fast symmetric encryption
- Authenticated encryption (integrity + confidentiality)
- Built into Web Crypto API
- NIST approved
- Provides integrity checking (prevents tampering)

*Disadvantages:*
- IV reuse is catastrophic (must use unique IV each time)
- No built-in protection against weak keys

*Alternatives Considered:*

- **AES-CBC:** No authentication, requires HMAC
- **AES-CTR:** No authentication
- **ChaCha20-Poly1305:** Not in Web Crypto API

**Why 256-bit keys?**
- Maximum security for AES
- Negligible performance difference from AES-128
- Future-proof against quantum computing (Grover's algorithm)

#### 3. Key Derivation: PBKDF2

**Purpose:** Derive encryption key from user password

**Algorithm:** PBKDF2 (Password-Based Key Derivation Function 2)

**Parameters:**
- Hash function: SHA-256
- Iterations: 100,000
- Salt size: 16 bytes (128 bits)
- Output key: 256 bits (for AES-GCM)

**Usage:**
```javascript
crypto.subtle.deriveKey({
  name: 'PBKDF2',
  salt: randomSalt,
  iterations: 100000,
  hash: 'SHA-256'
}, baseKey, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt'])
```

**Why PBKDF2?**

*Advantages:*
- Built into Web Crypto API
- NIST approved
- Slows down brute force attacks
- Simple, well-understood

*Disadvantages:*
- Not memory-hard (vulnerable to ASIC/GPU attacks)
- Slower than modern alternatives (Argon2) for same security
- 100k iterations may be too low for strong security

*Alternatives Considered:*

- **Argon2id:** Best choice, but not in Web Crypto API (would need JavaScript implementation)
- **scrypt:** Memory-hard, but not in Web Crypto API
- **bcrypt:** Not suitable for key derivation

**Why 100,000 iterations?**
- OWASP minimum recommendation
- Balance between security and UX (decryption time)
- Prevents brute force on weak passwords
- Trade-off: Stronger iteration count (1M+) would be more secure but slower

**Salt Requirements:**
- Random 16-byte salt per encryption
- Stored alongside encrypted data
- Prevents rainbow table attacks
- Ensures same password produces different keys for different users

### Server-Side Cryptography

#### 4. Password Hashing: Argon2id

**Purpose:** Hash user passwords for authentication

**Algorithm:** Argon2id (hybrid of Argon2i and Argon2d)

**Parameters:**
- Variant: Argon2id
- Time cost: 2 iterations
- Memory cost: 64 MB (65536 KB)
- Parallelism: 4 threads
- Salt length: 16 bytes
- Hash length: 32 bytes

**Usage:**
```python
from argon2 import PasswordHasher

ph = PasswordHasher(
    time_cost=2,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16
)

# Hash password
hash_str = ph.hash(password)

# Verify password
ph.verify(hash_str, password)
```

**Why Argon2id?**

*Advantages:*
- Winner of Password Hashing Competition (2015)
- Resistant to GPU/ASIC attacks (memory-hard)
- Resistant to side-channel attacks (hybrid mode)
- Configurable time/memory trade-off
- OWASP recommended

*Disadvantages:*
- Relatively new (less battle-tested than bcrypt)
- Requires more memory than alternatives

*Alternatives Considered:*

- **bcrypt:** Good, but not memory-hard
- **scrypt:** Good, but Argon2 is better
- **PBKDF2:** Not memory-hard, vulnerable to GPU attacks

**Parameter Choices:**

- **time_cost=2:** Minimum secure setting, balances security and performance
- **memory_cost=64MB:** Enough to resist GPU attacks, not excessive
- **parallelism=4:** Utilizes multi-core CPUs
- **salt_len=16:** Random salt prevents rainbow tables

#### 5. Session Tokens: JWT with HMAC-SHA256

**Purpose:** Authenticate users after login

**Algorithm:** JWT (JSON Web Token) with HMAC-SHA256

**Parameters:**
- Signature algorithm: HS256 (HMAC with SHA-256)
- Secret key: 256+ bit random secret
- Expiration: 60 minutes
- Claims: sub (user_id), exp (expiration), iat (issued at)

**Usage:**
```python
import jwt

# Create token
token = jwt.encode({
    'sub': user_id,
    'exp': expiration_time,
    'iat': issued_at
}, SECRET_KEY, algorithm='HS256')

# Verify token
payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
```

**Why JWT with HS256?**

*Advantages:*
- Stateless authentication (no server-side session storage needed)
- Self-contained (includes all needed info)
- Widely supported
- Can be validated without database lookup

*Disadvantages:*
- Cannot be revoked without database lookup
- Larger than opaque tokens
- Vulnerable if secret key is leaked

*Alternatives Considered:*

- **RS256 (RSA signatures):** More complex, no benefit for this use case
- **Opaque tokens:** Require database lookup on every request
- **Session cookies:** Server-side state, harder to scale

**Security Considerations:**

- **Short expiration:** 60 minutes limits damage from stolen token
- **Session revocation:** Database tracks token hashes for revocation
- **Algorithm fixed:** Prevents "none" algorithm attack
- **Minimal claims:** Only user_id included, no sensitive data

#### 6. MFA: TOTP (Time-Based One-Time Password)

**Purpose:** Second factor authentication

**Algorithm:** TOTP (RFC 6238)

**Parameters:**
- Hash function: SHA-1 (TOTP standard)
- Time step: 30 seconds
- Code length: 6 digits
- Valid window: ±1 time step (30 seconds before/after)

**Usage:**
```python
import pyotp

# Generate secret
secret = pyotp.random_base32()

# Verify token
totp = pyotp.TOTP(secret)
is_valid = totp.verify(token, valid_window=1)
```

**Why TOTP?**

*Advantages:*
- Standardized (RFC 6238)
- Compatible with Google Authenticator, Authy, etc.
- No network connection required
- Time-based (limited validity)

*Disadvantages:*
- Vulnerable to phishing (user can be tricked into entering code)
- Requires time synchronization
- SHA-1 (deprecated for other uses, but acceptable for TOTP)

*Alternatives Considered:*

- **HOTP:** Counter-based, but can get out of sync
- **SMS:** Vulnerable to SIM swapping
- **WebAuthn:** More secure, but more complex

## Data Flow and Encryption Layers

### Registration Flow

```
1. User Password
   ↓
2. [Client] Generate RSA-OAEP keypair
   ↓
3. [Client] PBKDF2(password, salt) → AES key
   ↓
4. [Client] AES-GCM(private_key, AES key) → encrypted_private_key
   ↓
5. [Client] Send to server: password, encrypted_private_key, public_key
   ↓
6. [Server] Argon2id(password) → password_hash
   ↓
7. [Server] Store: password_hash, encrypted_private_key, public_key
```

**Security Layers:**
- Password: Known only to user
- Private key: Encrypted with password-derived key (client-side)
- Password hash: Argon2id (server-side)
- Server storage: Contains encrypted private key, cannot decrypt

### Message Encryption Flow

```
1. Plaintext Message
   ↓
2. [Client] Fetch recipient's public_key from server
   ↓
3. [Client] RSA-OAEP(message, recipient_public_key) → encrypted_content
   ↓
4. [Client] Send to server: encrypted_content
   ↓
5. [Server] Store: encrypted_content (cannot decrypt)
   ↓
6. [Recipient Client] Fetch encrypted_content
   ↓
7. [Recipient Client] PBKDF2(password) → AES key
   ↓
8. [Recipient Client] AES-GCM decrypt → private_key
   ↓
9. [Recipient Client] RSA-OAEP(encrypted_content, private_key) → plaintext
```

**Security Layers:**
- Message encrypted with recipient's public key
- Only recipient's private key can decrypt
- Private key encrypted with password
- Server never sees plaintext message or private key

## Cryptographic Weaknesses and Limitations

### Known Limitations

1. **No Forward Secrecy**
   - **Problem:** If private key is compromised, all past messages can be decrypted
   - **Why:** Using static RSA keys, not ephemeral keys
   - **Fix:** Implement Signal Protocol (Double Ratchet)

2. **Password-Dependent Security**
   - **Problem:** Weak password = weak private key encryption
   - **Why:** PBKDF2 with 100k iterations may not be enough
   - **Fix:** Increase iterations, use Argon2id for key derivation, enforce password strength

3. **No Key Verification**
   - **Problem:** Server can substitute public keys (MITM attack)
   - **Why:** No out-of-band key verification
   - **Fix:** Display key fingerprints, QR code verification

4. **RSA Message Size Limit**
   - **Problem:** RSA-OAEP can only encrypt small messages (~190 bytes with 2048-bit key)
   - **Why:** RSA is asymmetric, limited by key size
   - **Fix:** Hybrid encryption (RSA for AES key, AES for message)

5. **No Sender Authentication**
   - **Problem:** Cannot cryptographically verify message sender
   - **Why:** No digital signatures
   - **Fix:** Sign messages with sender's private key (requires separate signing keypair)

6. **PBKDF2 Not Memory-Hard**
   - **Problem:** Vulnerable to GPU/ASIC attacks on weak passwords
   - **Why:** Web Crypto API doesn't include Argon2
   - **Fix:** Use JavaScript Argon2 implementation (performance trade-off)

7. **localStorage Vulnerability**
   - **Problem:** XSS can steal encrypted private key from localStorage
   - **Why:** Persistent storage for convenience
   - **Fix:** Use sessionStorage, in-memory only, or IndexedDB with better isolation

### Security Assumptions

1. **Web Crypto API is implemented correctly** - Trust browser vendor
2. **Random number generation is secure** - Browser's crypto.getRandomValues()
3. **TLS is secure** - HTTPS protects data in transit
4. **Browser is not compromised** - No malware or extensions stealing data
5. **Dependencies are trustworthy** - argon2-cffi, pyotp, PyJWT, etc.
6. **Server follows protocol** - Doesn't attempt MITM attacks

### Attack Vectors

**Realistic Attacks:**
1. **Weak Password Brute Force** - If user chooses weak password, private key can be decrypted
2. **Server Key Substitution** - Server replaces public key during retrieval
3. **XSS Attack** - Steal encrypted private key from localStorage
4. **Phishing** - Trick user into entering password on fake site
5. **Session Token Theft** - Steal JWT from localStorage

**Unrealistic for Demo:**
1. **Break RSA-2048** - Not feasible with current technology
2. **Break AES-256** - Not feasible with current technology
3. **Reverse Argon2id** - Computationally infeasible
4. **Break Web Crypto API** - Would require browser vulnerability

## Best Practices Applied

✅ **Use established libraries** - Web Crypto API, argon2-cffi, PyJWT
✅ **Never invent crypto** - All algorithms are standard, well-studied
✅ **Random IVs and salts** - New random values for each encryption
✅ **Authenticated encryption** - AES-GCM provides both encryption and integrity
✅ **Proper padding** - RSA-OAEP prevents padding oracle attacks
✅ **Key derivation** - PBKDF2 prevents dictionary attacks
✅ **Constant-time comparison** - Argon2 verifier uses constant-time
✅ **Short token expiration** - JWT expires in 60 minutes
✅ **Minimal JWT claims** - Only user_id, no sensitive data

## Recommendations for Production

### Critical

1. **Implement key fingerprint verification**
   - Display public key hash for manual verification
   - QR code for easy out-of-band verification
   - Warn on key changes

2. **Add digital signatures**
   - Sign messages with sender's private key
   - Verify signatures on receipt
   - Prevents key substitution attacks

3. **Increase PBKDF2 iterations**
   - At least 250,000 iterations
   - Or migrate to Argon2id for key derivation

4. **Implement forward secrecy**
   - Use Signal Protocol or similar
   - Ephemeral keys per message/session
   - Limits damage from key compromise

### Recommended

5. **Hybrid encryption for messages**
   - RSA for session key
   - AES for message content
   - Removes message size limit

6. **Use sessionStorage**
   - Don't persist keys in localStorage
   - Clear on browser close
   - Reduces XSS risk

7. **Add rate limiting**
   - Prevent password brute force
   - Limit MFA attempts
   - Protect against DoS

8. **Implement key rotation**
   - Periodic keypair regeneration
   - Secure key backup/recovery
   - Limits exposure window

## References

### Standards

- **RSA-OAEP:** RFC 8017 (PKCS #1 v2.2)
- **AES-GCM:** NIST SP 800-38D
- **PBKDF2:** RFC 8018 (PKCS #5 v2.1)
- **Argon2:** RFC 9106
- **JWT:** RFC 7519
- **TOTP:** RFC 6238

### Guidelines

- **OWASP Password Storage:** https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- **NIST Key Management:** SP 800-57
- **Web Crypto API:** W3C Recommendation

### Libraries

- **Web Crypto API:** Built into modern browsers
- **argon2-cffi:** https://github.com/hynek/argon2-cffi
- **PyJWT:** https://github.com/jpadilla/pyjwt
- **pyotp:** https://github.com/pyauth/pyotp
