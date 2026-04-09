# Copilot Instructions

## Stack
- Python 3.12
- pytest for testing, pytest-cov for coverage
- Pydantic v2 for data validation

## Code Style
- All functions must have type hints and docstrings
- Raise typed errors from `errors.py` — never raise plain `Exception`
- Prefer functional patterns

## Testing
- Minimum 80% coverage
- Every new function needs a unit test
- Tests must be written BEFORE implementation in TDD workflow