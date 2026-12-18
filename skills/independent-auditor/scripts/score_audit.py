#!/usr/bin/env python3
"""Deterministic score, weight normalization, cap, and verdict calculator
for the Universal Independent Auditor v2.0 skill (`independent-auditor`).

Stateless by design: reads JSON from stdin (or --input) and writes JSON
to stdout without creating any files on disk.
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

VERDICT_RANK = {
    "PASS": 5,
    "PASS WITH NOTES": 4,
    "REVISE": 3,
    "REJECT": 2,
    "REJECT_VETO": 1,
}


def round_half_up_int(val: Decimal) -> int:
    return int(val.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def round_half_up_1dp(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def largest_remainder_1dp(exact_weights: list[Decimal]) -> list[Decimal]:
    """Round exact percentage weights to 1 decimal place summing to 100.0."""
    if not exact_weights:
        return []
    scaled = [w * Decimal("10") for w in exact_weights]
    floors = [int(x) for x in scaled]
    remainders = [x - Decimal(f) for x, f in zip(scaled, floors)]
    deficit = 1000 - sum(floors)
    order = sorted(range(len(exact_weights)), key=lambda i: (-remainders[i], i))
    for idx in order[: max(0, deficit)]:
        floors[idx] += 1
    return [Decimal(f) / Decimal("10") for f in floors]


def normalize_weights(
    metrics: list[dict[str, Any]], mode: str = "AUTO"
) -> tuple[list[dict[str, Any]], list[str]]:
    """Apply SKILL.md v2.0 Section 3 weighting, rejection, and normalization rules."""
    notes: list[str] = []
    mode_u = mode.upper()

    valid: list[dict[str, Any]] = []
    unweighted: list[dict[str, Any]] = []
    auto_metrics: list[dict[str, Any]] = []

    for m in metrics:
        name = str(m["name"])
        is_auto = bool(m.get("auto", False))
        raw_w = m.get("weight", None)
        if is_auto and mode_u == "MIX":
            auto_metrics.append(dict(m))
            continue
        if raw_w is None:
            unweighted.append(dict(m))
            continue
        w = Decimal(str(raw_w))
        if w <= 0:
            notes.append(f"Rejected metric '{name}' with invalid weight ({w}% <= 0).")
            continue
        entry = dict(m)
        entry["_exact_w"] = w
        valid.append(entry)

    if not valid and not unweighted and not auto_metrics:
        notes.append("No valid user weights remaining — fallback to AUTO mode required.")
        return [], notes

    sum_valid = sum((m["_exact_w"] for m in valid), Decimal("0"))

    if unweighted:
        remaining = Decimal("100") - sum_valid
        if remaining <= 0:
            dropped = ", ".join(m["name"] for m in unweighted)
            notes.append(
                f"No remaining weight pool (user_sum={sum_valid}% >= 100%) — dropped unweighted metrics: {dropped}."
            )
        else:
            share = remaining / Decimal(len(unweighted))
            for m in unweighted:
                m["_exact_w"] = share
                valid.append(m)
            sum_valid = Decimal("100")

    if mode_u == "MIX" and auto_metrics:
        if sum_valid >= Decimal("100"):
            dropped = ", ".join(m["name"] for m in auto_metrics)
            notes.append(
                f"MIX mode with user_sum={sum_valid}% >= 100% — dropped auto metrics ({dropped}) and normalized user weights."
            )
        else:
            pool = Decimal("100") - sum_valid
            auto_given = [
                Decimal(str(m["weight"]))
                for m in auto_metrics
                if m.get("weight") is not None and Decimal(str(m["weight"])) > 0
            ]
            if len(auto_given) == len(auto_metrics):
                auto_sum = sum(auto_given, Decimal("0"))
                for m, aw in zip(auto_metrics, auto_given):
                    m["_exact_w"] = pool * (aw / auto_sum)
                    valid.append(m)
            else:
                share = pool / Decimal(len(auto_metrics))
                for m in auto_metrics:
                    m["_exact_w"] = share
                    valid.append(m)
            sum_valid = sum((m["_exact_w"] for m in valid), Decimal("0"))

    if sum_valid != Decimal("100") and sum_valid > 0:
        notes.append(
            f"Normalized weights proportionally from {sum_valid}% to 100.0% (multiplier {round_half_up_1dp(Decimal('100') / sum_valid)}x)."
        )
        for m in valid:
            m["_exact_w"] = (m["_exact_w"] * Decimal("100")) / sum_valid

    display_ws = largest_remainder_1dp([m["_exact_w"] for m in valid])
    for m, dw in zip(valid, display_ws):
        m["_display_w"] = dw

    return valid, notes


def score_to_base_verdict(score: int) -> str:
    if score >= 90:
        return "PASS"
    if score >= 75:
        return "PASS WITH NOTES"
    if score >= 60:
        return "REVISE"
    return "REJECT"


def evaluate_single(payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate single artifact using v2.0 rules (no artificial 74 cliff for P1)."""
    mode = str(payload.get("mode", "AUTO")).upper()
    metrics_in = payload.get("metrics", [])
    cross_p0 = list(payload.get("cross_cutting_p0_codes", []))
    cross_p1 = int(payload.get("cross_cutting_p1_count", 0))
    cross_p2 = int(payload.get("cross_cutting_p2_count", 0))

    normalized, notes = normalize_weights(metrics_in, mode=mode)
    if not normalized:
        return {"error": "No valid metrics after validation.", "notes": notes}

    rows: list[dict[str, Any]] = []
    exact_total = Decimal("0")
    veto_codes: list[str] = list(cross_p0)
    total_p0 = len(cross_p0)
    total_p1 = cross_p1
    total_p2 = cross_p2
    blocking_p1 = cross_p1 > 0
    cap_adjustments: list[str] = []

    for m in normalized:
        raw_score = m.get("score", 0)
        if not isinstance(raw_score, int) or raw_score < 0 or raw_score > 100:
            raise ValueError(
                f"Raw score for '{m['name']}' must be an integer 0-100 (got: {raw_score})."
            )
        p0_codes = list(m.get("p0_codes", []))
        p1_count = int(m.get("p1_count", 0))
        p2_count = int(m.get("p2_count", 0))

        total_p0 += len(p0_codes)
        total_p1 += p1_count
        total_p2 += p2_count
        veto_codes.extend(p0_codes)

        effective_score = raw_score
        cap_applied = None
        if p0_codes and effective_score > 39:
            effective_score = 39
            cap_applied = 39
            cap_adjustments.append(
                f"'{m['name']}': capped score from {raw_score} to P0 ceiling (39)."
            )

        if p1_count > 0 and m["_exact_w"] >= Decimal("25"):
            blocking_p1 = True

        exact_weighted = Decimal(effective_score) * m["_exact_w"] / Decimal("100")
        exact_total += exact_weighted

        rows.append(
            {
                "name": m["name"],
                "weight_display": f"{m['_display_w']:.1f}%",
                "score": effective_score,
                "weighted_display": f"{round_half_up_1dp(exact_weighted):.1f}",
                "cap_applied": cap_applied,
            }
        )

    if total_p1 >= 2:
        blocking_p1 = True

    final_score = round_half_up_int(exact_total)
    base_verdict = score_to_base_verdict(final_score)
    unique_vetos = list(dict.fromkeys(veto_codes))

    verdict = base_verdict
    tag = ""

    if unique_vetos:
        verdict = "REJECT"
        tag = f"[{', '.join(unique_vetos)}]"
    elif blocking_p1:
        if VERDICT_RANK[verdict] > VERDICT_RANK["REVISE"]:
            verdict = "REVISE"
            tag = "[CAP: P1]"
    elif total_p1 == 1:
        # Single local P1 in a metric with weight < 25% -> caps PASS at PASS WITH NOTES
        if VERDICT_RANK[verdict] > VERDICT_RANK["PASS WITH NOTES"]:
            verdict = "PASS WITH NOTES"
            tag = "[CAP: P1]"

    stop_loop = (not unique_vetos) and (not blocking_p1) and (final_score >= 80)

    verdict_line = f"Score: {final_score}/100 | Verdict: {verdict}"
    if tag:
        verdict_line += f" {tag}"
    verdict_line += f" | VETO: {', '.join(unique_vetos) if unique_vetos else 'None'}"

    return {
        "final_score": final_score,
        "exact_sum_1dp": f"{round_half_up_1dp(exact_total):.1f}",
        "verdict": verdict,
        "verdict_tag": tag,
        "veto_codes": unique_vetos,
        "blocking_p1": blocking_p1,
        "stop_loop_recommended": stop_loop,
        "verdict_line": verdict_line,
        "counts": {"p0": total_p0, "p1": total_p1, "p2": total_p2},
        "rows": rows,
        "notes": notes + cap_adjustments,
    }


def rank_variants(variants: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rank variants per SKILL.md v2.0 Section 5 comparative audit rules."""
    evaluated = []
    for v in variants:
        res = evaluate_single(v)
        v_key = "REJECT_VETO" if res["veto_codes"] else res["verdict"]
        sort_tuple = (
            VERDICT_RANK[v_key],
            res["final_score"],
            -res["counts"]["p0"],
            -res["counts"]["p1"],
            -res["counts"]["p2"],
        )
        evaluated.append(
            {
                "label": v.get("label", "Variant"),
                "result": res,
                "_sort": sort_tuple,
            }
        )

    evaluated.sort(key=lambda x: x["_sort"], reverse=True)
    ranked = []
    prev_sort = None
    rank_num = 0
    for idx, item in enumerate(evaluated, start=1):
        if item["_sort"] != prev_sort:
            rank_num = idx
            prev_sort = item["_sort"]
        ranked.append(
            {
                "rank": rank_num,
                "label": item["label"],
                "verdict_line": item["result"]["verdict_line"],
                "final_score": item["result"]["final_score"],
                "counts": item["result"]["counts"],
            }
        )
    return ranked


def run_self_test() -> None:
    # 1. Clean PASS -> stop_loop_recommended = True
    r1 = evaluate_single(
        {
            "mode": "AUTO",
            "metrics": [
                {"name": "A", "weight": 30, "score": 92},
                {"name": "B", "weight": 30, "score": 90},
                {"name": "C", "weight": 20, "score": 95},
                {"name": "D", "weight": 10, "score": 94},
                {"name": "E", "weight": 10, "score": 91},
            ],
        }
    )
    assert r1["final_score"] == 92 and r1["verdict"] == "PASS" and r1["stop_loop_recommended"], r1

    # 2. Single P1 in < 25% metric -> NO 74 cliff, caps PASS at PASS WITH NOTES, stop_loop = True
    r2 = evaluate_single(
        {
            "mode": "AUTO",
            "metrics": [
                {"name": "A", "weight": 80, "score": 94},
                {"name": "B", "weight": 20, "score": 80, "p1_count": 1},
            ],
        }
    )
    assert r2["rows"][1]["score"] == 80, r2
    assert r2["final_score"] == 91 and r2["verdict"] == "PASS WITH NOTES" and r2["stop_loop_recommended"], r2

    # 3. Single P1 in >= 25% metric -> blocking_p1 -> REVISE [CAP: P1], stop_loop = False
    r3 = evaluate_single(
        {
            "mode": "AUTO",
            "metrics": [
                {"name": "A", "weight": 30, "score": 80, "p1_count": 1},
                {"name": "B", "weight": 70, "score": 92},
            ],
        }
    )
    assert r3["final_score"] == 88 and r3["verdict"] == "REVISE" and r3["verdict_tag"] == "[CAP: P1]" and not r3["stop_loop_recommended"], r3

    # 4. Two P1s in small metrics -> blocking_p1 -> REVISE [CAP: P1]
    r4 = evaluate_single(
        {
            "mode": "AUTO",
            "metrics": [
                {"name": "A", "weight": 80, "score": 95},
                {"name": "B", "weight": 10, "score": 78, "p1_count": 1},
                {"name": "C", "weight": 10, "score": 78, "p1_count": 1},
            ],
        }
    )
    assert r4["verdict"] == "REVISE" and r4["verdict_tag"] == "[CAP: P1]" and not r4["stop_loop_recommended"], r4

    # 5. VETO beats everything and caps P0 metric at 39
    r5 = evaluate_single(
        {
            "mode": "USER",
            "metrics": [{"name": "A", "weight": 100, "score": 88, "p0_codes": ["VETO-LAW"]}],
        }
    )
    assert r5["rows"][0]["score"] == 39 and r5["verdict"] == "REJECT" and r5["verdict_tag"] == "[VETO-LAW]", r5

    # 6. Comparative ranking: score-based REJECT (55) beats REJECT [VETO-LAW] (88)
    ranked = rank_variants(
        [
            {
                "label": "Variant 1",
                "mode": "USER",
                "metrics": [{"name": "A", "weight": 100, "score": 88}],
                "cross_cutting_p0_codes": ["VETO-LAW"],
            },
            {
                "label": "Variant 2",
                "mode": "USER",
                "metrics": [{"name": "A", "weight": 100, "score": 55}],
            },
        ]
    )
    assert ranked[0]["label"] == "Variant 2" and ranked[1]["label"] == "Variant 1", ranked

    print("SELF-TEST PASSED (6/6 assertions OK)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Independent Auditor v2.0 deterministic scorer")
    parser.add_argument("--input", help="Path to JSON input file (defaults to stdin)")
    parser.add_argument("--compare", action="store_true", help="Rank list of variants")
    parser.add_argument("--self-test", action="store_true", help="Run built-in assertions")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    data = json.loads(raw)
    result = rank_variants(data["variants"]) if args.compare else evaluate_single(data)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
