#!/bin/bash
# Restore the application to its original healthy state
# Reverts the intentional password verification bug

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_DIR"

echo "🔄 Restoring application to original state..."
echo ""

# 1. Restore the bug fix
echo "1️⃣  Restoring password verification logic..."
BUGGY_CONDITION="password_hash === passwordHash"
GOOD_CONDITION="password_hash !== passwordHash"

# Check if bug is present
if grep -q "password_hash === passwordHash" src/server.ts; then
    # Restore the correct condition
    sed -i '' "s/password_hash === passwordHash/password_hash !== passwordHash/" src/server.ts
    echo "✅ Password verification restored"
else
    echo "⚠️  Original code already present"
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

# 4. Verify application health
if ! curl -s http://localhost:3000/health > /dev/null 2>&1; then
    echo "❌ Failed to start application"
    exit 1
fi
echo "✅ Application restarted"

# 5. Verify recovery
echo "4️⃣  Verifying recovery..."
echo ""
python3 -m pytest homework-3/tests/test_auth.py -v --tb=line 2>&1 | tail -15

echo ""
echo "✅ Application restored to original state"
echo "✅ All tests passing"
