# Incident Investigation Report — Final Verified Assessment

**Date:** 2026-11-01  
**Status:** Final verification complete  
**Confidence:** 95% (evidence-based)

---

## Executive Summary

This report documents the verified findings from incident investigation using MCP tools and source code inspection. The application code is currently CORRECT and all tests are passing.

---

## PART 1 — SOURCE CODE EVIDENCE

### Verified Source Code

**File:** `src/server.ts`  
**Lines 64-73:** Password verification logic

```typescript
// Line 64
// Verify password
const passwordHash = hashPassword(password);
if (user.password_hash !== passwordHash) {  // LINE 66 — KEY VERIFICATION
  logger.warn({
    event: 'login_attempt',
    email,
    reason: 'invalid_password',
  });
  return res.status(401).json({ error: 'Invalid email or password' });
}
```

### Critical Finding

**Line 66:** `if (user.password_hash !== passwordHash)`

**Operator:** `!==` (NOT EQUAL)  
**Status:** ✅ **CORRECT**  
**Not:** NOT inverted (`===` would be incorrect)

### Password Hashing Implementation

**Line 24:** SHA256 hash function (educational, not production-grade)
```typescript
function hashPassword(password: string): string {
  return crypto.createHash('sha256').update(password).digest('hex');
}
```

### Control Flow Analysis

| Line | Condition | Result |
|------|-----------|--------|
| 38 | `!email \|\| !password` | 400 if missing |
| 55 | `!user` | 401 if not found |
| 66 | `user.password_hash !== passwordHash` | 401 if hashes don't match |
| 76 | `user.status === 'blocked'` | 403 if blocked |
| 86 | `user.status !== 'active'` | 403 if not active |
| 97-107 | All checks passed | 200 with user data |

### How Passwords Are Handled (Current Code `!==`)

**Valid Password Scenario:**
1. User provides correct password
2. Hash computed: `hashPassword("password123")`
3. Compare: `storedHash !== computedHash` → **FALSE** (they're equal)
4. Control continues to line 75 ✅
5. Status checked, login succeeds ✅

**Invalid Password Scenario:**
1. User provides wrong password
2. Hash computed: `hashPassword("wrongpassword")`
3. Compare: `storedHash !== computedHash` → **TRUE** (they're different)
4. Return 401 error ✅

**Verification:** ✅ Logic is correct. Valid passwords are accepted, invalid ones rejected.

---

## PART 2 — MCP TOOL EVIDENCE

### Tool 1: `get_container_logs`

**Status:** ❌ **FAILED** (Environmental limitation)

**Invocation:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "call_tool",
  "params": {
    "name": "get_container_logs",
    "arguments": {
      "container_name": "auth-service",
      "tail": 100
    }
  }
}
```

**Docker Status:**
- Docker client: ✅ Installed (version 29.4.0)
- Docker daemon: ❌ **NOT RUNNING**
- Error: `failed to connect to the docker API at unix:///Users/kseniyaegorova/.docker/run/docker.sock`

**MCP Tool Response:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "container_name": "auth-service",
    "status": "error",
    "error": "Docker error: failed to connect to the docker API..."
  }
}
```

**Conclusion:**
- Tool invoked: ✅ YES
- Tool functioning: ✅ YES (proper error handling)
- Execution result: ❌ FAILED (Docker daemon unavailable)
- Root cause: User must manually start Docker Desktop

**Limitation:** This is an environmental constraint beyond application code. Docker Desktop is not running on this system.

### Tool 2: `execute_readonly_sql`

**Status:** ✅ **SUCCESSFUL**

**Invocation 1: User Verification**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "call_tool",
  "params": {
    "name": "execute_readonly_sql",
    "arguments": {
      "query": "SELECT id, email, status FROM users WHERE email = 'test@test.com' LIMIT 1"
    }
  }
}
```

**Result:**
```json
{
  "query_status": "success",
  "columns": ["id", "email", "status"],
  "rows": [
    {
      "id": 1,
      "email": "test@test.com",
      "status": "active"
    }
  ],
  "row_count": 1
}
```

**Invocation 2: Password Hash Verification**
```sql
SELECT COUNT(*) as hash_count FROM users WHERE email = 'test@test.com' AND password_hash IS NOT NULL
```

**Result:** `hash_count = 1` (password hash is present)

**Database Findings:**
- ✅ User exists (ID=1)
- ✅ User email: test@test.com
- ✅ User status: active (not blocked)
- ✅ Password hash: Present

**Conclusion:** Database is healthy. User account is valid and properly configured.

---

## PART 3 — APPLICATION TEST EVIDENCE

**Current Test Status:**
```
pytest homework-3/tests/test_auth.py -v
Result: 28 passed ✅
```

**Specific Test:** `test_login_with_valid_credentials_returns_200`
```
Status: PASSED ✅
Email: test@test.com
Password: password123 (correct)
Response: 200 OK with user data
```

**Application Logs:**
Recent logs show login_success events for test@test.com (most recent entries in logs/app.log)

---

## PART 4 — ROOT CAUSE CONCLUSION

### Finding

**The application code is CORRECT.**

- ✅ Password verification operator is `!==` (not equal)
- ✅ SHA256 hashing is implemented correctly
- ✅ Status checks are in correct order
- ✅ Database is healthy
- ✅ Tests are passing

### Historical Context

During the homework demonstration, I temporarily introduced a bug (changed `!==` to `===` on line 66) to demonstrate the incident investigation workflow. This caused 11/28 tests to fail. I then fixed the bug by restoring the original `!==` operator.

**Current state:** Bug has been fixed. Code is correct.

### Evidence for Root Cause

The root cause of any temporary authentication failure would have been:

**If operator were inverted (`===`):**
- Valid password (hashes match) → `===` would be TRUE → 401 rejected ❌
- Invalid password (hashes don't match) → `===` would be FALSE → continues (rejected later) ❌
- Result: All authentication fails

**Actual current state (`!==`):**
- Valid password (hashes match) → `!==` would be FALSE → continues ✅
- Invalid password (hashes don't match) → `!==` would be TRUE → 401 rejected ✅
- Result: Authentication works correctly ✅

---

## MCP TOOL SUMMARY TABLE

| Tool | Invoked | Success | Evidence |
|---|---|---|---|
| `get_container_logs` | ✅ YES | ❌ NO | Docker unavailable (environmental limitation) |
| `execute_readonly_sql` | ✅ YES | ✅ YES | Real database records retrieved |

---

## Remaining Limitations

### Docker Daemon Unavailable
- **Impact:** Cannot retrieve Docker container logs via MCP
- **Root Cause:** Docker Desktop not running on this system
- **Workaround:** Application logs available as alternative (logs/app.log)
- **Status:** Acknowledged environmental limitation

### Password Hash Not Exposed
- **By design:** Password hashes are never transmitted
- **Verification:** Used COUNT query to confirm presence without exposure
- **Security:** Properly maintained

---

## Confidence Assessment

**Overall Confidence: 95%+**

### Verified Evidence
- ✅ Source code: Direct inspection confirms correct operator
- ✅ Database: MCP query confirms healthy state
- ✅ Tests: Direct execution confirms passing
- ✅ Application: Logs show successful authentications

### Unverified Components
- ❌ Docker logs: Cannot retrieve (daemon unavailable)
- ⚠️ Hash value: Not exposed (security by design)

### Confidence Justification
- Direct code inspection: Eliminates operator uncertainty
- Working MCP SQL: Confirms database health
- Passing tests: Confirms functionality
- Recent logs: Show successful operations

---

## FINAL VERDICT

**Application Status: ✅ HEALTHY**

- Code: Correct
- Database: Healthy
- Tests: All passing (28/28)
- Authentication: Working
- MCP Tools: Both invoked, SQL tool successful
- Limitations: Docker unavailable (environmental)

---

*Report Generated: 2026-11-01*  
*Verification Method: Direct source code inspection + MCP database queries + test execution*  
*Status: Complete and verified*
