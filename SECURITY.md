# Security Policy

## Reporting Vulnerabilities

If you discover a security vulnerability in Aurelius, please report it responsibly.

**Do not open a public GitHub issue for security vulnerabilities.**

Instead, please email security reports to the maintainers. Include:

- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We will acknowledge receipt within 48 hours and provide a timeline for resolution.

## Security Measures

### Data Handling

- No user data is collected or stored by default
- All market data comes from public sources
- No API keys are required for basic functionality
- Portfolio data is stored locally only

### API Security

- Input validation on all endpoints
- Parameterized database queries (SQLAlchemy ORM)
- CORS configuration via environment variables
- Request size limits
- Rate limiting (configurable)

### Dependencies

- Regular dependency updates
- Security audit via `pip-audit`
- No unnecessary dependencies

### Environment Variables

- Secrets are never committed to the repository
- `.env.example` contains only placeholder values
- Production secrets should use secure secret management

## Scope

This security policy covers:

- The Aurelius Python backend
- The Aurelius frontend application
- Docker configurations
- CI/CD pipelines

Out of scope:

- Third-party data providers (Yahoo Finance, etc.)
- User-deployed instances
- Custom user strategies

## Best Practices for Deployment

1. Use HTTPS in production
2. Set strong `SECRET_KEY` values
3. Use managed database services
4. Enable audit logging
5. Run with minimal privileges
6. Keep dependencies updated
7. Use Docker for isolation
8. Implement network policies

## Acknowledgments

We appreciate the security research community and will acknowledge responsible reporters in our changelog (with permission).
