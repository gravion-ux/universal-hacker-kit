"""Regression tests for the finding quality gate."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from finding_gate import Finding, duplicate_verdict, verdict  # noqa: E402

ALL_YES = {
    "real": True,
    "in_scope": True,
    "reproducible": True,
    "impact_proven": True,
    "not_known": True,
    "evidence": True,
    "severity_justified": True,
}


def make(**kw):
    base = dict(
        target="shop.example.com",
        vuln_class="IDOR",
        endpoint="/api/orders/42",
        parameter="order_id",
        root_cause="missing ownership check",
        evidence_items=3,
        corroborating_sources=1,
        gate_answers=dict(ALL_YES),
    )
    base.update(kw)
    return Finding(**base)


def test_exact_duplicate_is_confirmed_and_blocked():
    known = [make()]
    result = verdict(make(), known)
    assert result["duplicate"] == "CONFIRMED"
    assert result["status"] == "DO_NOT_SUBMIT"


def test_numeric_id_change_is_still_exact_duplicate():
    known = [make(endpoint="/api/orders/7")]
    assert duplicate_verdict(make(endpoint="/api/orders/99"), known) == "CONFIRMED"


def test_near_duplicate_same_root_cause_different_parameter():
    known = [make(parameter="order_id")]
    result = verdict(make(parameter="invoice_id"), known)
    assert result["duplicate"] == "LIKELY"
    assert result["status"] == "NEEDS_WORK"


def test_gate_failure_blocks_confirmed_label():
    answers = dict(ALL_YES, impact_proven=False)
    result = verdict(make(gate_answers=answers), [])
    assert "impact_proven" in result["gate_failures"]
    assert result["status"] != "READY"


def test_weak_evidence_gate_failure_is_do_not_submit():
    answers = dict(ALL_YES, reproducible=False, evidence=False)
    result = verdict(make(gate_answers=answers, evidence_items=0, corroborating_sources=0), [])
    assert result["status"] == "DO_NOT_SUBMIT"


def test_confirmed_finding_passes_ready():
    result = verdict(make(), [])
    assert result["duplicate"] == "CLEAR"
    assert result["gate_failures"] == []
    assert result["confidence"] >= 80
    assert result["status"] == "READY"


def test_dataset_matches_thresholds_and_gate():
    data = json.loads((ROOT / "data" / "finding-quality-gate.json").read_text(encoding="utf-8"))
    assert data["confidence_thresholds"] == {"confirmed": 80, "likely": 50}
    assert len(data["gate_questions"]) == 7
    assert set(data["duplicate_verdicts"]) == {"CLEAR", "LIKELY", "CONFIRMED"}
