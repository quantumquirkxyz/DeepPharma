"""Drift-monitoring stage with explicit non-clinical claim boundaries."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def compare_drift(
    baseline: Mapping[str, Any],
    observed: Mapping[str, Any],
    thresholds: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    thresholds = thresholds or {}
    metrics: dict[str, Any] = {}
    findings: list[str] = []
    for key in sorted(set(baseline) | set(observed)):
        expected, actual = baseline.get(key), observed.get(key)
        if (
            not isinstance(expected, (int, float))
            or isinstance(expected, bool)
            or not isinstance(actual, (int, float))
            or isinstance(actual, bool)
        ):
            metrics[key] = {
                "baseline": expected,
                "observed": actual,
                "status": "unavailable",
            }
            continue
        delta = float(actual) - float(expected)
        limit = float(thresholds.get(key, thresholds.get("default", 0.0)))
        drifted = abs(delta) > limit
        metrics[key] = {
            "baseline": expected,
            "observed": actual,
            "delta": delta,
            "threshold": limit,
            "drifted": drifted,
        }
        if drifted:
            findings.append(key)
    return {
        "metrics": metrics,
        "drifted_metrics": findings,
        "drift_detected": bool(findings),
        "claim_boundaries": {
            "production_availability": False,
            "clinical_validity": False,
            "institutional_performance": False,
        },
    }
