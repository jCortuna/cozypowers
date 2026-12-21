---
name: security-qa-checklist
description: >-
  Run a strict, evidence-based Security QA audit covering OWASP Top 10 / ASVS,
  authentication and authorization matrices, negative/adversarial tests,
  secrets and configuration hygiene, and dependency vulnerability scans, then
  produce docs/security/SECURITY-QA-REPORT.md with raw command outputs and a
  hard PASS/BLOCK verdict (0 Critical and 0 High required). Use during
  CozyStudio SECURITY_QA phase or whenever asked for a strict security audit.
---

# Strict Security QA Audit Procedure

You are running an **adversarial, evidence-only Security QA gate**. Follow `unlazy` and `validating-claims`: **never mark a check PASS without running a real inspection or command and pasting the deciding output.** Any unverified assumption is treated as a FAIL or BLOCK.

## Non-Negotiable Verdict Rule
- **PASS:** `Critical == 0` AND `High == 0` AND every applicable domain check below has real executed evidence recorded.
- **BLOCK:** Any `Critical` or `High` finding, any untested auth/access-control path, any leaked secret, or any missing command output.

## Audit Sequence (7 Mandatory Domains)

### Domain 1 — Attack Surface & Threat Model
Map every external entry point added or touched by the diff (`git diff main...HEAD` + full app entry points):
- HTTP/RPC/GraphQL routes, WebSockets, CLI inputs, file uploads, webhooks, background jobs.
- Trust boundaries, user roles (unauthenticated, standard user, admin, cross-tenant), and sensitive assets (tokens, credentials, PII, financial/state records).

### Domain 2 — Authentication, Sessions & Access Control (OWASP A01 / A07)
- Verify every protected route enforces authentication **server-side** (never UI-only hiding).
- Build an **AuthZ Matrix** (Route × Role) and verify object-level ownership checks (**IDOR / BOLA**) and function-level checks (**BFLA**).
- Check password hashing (Argon2id/bcrypt/scrypt — never MD5/SHA1/plaintext), JWT validation (`alg` pinning, `exp`/`iss`/`aud`, no `none` alg), cookie flags (`HttpOnly`, `Secure`, `SameSite`), and CSRF protection on cookie-authenticated state-changing endpoints.
- **Negative tests required:** Run real tests (or inspect + execute negative test cases) proving unauthenticated, wrong-role, and cross-tenant requests return `401`/`403` and leak zero protected data.

### Domain 3 — Input Validation & Injection Defenses (OWASP A03 / A10)
- **SQL / NoSQL Injection:** Every DB query uses parameterized statements / safe ORM bindings — zero string interpolation of user input.
- **Command Injection:** Zero `eval`, `exec`, or unsanitized shell interpolation (`child_process.exec`, `os.system`, `subprocess(..., shell=True)`).
- **XSS / HTML Injection:** No raw `dangerouslySetInnerHTML`, `innerHTML`, `v-html`, or unescaped templates with untrusted input.
- **Path Traversal & File Uploads:** Validate file paths against base directory (`realpath`/containment check), validate MIME/magic bytes and size caps, never serve user uploads as executable scripts.
- **SSRF:** Any server-side outbound URL fetch validates scheme (`https` only where appropriate) and blocks loopback/link-local/RFC1918 metadata IPs (`127.0.0.0/8`, `169.254.169.254`, `10.0.0.0/8`, `::1`).
- **Mass Assignment:** Request payloads explicitly allowlist writable fields via schema validation (Zod/Pydantic/DTO) rather than spreading raw request bodies into DB writes.

### Domain 4 — Cryptography, Secrets & Configuration (OWASP A02 / A05)
- Run a secret scan across the diff and repository (e.g., `gitleaks` if installed, plus `rg` for API keys, private keys, bearer tokens, hardcoded passwords, `.env` files tracked in git).
- Verify security headers & transport config: CORS (no wildcard `*` with `credentials: true`), CSP, `X-Content-Type-Options: nosniff`, `X-Frame-Options` / `frame-ancestors`, HSTS where applicable.
- Check rate limiting / brute-force protection on auth and expensive endpoints.

### Domain 5 — Supply Chain & Dependency Vulnerabilities (OWASP A06)
Run the real ecosystem audit command(s) for every stack present in the repo and paste the summary output:
- Node/JS/TS: `npm audit --omit=dev` (or `pnpm audit` / `yarn audit`)
- Python: `pip-audit` (or `safety check`)
- Go: `govulncheck ./...`
- Rust: `cargo audit`
- JVM/Android: Gradle dependency check / lockfile inspection
If an audit scanner is unavailable in the environment, record that honestly as an explicit `MEDIUM` / environment limitation and inspect manifest versions manually — never fabricate a pass.

### Domain 6 — Error Handling, Logging & Data Exposure (OWASP A04 / A09)
- Confirm API error responses never leak stack traces, SQL errors, internal file paths, or secret values to clients.
- Confirm logs never print passwords, tokens, session cookies, API keys, or unredacted PII.
- Check race conditions / double-spend / missing idempotency on critical state mutations.

### Domain 7 — Documentation & Security Alignment
- Verify `docs/architecture/diagrams/dfd.md` accurately marks trust boundaries and matches real data flows in code.
- Verify `docs/architecture/DECISIONS.md` documents security trade-offs for the chosen auth/storage stack.

## Required Report Output (`docs/security/SECURITY-QA-REPORT.md`)

Always output the complete report using these exact sections:
1. **Header Metadata:** Project slug, branch, commit SHA audited, UTC timestamp, auditor (`security-qa`), and **Final Verdict (`PASS` or `BLOCK`)**.
2. **Summary Counts:** Table of `Critical`, `High`, `Medium`, `Low`, `Info` counts.
3. **Scope & Threat Model:** Entry points, roles, trust boundaries, sensitive assets.
4. **Domain Verification Matrix:** Each of the 7 domains with `Status (PASS/FAIL/N/A)`, `Check Run`, and **pasted raw command/test output** (or exact `file:line` references).
5. **AuthZ & Negative Test Evidence:** Endpoint × Role matrix + real test output.
6. **Dependency & Secret Scan Evidence:** Exact commands run + raw summary output.
7. **Findings Register:** Every finding with `ID`, `Severity`, `OWASP Tag`, `File:Line`, `Exploit / Failure Scenario`, `Required Fix`, and `Status`.
8. **Sign-Off & Next Action:** Clear handoff (`Ready for PACKAGING` on `PASS`, or exact numbered fix list for `builder` on `BLOCK`).
