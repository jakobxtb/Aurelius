# Contributing to Aurelius

Thank you for your interest in contributing to Aurelius. This document provides guidelines and instructions for contributing.

## Development Setup

### Prerequisites

- Python 3.11+
- Node.js 18+ (for frontend)
- PostgreSQL 15+ (optional, for persistence)
- Docker & Docker Compose (optional)

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/aurelius/aurelius.git
cd aurelius

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -e ".[dev]"

# Copy environment config
cp .env.example .env

# Run tests
pytest
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Code Quality

### Python

We use **Ruff** for linting and formatting:

```bash
# Lint
ruff check aurelius/ tests/

# Format
ruff format aurelius/ tests/

# Type checking
mypy aurelius/
```

### TypeScript/React

```bash
cd frontend
npm run lint
npm run type-check
```

## Testing

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=aurelius --cov-report=html

# Specific test file
pytest tests/test_risk.py

# Verbose output
pytest -v
```

### Test Guidelines

- Write tests for all new features
- Include edge cases (empty data, zero values, etc.)
- Tests should be deterministic
- Use descriptive test names
- Don't test implementation details

## Architecture Principles

1. **Clean Architecture**: Domain logic is independent of frameworks
2. **Interface Segregation**: Abstract base classes for providers
3. **Configuration over Convention**: Environment variables for settings
4. **Immutability**: Prefer immutable data structures where practical
5. **Explicit Error Handling**: No silent failures

## Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add new risk metric calculation
fix: correct VaR calculation for edge cases
docs: update API documentation
test: add tests for correlation matrix
refactor: extract common calculation logic
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch from `main`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Update documentation if needed
7. Submit a pull request

### PR Checklist

- [ ] Tests pass (`pytest`)
- [ ] Linting passes (`ruff check`)
- [ ] Type checking passes (`mypy`)
- [ ] Documentation updated
- [ ] No hardcoded values
- [ ] Environment variables documented

## Reporting Issues

- Use GitHub Issues
- Include reproduction steps
- Include environment details
- Check existing issues first

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
