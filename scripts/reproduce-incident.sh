#!/bin/bash
# Reproduce the controlled incident
# Introduces a password verification bug to demonstrate the investigation workflow

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_DIR"

echo "🔧 Reproducing controlled incident..."
echo ""

# 1. Introduce the bug
echo "1️⃣  Introducing password verification bug..."
BUGGY_CONDITION="if (user.password_hash === passwordHash) {"
GOOD_CONDITION="if (user.password_hash !== passwordHash) {"

# Check if bug already applied
if grep -q "password_hash === passwordHash" src/server.ts; then
    echo "⚠️  Bug already applied"
else
    # Apply the bug
    sed -i '' "s/password_hash !== passwordHash/password_hash === passwordHash/" src/server.ts
    echo "✅ Bug applied"
fi

# 2. Rebuild application
echo "2️⃣  Rebuilding application..."
npm run build > /dev/null 2>&1
echo "✅ Rebuilt"

# 3. Restart application
echo "3️⃣  Restarting application..."
pkill -f "node dist/server.js" || true
sleep 1
npm start > /tmp/auth-service.log 2>&1 &
sleep 3

# 4. Verify application is running
if ! curl -s http://localhost:3000/health > /dev/null 2>&1; then
    echo "❌ Failed to start application"
    exit 1
fi
echo "✅ Application restarted"

# 5. Run tests to show failure
echo "4️⃣  Running tests to reproduce failure..."
echo ""
python3 -m pytest homework-3/tests/test_auth.py -v --tb=line 2>&1 | tail -40

echo ""
echo "❌ Incident reproduced: Authentication is broken"
echo ""
echo "Next steps:"
echo "1. Investigate using MCP tools: get_container_logs and execute_readonly_sql"
echo "2. Identify the root cause"
echo "3. Run restore-incident.sh to fix"
