# Setup Instructions

## Prerequisites

Before you begin, ensure you have the following installed:

1. **Docker Desktop** (Required)
   - Download from: https://www.docker.com/products/docker-desktop
   - Includes Docker Engine and Docker Compose
   - Restart your computer after installation

2. **Git** (Required)
   - Download from: https://git-scm.com/downloads
   - Required for version control

3. **VS Code** (Recommended)
   - Download from: https://code.visualstudio.com/
   - Recommended extensions:
     - Python
     - ESLint
     - Docker
     - GitLens

## Step-by-Step Setup

### 1. Verify Docker Installation

Open PowerShell or Command Prompt and run:

```powershell
docker --version
docker compose version
```

You should see version numbers for both commands.

### 2. Clone or Navigate to Project

If you haven't already:

```powershell
cd "d:\Projects\SevDevs Password Manager v3"
```

### 3. Review Environment Configuration

The `.env` file already exists in `backend/.env`. For local development, the default values work fine.

**⚠️ Important:** The `SECRET_KEY` in `.env` is for development only. Never use in production!

### 4. Build and Start Services

```powershell
docker compose up --build
```

This command will:
- Build the backend Docker image (Python/FastAPI)
- Build the frontend Docker image (Node/React)
- Pull the PostgreSQL image
- Start all three services
- Initialize the database

**First run takes 5-10 minutes** to download images and install dependencies.

### 5. Access the Application

Once you see logs indicating services are ready:

- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs (Swagger UI)
- **PostgreSQL:** localhost:5432 (for database clients)

### 6. Create Test Accounts

1. Open http://localhost:5173 in your browser
2. Click "Register"
3. Create your first account:
   - Username: `alice`
   - Email: `alice@example.com`
   - Password: At least 12 characters (e.g., `AlicePassword123!`)
4. Wait for keypair generation (happens in your browser)
5. You'll be automatically logged in

6. Open a new incognito/private window
7. Register a second account:
   - Username: `bob`
   - Email: `bob@example.com`
   - Password: At least 12 characters (e.g., `BobPassword123!`)

### 7. Send Encrypted Messages

1. In Alice's browser:
   - Search for "bob" in the user search
   - Select Bob from the results
   - Type a message and send

2. In Bob's browser (incognito window):
   - Search for "alice"
   - Select Alice
   - You'll see Alice's encrypted message
   - Bob's browser will decrypt it using his private key

**Note:** You'll be prompted for your password to decrypt your private key when viewing messages.

## Stopping the Application

To stop all services:

```powershell
# Press Ctrl+C in the terminal running docker compose
# Then run:
docker compose down
```

To stop and remove all data (including database):

```powershell
docker compose down -v
```

## Troubleshooting

### Port Already in Use

If you see errors like "port 5173 already in use":

1. Stop any other services using those ports
2. Or modify ports in `docker-compose.yml`:

```yaml
ports:
  - "5174:5173"  # Change 5173 to 5174 for frontend
```

### Database Connection Errors

If backend can't connect to database:

1. Wait 10-15 seconds (database needs time to initialize)
2. Check database health: `docker compose ps`
3. Restart services: `docker compose restart backend`

### Docker Build Errors

If builds fail:

1. Clear Docker cache: `docker system prune -a`
2. Rebuild: `docker compose up --build`

### Frontend Not Loading

1. Check if containers are running: `docker compose ps`
2. Check frontend logs: `docker compose logs frontend`
3. Try accessing directly: http://localhost:5173

### Backend Errors

1. Check backend logs: `docker compose logs backend`
2. Verify `.env` file exists in `backend/`
3. Check database is healthy: `docker compose ps`

## Development Mode

### Running Backend Locally (Without Docker)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Start PostgreSQL in Docker
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=e2e_messaging postgres:16-alpine

# Update DATABASE_URL in .env to use localhost
# DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/e2e_messaging

# Run backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Running Frontend Locally (Without Docker)

```powershell
cd frontend
npm install
npm run dev
```

Access at: http://localhost:5173

## Docker Commands Reference

```powershell
# Start services
docker compose up

# Start in background
docker compose up -d

# Rebuild and start
docker compose up --build

# Stop services
docker compose down

# Stop and remove volumes (deletes database)
docker compose down -v

# View logs
docker compose logs

# View logs for specific service
docker compose logs backend
docker compose logs frontend

# Follow logs in real-time
docker compose logs -f

# Restart a service
docker compose restart backend

# Execute command in running container
docker compose exec backend python --version
docker compose exec frontend npm --version

# List running containers
docker compose ps

# Remove stopped containers
docker compose rm
```

## Testing the Application

### 1. Test Registration
- Open http://localhost:5173
- Register with username, email, password (12+ chars)
- Verify keypair generation happens in browser console
- Verify successful login after registration

### 2. Test Login
- Logout
- Login with same credentials
- Verify successful authentication
- Enter password when prompted to decrypt private key

### 3. Test Messaging
- Register two accounts (use incognito for second)
- Search for other user
- Send message from Account A
- Verify message appears encrypted in database
- Verify Account B can decrypt and read message

### 4. Test MFA (Optional)
- Login to account
- Setup MFA via API: `POST http://localhost:8000/auth/mfa/setup`
- Scan QR code with authenticator app
- Enable MFA with token: `POST http://localhost:8000/auth/mfa/enable`
- Logout and login - should now require MFA token

### 5. Test API
- Open http://localhost:8000/docs
- Explore API endpoints
- Try "Try it out" on endpoints
- Register → Login → Send Message workflow

## Next Steps

After successfully running the application:

1. **Read the documentation:**
   - `docs/ARCHITECTURE.md` - System design
   - `docs/THREAT_MODEL.md` - Security analysis
   - `docs/CRYPTOGRAPHY.md` - Crypto choices

2. **Explore the code:**
   - `backend/app/routes/` - API endpoints
   - `backend/app/security.py` - Cryptography
   - `frontend/src/utils/crypto.js` - Client-side crypto
   - `frontend/src/components/` - UI components

3. **Experiment:**
   - Try to read encrypted messages from database
   - Inspect network traffic to see encrypted payloads
   - Read JWT tokens (decode at jwt.io)
   - Check how private keys are encrypted

4. **Customize:**
   - Modify UI styling
   - Add features (within scope)
   - Improve error handling
   - Add logging

## Security Reminders

⚠️ **This is a demonstration project, not production-ready!**

- Default SECRET_KEY is insecure (for demo only)
- No rate limiting (vulnerable to brute force)
- No monitoring or logging
- localStorage used (vulnerable to XSS)
- No key verification (MITM possible)

**Do not use for sensitive communications!**

## Getting Help

If you encounter issues:

1. Check this SETUP.md file
2. Review error messages in terminal
3. Check Docker logs: `docker compose logs`
4. Read documentation in `docs/`
5. Check if ports are available
6. Verify Docker is running

## Resources

- **Docker Documentation:** https://docs.docker.com/
- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **React Documentation:** https://react.dev/
- **Web Crypto API:** https://developer.mozilla.org/en-US/docs/Web/API/Web_Crypto_API
- **PostgreSQL Documentation:** https://www.postgresql.org/docs/

---

**Ready to start? Run: `docker compose up --build`**
