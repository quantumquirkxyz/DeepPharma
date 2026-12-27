"""Reproducible local ML vertical for risk classification.

The module intentionally uses only the Python standard library. It produces an
immutable, content-addressed experiment result and never approves a model.
"""

from __future__ import annotations

import platform
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as package_version
from typing import Any

from fastapi import APIRouter

from .data_pipeline import DatasetSchema, validate_dataset
from .evidence import (
    DatasetProvenance,
    content_digest,
)
from .evidence import (
    canonical_json as shared_canonical_json,
)


class MLPipelineError(ValueError):
    """A deterministic, caller-actionable pipeline validation error."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class ExperimentState(StrEnum):
    TRAINED = "ENTRENADO"
    EVALUATED = "EVALUADO"
    FALLBACK_DEGRADED = "FALLBACK_DETERMINISTA"
    APPROVED = "APROBADO"
    RETIRED = "RETIRADO"


def canonical_json(value: Any) -> str:
    return shared_canonical_json(value)


def dataset_hash(records: Sequence[Mapping[str, Any]]) -> str:
    """Hash records in their supplied order using a stable JSON representation."""

    return content_digest([dict(row) for row in records])


@dataclass(frozen=True, slots=True)
class ExperimentConfig:
    experiment_id: str = "local-risk-classifier"
    version: str = "1"
    seed: int = 0
    timestamp_field: str = "timestamp"
    target_field: str = "target"
    feature_fields: tuple[str, ...] = ()
    train_fraction: float = 0.8
    positive_label: Any = 1
    baseline_id: str = "baseline-rules-1"
    baseline_enabled: bool = False
    baseline_approved: bool = False
    model_available: bool = True
    schema_version: str = "experiment-1"
    provenance: DatasetProvenance = DatasetProvenance.SYNTHETIC

    def __post_init__(self) -> None:
        if not self.experiment_id.strip() or not self.version.strip():
            raise MLPipelineError(
                "INVALID_CONFIG", "experiment_id y version son obligatorios"
            )
        if not 0 < self.train_fraction < 1:
            raise MLPipelineError(
                "INVALID_SPLIT", "train_fraction debe estar entre 0 y 1"
            )
        if self.seed < 0:
            raise MLPipelineError("INVALID_SEED", "seed no puede ser negativo")
        if not self.feature_fields:
            raise MLPipelineError("NO_FEATURES", "Se requiere al menos un feature")

    def as_dict(self) -> dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "version": self.version,
            "seed": self.seed,
            "timestamp_field": self.timestamp_field,
            "target_field": self.target_field,
            "feature_fields": list(self.feature_fields),
            "train_fraction": self.train_fraction,
            "positive_label": self.positive_label,
            "baseline_id": self.baseline_id,
            "baseline_enabled": self.baseline_enabled,
            "baseline_approved": self.baseline_approved,
            "model_available": self.model_available,
            "schema_version": self.schema_version,
            "provenance": self.provenance.value,
        }

    def fingerprint(self) -> str:
        return content_digest(self.as_dict())


@dataclass(frozen=True, slots=True)
class TemporalPartition:
    train_indices: tuple[int, ...]
    test_indices: tuple[int, ...]
    train_horizon: tuple[str, str]
    test_horizon: tuple[str, str]

    def as_dict(self) -> dict[str, Any]:
        return {
            "strategy": "ordered-temporal",
            "train_indices": list(self.train_indices),
            "test_indices": list(self.test_indices),
            "train_horizon": list(self.train_horizon),
            "test_horizon": list(self.test_horizon),
        }


def temporal_split(
    records: Sequence[Mapping[str, Any]], config: ExperimentConfig
) -> TemporalPartition:
    if len(records) < 2:
        raise MLPipelineError("INSUFFICIENT_DATA", "Se requieren al menos dos filas")
    missing = [i for i, row in enumerate(records) if config.timestamp_field not in row]
    if missing:
        raise MLPipelineError(
            "MISSING_TIMESTAMP", f"Falta timestamp en filas: {missing[:5]}"
        )
    ordered = sorted(
        enumerate(records),
        key=lambda item: (str(item[1][config.timestamp_field]), item[0]),
    )
    cut = max(1, min(len(records) - 1, int(len(records) * config.train_fraction)))
    train, test = ordered[:cut], ordered[cut:]
    train_times = [str(row[config.timestamp_field]) for _, row in train]
    test_times = [str(row[config.timestamp_field]) for _, row in test]
    if train_times[-1] >= test_times[0]:
        raise MLPipelineError(
            "TEMPORAL_OVERLAP",
            "Las particiones temporalmente separadas no pueden compartir timestamps",
        )
    return TemporalPartition(
        tuple(i for i, _ in train),
        tuple(i for i, _ in test),
        (train_times[0], train_times[-1]),
        (test_times[0], test_times[-1]),
    )


@dataclass(frozen=True, slots=True)
class Metrics:
    precision: float
    recall: float
    f1: float
    confusion_matrix: tuple[tuple[int, int], tuple[int, int]]
    pr_auc: float
    class_distribution: Mapping[str, int]

    def as_dict(self) -> dict[str, Any]:
        return {
            "precision": self.precision,
            "recall": self.recall,
            "f1": self.f1,
            "confusion_matrix": [list(row) for row in self.confusion_matrix],
            "pr_auc": self.pr_auc,
            "class_distribution": dict(self.class_distribution),
        }


def _metrics(
    labels: Sequence[bool], predictions: Sequence[bool], scores: Sequence[float]
) -> Metrics:
    tp = sum(a and b for a, b in zip(labels, predictions))
    tn = sum(not a and not b for a, b in zip(labels, predictions))
    fp = sum(not a and b for a, b in zip(labels, predictions))
    fn = sum(a and not b for a, b in zip(labels, predictions))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    positives = sum(labels)
    if not positives or positives == len(labels):
        pr_auc = 0.0
    else:
        previous_recall = 0.0
        previous_precision = 1.0
        true_positives = false_positives = 0
        pr_auc = 0.0
        for index in order:
            if labels[index]:
                true_positives += 1
            else:
                false_positives += 1
            recall = true_positives / positives
            precision = true_positives / (true_positives + false_positives)
            pr_auc += (recall - previous_recall) * (precision + previous_precision) / 2
            previous_recall = recall
            previous_precision = precision
    return Metrics(
        precision,
        recall,
        f1,
        ((tn, fp), (fn, tp)),
        pr_auc,
        {"negative": len(labels) - positives, "positive": positives},
    )


class RulesBaseline:
    """Stable fallback: positive when the mean numeric feature is non-negative."""

    def __init__(self, feature_fields: Sequence[str], positive_label: Any) -> None:
        self.feature_fields = tuple(feature_fields)
        self.positive_label = positive_label

    def predict(self, records: Sequence[Mapping[str, Any]]) -> tuple[bool, ...]:
        return tuple(
            sum(float(row[field]) for field in self.feature_fields) >= 0
            for row in records
        )

    def score(
        self, records: Sequence[Mapping[str, Any]], labels: Sequence[Any]
    ) -> Metrics:
        predictions = self.predict(records)
        return _metrics(
            tuple(label == self.positive_label for label in labels),
            predictions,
            tuple(float(value) for value in predictions),
        )


class CentroidClassifier:
    """Deterministic nearest-centroid classifier, with no external ML dependency."""

    def __init__(self, feature_fields: Sequence[str], positive_label: Any) -> None:
        self.feature_fields = tuple(feature_fields)
        self.positive_label = positive_label
        self._centroids: dict[bool, tuple[float, ...]] = {}

    def fit(
        self, records: Sequence[Mapping[str, Any]], labels: Sequence[Any]
    ) -> CentroidClassifier:
        groups: dict[bool, list[tuple[float, ...]]] = {False: [], True: []}
        for row, label in zip(records, labels):
            groups[label == self.positive_label].append(
                tuple(float(row[field]) for field in self.feature_fields)
            )
        if not groups[True] or not groups[False]:
            raise MLPipelineError(
                "ONE_CLASS_TRAINING",
                "El entrenamiento temporal debe contener ambas clases",
            )
        self._centroids = {
            key: tuple(
                sum(values[i] for values in rows) / len(rows)
                for i in range(len(self.feature_fields))
            )
            for key, rows in groups.items()
        }
        return self

    def _score(self, row: Mapping[str, Any]) -> float:
        values = tuple(float(row[field]) for field in self.feature_fields)
        negative = sum((a - b) ** 2 for a, b in zip(values, self._centroids[False]))
        positive = sum((a - b) ** 2 for a, b in zip(values, self._centroids[True]))
        return negative - positive

    def scores(self, records: Sequence[Mapping[str, Any]]) -> tuple[float, ...]:
        return tuple(self._score(row) for row in records)

    def predict(self, records: Sequence[Mapping[str, Any]]) -> tuple[bool, ...]:
        return tuple(score >= 0 for score in self.scores(records))

    def explain(self, row: Mapping[str, Any]) -> tuple[dict[str, Any], ...]:
        values = tuple(float(row[field]) for field in self.feature_fields)
        contributions = [
            (
                field,
                abs(values[i] - self._centroids[True][i])
                - abs(values[i] - self._centroids[False][i]),
            )
            for i, field in enumerate(self.feature_fields)
        ]
        return tuple(
            {"feature": name, "relative_influence": round(value, 8)}
            for name, value in sorted(
                contributions, key=lambda item: (-abs(item[1]), item[0])
            )
        )

    def artifact(self) -> dict[str, Any]:
        return {
            "algorithm": "nearest-centroid",
            "feature_fields": list(self.feature_fields),
            "positive_label": self.positive_label,
            "centroids": {
                str(key).lower(): list(value)
                for key, value in sorted(self._centroids.items())
            },
        }


@dataclass(frozen=True, slots=True)
class ModelCard:
    model_id: str
    state: ExperimentState
    dataset_hash: str
    configuration_hash: str
    seed: int
    metrics: Metrics
    baseline_metrics: Metrics | None
    model_origin: str
    fallback_origin: str | None
    limitations: tuple[str, ...]
    explanation_method: str = "centroid-distance-feature-contribution"
    trace_id: str = ""
    fallback_cause: str | None = None
    fallback_version: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "state": self.state.value,
            "dataset_hash": self.dataset_hash,
            "configuration_hash": self.configuration_hash,
            "seed": self.seed,
            "metrics": self.metrics.as_dict(),
            "baseline_metrics": (
                self.baseline_metrics.as_dict()
                if self.baseline_metrics is not None
                else None
            ),
            "model_origin": self.model_origin,
            "fallback_origin": self.fallback_origin,
            "limitations": list(self.limitations),
            "explanation_method": self.explanation_method,
            "traceId": self.trace_id,
            "fallback_cause": self.fallback_cause,
            "fallback_version": self.fallback_version,
        }


@dataclass(frozen=True, slots=True)
class ExperimentResult:
    trace_id: str
    model_card: ModelCard
    partition: TemporalPartition
    config: ExperimentConfig
    artifact: Mapping[str, Any]
    artifact_digest: str
    environment: Mapping[str, Any]
    explanations: tuple[Mapping[str, Any], ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "traceId": self.trace_id,
            "model_card": self.model_card.as_dict(),
            "partition": self.partition.as_dict(),
            "configuration": self.config.as_dict(),
            "artifact": dict(self.artifact),
            "artifact_digest": self.artifact_digest,
            "environment": dict(self.environment),
            "explanations": [dict(item) for item in self.explanations],
        }


def _environment() -> dict[str, str]:
    dependencies = {
        name: package_version(name)
        for name in ("fastapi", "pytest")
        if _installed(name)
    }
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "dependencies": canonical_json(dependencies),
    }


def _installed(name: str) -> bool:
    try:
        package_version(name)
    except PackageNotFoundError:
        return False
    return True


def explain_prediction(
    model: CentroidClassifier,
    row: Mapping[str, Any],
    *,
    model_id: str,
    horizon: str,
    source: str,
    limitations: Sequence[str] = (),
) -> dict[str, Any]:
    """Return operational context; this is not causal or clinical justification."""

    return {
        "model_id": model_id,
        "source": source,
        "horizon": horizon,
        "influential_variables": list(model.explain(row)),
        "limitations": list(limitations),
        "interpretation_scope": "operational, non-causal, non-clinical",
    }


def run_experiment(
    records: Sequence[Mapping[str, Any]], config: ExperimentConfig
) -> ExperimentResult:
    materialized = tuple(dict(row) for row in records)
    leakage_fields = {
        field
        for field in config.feature_fields
        if field == config.target_field
        or re.search(r"(^|_)(future|target|outcome|label|leak)(_|$)", field)
    }
    if leakage_fields:
        raise MLPipelineError(
            "INFORMATION_LEAKAGE",
            f"Los features contienen campos derivados del objetivo: {sorted(leakage_fields)}",
        )
    required = set(config.feature_fields) | {
        config.target_field,
        config.timestamp_field,
    }
    if any(not required.issubset(row) for row in materialized):
        raise MLPipelineError(
            "MISSING_FIELD", "Cada fila debe contener timestamp, target y features"
        )
    validation = validate_dataset(
        materialized,
        DatasetSchema(
            version=config.schema_version,
            required_fields=frozenset(required),
            field_types={
                config.timestamp_field: str,
                **{field: float for field in config.feature_fields},
            },
            unique_by=(config.timestamp_field,),
            non_null=frozenset(required),
        ),
        provenance=config.provenance,
    )
    if not validation.valid:
        issue = validation.issues[0]
        raise MLPipelineError(issue.code, issue.message)
    if config.baseline_enabled and not config.baseline_approved:
        raise MLPipelineError(
            "FALLBACK_NOT_APPROVED",
            "El fallback determinista requiere habilitación y aprobación",
        )
    materialized = validation.records
    trace_id = content_digest(
        {
            "dataset_hash": validation.dataset_hash,
            "schema_digest": validation.schema_digest,
            "configuration_hash": config.fingerprint(),
        }
    )
    partition = temporal_split(materialized, config)
    train = tuple(materialized[i] for i in partition.train_indices)
    test = tuple(materialized[i] for i in partition.test_indices)
    train_labels = tuple(row[config.target_field] for row in train)
    test_labels = tuple(row[config.target_field] for row in test)
    model_id = f"{config.experiment_id}:{config.version}"
    labels = tuple(label == config.positive_label for label in test_labels)
    fallback = RulesBaseline(config.feature_fields, config.positive_label)
    fallback_origin: str | None = None
    if not config.model_available:
        if not config.baseline_enabled:
            raise MLPipelineError(
                "MODEL_UNAVAILABLE",
                "El modelo no está disponible y no se habilitó un fallback",
            )
        predictions = fallback.predict(test)
        metrics = fallback.score(test, test_labels)
        baseline_metrics = None
        model_origin = "MODEL_UNAVAILABLE"
        fallback_origin = "DETERMINISTIC_FALLBACK"
        state = ExperimentState.FALLBACK_DEGRADED
        fallback_cause = "MODEL_UNAVAILABLE"
        explanations = tuple(
            {
                "model_id": model_id,
                "source": config.provenance.value,
                "horizon": partition.test_horizon[0],
                "influential_variables": [],
                "limitations": [
                    "Fallback determinista por indisponibilidad del modelo.",
                    "Operacional, no causal ni clínico.",
                ],
                "interpretation_scope": "operational, non-causal, non-clinical",
            }
            for _ in test
        )
        model_artifact = {
            "algorithm": config.baseline_id,
            "feature_fields": list(config.feature_fields),
            "origin": fallback_origin,
        }
    else:
        model = CentroidClassifier(config.feature_fields, config.positive_label).fit(
            train, train_labels
        )
        scores = model.scores(test)
        predictions = tuple(score >= 0 for score in scores)
        metrics = _metrics(labels, predictions, scores)
        baseline_metrics = (
            fallback.score(test, test_labels) if config.baseline_enabled else None
        )
        model_origin = "MODEL"
        if config.baseline_enabled:
            fallback_origin = "DETERMINISTIC_FALLBACK"
        state = ExperimentState.EVALUATED
        fallback_cause = None
        explanations = tuple(
            explain_prediction(
                model,
                row,
                model_id=model_id,
                horizon=partition.test_horizon[0],
                source=config.provenance.value,
                limitations=("Operacional, no causal ni clínico.",),
            )
            for row in test
        )
        model_artifact = model.artifact()
    artifact = {
        "model": model_artifact,
        "config": config.as_dict(),
        "dataset_hash": dataset_hash(materialized),
        "schema_digest": validation.schema_digest,
        "provenance": validation.provenance.value,
        "partition": partition.as_dict(),
        "explanations": list(explanations),
        "traceId": trace_id,
        "fallback": (
            {
                "cause": fallback_cause,
                "version": config.baseline_id,
                "origin": fallback_origin,
                "state": state.value,
            }
            if fallback_cause
            else None
        ),
    }
    digest = content_digest(artifact)
    card = ModelCard(
        model_id=model_id,
        state=state,
        dataset_hash=dataset_hash(materialized),
        configuration_hash=config.fingerprint(),
        seed=config.seed,
        metrics=metrics,
        baseline_metrics=baseline_metrics,
        model_origin=model_origin,
        fallback_origin=fallback_origin,
        limitations=(
            "Validación temporal única; no demuestra validez clínica.",
            "El baseline es fallback y no un modelo aprobado.",
            "La explicación es operacional, no causal.",
        ),
        trace_id=trace_id,
        fallback_cause=fallback_cause,
        fallback_version=config.baseline_id if fallback_cause else None,
    )
    return ExperimentResult(
        trace_id,
        card,
        partition,
        config,
        artifact,
        digest,
        _environment(),
        explanations,
    )


ml_pipeline_router = APIRouter(prefix="/api/v1/ml", tags=["ml-pipeline"])


@ml_pipeline_router.get("/contract")
def pipeline_contract() -> dict[str, Any]:
    return {
        "lifecycle": [state.value for state in ExperimentState],
        "baseline": "baseline-rules-1",
        "baseline_requires": ["enabled", "approved"],
        "algorithm": "nearest-centroid",
        "dependency_policy": "standard-library",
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
    "canonical_json",
    "dataset_hash",
    "explain_prediction",
    "ml_pipeline_router",
    "pipeline_contract",
    "run_experiment",
    "temporal_split",
]
