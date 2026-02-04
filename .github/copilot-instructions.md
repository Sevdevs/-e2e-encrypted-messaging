# E2E Encrypted Messaging App - Copilot Instructions

## Project Overview
A local-first, end-to-end encrypted messaging application for cybersecurity portfolio demonstration.

## Tech Stack
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL, argon2-cffi, pyotp, cryptography/PyNaCl
- **Frontend**: React (Vite), Web Crypto API
- **DevOps**: Docker, docker-compose

## Security Requirements
- Server is treated as untrusted
- All cryptography uses established libraries (no custom crypto)
- Client-side keypair generation and private key encryption
- End-to-end encryption for all messages
- Argon2 for password hashing
- TOTP for optional MFA

## Development Guidelines
- Prioritize security and clarity over features
- Document security decisions
- Keep code readable and well-commented
- Use modern Python and JavaScript patterns
- Follow principle of least privilege

## Project Constraints
- No advanced features (search, attachments, notifications)
- Not for production use
- Focus on demonstrating secure system design
- Easy to clone, run, and review locally
