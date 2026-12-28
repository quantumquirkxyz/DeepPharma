"""Typed stage contracts for the ML pipeline."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Protocol, TypeVar

T = TypeVar("T")
PIPELINE_STAGES = (
    "ingestion",
    "feature_engineering",
    "training",
    "evaluation",
    "registry_publication",
    "drift_monitoring",
)


class Stage(Protocol[T]):
    def __call__(self, value: T) -> T: ...


@dataclass(frozen=True, slots=True)
class FeatureSet:
    records: tuple[Mapping[str, Any], ...]
    feature_fields: tuple[str, ...]
    digest: str


@dataclass(frozen=True, slots=True)
class TrainingArtifact:
    algorithm: str
    payload: Mapping[str, Any]


class RegistryPublisher(Protocol):
    def publish(
        self, artifact: TrainingArtifact, *, model_card: Mapping[str, Any]
    ) -> str: ...


class DriftMonitor(Protocol):
    def compare(
        self, baseline: Mapping[str, Any], observed: Mapping[str, Any]
    ) -> Mapping[str, Any]: ...


def engineer_features(
    records: Sequence[Mapping[str, Any]], feature_fields: Sequence[str], *, digest: str
) -> FeatureSet:
    """Stage boundary; feature engineering is deterministic and non-mutating."""
    return FeatureSet(
        tuple(dict(record) for record in records), tuple(feature_fields), digest
    )
