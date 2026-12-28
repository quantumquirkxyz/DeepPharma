"""Evaluation stage adapters with non-clinical metrics only."""

from __future__ import annotations

from collections.abc import Sequence

from .pipeline import Metrics, _metrics


def evaluate_predictions(
    labels: Sequence[bool], predictions: Sequence[bool], scores: Sequence[float]
) -> Metrics:
    return _metrics(labels, predictions, scores)
