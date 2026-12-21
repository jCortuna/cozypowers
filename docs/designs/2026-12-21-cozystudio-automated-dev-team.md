# Design Blueprint: `cozystudio` — Client-Driven Automated Development Team for Antigravity

**Date:** 2026-12-21
**Status:** Approved
**Target Repository:** `jCortuna/cozypowers` (companion plugin `./cozystudio`)
**Runtime Surfaces:** Portable across **Antigravity App** (local plugin + declarative `sidecar.json`) and **Antigravity Web** (24/7 cloud `/automation` on Remote Agents)
**Core Constraint:** **Zero executable code** (Markdown + inert JSON manifests only — no hooks, no scripts, no telemetry).

---

## 1. Executive Overview

`cozystudio` turns Google Antigravity into an autonomous, full-stack software studio backed by the `cozypowers`, `cozydesign`, and `cozyfounder` skill libraries.

You act solely as the **client**:
1. **Client Intake (Interactive):** You talk to `/client-partner` and describe what you want. It interviews you until requirements, UI direction, and acceptance criteria are unambiguous, writes a plain-English **Client Contract** (`studio/brief.md`), and waits for your single "go."
2. **Continuous Autonomous Execution (Unattended):** Once approved, the scheduled **`studio-conductor`** Automation takes over on a recurring cadence (every 30 minutes by default). Across fresh conversations — immune to context rot and resilient to 5-hour/weekly quota refreshes — it dispatches specialized subagents to plan, architect, document (ADRs, ERD, 3-level DFD/PFD), build via TDD + `ponytail`, review code/UI, run a strict **Security QA audit**, and package the deliverable.
3. **Client Approval:** Only when **every acceptance gate in `studio/GATES.md` passes with real command output**, **`reviewer` approves**, and **`security-qa` passes with 0 Critical / 0 High findings** does the studio pause at `AWAITING_CLIENT_APPROVAL` and present the finished deliverable (PR, walkthrough, visual diagrams, technical docs, and Security QA report). You either **Approve** (ship) or give **Revision Notes** (re-entering continuous mode automatically).

---

## 2. Architecture Decision Records (ADRs)

### ADR-001: Single Studio Conductor + Specialized Custom Subagents (vs. 5 Separate Automations or Single Monolithic Agent)
- **Chosen:** One recurring `studio-conductor` automation (`flash`) dispatching 5 specialized Markdown subagents (`agents/*.md`) with explicit `tools:` allowlists and `model:` tiers.
- **Alternatives Considered:**
  1. *5 Separate Scheduled Automations (one per role):* Stronger outer OS/process permission isolation, but forces 5 separate cron schedules, 5 permission-review dialogs, static priority (a P0 bug waits on the next role's schedule), and higher setup friction for every target repo.
  2. *Single Monolithic Agent:* Simplest prompt, but blurs builder and reviewer incentives (the author grades its own homework), wastes `pro` quota on idle checks, and gives a reviewer write access to production code.
- **Why Chosen:** One automation to enable per repo; dynamic prioritization; cheap idle ticks on `flash`; and per-role least privilege enforced via each subagent's YAML `tools:` allowlist (e.g., `reviewer` and `security-qa` physically omit `edit_file` and `write_file`).
- **Trade-offs & Mitigations:** The Conductor's outer `agent_permissions` must cover the union of commands specialists run. Mitigated by (a) scoping all commands strictly (never `main`, never force-push, never merge), (b) stripping write tools from audit subagents, and (c) hard stop-caps on retries/rounds.

### ADR-002: Git-Backed `studio/` State Files on Feature Branch (vs. External DB or GitHub-Only Labels)
- **Chosen:** Five plain-text/JSON files under `studio/` (`brief.md`, `plan.md`, `GATES.md`, `state.json`, `handoff.md`) committed directly to the feature branch `studio/<slug>`.
- **Alternatives Considered:**
  1. *External database / MCP state server:* Adds hosting, auth, and executable code — violates `cozypowers`'s zero-code, zero-dependency principle.
  2. *GitHub Issues & Labels only:* Great for multi-ticket kanban, but forces the client to manage ticket labels manually and scatters plans/gates/handoffs across comment threads that are harder to diff atomically with code.
- **Why Chosen:** 100% portable across Antigravity Web (stateless fresh VMs every tick) and Antigravity App; atomic versioned history alongside code; zero external infrastructure; instant crash recovery via `git status` + `state.json`.
- **Trade-offs:** Requires `git fetch` / `git push` on `studio/*` branches; single active build per branch (WIP=1) avoids merge conflicts.

### ADR-003: Crash-Safe Atomic Checkpointing + Proactive `agy usage --json` Guard (vs. Relying on Mid-Turn Token Warnings)
- **Chosen:** Two-layer token/quota resilience: (1) local proactive quota check via `agy usage --json` before dispatching `pro` subagents; (2) mandatory atomic commit + state checkpoint after every 2–15 min task slice; (3) recurring cron tick auto-resumes automatically once quota refreshes.
- **Alternatives Considered:**
  1. *Single long-running `/goal` or interactive session:* Vulnerable to session drops, context window saturation, and hard quota cutoffs that halt the session until a human types "continue."
  2. *Custom daemon polling usage API:* Violates zero-executable-code rule and won't run on Antigravity Web Remote Agents.
- **Why Chosen:** Hard quota cutoffs terminate a turn immediately without giving the model a cleanup turn. Atomic checkpointing guarantees at most one small slice is ever interrupted, and the recurring Automation cron guarantees zero-touch continuation on the first tick after refresh.

### ADR-004: Dedicated Read-Only `security-qa` Subagent (vs. Combined Code/UI/Security Review)
- **Chosen:** Separate `reviewer` (code quality + UI `interface-review` + docs accuracy) and `security-qa` (strict OWASP/ASVS, AuthZ matrix, secret/dependency audit, adversarial tests) into two distinct read-only subagents.
- **Alternatives Considered:**
  1. *Single combined reviewer:* Context fills quickly on full-stack diffs; security checks routinely degrade into generic surface comments when bundled with styling/refactoring feedback.
  2. *Automated linter/SAST script only:* Misses business-logic flaws (IDOR, privilege escalation, auth bypass) and adds executable code to the plugin.
- **Why Chosen:** Gives security an uncrowded context window, forces an explicit `docs/security/SECURITY-QA-REPORT.md` artifact with pasted raw evidence, and enforces a non-negotiable hard veto (0 Critical / 0 High findings).

### ADR-005: Declarative `sidecar.json` (`builtin: "schedule"`) + Native `/automation` (vs. Custom Shell/Python Cron Scripts)
- **Chosen:** Antigravity's built-in `"builtin": "schedule"` + `agentapi new-conversation` in `sidecar.json` for App, and identical prompt instructions for Web `/automation`.
- **Alternatives Considered:**
  1. *Custom Python/Node sidecar script:* Enables webhook listeners, but breaks `cozypowers`'s zero-executable-code guarantee and doesn't run on Antigravity Web.
- **Why Chosen:** Auditable in seconds, zero runnable code in the plugin repo, native Antigravity permission review dialog, and seamless App ↔ Web parity.

---

## 3. Team Roster & Permission Matrix

| Role | Format / Invocation | Model | Verified Antigravity Tools | Knowledge (`cozypowers` + companions) | Responsibility |
|---|---|---|---|---|---|
| **`client-partner`** | Interactive Skill (`/client-partner`) | `pro` | Main session tools | `brainstorming`, `shaping-specs`, `cozyfounder/*`, `designing-interfaces`, `tastemaker` | Interviews client, writes `studio/brief.md`, initializes `studio/state.json` on `studio/<slug>`, handles final client sign-off & revision intake. |
| **`studio-conductor`** | Scheduled Automation (`sidecar.json` / `/automation`) | `flash` | Scoped `git`, `gh`, `read_file`, `write_file`, `invoke_subagent`, `agy usage` (local) | Pure orchestrator + `cozystudio` rules | Wakes on cron, checks idle/quota/lease, dispatches 1 specialist per tick, persists audit reports & state, pushes `studio/<slug>`. |
| **`architect`** | Custom Subagent (`agents/architect.md`) | `pro` | `read_file`, `write_file`, `edit_file`, `run_command`, `send_message` | `writing-plans`, `designing-interfaces`, `tastemaker`, `unlazy` | Writes `studio/plan.md`, `studio/GATES.md`, `docs/architecture/OVERVIEW.md`, `DECISIONS.md` (ADRs), `diagrams/erd.md`, `dfd.md` (L0–L2), `pfd.md` (L0–L2). |
| **`builder`** | Custom Subagent (`agents/builder.md`) | `pro` | `read_file`, `write_file`, `edit_file`, `run_command`, `send_message` | `executing-plans`, `test-driven-development`, `ponytail`, `systematic-debugging`, `design-engineering`, `cozydesign/*` | Executes 1–2 atomic tasks per tick on `studio/<slug>` using TDD + `ponytail`, updates docs/diagrams on schema/flow changes, commits & pushes after each task. |
| **`reviewer`** | Custom Subagent (`agents/reviewer.md`) | `pro` | **Read-only:** `read_file`, `run_command`, `send_message` | `interface-review`, `better-interface`, `validating-claims`, `shipping` | Audits diff, UI/a11y, doc/diagram accuracy against code, and `GATES.md` evidence. Cannot edit files. Returns structured `APPROVE` or `BLOCK` report. |
| **`security-qa`** | Custom Subagent (`agents/security-qa.md`) | `pro` | **Read-only:** `read_file`, `run_command`, `send_message` | `unlazy`, `validating-claims`, `systematic-debugging` + bundled `security-qa-checklist` | Runs strict OWASP/ASVS, AuthZ matrix, secret/dependency scans, and negative tests. Cannot edit files. Returns full `SECURITY-QA-REPORT.md` + `PASS`/`BLOCK` verdict. |
| **`delivery-lead`** | Custom Subagent (`agents/delivery-lead.md`) | `flash` | **Read-only + PR:** `read_file`, `run_command`, `send_message` | `shipping`, `validating-claims` | Re-verifies all `GATES.md` boxes, docs, diagrams, and `SECURITY-QA-REPORT.md` (0 Crit/High), creates/updates Draft PR with Client Walkthrough, returns ready status. |

> **Critical Antigravity Note:** Custom subagent YAML frontmatter `tools:` lists ONLY verified Antigravity built-in tool names (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `send_message`) to avoid the known hang bug with unmapped tool names.

---

## 4. Visual Architecture Diagrams (ERD, 3-Level DFD, 3-Level PFD)

### 4.1 Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    CLIENT_CONTRACT ||--|{ PLAN_TASK : "decomposes into"
    CLIENT_CONTRACT ||--|{ ACCEPTANCE_GATE : "verified by"
    CLIENT_CONTRACT ||--|{ ARCH_ARTIFACT : "documented by"
    CLIENT_CONTRACT ||--|| STUDIO_STATE : "tracked by"
    STUDIO_STATE ||--o{ RUN_LEASE : "guarded by"
    STUDIO_STATE ||--o{ HANDOFF_ENTRY : "logs"
    PLAN_TASK ||--o{ REVIEW_FINDING : "audited by"
    PLAN_TASK ||--o{ SECURITY_FINDING : "tested by"
    CLIENT_CONTRACT ||--o{ SECURITY_QA_REPORT : "gated by"
    SECURITY_QA_REPORT ||--o{ SECURITY_FINDING : "contains"
    CLIENT_CONTRACT ||--o| DELIVERY_PR : "delivered via"

    CLIENT_CONTRACT {
        string slug PK
        string title
        string client_approved_at
        string branch_name
        string status
        int revision_number
    }
    STUDIO_STATE {
        string slug FK
        string phase
        string current_task_id
        int review_round
        int task_retries
        string paused_reason
        datetime resume_after
        string last_commit
        datetime updated_at
    }
    RUN_LEASE {
        string run_id PK
        string surface
        datetime locked_at
        int ttl_minutes
        string active_specialist
    }
    PLAN_TASK {
        string task_id PK
        string title
        string status
        string commit_sha
        string target_files
    }
    ACCEPTANCE_GATE {
        string gate_id PK
        string check_command
        string expected_output
        string raw_evidence
        boolean passed
    }
    ARCH_ARTIFACT {
        string path PK
        string artifact_type
        boolean synced_with_code
    }
    REVIEW_FINDING {
        string finding_id PK
        string category
        string severity
        string file_line
        string status
    }
    SECURITY_QA_REPORT {
        string report_id PK
        string commit_sha
        int critical_count
        int high_count
        int medium_count
        string verdict
        datetime executed_at
    }
    SECURITY_FINDING {
        string sec_id PK
        string owasp_category
        string severity
        string evidence_output
        string remediation
        string status
    }
    HANDOFF_ENTRY {
        datetime timestamp PK
        string role
        string summary
        string next_action
    }
    DELIVERY_PR {
        int pr_number PK
        string url
        string client_decision
        datetime delivered_at
    }
```

---

### 4.2 Data Flow Diagrams (DFD — Levels 0, 1, and 2)

#### DFD Level 0 — Context Diagram
```mermaid
flowchart LR
    Client(["Client (User)"])
    GH[("GitHub Repo & PRs")]
    Quota[("Antigravity Quota Service")]
    Studio(("0.0 cozystudio\nAutomated Dev Team"))

    Client -->|"Feature Goals, Answers, Approval / Revisions"| Studio
    Studio -->|"Clarifying Questions, Client Brief, Final Walkthrough & Reports"| Client
    Studio -->|"Branches, Commits, Docs, Diagrams, Security QA Report, Draft PR"| GH
    GH -->|"Repo Code, State Files, CI / PR Feedback"| Studio
    Quota -->|"Remaining Quota & Reset Timestamp"| Studio
```

#### DFD Level 1 — Major Subsystems & Data Stores
```mermaid
flowchart TD
    Client(["Client"])
    D1[("D1: studio/ State & Contract")]
    D2[("D2: Source Code & Tests")]
    D3[("D3: docs/architecture/ & Diagrams")]
    D4[("D4: docs/security/ QA Report")]
    D5[("D5: GitHub Remote & PRs")]

    P1(("1.0 Client Intake\n& Sign-Off"))
    P2(("2.0 Studio Conductor\nScheduler & Router"))
    P3(("3.0 Architecture &\nPlanning"))
    P4(("4.0 Atomic Build\n& TDD"))
    P5(("5.0 Independent\nReview & Security QA"))
    P6(("6.0 Delivery\nPackaging"))

    Client <-->|"Requirements / Approval"| P1
    P1 -->|"brief.md, initial state.json"| D1
    D1 <-->|"state.json, handoff.md, lease"| P2
    P2 -->|"Dispatch: PLANNING"| P3
    P3 -->|"plan.md, GATES.md"| D1
    P3 -->|"OVERVIEW, ADRs, ERD, DFD, PFD"| D3
    P2 -->|"Dispatch: BUILDING"| P4
    D1 -->|"plan.md, handoff.md"| P4
    D3 -->|"Architecture & Design Specs"| P4
    P4 <-->|"Code & Unit/Integration Tests"| D2
    P4 -->|"Updated plan/handoff/GATES"| D1
    P4 -->|"Synced Docs/Diagrams"| D3
    P2 -->|"Dispatch: REVIEWING / SECURITY_QA"| P5
    D2 -->|"Diff & Test Execution"| P5
    D3 -->|"Docs & Diagrams to Verify"| P5
    P5 -->|"SECURITY-QA-REPORT.md"| D4
    P5 -->|"Verdict & Blockers"| D1
    P2 -->|"Dispatch: PACKAGING"| P6
    D1 & D3 & D4 -->|"Verified Evidence Bundle"| P6
    P6 -->|"Draft PR + Walkthrough"| D5
    D5 -->|"Delivery Notice"| Client
```

#### DFD Level 2 — Detailed Tick & Security/QA Data Flows (Decomposition of 2.0, 4.0, and 5.0)
```mermaid
flowchart TD
    Cron(["Cron Trigger\n(30m)"])
    QuotaAPI[("agy usage --json\n(Local App/CLI)")]
    D1[("D1: studio/state.json\n& handoff.md")]
    D2[("D2: Git Branch\nstudio/<slug>")]
    D4[("D4: docs/security/\nSECURITY-QA-REPORT.md")]

    P21(("2.1 Sync & Idle\nFilter"))
    P22(("2.2 Quota &\nLease Guard"))
    P23(("2.3 Dirty-Tree\nCrash Recovery"))
    P24(("2.4 Specialist\nDispatcher"))
    P41(("4.1 TDD Red-Green-\nRefactor Slice"))
    P42(("4.2 Atomic Commit\n& Checkpoint"))
    P51(("5.1 Code & UI\nReviewer"))
    P52(("5.2 Strict Security\nQA Auditor"))
    P53(("5.3 Verdict &\nEscalation Router"))

    Cron --> P21
    D2 -->|"git fetch"| P21
    D1 -->|"phase, resume_after"| P21
    P21 -->|"Active phase"| P22
    QuotaAPI -->|"pct_remaining, reset_at"| P22
    P22 -->|"Quota < 15% -> paused_reason"| D1
    P22 -->|"Lease acquired"| P23
    D2 -->|"git status"| P23
    P23 -->|"Clean tree"| P24
    P24 -->|"1-2 tasks"| P41
    P41 -->|"Passing tests + minimal diff"| P42
    P42 -->|"git commit + push + handoff"| D1
    P42 -->|"Pushed commits"| D2
    P24 -->|"Code/UI audit"| P51
    P24 -->|"OWASP/AuthZ/Secrets/Deps"| P52
    P51 -->|"Approve/Block + findings"| P53
    P52 -->|"Raw outputs + severity table"| D4
    P52 -->|"PASS/BLOCK + Crit/High count"| P53
    P53 -->|"Next phase or NEEDS_HUMAN_DECISION"| D1
```

---

### 4.3 Process Flow Diagrams (PFD — Levels 0, 1, and 2)

#### PFD Level 0 — End-to-End Client-to-Delivery Process
```mermaid
flowchart LR
    Start([Client Request]) --> Intake[Client Intake Interview]
    Intake --> SignOff{Client Approves\nBrief?}
    SignOff -->|No: Refine| Intake
    SignOff -->|Yes: Go| AutoLoop[Continuous Autonomous\nStudio Execution]
    AutoLoop --> Blocked{Hit Retry Cap or\nPermission Block?}
    Blocked -->|Yes| Escalate[Notify Client with\nOptions & Pause]
    Escalate -->|Client Decision| AutoLoop
    Blocked -->|No: All Gates Green| Present[Present Deliverable PR,\nDocs & Security Report]
    Present --> ClientRev{Client Approves\nOutput?}
    ClientRev -->|Request Revisions| LogRev[Log Revision Notes\ninto brief/plan]
    LogRev --> AutoLoop
    ClientRev -->|Approved| Ship([Client Merges / Ships])
```

#### PFD Level 1 — Continuous Autonomous Execution Pipeline
```mermaid
flowchart TD
    Active([phase = PLANNING]) --> Arch[architect: Write Plan, GATES.md,\nADRs, ERD, 3-Level DFD & PFD]
    Arch --> Build[builder: Execute 1-2 Atomic Tasks\nvia TDD + ponytail + Checkpoint]
    Build --> MoreTasks{Unchecked Tasks\nin plan.md?}
    MoreTasks -->|Yes| NextTick1([Wait for Next Cron Tick]) --> Build
    MoreTasks -->|No| Review[reviewer: Read-Only Code, UI\ninterface-review & Docs Audit]
    Review --> RevPass{Reviewer\nApproved?}
    RevPass -->|Blocked| CheckCap1{review_round\n<= 3?}
    CheckCap1 -->|Yes| Build
    CheckCap1 -->|No| Escalate([NEEDS_HUMAN_DECISION])
    RevPass -->|Approved| SecQA[security-qa: OWASP, AuthZ,\nSecrets, Deps & Negative Tests]
    SecQA --> SecPass{0 Critical &\n0 High?}
    SecPass -->|No: Veto| CheckCap2{review_round\n<= 3?}
    CheckCap2 -->|Yes| Build
    CheckCap2 -->|No| Escalate
    SecPass -->|Yes: PASS| Pack[delivery-lead: Verify All Gates,\nBuild Walkthrough & Draft PR]
    Pack --> WaitClient([AWAITING_CLIENT_APPROVAL])
```

#### PFD Level 2 — Single Conductor Tick, Quota Guard & Crash Recovery Flow
```mermaid
flowchart TD
    Wake([Cron Fires: Fresh Context]) --> Fetch[git fetch origin & read studio/state.json]
    Fetch --> IsActive{phase in ACTIVE\nstates?}
    IsActive -->|No| FastExit([Exit Immediately - Near 0 Quota])
    IsActive -->|Yes| CheckResume{now < resume_after?}
    CheckResume -->|Yes| FastExit
    CheckResume -->|No| HasAgy{Local agy CLI\navailable?}
    HasAgy -->|Yes| RunUsage[Run agy usage --json]
    RunUsage --> LowQuota{remaining < 15%?}
    LowQuota -->|Yes| SavePause[Write paused_reason=quota_low\n& resume_after; push state] --> FastExit
    LowQuota -->|No| LeaseCheck
    HasAgy -->|No: Cloud Web| LeaseCheck{Active lease\n< 25 min old?}
    LeaseCheck -->|Yes| FastExit
    LeaseCheck -->|No| Acquire[Write run_id & locked_at; push]
    Acquire --> DirtyCheck{Uncommitted files\nfrom prior crash?}
    DirtyCheck -->|Yes| Recover[Log partial work in handoff.md\n& git reset --hard last_commit] --> Dispatch
    DirtyCheck -->|No| Dispatch[Dispatch 1 Specialist Subagent]
    Dispatch --> ToolDenied{Unattended\nPermission Denied?}
    ToolDenied -->|Yes| PausePerm[Record missing grant;\nphase=NEEDS_HUMAN_DECISION] --> PushExit
    ToolDenied -->|No| HardQuota{Hit Hard Quota\nMid-Turn?}
    HardQuota -->|Yes| CutOff([Turn Terminates;\nPrior Tasks Already Committed;\nFirst Post-Refresh Tick Resumes])
    HardQuota -->|No| VerifyCP[Update state.json & handoff.md;\nclear lease; push studio/<slug>]
    VerifyCP --> PushExit([Exit Cleanly Until Next Tick])
```

---

## 5. `studio/` State & Checkpoint Contracts

### 5.1 `studio/state.json` Schema
```json
{
  "slug": "example-feature",
  "title": "Human-readable feature or project title",
  "branch": "studio/example-feature",
  "phase": "PLANNING",
  "current_task_id": null,
  "review_round": 0,
  "max_review_rounds": 3,
  "task_retries": 0,
  "max_task_retries": 3,
  "revision_number": 0,
  "paused_reason": null,
  "resume_after": null,
  "run_lease": {
    "run_id": null,
    "locked_at": null,
    "ttl_minutes": 25
  },
  "last_commit": "",
  "pr_number": null,
  "updated_at": "2026-12-21T00:00:00Z"
}
```

Valid `phase` values:
- Inactive (fast-exit): `INTAKE`, `AWAITING_CLIENT_APPROVAL`, `NEEDS_HUMAN_DECISION`, `SHIPPED`
- Active (Conductor acts): `PLANNING`, `BUILDING`, `REVIEWING`, `SECURITY_QA`, `PACKAGING`

---

## 6. Mandatory Deliverables & Strict Security QA Standard

Every project completed by `cozystudio` must ship with these verified files before `AWAITING_CLIENT_APPROVAL`:

1. **Technical Documentation (`docs/architecture/`):**
   - `OVERVIEW.md` — architecture overview, component map, local setup, env vars, runbook.
   - `DECISIONS.md` — Architecture Decision Records (ADRs) explaining **why every chosen stack, framework, DB, and major dependency beat at least 2 concrete alternatives**.
   - `diagrams/erd.md` — Mermaid `erDiagram` with entities, keys, relationships, and constraints.
   - `diagrams/dfd.md` — Mermaid Data Flow Diagrams for **Level 0 (Context)**, **Level 1 (Subsystems)**, and **Level 2 (Detailed Flows)**.
   - `diagrams/pfd.md` — Mermaid Process Flow Diagrams for **Level 0 (End-to-End)**, **Level 1 (Workflow)**, and **Level 2 (Operational / Error & Retry Logic)**.
2. **Strict Security QA Report (`docs/security/SECURITY-QA-REPORT.md`):**
   - Generated by read-only `security-qa` subagent and persisted by `studio-conductor`.
   - Mandatory sections:
     - **Target Scope & Threat Model** (attack surface, trust boundaries, roles, sensitive assets)
     - **OWASP Top 10 / ASVS Verification Matrix** (Injection, Broken Access Control/IDOR, AuthN/Session, Cryptographic Failures, SSRF, CSRF, Security Misconfiguration, Mass Assignment, Unsafe Deserialization, Logging/Error Leakage)
     - **AuthZ & Negative Test Results** (real executed test outputs proving unauthorized/cross-tenant/malformed requests fail closed)
     - **Secrets & Dependency Supply-Chain Audit** (real outputs from secret pattern scan + ecosystem audit e.g. `npm audit` / `pip-audit` / `govulncheck`)
     - **Findings Register** (ID, Severity, OWASP tag, File:Line, Repro, Status)
     - **Final Gate Verdict:** `PASS` (requires **0 Critical and 0 High** findings + real command output for every check) or `BLOCK` (automatically routes back to `builder`).

---

## 7. Portable Deployment (App & Web)

### Option A: Antigravity App (Global Plugin with Declarative Sidecar)
1. Install `cozypowers`, `cozydesign`, `cozyfounder`, and `cozystudio` into `~/.gemini/config/plugins/`.
2. Enable `cozystudio` in **Plugins > Installed** — Antigravity walks you through picking your target workspace (`repo_dir`) and reviewing the exact scoped `agent_permissions` declared in `cozystudio/sidecars/studio-conductor/sidecar.json`.
3. Open a chat in your target repo and run `/client-partner` to kick off a project as the client.

### Option B: Antigravity Web (24/7 Cloud Remote Agents)
1. Copy or enable `.agents/agents/` and `.agents/skills/client-partner/` (or install the `cozystudio` plugin) in your target repository alongside `cozypowers` + `cozydesign` + `cozyfounder`.
2. Run `/automation` once in your Antigravity Web project using the Conductor prompt in `cozystudio/templates/web-automation-prompt.md`, set cadence `CRON_TZ=Asia/Manila */30 * * * *`, model `Flash`, and run the one-time permission test pass.
3. Keep the local App sidecar paused while the Web cloud automation is active so two Conductors never race.
