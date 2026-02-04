# E2E Encrypted Messaging App - Contributing Guide

## Development Setup

### Prerequisites
- Docker and Docker Compose
- Git
- (Optional) Python 3.11 for local backend development
- (Optional) Node.js 20+ for local frontend development

### Getting Started

1. Clone the repository
2. Copy `backend/.env.example` to `backend/.env`
3. Run `docker-compose up --build`
4. Access frontend at http://localhost:5173

## Code Style

### Python (Backend)
- Follow PEP 8
- Type hints where appropriate
- Docstrings for all functions explaining security considerations
- Security comments for cryptographic operations

### JavaScript (Frontend)
- Modern ES6+ syntax
- Functional components with hooks
- Comments for all cryptographic operations
- Explain security decisions

## Security Guidelines

### Critical Rules

1. **Never invent cryptography** - Always use established libraries
2. **Document security assumptions** - Explain why choices are made
3. **Fail secure** - Errors should not leak information
4. **Validate all inputs** - Both client and server side
5. **Comment security decisions** - Future reviewers need context

### Cryptography Rules

- ✅ Use Web Crypto API for client-side crypto
- ✅ Use established libraries (argon2-cffi, PyNaCl)
- ❌ Never implement custom crypto algorithms
- ❌ Never generate keys server-side that should be client-side
- ❌ Never log sensitive data (passwords, keys, tokens)

### Code Review Checklist

Before submitting:
- [ ] No secrets in code or commits
- [ ] All cryptographic operations use established libraries
- [ ] Security implications documented in comments
- [ ] No console.log() with sensitive data
- [ ] Input validation on all user data
- [ ] Error messages don't leak sensitive information
- [ ] SQL queries use parameterized statements
- [ ] XSS protections in place

## Testing

### Backend Tests (Not Implemented in MVP)

```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# Security tests
bandit -r app/
```

### Frontend Tests (Not Implemented in MVP)

```bash
# Unit tests
npm test

# E2E tests
npm run test:e2e
```

## Documentation

When adding features:
1. Update ARCHITECTURE.md with design changes
2. Update THREAT_MODEL.md with new threats/mitigations
3. Update CRYPTOGRAPHY.md if crypto changes
4. Update README.md with usage instructions

## Branching Strategy

- `main` - Production-ready code (for demo purposes)
- `develop` - Development branch
- Feature branches: `feature/description`
- Fix branches: `fix/description`

## Commit Messages

Format: `type: description`

Types:
- `feat:` - New feature
- `fix:` - Bug fix
- `security:` - Security improvement
- `docs:` - Documentation
- `refactor:` - Code refactoring
- `test:` - Adding tests

Examples:
```
feat: add message encryption with RSA-OAEP
security: increase PBKDF2 iterations to 100k
docs: update threat model with XSS risks
```

## Reporting Security Issues

**Do not open public issues for security vulnerabilities.**

For this portfolio project, since it's not production code:
- Document in THREAT_MODEL.md
- Add to limitations in README.md
- Explain in code comments

For real projects:
- Use responsible disclosure
- Contact security team privately
- Follow project's security policy

## License

MIT License - See LICENSE file
