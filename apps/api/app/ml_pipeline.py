"""Compatibility API boundary for the staged ``deeppharma_ml`` package.

Pure pipeline orchestration lives in ``packages/py-ml``. This module retains the
existing API import and contract route without coupling the ML package to
FastAPI or the API application's persistence layer.
"""

from __future__ import annotations

from typing import Any

from deeppharma_ml.pipeline import (
    CentroidClassifier,
    ExperimentConfig,
    ExperimentResult,
    ExperimentState,
    Metrics,
    MLPipelineError,
    ModelCard,
    RulesBaseline,
    TemporalPartition,
    _metrics,
    canonical_json,
    dataset_hash,
    explain_prediction,
    run_experiment,
    temporal_split,
)
from deeppharma_ml.stages import PIPELINE_STAGES
from fastapi import APIRouter

ml_pipeline_router = APIRouter(prefix="/api/v1/ml", tags=["ml-pipeline"])


@ml_pipeline_router.get("/contract")
def pipeline_contract() -> dict[str, Any]:
    return {
        "lifecycle": [state.value for state in ExperimentState],
        "baseline": "baseline-rules-1",
        "baseline_requires": ["enabled", "approved"],
        "algorithm": "nearest-centroid",
        "dependency_policy": "standard-library",
        "stages": list(PIPELINE_STAGES),
        "provenance": "synthetic-fixtures-only",
    }


__all__ = [
    "CentroidClassifier",
    "ExperimentConfig",
    "ExperimentResult",
    "ExperimentState",
    "MLPipelineError",
    "Metrics",
    "ModelCard",
    "RulesBaseline",
    "TemporalPartition",
    "_metrics",
    "canonical_json",
    "dataset_hash",
    "explain_prediction",
    "ml_pipeline_router",
    "pipeline_contract",
    "run_experiment",
    "temporal_split",
]
