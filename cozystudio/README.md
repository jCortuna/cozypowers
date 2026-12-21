# cozystudio

*A development team, but cozy.* A client-driven automated development studio for Google Antigravity powered by [`cozypowers`](../README.md), [`cozydesign`](../cozydesign/README.md), and [`cozyfounder`](../cozyfounder/README.md).

You act as the **client**:
1. Run `/client-partner` and explain what you want built. It interviews you until requirements, UI direction, and acceptance criteria are clear, then asks for a single **"go."**
2. Once approved, the scheduled **`studio-conductor`** Automation takes over continuously — planning, writing architecture docs & visual diagrams, building via TDD + `ponytail`, reviewing code & UI, running strict **Security QA**, and iterating across ticks (and automatically resuming after 5-hour or weekly quota refreshes without needing a nudge).
3. It only comes back to you when every gate passes and a demo-ready Draft PR, visual documentation suite, and Security QA report are waiting for your **Approve** or **Request Revisions** decision.

Built to the exact same principles as `cozypowers`:
- **Zero executable code.** No hooks, no scripts, no binaries — only Markdown files and small declarative JSON manifests.
- **Least-privilege separation.** `reviewer`, `security-qa`, and `delivery-lead` omit `edit_file` and `write_file`; `studio-conductor`'s `sidecar.json` restricts `git push` via regex exclusively to `origin studio/*` (never `main`, never force-push, never merge).
- **Portable across Antigravity App and Antigravity Web.** All durable state lives in `studio/` on the `studio/<slug>` feature branch.

See the full design blueprint — including ADRs, ERD, 3-level DFD, and 3-level PFD — in [`docs/designs/2026-12-21-cozystudio-automated-dev-team.md`](../docs/designs/2026-12-21-cozystudio-automated-dev-team.md).

## What's inside

| Component | Path | Model | Role |
|---|---|---|---|
| `/client-partner` | `skills/client-partner/SKILL.md` | `pro` | Interactive client intake, acceptance review, revision intake, and escalation unblocking |
| `/security-qa-checklist` | `skills/security-qa-checklist/SKILL.md` | `pro` | 7-domain OWASP/ASVS, AuthZ matrix, secret/dependency scan procedure and report format |
| `studio-conductor` | `sidecars/studio-conductor/sidecar.json` | `flash` | Scheduled 30-min automation: fast-exits when idle, guards quota & leases, dispatches 1 specialist per tick |
| `architect` | `agents/architect.md` | `pro` | Produces `studio/plan.md`, `studio/GATES.md`, stack ADRs, ERD, and 3-level DFD & PFD diagrams |
| `builder` | `agents/builder.md` | `pro` | Executes 1–2 atomic tasks per tick via TDD + `ponytail`, keeps diagrams in sync, commits & pushes each task |
| `reviewer` *(read-only)* | `agents/reviewer.md` | `pro` | Audits diff, tests, UI (`interface-review`), and doc/diagram accuracy; returns `APPROVE` or `BLOCK` |
| `security-qa` *(read-only)* | `agents/security-qa.md` | `pro` | Hard-veto security auditor producing `docs/security/SECURITY-QA-REPORT.md` (requires 0 Critical & 0 High) |
| `delivery-lead` *(read-only + PR)* | `agents/delivery-lead.md` | `flash` | Verifies every gate & doc is closed with evidence, opens/updates client-ready Draft PR |
| Studio Rules | `rules/AGENTS.md` | Always-on | Enforces branch safety, atomic checkpointing, quota recovery, and mandatory deliverables |

## Mandatory Deliverables Per Client Project

No build reaches `AWAITING_CLIENT_APPROVAL` until all of the following exist and pass verification:
- `docs/architecture/OVERVIEW.md` — architecture overview, module map, setup & runbook
- `docs/architecture/DECISIONS.md` — ADRs justifying every major stack/framework/DB choice against >= 2 concrete alternatives
- `docs/architecture/diagrams/erd.md` — Mermaid Entity-Relationship Diagram
- `docs/architecture/diagrams/dfd.md` — Mermaid Data Flow Diagrams (**Levels 0, 1, and 2**)
- `docs/architecture/diagrams/pfd.md` — Mermaid Process Flow Diagrams (**Levels 0, 1, and 2**)
- `docs/security/SECURITY-QA-REPORT.md` — strict Security QA report with pasted raw outputs and **0 Critical / 0 High** findings
- `studio/GATES.md` — every acceptance box checked `[x]` with real command output

## Install & Setup

Install `cozypowers`, `cozydesign`, and `cozyfounder` alongside `cozystudio` so the specialists inherit their full methodology libraries.

### Option A — Antigravity App (Local Plugin + Bundled Scheduled Sidecar)

1. Copy `cozystudio/` into your global plugins folder (sidecars only run from global plugins, not `.agents/plugins/`):
   ```bash
   cp -r cozystudio ~/.gemini/config/plugins/cozystudio
   ```
2. Open **Antigravity App → Plugins → Installed**, find **CozyStudio** (it starts Disabled because `sidecar.json` declares `arguments` and `agent_permissions`), click **⋮ → Enable**.
3. Pick your target repository for `repo_dir`, review the scoped permissions, and enable.
4. Add your target repo's test/lint/audit commands (e.g., `command(npm test)`, `command(npm audit)`, `command(pytest)`) to the CozyStudio Conductor project's permissions so unattended runs can execute them.
5. Open a chat in your target repo and run `/client-partner`.

### Option B — Antigravity Web (24/7 Cloud Remote Agents)

1. Copy `cozystudio/agents/*.md` into your target repo's `.agents/agents/`, `cozystudio/skills/*` into `.agents/skills/`, and `cozystudio/rules/AGENTS.md` into `.agents/rules/cozystudio.md` (or enable the plugin).
2. Follow [`templates/web-automation-prompt.md`](templates/web-automation-prompt.md) to register the 30-minute cloud `/automation` on `Flash` and run its one-time permission test pass.
3. Keep the local App sidecar **paused** whenever the Web cloud automation is active so two Conductors never race on the same branch.

### Smoke Test Before Leaving Unattended

1. Validate the plugin manifest locally if `agy` CLI is installed: `agy plugin validate ./cozystudio`.
2. In an interactive chat, test invoking one read-only subagent (`reviewer` or `security-qa`) to confirm YAML frontmatter tools load cleanly.
3. Run a small pilot feature through `/client-partner` and click **Run Now** on the Conductor once to verify scoped permissions before letting it run unattended overnight.

## Honest Limits

- **Hard quota walls stop mid-turn.** No agent gets a cleanup turn after a sudden rate-limit error. `cozystudio` mitigates this via `agy usage --json` pre-checks (local App/CLI), 2–15 min atomic commits, and recurring cron ticks that auto-resume cleanly as soon as quota refreshes.
- **Unattended permission denials fail closed.** If your repo uses a new build or test command not yet pre-approved, the Conductor pauses at `NEEDS_HUMAN_DECISION` and lists the exact command to grant instead of looping.
- **Automated Security QA is strict, not a substitute for an external pentest** on high-compliance production systems (e.g., PCI-DSS / HIPAA).

## Files

```text
cozystudio/
├── .claude-plugin/plugin.json
├── plugin.json
├── README.md
├── rules/
│   └── AGENTS.md
├── skills/
│   ├── client-partner/SKILL.md
│   └── security-qa-checklist/SKILL.md
├── agents/
│   ├── architect.md
│   ├── builder.md
│   ├── reviewer.md
│   ├── security-qa.md
│   └── delivery-lead.md
├── sidecars/
│   └── studio-conductor/sidecar.json
└── templates/
    ├── web-automation-prompt.md
    ├── state.example.json
    └── SECURITY-QA-REPORT.template.md
```
