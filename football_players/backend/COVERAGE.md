# Code Coverage Guide

## Overview

This project uses `pytest-cov` to measure and enforce code coverage for the FastAPI backend. The minimum coverage threshold is set to **80%**.

## Quick Start

### Run Tests with Coverage

```bash
cd backend
pytest
```

This will:
- Run all tests
- Generate coverage report
- Show missing lines in terminal
- Create HTML report in `htmlcov/`
- **Fail if coverage < 80%**

### View HTML Report

```bash
# After running tests
open htmlcov/index.html
# Or on Windows:
start htmlcov/index.html
```

## Coverage Configuration

### Files Included

- `app/api/**` - API endpoints and routes
- `app/core/**` - Core functionality (database, security, config)
- `app/models/**` - Database models
- `app/schemas/**` - Pydantic schemas
- `app/main.py` - Application entry point

### Files Excluded

- `__init__.py` files
- Migration files (`alembic/`)
- Test files (`tests/`, `test_*.py`)
- Setup/seed scripts
- Virtual environments

## Coverage Reports

### Terminal Report

Shows:
- Coverage percentage per module
- Missing line numbers
- Branch coverage

Example output:
```
Name                      Stmts   Miss  Cover   Missing
------------------------------------------------------
app/api/v1/endpoints/auth.py    45      2    96%   23-24
app/core/security.py            30      5    83%   45-49
------------------------------------------------------
TOTAL                          500    100    80%
```

### HTML Report

Located at: `htmlcov/index.html`

Features:
- Interactive coverage visualization
- Line-by-line coverage highlighting
- Module-level coverage summary
- Easy navigation

### XML Report

Generated at: `coverage.xml`

Useful for:
- CI/CD integration
- Coverage badge generation
- External tools

## Coverage Thresholds

### Current Threshold: 80%

The test suite will **fail** if overall coverage drops below 80%.

To change the threshold, update `pytest.ini`:
```ini
--cov-fail-under=80  # Change to desired percentage
```

### Per-Module Coverage Goals

| Module | Target Coverage |
|--------|----------------|
| API Endpoints | ≥ 90% |
| Business Logic | ≥ 85% |
| Models | ≥ 80% |
| Schemas | ≥ 75% |
| Core Utilities | ≥ 80% |

## Improving Coverage

### Identify Low Coverage Areas

1. Run tests with coverage:
   ```bash
   pytest --cov=app --cov-report=term-missing
   ```

2. Check HTML report for visual gaps

3. Look for missing line numbers in terminal output

### Add Tests For

1. **Error Paths**
   - Invalid input validation
   - Database errors
   - Authentication failures

2. **Edge Cases**
   - Boundary conditions
   - Empty data
   - Null values

3. **Business Logic**
   - Rating calculations
   - Match state transitions
   - Authorization checks

4. **Integration Points**
   - API endpoint combinations
   - Database operations
   - Authentication flows

## Coverage Commands

### Basic Coverage

```bash
# Run with coverage (default)
pytest

# Run specific test file with coverage
pytest tests/test_auth.py --cov=app

# Run with verbose coverage
pytest --cov=app --cov-report=term-missing -v
```

### Coverage Reports

```bash
# Generate HTML report only
pytest --cov=app --cov-report=html

# Generate multiple reports
pytest --cov=app --cov-report=term --cov-report=html --cov-report=xml

# Show branch coverage
pytest --cov=app --cov-branch
```

### Coverage Analysis

```bash
# Check coverage without running tests
coverage report

# Generate HTML from existing .coverage file
coverage html

# Show missing lines
coverage report --show-missing
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests with Coverage
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - run: |
          cd backend
          pip install -r requirements.txt
          pytest --cov=app --cov-report=xml
      - uses: codecov/codecov-action@v2
        with:
          file: ./backend/coverage.xml
          flags: backend
```

### Coverage Badge

Add to README.md:
```markdown
![Coverage](https://codecov.io/gh/your-org/football-players/branch/main/graph/badge.svg)
```

## Troubleshooting

### Coverage Not Generating

1. Check `.coveragerc` configuration
2. Verify `pytest-cov` is installed: `pip list | grep pytest-cov`
3. Ensure source paths are correct

### Coverage Too Low

1. Identify missing lines: `pytest --cov=app --cov-report=term-missing`
2. Check HTML report for visual gaps
3. Add tests for uncovered code paths
4. Review excluded files in `.coveragerc`

### False Positives

If coverage shows lines as uncovered but they are tested:

1. Check for `pragma: no cover` comments
2. Verify test actually executes the code
3. Check for conditional imports
4. Review branch coverage

## Best Practices

1. **Aim for 80%+ coverage** - Balance between thoroughness and practicality
2. **Focus on business logic** - Critical paths should be 100% covered
3. **Test error paths** - Don't just test happy paths
4. **Review coverage regularly** - Check reports after major changes
5. **Don't chase 100%** - Some code (like type hints) doesn't need coverage

## Coverage Metrics

### Current Coverage Status

Run to see current status:
```bash
pytest --cov=app --cov-report=term
```

### Coverage by Module

Check HTML report for detailed breakdown:
- Open `htmlcov/index.html`
- Navigate to specific modules
- See line-by-line coverage

## Additional Resources

- [pytest-cov Documentation](https://pytest-cov.readthedocs.io/)
- [Coverage.py Documentation](https://coverage.readthedocs.io/)
- [Coverage Best Practices](https://coverage.readthedocs.io/en/latest/branch.html)

