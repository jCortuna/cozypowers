# Gates: `cozystudio` Companion Plugin & Blueprint

- [ ] G1: Zero executable code anywhere in `cozypowers` (preserves repo core principle)
  CHECK: `find . -type d \( -name hooks -o -name scripts \) -not -path "./.git/*" && find . -type f ! -name '*.md' ! -name '*.csv' ! -name '*.json' -not -path "./.git/*" | sort`
  EXPECT: Only `./.gitignore` and `./LICENSE` (no `hooks/`, no `scripts/`, no runnable code files)
  EVIDENCE: pending

- [ ] G2: Every JSON manifest, sidecar, and template is valid JSON
  CHECK: `python3 -c 'import glob, json; files=sorted(glob.glob("**/*.json", recursive=True)); [json.load(open(f)) for f in files]; print(f"OK: {len(files)} JSON files valid")'`
  EXPECT: `OK: <N> JSON files valid` with exit code 0
  EVIDENCE: pending

- [ ] G3: Antigravity `cozystudio/plugin.json` matches official schema constraints (required `name` kebab-case, `additionalProperties: false` fields only, `suggestedPrompts` <= 3)
  CHECK: Python validation script checking exact allowed top-level keys of `cozystudio/plugin.json` against `https://antigravity.google/schemas/v1/plugin.json`
  EXPECT: `OK: plugin.json schema valid` with exit code 0
  EVIDENCE: pending

- [ ] G4: All 5 custom subagents have valid YAML frontmatter, verified Antigravity tool names only, and read-only enforcement for `reviewer`, `security-qa`, and `delivery-lead`
  CHECK: Python YAML audit script inspecting `cozystudio/agents/*.md`
  EXPECT: `OK: 5 agents valid; read-only roles verified` with exit code 0
  EVIDENCE: pending

- [ ] G5: All bundled skills have valid YAML frontmatter (`name` matches directory name, `description` present and <= 1024 chars)
  CHECK: Python YAML audit script inspecting `cozystudio/skills/*/SKILL.md`
  EXPECT: `OK: 2 skills valid` with exit code 0
  EVIDENCE: pending

- [ ] G6: `studio-conductor/sidecar.json` enforces least privilege (uses `builtin: "schedule"`, `CRON_TZ=`, `agentapi new-conversation`, no wildcard grants `*`, no `main` branch push, no `gh pr merge`)
  CHECK: Python security audit script inspecting `cozystudio/sidecars/studio-conductor/sidecar.json`
  EXPECT: `OK: sidecar.json security checks passed` with exit code 0
  EVIDENCE: pending

- [ ] G7: Blueprint contains ADRs, ERD, 3-level DFD (L0/L1/L2), 3-level PFD (L0/L1/L2), quota auto-resume protocol, and strict Security QA requirements
  CHECK: `grep -cE "^### ADR-|erDiagram|DFD Level [012]|PFD Level [012]|SECURITY-QA-REPORT|agy usage" docs/designs/2026-12-21-cozystudio-automated-dev-team.md`
  EXPECT: Count >= 14
  EVIDENCE: pending

- [ ] G8: No placeholders (`TODO`, `FIXME`, `TBD`, `not implemented`) left in new or changed files
  CHECK: `git diff main...HEAD -- ':!docs/plans/*GATES.md' | grep -E "^\+" | grep -nE "TODO|FIXME|\bTBD\b|not implemented" || echo "CLEAN"`
  EXPECT: `CLEAN`
  EVIDENCE: pending
