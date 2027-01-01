# AI PERSONAL SECURITY — Security Architecture

## 1. Authentication & Session Security
- Passwords hashed with `PBKDF2-HMAC-SHA256` (200,000 iterations) with cryptographically random 16-byte salt via Python `hashlib` and `secrets`.
- Session tokens are stored as server-side random opaque tokens hashed with SHA-256 in the `user_sessions` table, supporting instant revocation (logout, device revoke, account deletion).
- Constant-time comparison (`hmac.compare_digest`) used for password and token checks.

## 2. User Data Isolation
- Every user-owned table (`conversations`, `messages`, `scans`, `memories`, `files`, `intent_actions`, `agent_runs`, `automations`, `user_sessions`) stores `user_id` and every query filters strictly by the authenticated `current_user.id`.

## 3. Input Validation & Safe File Uploads
- All API payloads validated via Pydantic v2 schemas.
- SQLAlchemy ORM parameterized queries prevent SQL injection.
- File uploads enforce an explicit allowlist of safe extensions, maximum file size (10 MB default), sanitized filenames (preventing path traversal), and per-user isolated storage directories. Uploaded files are never executed.

## 4. Security Headers & Rate Limiting
- Responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin`.
- Auth endpoints enforce an in-memory sliding-window rate limiter.

## 5. AI Intent Shield
- High-impact operations follow a mandatory state machine: `pending_approval → approved / cancelled → executed / failed`.
- All decisions and outcomes are recorded in an auditable database table.

## 6. Secret Management
- All API keys and credentials are loaded solely from environment variables on the server.
- No secrets are ever exposed to the frontend bundle or committed to version control.
