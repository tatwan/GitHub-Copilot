# Copilot Instructions

## Stack
- Python 3.12, FastAPI, SQLAlchemy 2.0, Redis
- pytest for testing, Pydantic v2 for validation

## Code Style
- All functions must have type hints and docstrings
- Raise typed errors from `errors.py` — never raise plain `Exception`
- Prefer functional patterns; avoid mutable global state

## Security
- Never log raw passwords, tokens, or card numbers
- All endpoints require authentication middleware
- Validate all inputs with Pydantic before any DB operation
- Use parameterized queries — no raw SQL string formatting

## Testing
- Minimum 80% coverage
- Every new function needs a unit test
- Use pytest fixtures for test setup and teardown