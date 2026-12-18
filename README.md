# Agent Skills

[![Validate Skills](https://github.com/zawadzielex/agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/zawadzielex/agent-skills/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills Standard](https://img.shields.io/badge/Standard-Agent%20Skills-10b981.svg)](https://agentskills.io)

AI agents rubber-stamp their own work, invent endless stylistic nitpicks, and get stuck in infinite fix loops. This open-source repository ships portable [Agent Skills](https://agentskills.io) — starting with **`independent-auditor` v2.0**, a zero-dependency protocol for unbiased 0–100 scoring, hard `VETO` gates, and bounded `RE-AUDIT LOCK` fix loops.

```bash
npx skills add zawadzielex/agent-skills
```

```text
# Sample output — catches a real blocker without ping-ponging on style
Round 1: Score: 84/100 | Verdict: REVISE [CAP: P1] | VETO: None   (P1-1: missing Stripe idempotencyKey)
Round 2: Score: 91/100 | Verdict: PASS             | VETO: None   (P1-1: CLOSED via RE-AUDIT LOCK)
```

---

## Why `independent-auditor`?

| Typical AI Review Failure | `independent-auditor` v2.0 Mechanism | Concrete Outcome |
| :--- | :--- | :--- |
| Self-confirmation bias on own code | **Isolated read-only subagent** with sanitized input (zero chat history) | Honest critique backed by `file:line` evidence |
| High average hides a critical bug | **Hard `VETO` (`P0`) & `[CAP: P1]`** (single `P1` in `≥ 25%` metric caps at `REVISE`) | Blockers never slip through as `90/100 PASS` |
| Endless nitpicking & fix-loop ping-pong | **Materiality Test + `RE-AUDIT LOCK`** (max 3 rounds, no new `P2` in Round 2+) | Loops converge cleanly in 1–2 rounds |
| Arithmetic drift in weighted scorecards | **Deterministic `score_audit.py`** (Python 3 stdlib, zero external dependencies) | Exact `round_half_up` math & `--compare` A/B ranking |

---

## Skills Catalog

| Skill | Version | Description | Assets |
| :--- | :---: | :--- | :--- |
| [`independent-auditor`](skills/independent-auditor/SKILL.md) | 2.0 | Unbiased 0–100 weighted auditor for any artifact (code, strategy, copy, UX, finance, docs) with web fact-checking, strict context isolation, and anti-loop guards. | `SKILL.md`, `examples.md`, `usage-patterns.md`, `score_audit.py` |

---

## Installation

### Option 1: CLI (`npx skills`) — Recommended

Install all skills:

```bash
npx skills add zawadzielex/agent-skills
```

Install `independent-auditor` only:

```bash
npx skills add zawadzielex/agent-skills --skill independent-auditor
```

### Option 2: Manual Clone & Copy

First clone the repository:

```bash
git clone https://github.com/zawadzielex/agent-skills.git
cd agent-skills
```

Then copy `skills/independent-auditor` into your agent's skills directory:

| Tool | Global Path | Project Path |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/` | `.agents/skills/` |
| **Claude Code** | `~/.claude/skills/` | `.claude/skills/` |
| **Cursor** | `~/.cursor/skills/` | `.cursor/skills/` |
| **Codex** | `~/.codex/skills/` | `.agents/skills/` |
| **OpenCode** | `~/.config/opencode/skills/` | `.opencode/skills/` |

**macOS / Linux:**

```bash
cp -r ./skills/independent-auditor ~/.gemini/config/skills/independent-auditor
```

**Windows (PowerShell):**

```powershell
Copy-Item -Path ".\skills\independent-auditor" -Destination "$HOME\.gemini\config\skills\independent-auditor" -Recurse -Force
```

---

## Quick Start: `independent-auditor`

### 1. Minimal Invocation (Round 1)

```markdown
Invoke Independent Auditor on `src/api/checkout.ts`.
Task goal: Safely create a Stripe checkout session with server-side amount validation.
```

<details>
<summary>Full Round 1 template (with custom weights, hard requirements, and reference docs)</summary>

```markdown
Invoke Independent Auditor (clean context, zero prior preferences, zero task documentation).
- Artifact to audit: src/api/checkout.ts
- Task goal: Safely create a Stripe checkout session with server-side amount validation.
- USER WEIGHTS (optional): AUTO
- HARD REQUIREMENTS (optional): Amount must be calculated strictly from the product database.
- REFERENCE DOCUMENTS (optional): None
```

</details>

### 2. Expected Output (Confirming the Skill Fired)

A valid run always outputs the 5-section protocol (`AUDIT CONFIGURATION` → `FINDINGS` → `SCORECARD` → `FINAL VERDICT` → `TOP 3 IMPROVEMENT LEVERS`):

```text
### 4. FINAL VERDICT
Score: 84/100 | Verdict: REVISE [CAP: P1] | VETO: None

### 5. TOP 3 IMPROVEMENT LEVERS
1. Add deterministic `idempotencyKey` (`P1-1`, `src/api/checkout.ts:68`): lifts `[CAP: P1]` (+7.2 pts → ~91/100 PASS).
```

### 3. Follow-Up Invocation (Round 2 — `RE-AUDIT LOCK`)

After fixing the `P0`/`P1` blockers, lock the re-audit so the agent checks only closure and regressions without inventing new nitpicks:

```markdown
Invoke Independent Auditor in RE-AUDIT LOCK mode on `src/api/checkout.ts`.
- Task goal: Verify closure of Round 1 blockers with zero new regressions.
- REFERENCE DOCUMENTS: round_1_report.md [RE-AUDIT LOCK]
```

### Documentation & Examples

* [**SKILL.md**](skills/independent-auditor/SKILL.md) — Complete v2.0 protocol, weighting math, Materiality Test, and anti-loop rules.
* [**examples.md**](skills/independent-auditor/references/examples.md) — Three golden mini-reports: clean `PASS` (*Satisficing*), `MIX` mode `[CAP: P1]`, and Round 2 `RE-AUDIT LOCK`.
* [**usage-patterns.md**](skills/independent-auditor/references/usage-patterns.md) — Four real-world playbooks (multi-file compliance, backend cohort math, hybrid deterministic + blind visual pipeline, and `score_audit.py` CLI).

---

## Development & Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for the PR workflow, `SKILL.md` starter template, and quality checklist.

<details>
<summary>Local validation & repository layout</summary>

Run the zero-dependency validator to check skill metadata, Python syntax (`ast.parse`), and built-in self-tests:

```bash
python scripts/validate_skills.py
```

Run the deterministic scorer self-test directly:

```bash
python skills/independent-auditor/scripts/score_audit.py --self-test
```

```text
agent-skills/
├── .github/workflows/validate.yml   # GitHub Actions CI validation
├── scripts/validate_skills.py       # Stateless frontmatter & script validator
├── skills/
│   └── independent-auditor/
│       ├── SKILL.md
│       ├── references/
│       │   ├── examples.md
│       │   └── usage-patterns.md
│       └── scripts/score_audit.py
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

</details>

## License

Released under the [MIT License](LICENSE).
