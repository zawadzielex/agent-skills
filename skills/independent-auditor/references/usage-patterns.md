# Real-World Usage Patterns (`independent-auditor` v2.0)

This guide shows 4 battle-tested workflows for `independent-auditor` adapted into anonymized, domain-neutral examples. Use these patterns to run multi-file audits, prevent fix-loop ping-pong on high-stakes code, pair deterministic checks with blind visual judging, and verify scores with `score_audit.py`.

### Contents
1. [Pattern 1: Multi-File Content & Compliance Batch Audit](#pattern-1-multi-file-content--compliance-batch-audit-user-weights--dual-references)
2. [Pattern 2: Backend Logic & Analytics Audit](#pattern-2-backend-logic--analytics-audit-catching-cap-p1-above-90100)
3. [Pattern 3: Hybrid Pipeline (Deterministic + Blind Visual Judge)](#pattern-3-hybrid-pipeline-deterministic-checks--isolated-blind-visual-judge)
4. [Pattern 4: Deterministic Scoring & A/B Ranking with `score_audit.py`](#pattern-4-deterministic-scoring--comparative-ab-ranking-with-score_auditpy)

---

## Pattern 1: Multi-File Content & Compliance Batch Audit (`USER` Weights + Dual References)

**When to use:** Auditing a content plan and multiple article drafts simultaneously against strict regulatory/legal constraints (`HARD REQUIREMENTS`) and an internal style guide.

### Invocation Prompt

```markdown
Invoke Independent Auditor (clean context, zero prior preferences, zero task documentation).
- Artifact to audit: docs/content/CONTENT_PLAN.md, docs/content/drafts/01_security.md, docs/content/drafts/02_pricing.md, docs/content/drafts/03_architecture.md
- Task goal: Verify that the content plan and 3 launch drafts meet SOC 2 / GDPR claim rules, answer-first AI search structure, and audience objection handling.
- USER WEIGHTS:
  - Regulatory & Legal Compliance (30%)
  - Answer-First Structure & Citation Readiness (30%)
  - Audience Objection Coverage (20%)
  - Writing Craft & Brand Voice (20%)
- HARD REQUIREMENTS:
  - No uncertified compliance claims (e.g., never claim "ISO 27001 certified" while audit is pending).
  - Every benchmark statistic must cite a primary source or internal telemetry date.
  - Pricing figures must match the published tiers ($49 / $149 / $399).
- REFERENCE DOCUMENTS:
  - docs/STYLE_GUIDE.md [internal consistency]
  - docs/RESEARCH_BENCHMARKS.md [independent fact base]
```

### How It Plays Out (Round 1 → Round 2 `RE-AUDIT LOCK`)

1. **VETO Gate Matrix:** The auditor first runs a pass/fail matrix across all 4 files for every `HARD REQUIREMENT`. Zero `P0` violations lets scoring proceed.
2. **Round 1 Result:** Three files score `95–97/100 (PASS)`. Draft `03_architecture.md` scores `89/100` but contains an unsourced claim (`"reduces incident triage by 60%"`) flagged as `P1-1` in a `30%` metric → `REVISE [CAP: P1]`.
3. **Round 2 (`RE-AUDIT LOCK`):** The author replaces the unsourced claim with a verified benchmark from `RESEARCH_BENCHMARKS.md` and passes Round 1's frozen `P1-1` list to a fresh subagent.
4. **Final Outcome:** `P1-1 — CLOSED`, zero regressions, final score `96/100 (PASS)`. Because `RE-AUDIT LOCK` forbids inventing new `P2` items, the loop ends cleanly in Round 2.

---

## Pattern 2: Backend Logic & Analytics Audit (Catching `[CAP: P1]` Above 90/100)

**When to use:** Auditing business-critical backend code (billing, cohort math, permissions) where the overall code is clean, but a single subtle logic bug in a core metric would cause silent data corruption.

### Why Standard Scoring Fails Without `[CAP: P1]`
A router with great structure, tests, and readability can easily average `90/100` even with one broken aggregation formula. `independent-auditor` solves this: a single `P1` in a metric weighted `≥ 25%` automatically caps the verdict at `REVISE [CAP: P1]`.

### Invocation Prompt

```markdown
Invoke Independent Auditor (clean context, zero prior preferences, zero task documentation).
- Artifact to audit: src/api/cohorts_router.py, tests/test_cohorts_router.py
- Task goal: Compute mature M1/M2/M3+ retention cohorts accurately, isolating paused accounts and suppressing cohorts with sample size N < 15.
- USER WEIGHTS: AUTO
- HARD REQUIREMENTS:
  - Paused accounts must not be counted as churned.
  - Multi-period retention (M3+) must filter strictly to cohorts with >= 3 elapsed billing periods.
- REFERENCE DOCUMENTS: None
```

### Trajectory

| Round | Score | Verdict | Key Event |
| :---: | :---: | :--- | :--- |
| **Round 1** | `90/100` | `REVISE [CAP: P1]` | `P1-1` in `Correctness & Logic (30%)`: M3+ denominator included immature cohorts (`periods == 2`), inflating churn. |
| **Round 2 (`RE-AUDIT LOCK`)** | `97/100` | `PASS` | `P1-1 — CLOSED` (filtered to `periods >= 3` + added regression unit test). Loop terminated. |

---

## Pattern 3: Hybrid Pipeline (Deterministic Checks + Isolated Blind Visual Judge)

**When to use:** Auditing landing pages, dashboards, or marketing assets where an AI agent that just built the UI suffers from confirmation bias and over-rewards visual complexity.

```mermaid
flowchart LR
    A["1. Static Code Audit<br/>HTML / CSS / Schema"] --> D["Deterministic Aggregator<br/>Hard VETO + Measured Metrics"]
    B["2. Live DOM / Runtime<br/>A11y Contrast / CWV / Layout"] --> D
    C["3. Pixel Metrics<br/>Whitespace / Clutter / Blur"] --> D
    D --> E["Sanitized Brief + Raw Screenshots<br/>(Zero Author Commentary)"]
    E --> F["4. Fresh Subagent<br/>independent-auditor (Read-Only)<br/>5-Second Test + Rubric Scoring"]
    F --> G["Final Verdict<br/>PASS / PASS WITH NOTES / REVISE / REJECT"]
```

### Key Anti-Bias Rules Applied
1. **Deterministic-First Gating:** Broken images, horizontal overflow, or WCAG contrast failures trigger `VETO-FUNC` / `VETO-REQ` before qualitative review. A visual judge cannot override a deterministic `VETO`.
2. **Sanitized Visual Brief:** The fresh subagent receives only raw screenshots (`desktop_atf.png`, `mobile_atf.png`, `squint_blur.png`) and the 1–2 sentence task goal — never the builder's rationale or commit messages.
3. **Anti-Complexity Calibration:** Pair the prompt with `HARD REQUIREMENTS` that reward whitespace and visual hierarchy rather than decorative clutter.

---

## Pattern 4: Deterministic Scoring & Comparative A/B Ranking with `score_audit.py`

Use `skills/independent-auditor/scripts/score_audit.py` to eliminate arithmetic drift in weighted tables, caps, and multi-variant comparisons. The script reads JSON from `stdin` (or `--input <file>`) and writes nothing to disk.

> **Shell note:** Examples below use Bash heredocs (`<< 'EOF'`). On **Windows PowerShell**, pipe a here-string instead: `@' { ... } '@ | python skills/independent-auditor/scripts/score_audit.py`. On macOS/Linux, use `python3` if `python` is not aliased.

### A. Single Artifact Evaluation (Verifying `[CAP: P1]`)

```bash
python skills/independent-auditor/scripts/score_audit.py << 'EOF'
{
  "mode": "AUTO",
  "metrics": [
    {"name": "Correctness & Logic", "weight": 30, "score": 78, "p1_count": 1},
    {"name": "Security & Resilience", "weight": 25, "score": 94},
    {"name": "Readability & Maintainability", "weight": 20, "score": 92},
    {"name": "Performance & Scalability", "weight": 15, "score": 95},
    {"name": "Testability", "weight": 10, "score": 96}
  ]
}
EOF
```

Expected key output fields:
* `final_score`: `89`
* `verdict`: `"REVISE"` (`verdict_tag`: `"[CAP: P1]"`)
* `blocking_p1`: `true`
* `stop_loop_recommended`: `false`

### B. Blind Comparative A/B Ranking (`--compare`)

When comparing two anonymized drafts or architectural proposals (`Variant 1` vs `Variant 2`), pipe both into `--compare`:

```bash
python skills/independent-auditor/scripts/score_audit.py --compare << 'EOF'
{
  "variants": [
    {
      "label": "Variant 1",
      "mode": "USER",
      "metrics": [
        {"name": "Clarity", "weight": 50, "score": 92},
        {"name": "Compliance", "weight": 50, "score": 88, "p0_codes": ["VETO-LAW"]}
      ]
    },
    {
      "label": "Variant 2",
      "mode": "USER",
      "metrics": [
        {"name": "Clarity", "weight": 50, "score": 82},
        {"name": "Compliance", "weight": 50, "score": 84}
      ]
    }
  ]
}
EOF
```

Expected ranking:
1. **`Variant 2`** — `Score: 83/100 | Verdict: PASS WITH NOTES | VETO: None`
2. **`Variant 1`** — `Score: 66/100 | Verdict: REJECT [VETO-LAW] | VETO: VETO-LAW` *(Compliance capped at 39; VETO always ranks below non-VETO variants)*
