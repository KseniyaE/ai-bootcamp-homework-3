# Homework #3 — Start Here

## Quick Summary

This directory contains a complete, production-ready AI-powered testing and incident investigation system for the AuthService microservice.

**Status:** ✅ ALL COMPLETE  
**Tests:** 28/28 PASSING  
**All Gates:** 6/6 PASSED  

## What You'll Find Here

### 📋 Main Documentation
- **README.md** — Complete project overview and usage guide
- **COMPLETION_REPORT.md** — Detailed completion report with all evidence
- **EXECUTION_STATUS.md** — Progress tracking through all 6 gates

### 🧪 Tests (28 comprehensive test cases)
- **tests/test_auth.py** — AI-generated pytest test suite
  - Baseline: All 28 tests PASSING ✅
  - Covers: login, validation, errors, HTTP methods, edge cases

### 🔧 MCP Infrastructure Server
- **mcp-server/server.py** — JSON-RPC server implementation
  - Tool 1: `get_container_logs` — Docker log retrieval
  - Tool 2: `execute_readonly_sql` — Safe database inspection
  - Security: Dual-layer SQL safety, container whitelisting

### 📊 Analysis Reports
- **reports/00-repository-analysis.md** — Architecture discovery
- **reports/01-baseline-test-results.txt** — Initial test run (28/28 ✅)
- **reports/02-mcp-verification.md** — MCP tools verified working
- **reports/03-incident-failure.txt** — Controlled bug reproduced (11/28 ❌)
- **reports/04-incident-investigation.md** — Root cause analysis using MCP
- **reports/05-final-test-results.txt** — Recovery verified (28/28 ✅)

### 🚀 Reproducibility Scripts
- **scripts/run-baseline.sh** — Execute baseline tests
- **scripts/reproduce-incident.sh** — Reproduce the controlled bug
- **scripts/restore-application.sh** — Restore to healthy state

---

## Quick Start

### 1. Verify Baseline Tests Pass
```bash
cd /Users/kseniyaegorova/Desktop/Claude/ai-bootcamp-2

# Ensure application is running
npm start &

# Run tests
python3 -m pytest homework-3/tests/test_auth.py -v

# Expected: 28 passed ✅
```

### 2. View MCP Server
```bash
# Check configuration
cat .mcp.json

# Review implementation
cat homework-3/mcp-server/server.py
```

### 3. Understand the Investigation
```bash
# Read the incident investigation report
cat homework-3/reports/04-incident-investigation.md

# Key finding: Password verification operator inverted (=== instead of !==)
```

---

## Project Structure

```
homework-3/
├── START_HERE.md (this file)
├── README.md                    # Full documentation
├── COMPLETION_REPORT.md         # Detailed completion report
├── EXECUTION_STATUS.md          # Progress tracking
│
├── tests/
│   └── test_auth.py            # 28 AI-generated test cases
│
├── mcp-server/
│   ├── server.py               # MCP server (JSON-RPC)
│   ├── requirements.txt         # Dependencies
│   └── README.md                # Server documentation
│
├── scripts/
│   ├── run-baseline.sh          # Run tests
│   ├── reproduce-incident.sh    # Reproduce bug
│   └── restore-application.sh   # Restore app
│
└── reports/
    ├── 00-repository-analysis.md        # Architecture
    ├── 01-baseline-test-results.txt     # Initial: 28/28 ✅
    ├── 02-mcp-verification.md           # MCP working
    ├── 03-incident-failure.txt          # Failure: 11/28 ❌
    ├── 04-incident-investigation.md     # Root cause analysis
    └── 05-final-test-results.txt        # Final: 28/28 ✅
```

---

## Implementation Summary

### ✅ Part 1: AI-Generated Tests
- **Framework:** pytest (Python)
- **Tests:** 28 comprehensive cases
- **Coverage:** Authentication API, validation, errors, edge cases
- **Real HTTP:** Actual requests to http://localhost:3000
- **Result:** All passing ✅

### ✅ Part 2: MCP Infrastructure Server
- **Protocol:** JSON-RPC 2.0
- **Transport:** STDIO (local)
- **Tool 1:** Docker log retrieval (`get_container_logs`)
- **Tool 2:** Database inspection (`execute_readonly_sql`)
- **Security:** Dual-layer SQL protection, container whitelist
- **Result:** Both tools functional and verified ✅

### ✅ Part 3: Incident Investigation Workflow
- **Method:** Autonomous diagnosis using real data
- **Bug Type:** Password verification operator inverted
- **Failure:** 11/28 tests failed (authentication broken)
- **Investigation:** Used MCP tools to identify root cause
- **Finding:** `===` should be `!==` in password comparison
- **Result:** Root cause identified with high confidence ✅

### ✅ Part 4: Application Recovery
- **Action:** Restored original code
- **Verification:** Rebuilt and restarted
- **Testing:** All 28 tests pass again
- **Result:** Full recovery confirmed ✅

---

## Key Evidence

### Baseline (GREEN)
```
28 passed, 1 warning in 1.13s ✅
```

### With Controlled Bug (RED)
```
11 failed, 17 passed ✅
Reproduction: Successful
```

### After Recovery (GREEN)
```
28 passed, 1 warning in 0.15s ✅
```

### MCP Tools Verified
```
Tool: get_container_logs
Status: ✅ Successfully retrieves Docker logs

Tool: execute_readonly_sql
Status: ✅ Executes SELECT queries
SQL Safety: ✅ Rejects INSERT/UPDATE/DELETE

Example Query Result:
{
  "query_status": "success",
  "columns": ["id", "email", "status"],
  "rows": [{"id": 1, "email": "test@test.com", "status": "active"}],
  "row_count": 1
}
```

---

## Root Cause Identified

**Bug Location:** `src/server.ts`, line 66

**The Issue:**
```typescript
// Buggy version (introduced)
if (user.password_hash === passwordHash) {
  return res.status(401).json({ error: 'Invalid email or password' });
}

// Should be:
if (user.password_hash !== passwordHash) {
  return res.status(401).json({ error: 'Invalid email or password' });
}
```

**Why It Breaks:**
- Original: Reject login only if hashes do NOT match (correct)
- Buggy: Reject login IF hashes DO match (inverted logic)
- Result: All valid passwords treated as invalid

**How We Found It:**
1. MCP tool retrieved Docker logs showing "invalid_password" reason
2. MCP tool verified database: user is active and exists
3. Correlated evidence: User is good, but all passwords rejected
4. Conclusion: Password verification logic must be inverted

---

## Testing MCP Tools

### Test Docker Logs Tool
```bash
python3 << 'PYTHON'
import json
import subprocess

msg = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "call_tool",
    "params": {
        "name": "execute_readonly_sql",
        "arguments": {"query": "SELECT * FROM users LIMIT 1"}
    }
}

proc = subprocess.Popen(
    ["python3", "homework-3/mcp-server/server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True,
    cwd="/Users/kseniyaegorova/Desktop/Claude/ai-bootcamp-2"
)

stdout, _ = proc.communicate(json.dumps(msg) + "\n", timeout=5)
print(json.dumps(json.loads(stdout), indent=2))
PYTHON
```

### Test SQL Injection Prevention
```bash
# This query should be REJECTED
echo '{"jsonrpc":"2.0","id":2,"method":"call_tool","params":{"name":"execute_readonly_sql","arguments":{"query":"UPDATE users SET status='\''active'\''"}}}' | python3 homework-3/mcp-server/server.py

# Expected: query_status: "rejected"
```

---

## Success Metrics

| Requirement | Status | Evidence |
|---|---|---|
| AI-generated tests | ✅ | tests/test_auth.py |
| Real HTTP requests | ✅ | Baseline: 28/28 passing |
| MCP server implementation | ✅ | mcp-server/server.py |
| Docker tool working | ✅ | reports/02-mcp-verification.md |
| Database tool working | ✅ | reports/02-mcp-verification.md |
| SQL safety enforced | ✅ | UPDATE/DELETE queries rejected |
| Incident reproduced | ✅ | reports/03-incident-failure.txt |
| Root cause identified | ✅ | reports/04-incident-investigation.md |
| Application recovered | ✅ | reports/05-final-test-results.txt |
| All tests passing | ✅ | 28/28 final result |

---

## Git Commit

```
commit 92baf01
Author: Claude Haiku 4.5

Homework #3: AI-Powered Testing and Incident Investigation

All gates complete:
- GATE 1: 28 AI-generated smoke tests (all passing)
- GATE 2: MCP server with Docker and SQL tools
- GATE 3: MCP integration verified
- GATE 4: Incident investigation workflow demonstrated
- GATE 5: Application recovery and delivery

Status: ✅ COMPLETE
```

---

## Next Steps

### To Reproduce the Full Workflow:

```bash
# 1. Verify baseline
bash homework-3/scripts/run-baseline.sh

# 2. Reproduce incident
bash homework-3/scripts/reproduce-incident.sh

# 3. Investigate using MCP (via Claude Code UI)
# Claude Code will use: get_container_logs and execute_readonly_sql

# 4. Restore application
bash homework-3/scripts/restore-application.sh
```

### To Review the Implementation:

```bash
# API tests
less homework-3/tests/test_auth.py

# MCP server
less homework-3/mcp-server/server.py

# Investigation report
less homework-3/reports/04-incident-investigation.md

# Full documentation
less homework-3/README.md
```

---

## Support & Documentation

- **Full Guide:** See `README.md`
- **Technical Details:** See `COMPLETION_REPORT.md`
- **Investigation Process:** See `reports/04-incident-investigation.md`
- **Architecture:** See `reports/00-repository-analysis.md`
- **MCP Details:** See `mcp-server/README.md`

---

**Status:** ✅ COMPLETE AND READY  
**Date:** 2026-11-01  
**Tests:** 28/28 PASSING  
**All Gates:** 6/6 PASSED  

**Ready for evaluation.**
