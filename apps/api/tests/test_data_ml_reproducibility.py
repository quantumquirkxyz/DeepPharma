from app.data_pipeline import (
    DatasetSchema,
    DatasetState,
    PreprocessConfig,
    dataset_hash,
    preprocess_dataset,
    validate_dataset,
)
from app.ml_pipeline import ExperimentConfig, ExperimentState, run_experiment

SCHEMA = DatasetSchema(
    version="inventory-1",
    required_fields=frozenset({"timestamp", "signal", "target"}),
    field_types={"timestamp": str, "signal": int, "target": int},
    unique_by=("timestamp",),
    non_null=frozenset({"timestamp", "signal", "target"}),
)


def records() -> list[dict[str, object]]:
    return [
        {"timestamp": "2026-01-01", "signal": -3, "target": 0},
        {"timestamp": "2026-01-02", "signal": -1, "target": 0},
        {"timestamp": "2026-01-03", "signal": 2, "target": 1},
        {"timestamp": "2026-01-04", "signal": 4, "target": 1},
        {"timestamp": "2026-01-05", "signal": 5, "target": 1},
    ]


def config() -> ExperimentConfig:
    return ExperimentConfig(feature_fields=("signal",), train_fraction=0.6, seed=42)


def test_validation_and_preprocessing_preserve_provenance_and_digest() -> None:
    checked = validate_dataset(records(), SCHEMA, trace_id="run-trace")
    assert checked.state is DatasetState.VALIDATED
    prepared = preprocess_dataset(checked, PreprocessConfig(version="clean-1"))
    assert prepared.source_hash == dataset_hash(checked.records)
    assert prepared.output_hash == dataset_hash(prepared.records)
    assert prepared.trace_id == "run-trace"


def test_temporal_leakage_fixture_is_rejected() -> None:
    checked = validate_dataset(records(), SCHEMA)
    rejected = preprocess_dataset(
        checked,
        PreprocessConfig(version="unsafe", leakage_fields=frozenset({"future_stock"})),
    )
    assert rejected.state is DatasetState.REJECTED
    assert rejected.error == "INFORMATION_LEAKAGE"


def test_identical_experiments_are_content_addressed_and_limited() -> None:
    first = run_experiment(records(), config())
    second = run_experiment(records(), config())
    assert first.as_dict() == second.as_dict()
    assert first.artifact_digest == second.artifact_digest
    assert first.model_card.state is ExperimentState.EVALUATED
    assert first.model_card.dataset_hash == dataset_hash(records())
    assert first.model_card.metrics.as_dict()["confusion_matrix"] == [[0, 0], [0, 2]]
    assert "no demuestra validez clínica" in " ".join(first.model_card.limitations)


def test_experiment_retains_metrics_and_non_causal_explanation_contract() -> None:
    result = run_experiment(records(), config())
    card = result.model_card
    assert {"precision", "recall", "f1", "pr_auc", "confusion_matrix"} <= set(
        card.metrics.as_dict()
    )
    assert card.baseline_metrics.as_dict()
    assert result.partition.as_dict()["strategy"] == "ordered-temporal"


def test_pipeline_contracts_are_exposed_under_versioned_api() -> None:
    from app.main import app

    paths = set(app.openapi()["paths"])
    assert "/api/v1/pipeline/load" in paths
    assert "/api/v1/ml/contract" in paths
