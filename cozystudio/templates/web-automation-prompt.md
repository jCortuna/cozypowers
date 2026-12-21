# Antigravity Web Cloud Automation Setup (`/automation`)

Use this prompt to run **CozyStudio Conductor** 24/7 on **Antigravity Web (Remote Agents)** even when your laptop is closed.

> **Important:** Enable **either** this Web cloud automation **or** the local Antigravity App `sidecar.json` for a given repository — never both at the same time — so two Conductors do not race on the same branch.

## Step 1 — Run `/automation` in Your Antigravity Web Project

Paste this into the composer in your target project on Antigravity Web:

```text
/automation every 30 minutes in Asia/Manila (CRON_TZ=Asia/Manila */30 * * * *), run the CozyStudio Conductor tick:

1. Run `git fetch origin` and check for an active `studio/*` branch containing `studio/state.json`. If none exists, exit immediately.
2. Check out that branch (`git checkout studio/<slug>`) and read `studio/state.json`.
3. Fast-exit if `phase` is `INTAKE`, `AWAITING_CLIENT_APPROVAL`, `NEEDS_HUMAN_DECISION`, or `SHIPPED` — spawn zero subagents.
4. If `resume_after` is in the future, exit immediately. If `agy` CLI is available, run `agy usage --json`; if remaining quota is below 15%, write `paused_reason: "quota_low"` and `resume_after`, commit & push `studio/<slug>`, and exit.
5. Check `run_lease.locked_at`: if a lease is less than `ttl_minutes` (25) old, exit immediately. Otherwise acquire a fresh lease (`run_id`, `locked_at`, clear `paused_reason`/`resume_after`), commit & push `studio/<slug>`.
6. Check `git status`: if dirty uncommitted files remain from an interrupted prior run, note them in `studio/handoff.md` and run `git reset --hard <last_commit>`.
7. Dispatch exactly ONE specialist subagent matching `phase`:
   - `PLANNING` -> `architect`
   - `BUILDING` -> `builder` (max 1-2 atomic tasks, TDD + ponytail, commit & push after every task)
   - `REVIEWING` -> `reviewer` (read-only code, UI interface-review, and docs/diagram accuracy audit)
   - `SECURITY_QA` -> `security-qa` (read-only strict OWASP/AuthZ/secrets/deps audit with hard veto)
   - `PACKAGING` -> `delivery-lead` (verifies all GATES.md, ADRs, ERD, 3-level DFD/PFD, and Security QA report, then creates/updates Draft PR)
8. Route the result:
   - Any `PERMISSION_DENIED` -> record exact denied tool in `studio/handoff.md`, set `phase: "NEEDS_HUMAN_DECISION"`, `paused_reason: "permission_denied"`, stop immediately.
   - `architect` done -> set `phase: "BUILDING"`.
   - `builder` returns `READY_FOR_REVIEW` -> set `phase: "REVIEWING"`, `task_retries: 0`. If `TASK_FAILED`, increment `task_retries` (if `> max_task_retries`, set `NEEDS_HUMAN_DECISION`).
   - `reviewer` returns `APPROVE` -> set `phase: "SECURITY_QA"`. If `BLOCK`, write blockers to `studio/handoff.md`, increment `review_round`, route to `BUILDING` (or `NEEDS_HUMAN_DECISION` if `review_round > max_review_rounds`).
   - `security-qa` returns -> ALWAYS write its complete report to `docs/security/SECURITY-QA-REPORT.md`. If `VERDICT: PASS` (0 Critical, 0 High), set `phase: "PACKAGING"`. If `VERDICT: BLOCK`, write `[SEC-BLOCKER]` items to `studio/handoff.md`, increment `review_round`, route to `BUILDING` (or `NEEDS_HUMAN_DECISION` if over cap).
   - `delivery-lead` returns `DELIVERY_READY` -> record `pr_number`, set `phase: "AWAITING_CLIENT_APPROVAL"`.
9. Clear `run_lease` (`run_id: null`, `locked_at: null`), update `last_commit` and `updated_at`, commit and push `origin studio/<slug>`, and exit. Never push to `main`, never force-push, and never merge PRs.
```

## Step 2 — Configure Model & Scoped Permissions

1. In the Automations tab, keep the Conductor model set to **Flash** (specialists automatically use `pro` via their `agents/*.md` frontmatter only when real work exists).
2. Accept `/automation`'s **test run** option so Antigravity records the exact scoped permissions for your repository's test, lint, build, and security audit commands (e.g., `npm test`, `npm audit`, `pytest`, `pip-audit`).
3. Turn the automation **On** in the Automations tab.
4. Whenever you have a feature or project to commission, open a chat and run `/client-partner`.
