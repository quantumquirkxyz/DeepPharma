import pytest

from app.data_pipeline import (
    DatasetProvenance,
    DatasetSchema,
    DatasetState,
    PreprocessConfig,
    dataset_hash,
    preprocess_dataset,
    validate_dataset,
)
from app.ml_pipeline import (
    ExperimentConfig,
    ExperimentState,
    MLPipelineError,
    _metrics,
    run_experiment,
    temporal_split,
)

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
    return ExperimentConfig(
        feature_fields=("signal",),
        train_fraction=0.6,
        seed=42,
        baseline_enabled=True,
        baseline_approved=True,
    )


def test_validation_and_preprocessing_preserve_provenance_and_digest() -> None:
    checked = validate_dataset(
        records(),
        SCHEMA,
        trace_id="run-trace",
        provenance=DatasetProvenance.PUBLIC,
    )
    assert checked.state is DatasetState.VALIDATED
    assert checked.provenance is DatasetProvenance.PUBLIC
    assert len(checked.schema_digest) == 64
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
    assert first.trace_id == second.trace_id
    assert first.as_dict()["traceId"] == first.trace_id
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
    assert result.explanations[0]["interpretation_scope"] == (
        "operational, non-causal, non-clinical"
    )
    assert result.as_dict()["artifact"]["schema_digest"]


def test_temporal_overlap_is_rejected_with_stable_code() -> None:
    overlapping = records()
    overlapping[3]["timestamp"] = overlapping[2]["timestamp"]
    with pytest.raises(MLPipelineError) as error:
        temporal_split(overlapping, config())
    assert error.value.code == "TEMPORAL_OVERLAP"


def test_fallback_requires_explicit_approval() -> None:
    with pytest.raises(MLPipelineError) as error:
        run_experiment(
            records(),
            ExperimentConfig(
                feature_fields=("signal",),
                train_fraction=0.6,
                baseline_enabled=True,
            ),
        )
    assert error.value.code == "FALLBACK_NOT_APPROVED"


def test_unavailable_model_returns_explicit_fallback_degradation() -> None:
    result = run_experiment(
        records(),
        ExperimentConfig(
            feature_fields=("signal",),
            train_fraction=0.6,
            baseline_enabled=True,
            baseline_approved=True,
            model_available=False,
        ),
    )
    assert result.model_card.state is ExperimentState.FALLBACK_DEGRADED
    assert result.model_card.model_origin == "MODEL_UNAVAILABLE"
    assert result.model_card.fallback_origin == "DETERMINISTIC_FALLBACK"
    assert result.model_card.fallback_cause == "MODEL_UNAVAILABLE"
    assert result.model_card.fallback_version == "baseline-rules-1"


@pytest.mark.parametrize("field", ("target", "future_stock", "outcome_label"))
def test_target_and_future_derived_features_are_rejected(field: str) -> None:
    with pytest.raises(MLPipelineError) as error:
        run_experiment(
            records(),
            ExperimentConfig(feature_fields=(field,), train_fraction=0.6),
        )
    assert error.value.code == "INFORMATION_LEAKAGE"


def test_precision_recall_area_is_not_rank_auc() -> None:
    metrics = _metrics((True, False), (False, False), (0.1, 0.9))
    assert metrics.pr_auc == pytest.approx(0.25)


def test_empty_preprocessing_result_returns_stable_failure() -> None:
    schema = DatasetSchema(
        version="nullable-1",
        required_fields=frozenset({"signal"}),
    )
    checked = validate_dataset([{"signal": None}], schema)
    result = preprocess_dataset(
        checked,
        PreprocessConfig(
            version="drop-empty", operations=("drop_nulls", "normalize_numeric")
        ),
    )
    assert result.state is DatasetState.FAILED
    assert result.error == "INSUFFICIENT_RESULT"


def test_pipeline_contracts_are_exposed_under_versioned_api() -> None:
    from app.main import app

    paths = set(app.openapi()["paths"])
    assert "/api/v1/pipeline/load" in paths
    assert "/api/v1/ml/contract" in paths
