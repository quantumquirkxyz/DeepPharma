"""Training stage adapters for deterministic synthetic experiments."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .pipeline import CentroidClassifier


def train_classifier(
    records: Sequence[Mapping[str, Any]],
    labels: Sequence[Any],
    feature_fields: Sequence[str],
    positive_label: Any = 1,
) -> CentroidClassifier:
    return CentroidClassifier(feature_fields, positive_label).fit(records, labels)
