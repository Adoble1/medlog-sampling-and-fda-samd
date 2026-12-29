"""
Minimal risk-based sampling wrapper for MedLog-style clinical AI logging.

This is an educational example showing how to decide whether to emit a full
MedLog record based on risk/uncertainty, and how to fall back to a minimal
record. It does not depend on the official MedLog collector; it produces
dictionaries that can be serialized and sent to any MedLog-compatible endpoint.

Usage sketch:
    decision = should_log(confidence=0.42, is_high_stakes=True, ...)
    record = build_record(..., sampling_decision=decision)
    # send record to collector / gateway
"""

from __future__ import annotations

import hashlib
import random
import time
import uuid
from dataclasses import asdict, dataclass
from typing import Any, Literal, Optional


SamplingMode = Literal["full", "minimal", "skip"]


@dataclass
class SamplingDecision:
    mode: SamplingMode
    reason: str
    sample_rate_applied: float


def should_log(
    confidence: Optional[float] = None,
    is_high_stakes: bool = False,
    has_adverse_prediction: bool = False,
    force_outcome_linked: bool = False,
    base_sample_rate: float = 0.05,
    low_confidence_threshold: float = 0.6,
    rng: Optional[random.Random] = None,
) -> SamplingDecision:
    """Decide whether and how to log a MedLog record.

    Priority order:
    1. Outcome-linked or explicit high-risk → always full
    2. Low confidence or high-stakes → always full
    3. Otherwise apply base_sample_rate (Bernoulli)
    """
    rng = rng or random.Random()

    if force_outcome_linked or has_adverse_prediction:
        return SamplingDecision("full", "outcome_linked_or_adverse", 1.0)

    if is_high_stakes:
        return SamplingDecision("full", "high_stakes", 1.0)

    if confidence is not None and confidence < low_confidence_threshold:
        return SamplingDecision("full", "low_confidence", 1.0)

    # Routine case — probabilistic down-sampling
    if rng.random() < base_sample_rate:
        return SamplingDecision("full", "base_rate_sample", base_sample_rate)

    # Optional: still emit a minimal record at a higher rate, or skip entirely
    return SamplingDecision("minimal", "routine_minimal", base_sample_rate)


def build_medlog_record(
    model_name: str,
    model_version: str,
    inputs: dict[str, Any],
    outputs: dict[str, Any],
    sampling: SamplingDecision,
    user: Optional[str] = None,
    target: Optional[str] = None,
    artifacts: Optional[dict[str, Any]] = None,
    event_id: Optional[str] = None,
) -> dict[str, Any]:
    """Construct a MedLog-style record dictionary.

    In minimal mode, inputs and artifacts are omitted (or replaced with hashes)
    to reduce payload size.
    """
    event_id = event_id or str(uuid.uuid4())
    now = time.time()

    header = {
        "event_id": event_id,
        "timestamp": now,
        "schema_version": "medlog-1.0",
        "sampling_mode": sampling.mode,
        "sampling_reason": sampling.reason,
    }

    model = {
        "name": model_name,
        "version": model_version,
    }

    record: dict[str, Any] = {
        "header": header,
        "model": model,
        "user": user,
        "target": target,
        "outputs": outputs,
    }

    if sampling.mode == "full":
        record["inputs"] = inputs
        if artifacts:
            record["artifacts"] = artifacts
    else:
        # Minimal: store only a hash of inputs for later correlation if needed
        inputs_blob = str(sorted(inputs.items())).encode()
        record["inputs_hash"] = hashlib.sha256(inputs_blob).hexdigest()[:16]

    return record


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Simulate a low-confidence prediction on a high-stakes case
    decision = should_log(
        confidence=0.41,
        is_high_stakes=True,
        base_sample_rate=0.05,
    )
    print("Decision:", decision)

    record = build_medlog_record(
        model_name="EchoFocus-Measure",
        model_version="1.2.0",
        inputs={"lvedv": 120, "image_id": "echo-987"},
        outputs={"lvef": 0.52, "confidence": 0.41},
        sampling=decision,
        user="clinician-42",
        target="patient-abc",
    )
    print("Record keys:", list(record.keys()))
    print("Sampling mode in header:", record["header"]["sampling_mode"])
