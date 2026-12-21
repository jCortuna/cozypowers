# Plan: `cozystudio` Companion Plugin

**Design:** [`docs/designs/2026-12-21-cozystudio-automated-dev-team.md`](../designs/2026-12-21-cozystudio-automated-dev-team.md)
**Gates:** [`docs/plans/2026-12-21-cozystudio-GATES.md`](./2026-12-21-cozystudio-GATES.md)
**Branch:** `feat/cozystudio`

## Task 1: Plugin manifests and shared studio rules
- **Files:**
  - `cozystudio/plugin.json`
  - `cozystudio/.claude-plugin/plugin.json`
  - `cozystudio/rules/AGENTS.md`
- **No unit test:** Declarative JSON manifests and Markdown rules; verified via JSON schema validation (`jq`/python) and zero-code audit.
- **Change:** Create Antigravity and Claude Code plugin manifests matching `cozydesign`/`cozyfounder`, plus always-on studio guardrails (branch isolation, atomic checkpointing, quota-aware pause/resume, permission-denial stop rule, mandatory visual docs & Security QA gate).
- **Verify:** `python3 -m json.tool cozystudio/plugin.json >/dev/null && python3 -m json.tool cozystudio/.claude-plugin/plugin.json >/dev/null`
- **Commit:** `feat(cozystudio): add plugin manifests and studio rules`

## Task 2: Interactive `/client-partner` and `/security-qa-checklist` skills
- **Files:**
  - `cozystudio/skills/client-partner/SKILL.md`
  - `cozystudio/skills/security-qa-checklist/SKILL.md`
- **No unit test:** Markdown skill procedures; verified via YAML frontmatter checks and skill-name/folder-name parity.
- **Change:** Write `/client-partner` (client intake interview, brief + initial `state.json`/`handoff.md` creation, final approval & revision routing) and `/security-qa-checklist` (OWASP Top 10 / ASVS matrix, AuthZ negative tests, secrets/dependency scans, 0-Critical/0-High veto report template).
- **Verify:** Frontmatter `name:` matches folder name (`client-partner`, `security-qa-checklist`) and `description:` is 1–1024 chars.
- **Commit:** `feat(cozystudio): add client-partner and security-qa-checklist skills`

## Task 3: Five specialized custom subagents (`cozystudio/agents/*.md`)
- **Files:**
  - `cozystudio/agents/architect.md`
  - `cozystudio/agents/builder.md`
  - `cozystudio/agents/reviewer.md`
  - `cozystudio/agents/security-qa.md`
  - `cozystudio/agents/delivery-lead.md`
- **No unit test:** Declarative Markdown subagents; verified via YAML frontmatter parsing + strict allowlist check against verified Antigravity built-in tool names (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `send_message`) and confirming `reviewer`, `security-qa`, and `delivery-lead` have NO write/edit tools.
- **Change:** Author each specialist with exact `cozypowers`/`cozydesign`/`cozyfounder` skill routing, atomic checkpoint rules, ADR + ERD + 3-level DFD/PFD duties, and read-only enforcement for audit roles.
- **Verify:** Python YAML validator checks all 5 agents for required fields (`name`, `description`, `model`, `subagent`, `tools`) and tool-name allowlist compliance.
- **Commit:** `feat(cozystudio): add architect, builder, reviewer, security-qa, and delivery-lead subagents`

---
**CHECKPOINT 1:** Confirm all skills and subagents validate cleanly before wiring the Automation sidecar and templates.

## Task 4: Declarative Conductor sidecar (`sidecar.json`) & Web automation prompt/templates
- **Files:**
  - `cozystudio/sidecars/studio-conductor/sidecar.json`
  - `cozystudio/templates/web-automation-prompt.md`
  - `cozystudio/templates/state.example.json`
  - `cozystudio/templates/SECURITY-QA-REPORT.template.md`
- **No unit test:** Declarative sidecar JSON and Markdown templates; verified via JSON validation, scoped-permission audit (no wildcards, no push to `main`, no merge), and cron/timezone validation (`CRON_TZ=`).
- **Change:** Create Antigravity App declarative scheduled sidecar (`builtin: "schedule"` + `agentapi new-conversation` + `workspace_arg` + scoped `agent_permissions`) and matching Antigravity Web `/automation` prompt + starter state and Security QA report templates.
- **Verify:** `python3 -m json.tool` passes on all JSON files; zero wildcard grants (`*`) in `access_grants`; zero `git push origin main` or `gh pr merge` grants.
- **Commit:** `feat(cozystudio): add studio-conductor automation sidecar and portable templates`

## Task 5: Documentation, marketplace registration, and full verification audit
- **Files:**
  - `cozystudio/README.md`
  - `.claude-plugin/marketplace.json`
  - `README.md`
- **Change:** Write `cozystudio/README.md` (install for App/Web/Claude Code, smoke-test checklist, honest limits, file map), register `cozystudio` in `.claude-plugin/marketplace.json`, and mention it alongside `cozydesign` and `cozyfounder` in root `README.md`.
- **Verify:** Execute every gate in `docs/plans/2026-12-21-cozystudio-GATES.md` (zero-executable-code audit, JSON validity, frontmatter & tool allowlist audit, read-only auditor check, permission-scope security audit, placeholder sweep, and Mermaid diagram syntax check).
- **Commit:** `docs(cozystudio): add README and register cozystudio in cozypowers marketplace`
