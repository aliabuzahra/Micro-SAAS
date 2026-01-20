# Testing Guide

## Quick Start

### Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest -v
```

### Run Specific Test Suite

```bash
# Auth tests
pytest tests/test_auth.py -v

# Match tests
pytest tests/test_matches.py -v

# Rating tests
pytest tests/test_ratings.py -v
```

## Test Coverage

### ✅ Auth Tests (8 tests)

- User registration
- Duplicate email prevention
- Login with valid/invalid credentials
- JWT token validation
- Protected endpoint access

### ✅ Match Tests (15 tests)

- Match creation
- Match listing and filtering
- Player joining
- Match completion
- Auto-close when full
- Creator-only actions

### ✅ Player Participation (5 tests)

- Authentication requirements
- Creator auto-join
- Match players table updates

### ✅ Rating Tests (10 tests)

- Business rule enforcement
- Rating creation
- Average rating calculation
- Validation (stars 1-5)

### ✅ Venue Tests (7 tests)

- Venue creation
- Venue assignment
- Venue statistics
- No booking/payment logic

### ✅ Security Tests (10 tests)

- SQL injection prevention
- Invalid ID handling
- Unauthorized access
- Input validation

**Total: ~55 automated tests**

## Code Coverage

### Coverage Configuration

- **Minimum threshold: 80%** (enforced automatically)
- Coverage tool: `pytest-cov`
- Configuration: `.coveragerc` and `pytest.ini`

### Running Tests with Coverage

```bash
# Basic (coverage included by default)
pytest

# Detailed coverage report
pytest --cov=app --cov-report=term-missing

# Generate HTML report
pytest --cov=app --cov-report=html

# View HTML report
# Windows: start htmlcov/index.html
# Mac/Linux: open htmlcov/index.html
```

### Coverage Reports

- **Terminal**: Shows missing lines per module
- **HTML**: Interactive report at `htmlcov/index.html`
- **XML**: For CI/CD integration at `coverage.xml`

See `COVERAGE.md` for detailed coverage guide.

## Test Database

Tests use an in-memory SQLite database that:

- Is created fresh for each test
- Is automatically cleaned up
- Is isolated from production data

## Continuous Integration

Tests are ready for CI/CD:

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: "3.9"
      - run: |
          cd backend
          pip install -r requirements.txt
          pytest -v
```

## Test Quality Metrics

- ✅ All tests follow AAA pattern (Arrange-Act-Assert)
- ✅ Tests are idempotent (can run multiple times)
- ✅ No mocking of business logic
- ✅ Clear test names and documentation
- ✅ Isolated test database per test
- ✅ Comprehensive edge case coverage

## Troubleshooting

### Import Errors

```bash
# Run from backend directory
cd backend
pytest
```

### Database Errors

- Ensure SQLite is available
- Check conftest.py database URL

### Async Errors

- Ensure pytest-asyncio is installed
- Check pytest.ini configuration
