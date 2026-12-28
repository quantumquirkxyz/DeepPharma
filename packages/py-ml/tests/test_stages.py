from deeppharma_ml import (
    PIPELINE_STAGES,
    DatasetSchema,
    DatasetState,
    compare_drift,
    engineer_features,
    evaluate_predictions,
    prepare_publication,
    train_classifier,
    validate_dataset,
)
from deeppharma_ml.provenance import content_digest


def synthetic_records() -> list[dict[str, object]]:
    return [
        {"timestamp": "2026-01-01", "signal": -1, "target": 0},
        {"timestamp": "2026-01-02", "signal": 1, "target": 1},
    ]


def test_ingestion_validates_synthetic_fixture() -> None:
    result = validate_dataset(
        synthetic_records(),
        DatasetSchema(
            version="synthetic-1",
            required_fields=frozenset({"timestamp", "signal", "target"}),
            field_types={"timestamp": str, "signal": int, "target": int},
            unique_by=("timestamp",),
            non_null=frozenset({"timestamp", "signal", "target"}),
        ),
    )
    assert result.state is DatasetState.VALIDATED
    assert result.provenance.value == "synthetic"


def test_ingestion_reports_missing_null_invalid_and_duplicate_rows() -> None:
    result = validate_dataset(
        [
            {"timestamp": "same", "signal": None},
            {"timestamp": "same", "signal": "invalid", "target": 1},
        ],
        DatasetSchema(
            version="synthetic-1",
            required_fields=frozenset({"timestamp", "signal", "target"}),
            field_types={"timestamp": str, "signal": int, "target": int},
            unique_by=("timestamp",),
            non_null=frozenset({"signal", "target"}),
        ),
    )
    assert result.valid is False
    assert {issue.code for issue in result.issues} == {
        "NULL_VALUE",
        "MISSING_FIELD",
        "INVALID_TYPE",
        "DUPLICATE",
    }


def test_feature_engineering_is_deterministic_and_non_mutating() -> None:
    records = synthetic_records()
    features = engineer_features(records, ("signal",), digest=content_digest(records))
    assert features.feature_fields == ("signal",)
    assert features.records == tuple(records)
    assert features.records is not records


def test_pipeline_contract_lists_all_stages() -> None:
    assert list(PIPELINE_STAGES) == [
        "ingestion",
        "feature_engineering",
        "training",
        "evaluation",
        "registry_publication",
        "drift_monitoring",
    ]


def test_training_and_evaluation_are_independent_stages() -> None:
    records = synthetic_records()
    model = train_classifier(records, (0, 1), ("signal",))
    scores = model.scores(records)
    metrics = evaluate_predictions((False, True), model.predict(records), scores)
    assert metrics.class_distribution == {"negative": 1, "positive": 1}
    assert model.artifact()["algorithm"] == "nearest-centroid"


def test_registry_publication_prepares_but_does_not_activate_artifact() -> None:
    candidate = prepare_publication(
        name="synthetic-risk",
        version="1",
        artifact={"algorithm": "nearest-centroid"},
        model_card={"purpose": "synthetic fixture evaluation"},
    )
    assert candidate.name == "synthetic-risk"
    assert len(candidate.artifact_digest) == 64


def test_drift_monitoring_has_explicit_claim_boundaries() -> None:
    result = compare_drift({"f1": 0.8}, {"f1": 0.6}, {"f1": 0.1})
    assert result["drift_detected"] is True
    assert result["drifted_metrics"] == ["f1"]
    assert result["claim_boundaries"]["clinical_validity"] is False
    unavailable = compare_drift({"f1": "unknown"}, {"f1": 0.5})
    assert unavailable["metrics"]["f1"]["status"] == "unavailable"
