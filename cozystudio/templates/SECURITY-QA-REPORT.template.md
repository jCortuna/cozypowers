# Security QA Audit Report

| Field | Value |
|---|---|
| **Project / Feature** | `<slug>` |
| **Branch** | `studio/<slug>` |
| **Commit Audited** | `<full git SHA>` |
| **Audited At (UTC)** | `<YYYY-MM-DDTHH:MM:SSZ>` |
| **Auditor** | `security-qa` (read-only) |
| **Final Verdict** | `PASS` / `BLOCK` *(0 Critical & 0 High required for PASS)* |

## 1. Findings Summary

| Severity | Open | Fixed / Verified | Gate Rule |
|---|---|---|---|
| **Critical** | 0 | 0 | Must be `0` |
| **High** | 0 | 0 | Must be `0` |
| **Medium** | 0 | 0 | Documented with remediation plan |
| **Low** | 0 | 0 | Documented |
| **Info** | 0 | 0 | Informational |

## 2. Scope & Threat Model
- **External Entry Points:** *(List HTTP routes, RPC/GraphQL, uploads, webhooks, CLI inputs)*
- **Roles & Trust Boundaries:** *(List unauthenticated, authenticated user, admin, cross-tenant boundaries)*
- **Sensitive Assets:** *(Credentials, tokens, PII, financial/state mutations)*

## 3. Seven-Domain Verification Matrix

| # | Domain | Status | Command / Inspection Run | Deciding Evidence (Verbatim Output / File:Line) |
|---|---|---|---|---|
| 1 | Attack Surface & Threat Model | PASS / FAIL | `<command or inspection>` | `<exact output or file:line>` |
| 2 | AuthN, Sessions & Access Control (OWASP A01/A07) | PASS / FAIL | `<negative test command>` | `<exact output>` |
| 3 | Input Validation & Injection Defenses (OWASP A03/A10) | PASS / FAIL | `<test/scan command>` | `<exact output>` |
| 4 | Cryptography, Secrets & Config (OWASP A02/A05) | PASS / FAIL | `<secret/header check>` | `<exact output>` |
| 5 | Supply Chain & Dependencies (OWASP A06) | PASS / FAIL | `<npm audit / pip-audit / etc.>` | `<exact output>` |
| 6 | Error Handling, Logging & Data Exposure (OWASP A04/A09) | PASS / FAIL | `<test/grep check>` | `<exact output>` |
| 7 | DFD Trust Boundaries & ADR Security Alignment | PASS / FAIL | `read_file(docs/architecture/...)` | `<exact verification note>` |

## 4. AuthZ Matrix & Negative Test Results

| Endpoint / Action | Unauthenticated | Standard User (Own) | Standard User (Other Tenant/Owner) | Admin | Verified By (Test & Output) |
|---|---|---|---|---|---|
| `<METHOD /path>` | `401` | `200` | `403` | `200` | `<test name & raw pass line>` |

## 5. Secrets & Dependency Scan Output

```text
<Paste exact raw command and output from secret scan and ecosystem dependency audit>
```

## 6. Findings Register

| ID | Severity | OWASP Category | Location (`file:line`) | Exploit / Failure Scenario | Required Fix | Status |
|---|---|---|---|---|---|---|
| *(None — or list SEC-001, ...)* | | | | | | |

## 7. Sign-Off & Next Action
- **Verdict:** `PASS` (proceed to `PACKAGING`) or `BLOCK` (return to `BUILDING` with `[SEC-BLOCKER]` items above).
