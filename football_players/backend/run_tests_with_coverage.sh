#!/bin/bash
# Script to run tests with coverage reporting
# Usage: ./run_tests_with_coverage.sh

echo "🧪 Running tests with coverage..."
echo ""

cd "$(dirname "$0")"

# Run tests with coverage
pytest --cov=app \
       --cov-report=term-missing \
       --cov-report=html \
       --cov-report=xml \
       --cov-branch \
       --cov-fail-under=80 \
       -v

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ All tests passed with coverage ≥ 80%"
    echo ""
    echo "📊 Coverage reports generated:"
    echo "   - Terminal: Shown above"
    echo "   - HTML: htmlcov/index.html"
    echo "   - XML: coverage.xml"
    echo ""
    echo "🌐 Open HTML report:"
    echo "   open htmlcov/index.html"
    echo "   (or start htmlcov/index.html on Windows)"
else
    echo ""
    echo "❌ Tests failed or coverage below 80%"
    exit 1
fi

