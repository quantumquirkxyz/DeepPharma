import pytest

from app.ml_pipeline import (
    ExperimentConfig,
    ExperimentState,
    MLPipelineError,
    dataset_hash,
    ml_pipeline_router,
    run_experiment,
    temporal_split,
)


def _records() -> list[dict[str, object]]:
    return [
        {"timestamp": "2026-01-01", "signal": -3, "target": 0},
        {"timestamp": "2026-01-02", "signal": -1, "target": 0},
        {"timestamp": "2026-01-03", "signal": 2, "target": 1},
        {"timestamp": "2026-01-04", "signal": 4, "target": 1},
        {"timestamp": "2026-01-05", "signal": 5, "target": 1},
    ]


def _config() -> ExperimentConfig:
    return ExperimentConfig(feature_fields=("signal",), train_fraction=0.6, seed=42)


def test_temporal_split_is_ordered_and_has_no_overlap() -> None:
    partition = temporal_split(list(reversed(_records())), _config())
    assert partition.train_indices == (4, 3, 2)
    assert set(partition.train_indices).isdisjoint(partition.test_indices)
    assert partition.train_horizon == ("2026-01-01", "2026-01-03")


def test_experiment_is_reproducible_and_content_addressed() -> None:
    first = run_experiment(_records(), _config())
    second = run_experiment(_records(), _config())
    assert first.as_dict() == second.as_dict()
    assert first.model_card.state is ExperimentState.EVALUATED
    assert first.model_card.as_dict()["state"] == "EVALUADO"
    assert first.model_card.dataset_hash == dataset_hash(_records())
    assert len(first.artifact_digest) == 64
    assert first.model_card.metrics.confusion_matrix == ((0, 0), (0, 2))


def test_result_retains_metrics_baseline_explanation_and_split() -> None:
    result = run_experiment(_records(), _config())
    card = result.model_card
    assert {
        "precision",
        "recall",
        "f1",
        "pr_auc",
        "confusion_matrix",
    } <= card.metrics.as_dict().keys()
    assert card.baseline_metrics.as_dict()
    assert card.explanation_method
    assert result.partition.as_dict()["strategy"] == "ordered-temporal"
    assert "configuration" in result.as_dict()


def test_missing_timestamp_is_rejected() -> None:
    with pytest.raises(MLPipelineError, match="timestamp"):
        temporal_split(
            [{"signal": 1, "target": 1}, {"signal": 2, "target": 1}], _config()
        )


def test_router_is_exportable_without_integrating_main() -> None:
    assert ml_pipeline_router.prefix == "/api/v1/ml"
    assert any(
        route.path == "/api/v1/ml/contract" for route in ml_pipeline_router.routes
    )
