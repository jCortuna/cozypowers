# CozyStudio — Always-On Studio Guardrails

This workspace uses **CozyStudio**, a client-driven automated development team powered by `cozypowers`, `cozydesign`, and `cozyfounder`. Every agent — Conductor and specialist subagents alike — must obey these rules without exception.

## 1. Two Human Touchpoints Only
- **Touchpoint 1 (Intake):** Only `/client-partner` interviews the client and writes `studio/brief.md`.
- **Touchpoint 2 (Approval):** Only after every gate in `studio/GATES.md` passes with real command output, `reviewer` approves, and `security-qa` passes with **0 Critical and 0 High** findings may `studio/state.json` transition to `AWAITING_CLIENT_APPROVAL`.
- Never interrupt the client for intermediate planning, coding, or review handoffs unless `review_round > max_review_rounds`, `task_retries > max_task_retries`, or an unattended permission denial blocks progress (`NEEDS_HUMAN_DECISION`).

## 2. Branch & Production Safety
- All autonomous work happens exclusively on the feature branch recorded in `studio/state.json` (`studio/<slug>`).
- **Never** commit to, push to, or force-push `main` / `master`.
- **Never** merge pull requests, deploy to production, or print/commit secrets, tokens, or `.env` files.

## 3. Crash-Safe Checkpointing & Quota Auto-Resume
- Treat every turn as potentially cut off by a 5-hour or weekly quota wall without warning.
- Work in **atomic 2–15 minute slices**. After **every** passing slice:
  1. Run the slice's tests and confirm green output.
  2. Update `studio/plan.md`, `studio/handoff.md`, and `studio/state.json` (`last_commit`, `current_task_id`, `updated_at`).
  3. Commit and push to `origin studio/<slug>`.
- Never hold large uncommitted diffs across multiple tasks.
- If a scheduled tick detects dirty uncommitted files from an interrupted prior run, log the partial state in `studio/handoff.md`, reset cleanly to `last_commit`, and resume from the exact unchecked task.
- If a tool call is denied by unattended automation permissions, **do not retry in a loop**: record the exact denied command/path in `studio/handoff.md`, set `phase: "NEEDS_HUMAN_DECISION"` and `paused_reason: "permission_denied"`, commit/push if allowed, and stop.

## 4. Mandatory Knowledge Routing (`cozypowers` + Companions)
- **Intake & Product:** `brainstorming`, `shaping-specs`, `cozyfounder` (`cozy-founder-board`, `cozy-founder-competitors`, `cozy-founder-consumer`, `cozy-founder-plan`), `designing-interfaces`, `tastemaker`.
- **Architecture & Planning:** `writing-plans`, `designing-interfaces`, `tastemaker`, `unlazy`.
- **Implementation:** `executing-plans`, `test-driven-development`, `ponytail`, `systematic-debugging`, `design-engineering`, `cozydesign` (`better-*`, `micro-interactions`, `animate`).
- **Verification & Delivery:** `interface-review`, `better-interface`, `validating-claims`, `unlazy`, `shipping`, `security-qa-checklist`.

## 5. Mandatory Project Deliverables (Hard Gate)
No deliverable may reach `AWAITING_CLIENT_APPROVAL` without all of these committed and verified against real code:
1. `docs/architecture/OVERVIEW.md` — architecture overview, module breakdown, setup/runbook.
2. `docs/architecture/DECISIONS.md` — ADRs explaining why every chosen stack, framework, DB, and major library beat at least 2 concrete alternatives.
3. `docs/architecture/diagrams/erd.md` — Mermaid `erDiagram` with keys, cardinality, and constraints.
4. `docs/architecture/diagrams/dfd.md` — Mermaid Data Flow Diagrams for **Level 0**, **Level 1**, and **Level 2**.
5. `docs/architecture/diagrams/pfd.md` — Mermaid Process Flow Diagrams for **Level 0**, **Level 1**, and **Level 2**.
6. `docs/security/SECURITY-QA-REPORT.md` — complete Security QA report with raw executed outputs and **0 Critical / 0 High** findings.
7. `studio/GATES.md` — every box checked `[x]` with pasted raw command output (never "passed" without evidence).
