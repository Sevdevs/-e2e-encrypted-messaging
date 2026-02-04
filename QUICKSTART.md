# E2E Encrypted Messaging - Quick Reference

## 🚀 Quick Start

```bash
docker compose up --build
```

Then open: http://localhost:5173

## 📋 Commands

| Action | Command |
|--------|---------|
| Start app | `docker compose up` |
| Start in background | `docker compose up -d` |
| Stop app | `docker compose down` |
| View logs | `docker compose logs -f` |
| Rebuild | `docker compose up --build` |
| Reset database | `docker compose down -v` |

## 🔗 URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Database | localhost:5432 |

## 🔑 Default Credentials (Development)

Database:
- User: `postgres`
- Password: `postgres`
- Database: `e2e_messaging`

Backend:
- SECRET_KEY: See `backend/.env` (change for production!)

## 📝 User Flow

1. **Register Account**
   - Username (3+ chars)
   - Email (valid format)
   - Password (12+ chars)
   - Keys generated in browser

2. **Login**
   - Username + Password
   - Optional MFA token
   - Receive JWT

3. **Send Message**
   - Search for recipient
   - Type message
   - Client encrypts with recipient's public key
   - Server stores encrypted message

4. **Read Message**
   - Enter password to decrypt private key
   - Client decrypts message with private key
   - View plaintext message

## 🔐 Security Flow

```
Registration:
User Password → Argon2 → Server (hash stored)
User Password → PBKDF2 → AES Key → Encrypt Private Key → Server (encrypted key stored)
Generated Keypair: Public Key → Server (plaintext), Private Key → Encrypted → Server

Login:
User Password → Server verifies Argon2 hash → JWT returned
Server returns encrypted private key → Client decrypts with password

Messaging:
Message + Recipient Public Key → RSA-OAEP Encrypt → Server (encrypted message stored)
Encrypted Message + User Private Key → RSA-OAEP Decrypt → Plaintext Message
```

## 🛠️ API Endpoints

### Auth
- `POST /auth/register` - Create account
- `POST /auth/login` - Login
- `POST /auth/logout` - Logout
- `POST /auth/mfa/setup` - Setup MFA
- `POST /auth/mfa/enable` - Enable MFA

### Users
- `GET /users/me` - Current user
- `GET /users/search?query=` - Search users
- `GET /users/{username}` - Get user

### Messages
- `POST /messages/` - Send message
- `GET /messages/` - List messages
- `GET /messages/conversation/{user_id}` - Conversation
- `PUT /messages/{message_id}/read` - Mark read

## 🧪 Testing Manually

### Test E2E Encryption

1. Register two users (use incognito for second)
2. Send message from User A to User B
3. Check database: `docker compose exec db psql -U postgres -d e2e_messaging -c "SELECT encrypted_content FROM messages;"`
4. Content should be base64 gibberish (encrypted)
5. User B should see plaintext in browser (decrypted)

### Test Server Cannot Decrypt

The server has:
- ✅ Encrypted private key (cannot decrypt without password)
- ✅ Public key (can only encrypt, not decrypt)
- ✅ Encrypted messages (cannot decrypt without private key)

The server does NOT have:
- ❌ User passwords (only Argon2 hashes)
- ❌ Private keys (encrypted with password)
- ❌ Plaintext messages (only encrypted ciphertext)

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| README.md | Project overview |
| SETUP.md | Installation guide |
| ARCHITECTURE.md | System design |
| THREAT_MODEL.md | Security analysis |
| CRYPTOGRAPHY.md | Crypto choices |
| CONTRIBUTING.md | Development guide |

## ⚙️ File Structure

```
backend/
  app/
    routes/      - API endpoints
    models.py    - Database models
    security.py  - Crypto utilities
    main.py      - FastAPI app

frontend/
  src/
    components/  - React components
    utils/
      crypto.js  - Web Crypto API
      api.js     - Backend client

docs/            - Documentation
docker-compose.yml
```

## 🐛 Common Issues

**Port in use:**
```bash
# Change ports in docker-compose.yml
ports:
  - "5174:5173"  # Frontend
  - "8001:8000"  # Backend
```

**Database not ready:**
```bash
# Wait 10 seconds, then:
docker compose restart backend
```

**Build fails:**
```bash
docker system prune -a
docker compose up --build
```

## 🔍 Debugging

View logs:
```bash
docker compose logs backend
docker compose logs frontend
docker compose logs db
```

Exec into container:
```bash
docker compose exec backend bash
docker compose exec frontend sh
docker compose exec db psql -U postgres
```

Check database:
```sql
-- Connect to database
docker compose exec db psql -U postgres -d e2e_messaging

-- List tables
\dt

-- View users
SELECT id, username, email, mfa_enabled FROM users;

-- View messages (encrypted)
SELECT sender_id, recipient_id, created_at FROM messages;
```

## 💡 Tips

- Use different browsers for testing multiple users
- Check browser console for crypto operations
- Inspect network tab to see encrypted payloads
- Read code comments for security explanations
- Review docs/ for threat model and architecture

## ⚠️ Remember

This is a **portfolio demonstration**, NOT production-ready!

- No key verification
- No forward secrecy
- No rate limiting
- Development secrets
- No monitoring

**Do not use for sensitive communications!**

---

**Need help? Check SETUP.md for detailed instructions.**
