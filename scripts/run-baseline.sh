#!/bin/bash
# Run baseline smoke tests
# Verifies that all API tests pass when application is healthy

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_DIR"

echo "🧪 Running baseline API smoke tests..."
echo ""

# Ensure application is running
if ! curl -s http://localhost:3000/health > /dev/null 2>&1; then
    echo "❌ Application is not running on http://localhost:3000"
    echo "Start the application with: npm start"
    exit 1
fi

# Run tests
python3 -m pytest homework-3/tests/test_auth.py -v --tb=short

echo ""
echo "✅ Baseline test run complete"
