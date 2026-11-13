# Repository Analysis Report — Gate 0

## Architecture Overview

**Project:** AuthService - Educational Authentication Microservice  
**Language:** TypeScript  
**Framework:** Express.js 4.18  
**Runtime:** Node.js 20+  
**Database:** SQLite3  
**Containerization:** Docker + Docker Compose  

## Actual Authorization API Contract

### Health Check Endpoint
```
GET /health
Response: 200 OK
{
  "status": "ok",
  "timestamp": "ISO 8601 string"
}
```

### Login Endpoint (Primary)
```
POST /login
Content-Type: application/json

Request Body:
{
  "email": "string",
  "password": "string"
}

Response Scenarios:

1. Successful Login (200 OK)
   {
     "success": true,
     "message": "Login successful",
     "user": {
       "id": number,
       "email": "string",
       "status": "active"
     }
   }

2. Invalid Password (401 Unauthorized)
   {
     "error": "Invalid email or password"
   }

3. User Not Found (401 Unauthorized)
   {
     "error": "Invalid email or password"
   }

4. User Blocked (403 Forbidden)
   {
     "error": "User account is blocked"
   }

5. Missing Fields (400 Bad Request)
   {
     "error": "Email and password are required"
   }

6. Invalid User Status (403 Forbidden)
   {
     "error": "User account is not active"
   }
```

### Password Verification Logic
- Hash algorithm: SHA256 (educational purposes only)
- Hash method: `crypto.createHash('sha256').update(password).digest('hex')`
- No salt used (educational simplification)

## Database Technology and Schema

**Engine:** SQLite3  
**Database File:** `./database.sqlite`  

### Users Table Schema
```sql
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  status TEXT DEFAULT 'active',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Seed Data (Default)
- `test@test.com` / `password123` → active
- `blocked@test.com` / `password123` → blocked
- `admin@test.com` / `adminpass` → active

Note: SHA256 hashing used (actual hash values never exposed in production)
Security: Password hashes stored and compared, never transmitted or logged

## Docker Configuration

### Service Name
```
auth-service
```

### Container Details
- **Image:** node:20-alpine (multistage build)
- **Port Mapping:** `3000:3000`
- **Working Directory:** `/app`
- **Health Check:** GET /health (30s interval, 5s start period)

### Volumes
- Database: `./database.sqlite:/app/database.sqlite`
- Logs: `./logs:/app/logs`

### Environment Variables (Docker)
- `NODE_ENV=production`
- `LOG_LEVEL=info`

## Logging Architecture

**Logger:** Pino 8.16+  
**Format:** JSON  
**Output:** `./logs/app.log` (JSON lines)  

### Key Log Events
- `login_success`: Successful authentication
- `login_attempt`: Failed authentication (includes reason)
- `server_started`: Application startup
- `request`: All HTTP requests
- `404_not_found`: Endpoint not found
- `login_error`: Unexpected server errors during login

## Environment Requirements

### Local Development
- Node.js 18+ (npm 9+)
- SQLite3
- TypeScript transpilation via ts-node

### Docker Execution
- Docker Engine
- Docker Compose 3.9+

## Existing Testing Capabilities

### Built-in Database Management Scripts
1. `npm run init-db` — Initialize database with seed data
2. `npm run break-user [email]` — Block a user (simulate failure)
3. `npm run restore-user [email]` — Restore blocked user to active

### No Existing Test Framework
- No Jest, Vitest, or Mocha configuration
- No existing API tests
- No existing MCP configuration

## Execution Workflow

### Local Development Path
```bash
npm install
npm run init-db
npm run dev
# Application listens on http://localhost:3000
```

### Docker Compose Path (Recommended)
```bash
docker-compose up --build
# Application listens on http://localhost:3000
# Database and logs automatically initialized
```

### Health Verification
```bash
curl http://localhost:3000/health
# Expected: 200 OK with { "status": "ok", ... }
```

## Identified Risks

1. **Database Permission Isolation** — Need to ensure MCP database tool uses read-only connection
2. **Log Volume** — Docker logs may be large; need tail/limit parameters
3. **Sensitive Data in Logs** — Password hashes and user IDs present in logs
4. **Container Name Discovery** — Docker tool must reliably discover the auth-service container name
5. **Test Framework Selection** — Must choose appropriate framework for Node.js/TypeScript

## Proposed Implementation Approach

### Part 1: API Smoke Tests
- Framework: **pytest** (Python, easy to use, no existing conflict)
- Transport: Direct HTTP requests to http://localhost:3000
- Test scenarios: 6 required (plus optional additional)
- Verification: Baseline GREEN before proceeding

### Part 2: MCP Server Implementation
- Language: **Python** (simplifies ecosystem)
- SDK: Official MCP SDK (`mcp`)
- Transport: STDIO (local integration with Claude Code)
- Tools:
  1. `get_container_logs` — Docker API + CLI
  2. `execute_readonly_sql` — SQLite3 read-only connection

### Part 3: Controlled Incident
- Bug Type: Application logic error in password verification
- Modification: Temporary code change to break valid login
- Reproduction: pytest suite will fail
- Investigation: Claude Code uses MCP tools to diagnose
- Recovery: Restore original code, verify GREEN

### Part 4: Documentation
- Execution status file tracking all gates
- Repository analysis (this file)
- MCP verification evidence
- Incident investigation report
- Final test results

## Exact Commands Planned for Execution

### Dependency Installation
```bash
cd /Users/kseniyaegorova/Desktop/Claude/ai-bootcamp-2
npm install
pip install mcp pytest pino-pretty docker sqlite3
```

### Database Initialization
```bash
npm run init-db
```

### Application Startup (Docker)
```bash
docker-compose up --build
```

### Health Check
```bash
curl -X GET http://localhost:3000/health
```

### Test Execution
```bash
pytest homework-3/tests/test_auth.py -v
```

### MCP Server Startup
```bash
python homework-3/mcp-server/server.py
```

### Incident Introduction
```bash
npm run break-user test@test.com
```

### Recovery
```bash
npm run restore-user test@test.com
```

## Gate 0 Completion Checklist

- [x] Repository inspected and cloned
- [x] Git status verified (clean main branch)
- [x] Project structure documented
- [x] Application architecture identified
- [x] Authorization API contract discovered
- [x] Database schema analyzed
- [x] Docker configuration understood
- [x] Existing testing capabilities evaluated
- [x] Execution workflow identified
- [x] Risk assessment completed
- [x] Implementation approach defined
- [x] Exact execution commands specified

**Status:** READY FOR GATE 1

---

*Analysis completed: 2026-11-01*
