# Calibration Examples (Golden Examples — v2.0)

The 3 mini-reports below calibrate report formatting, the Materiality Test for `P1`, the *Satisficing* principle (`PASS` without nitpicking), and `RE-AUDIT LOCK` mode.

---

## Example 1: Clean `PASS` (Satisficing Calibration — Zero Forced Nitpicks)

### 1. AUDIT CONFIGURATION
* **Task Type:** Copy / Marketing — B2B product Hero section (`hero.md`).
* **Task Goal:** Deliver a clear value proposition and a concrete CTA to book a demo.
* **Method & Isolation:** Full file read | Subagent (read-only mode).
* **Mode & Weights:** `AUTO` — Value Proposition Clarity (`30.0%`), Audience Fit & Persuasion (`25.0%`), Structure & Readability (`20.0%`), Factual & Legal Compliance (`15.0%`), CTA Strength (`10.0%`).
* **`HARD REQUIREMENTS`:** No unverified ROI guarantees.
* **`REFERENCE DOCUMENTS`:** None.
* **External Sources & Limitations:** None.

### 2. FINDINGS (`P0` / `P1` / `P2`)
`No issues found` *(the artifact meets its goal with zero blockers; no reason to invent stylistic nitpicks).*

### 3. SCORECARD (Weighted Table)
| Metric | Weight | Score (0–100) | Weighted Pts | Synthesis (Section 2 IDs) |
| :--- | :---: | :---: | :---: | :--- |
| Value Proposition Clarity | 30.0% | 94 | 28.2 | Concrete promise in headline and subheadline, zero jargon. |
| Audience Fit & Persuasion | 25.0% | 90 | 22.5 | Addresses a real B2B pain point; no empty adjectives. |
| Structure & Readability | 20.0% | 93 | 18.6 | Short paragraphs, clear visual hierarchy. |
| Factual & Legal Compliance | 15.0% | 96 | 14.4 | No unverified ROI claims; all numbers cite sources. |
| CTA Strength | 10.0% | 92 | 9.2 | Specific "Book a 15-min demo" CTA with clear outcome. |
| **TOTAL** | **100.0%** | **—** | **92.9 → 93/100** | Score after `round_half_up` |

### 4. FINAL VERDICT
`Score: 93/100 | Verdict: PASS | VETO: None`

### 5. TOP 3 IMPROVEMENT LEVERS
`No changes required`

---

## Example 2: `MIX` Mode Audit with a Material `P1`

### 1. AUDIT CONFIGURATION
* **Task Type:** Code / Architecture — payment endpoint `src/api/checkout.ts`.
* **Task Goal:** Safely create a Stripe checkout session with server-side amount validation.
* **Method & Isolation:** Static analysis of 100% of file | Subagent (read-only mode).
* **Mode & Weights:** `MIX` — `Security (40.0%)` [USER], `Correctness & Logic (25.0%)`, `Readability (15.0%)`, `Performance (10.0%)`, `Testability (10.0%)` [AUTO].
* **`HARD REQUIREMENTS`:** Amount must be calculated strictly from the product database.
* **`REFERENCE DOCUMENTS`:** None.
* **External Sources & Limitations:** Stripe API documentation (`idempotencyKey`).

### 2. FINDINGS (`P0` / `P1` / `P2`)
* **`P1-1`** | `Security` | Missing `idempotencyKey` on Stripe session creation → **Evidence:** `src/api/checkout.ts:68` — network retries create duplicate charges (passes Materiality Test: direct financial loss). → **Concrete Fix:** Pass a deterministic `idempotencyKey` (`orderId + attempt`).
* **`P2-1`** | `Readability` | Magic number `100` in currency conversion → **Evidence:** `src/api/checkout.ts:42`. → **Concrete Fix:** Extract constant `MINOR_UNIT_MULTIPLIER` *(optional — non-blocking)*.

### 3. SCORECARD (Weighted Table)
| Metric | Weight | Score (0–100) | Weighted Pts | Synthesis (Section 2 IDs) |
| :--- | :---: | :---: | :---: | :--- |
| Security | 40.0% | 76 | 30.4 | Server-side amount check is sound; `-18 pt` deduction for missing idempotency (`P1-1`). |
| Correctness & Logic | 25.0% | 90 | 22.5 | Proper error handling and input validation. |
| Readability | 15.0% | 86 | 12.9 | Clean layout, minor `P2-1` issue. |
| Performance | 10.0% | 92 | 9.2 | Single database query. |
| Testability | 10.0% | 88 | 8.8 | Clean Stripe client dependency injection. |
| **TOTAL** | **100.0%** | **—** | **83.8 → 84/100** | Score after `round_half_up` |

### 4. FINAL VERDICT
`Score: 84/100 | Verdict: REVISE [CAP: P1] | VETO: None` *(blocking `P1-1` in a metric with weight `40% ≥ 25%`)*.

### 5. TOP 3 IMPROVEMENT LEVERS
1. **Add `idempotencyKey` (`P1-1`, `src/api/checkout.ts:68`):** Lifts `[CAP: P1]` (verdict moves from `REVISE [CAP: P1]` to `PASS`, score `~91/100`, `+7.2 pts`).

---

## Example 3: Round 2 in `RE-AUDIT LOCK` Mode (No Ping-Pong)

### 1. AUDIT CONFIGURATION
* **Task Type:** Code / Architecture — re-audit of `src/api/checkout.ts`.
* **Task Goal:** Verify closure of `P1-1` from Round 1 with no regressions.
* **Method & Isolation:** Static analysis | Subagent (`RE-AUDIT LOCK` — no new `P2` items allowed).
* **Mode & Weights:** Identical to Round 1 (`MIX`).
* **`REFERENCE DOCUMENTS`:** `round_1_report.md [RE-AUDIT LOCK]`.

### 2. FINDINGS (`P0` / `P1` / `P2`)
`No open P0/P1 issues and no regressions detected.`

### 3. SCORECARD (Weighted Table)
| Metric | Weight | Score (0–100) | Weighted Pts | Synthesis (Section 2 IDs) |
| :--- | :---: | :---: | :---: | :--- |
| Security | 40.0% | 94 | 37.6 | `P1-1` closed (`idempotencyKey` added at line 69), no regressions. |
| Remaining Metrics | 60.0% | 89 | 53.4 | Unchanged from Round 1. |
| **TOTAL** | **100.0%** | **—** | **91.0 → 91/100** | Score after `round_half_up` |

### 4. FINAL VERDICT
`Score: 91/100 | Verdict: PASS | VETO: None`
* **Prior P0/P1 Status:** `P1-1 — CLOSED`

### 5. TOP 3 IMPROVEMENT LEVERS
`No changes required` *(fix loop completed cleanly in Round 2)*.
