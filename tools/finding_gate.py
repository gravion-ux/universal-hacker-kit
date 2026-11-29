"""Finding quality gate: dedup fingerprinting + accuracy checks.

A finding only earns the CONFIRMED label after it survives two gates:

1. Duplicate gate — a canonical fingerprint (target, vulnerability
   class, endpoint, parameter, root cause) is compared against known
   findings. An exact fingerprint match is a confirmed duplicate; the
   same target/class/root cause through a different parameter is a
   likely near-duplicate and must be merged or justified.
2. Accuracy gate — the 7-Question Gate. One wrong answer kills the
   finding: it is downgraded or rejected with reasons, never emitted
   as confirmed.

Confidence is scored from evidence strength and corroboration, with
fixed thresholds so verdicts stay consistent across sessions.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

# Confidence thresholds (0-100).
CONFIRMED_THRESHOLD = 80
LIKELY_THRESHOLD = 50

# The 7-Question Gate: every answer must be yes for READY.
GATE_QUESTIONS = (
    "real",  # Is the behaviour actually a vulnerability, not intended?
    "in_scope",  # Is the asset in scope and the class accepted?
    "reproducible",  # Can a triager replay it from the report alone?
    "impact_proven",  # Did the PoC demonstrate the claimed impact?
    "not_known",  # Is it free of known/accepted/duplicate records?
    "evidence",  # Is raw evidence attached (requests, responses, PoC)?
    "severity_justified",  # Does the severity match proof and program cap?
)


def _norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")


def _norm_endpoint(endpoint: str) -> str:
    path = endpoint.strip().lower()
    path = re.sub(r"https?://[^/]+", "", path)
    path = path.split("?", 1)[0]
    path = re.sub(r"/\d+(?=/|$)", "/{id}", path)  # numeric ids are not identity
    return _norm(path)


@dataclass(frozen=True)
class Finding:
    target: str
    vuln_class: str
    endpoint: str
    parameter: str
    root_cause: str
    evidence_items: int = 0
    corroborating_sources: int = 0
    gate_answers: dict = field(default_factory=dict)

    def fingerprint(self) -> str:
        canonical = "|".join(
            (
                _norm(self.target),
                _norm(self.vuln_class),
                _norm_endpoint(self.endpoint),
                _norm(self.parameter),
                _norm(self.root_cause),
            )
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]

    def root_key(self) -> tuple:
        return (_norm(self.target), _norm(self.vuln_class), _norm(self.root_cause))


def duplicate_verdict(finding: Finding, known: list) -> str:
    """CLEAR, LIKELY (near-duplicate) or CONFIRMED (exact duplicate)."""
    fp = finding.fingerprint()
    for other in known:
        if other.fingerprint() == fp:
            return "CONFIRMED"
    for other in known:
        if other.root_key() == finding.root_key():
            return "LIKELY"
    return "CLEAR"


def gate_failures(finding: Finding) -> list:
    return [q for q in GATE_QUESTIONS if not finding.gate_answers.get(q, False)]


def confidence(finding: Finding) -> int:
    score = 40
    score += min(finding.evidence_items, 4) * 10
    score += min(finding.corroborating_sources, 2) * 10
    return min(score, 100)


def verdict(finding: Finding, known: list) -> dict:
    dup = duplicate_verdict(finding, known)
    failures = gate_failures(finding)
    conf = confidence(finding)
    if dup == "CONFIRMED":
        status = "DO_NOT_SUBMIT"
    elif failures:
        status = "NEEDS_WORK" if conf >= LIKELY_THRESHOLD else "DO_NOT_SUBMIT"
    elif dup == "LIKELY":
        status = "NEEDS_WORK"
    elif conf >= CONFIRMED_THRESHOLD:
        status = "READY"
    else:
        status = "NEEDS_WORK"
    return {
        "fingerprint": finding.fingerprint(),
        "duplicate": dup,
        "gate_failures": failures,
        "confidence": conf,
        "status": status,
    }
