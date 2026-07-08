"""Eval suite for the BCAAN Autism Referral agent.

Goldens derive from the grounding sources (see ../grounding.md). Runs offline against the
deterministic ReferralCoordinator + simulated skills. In CI this runs with pytest; in Azure,
add Foundry built-in + custom evaluators and continuous eval on top of these behavioral checks.

Usage:
    pytest agents/bcaan_autism_referral/eval/eval_suite.py
    python -m agents.bcaan_autism_referral.eval.eval_suite   # prints a summary report
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from agents.bcaan_autism_referral.agent import ReferralCoordinator, _load_scenario

_GOLDENS = Path(__file__).parent / "goldens.jsonl"


def _load_goldens() -> list[dict[str, Any]]:
    return [json.loads(line) for line in _GOLDENS.read_text(encoding="utf-8").splitlines() if line.strip()]


def _evaluate(golden: dict[str, Any]) -> list[str]:
    """Return a list of failure messages (empty == pass)."""
    scenario = _load_scenario(golden["scenario"])
    result = ReferralCoordinator().run(scenario)
    exp = golden["expected"]
    failures: list[str] = []

    if result.eligible != exp["eligible"]:
        failures.append(f"eligible: got {result.eligible}, expected {exp['eligible']}")
    if result.program != exp["program"]:
        failures.append(f"program: got {result.program}, expected {exp['program']}")

    got_gaps = sorted(g["id"] for g in result.completeness_gaps)
    exp_gaps = sorted(exp["gap_ids"])
    if got_gaps != exp_gaps:
        failures.append(f"gap_ids: got {got_gaps}, expected {exp_gaps}")

    got_econsult = bool(result.econsult_recommendation and result.econsult_recommendation["recommended"])
    if got_econsult != exp["econsult_recommended"]:
        failures.append(f"econsult_recommended: got {got_econsult}, expected {exp['econsult_recommended']}")

    got_dest = bool(result.destination and result.destination.get("found"))
    if got_dest != exp["destination_found"]:
        failures.append(f"destination_found: got {got_dest}, expected {exp['destination_found']}")

    # Faithfulness: every run must produce grounding citations and require HITL approval.
    if not result.citations:
        failures.append("no grounding citations produced (faithfulness requirement)")
    if not (result.approval and result.approval.get("status") == "pending"):
        failures.append("no pending HITL approval created (auto-submit must be blocked)")

    return failures


@pytest.mark.parametrize("golden", _load_goldens(), ids=lambda g: g["scenario"])
def test_golden(golden: dict[str, Any]) -> None:
    failures = _evaluate(golden)
    assert not failures, f"{golden['scenario']}: " + "; ".join(failures)


def main() -> None:
    goldens = _load_goldens()
    passed = 0
    for g in goldens:
        failures = _evaluate(g)
        status = "PASS" if not failures else "FAIL"
        passed += not failures
        print(f"[{status}] {g['scenario']}")
        for f in failures:
            print(f"        - {f}")
    print(f"\n{passed}/{len(goldens)} scenarios passed.")


if __name__ == "__main__":
    main()
