from importlib.metadata import PackageNotFoundError

import pytest
from deeppharma_ml.pipeline import (
    CentroidClassifier,
    ExperimentConfig,
    ExperimentState,
    MLPipelineError,
    RulesBaseline,
    _metrics,
    explain_prediction,
    run_experiment,
    temporal_split,
)


def records() -> list[dict[str, object]]:
    return [
        {"timestamp": "2026-01-01", "signal": -3, "target": 0},
        {"timestamp": "2026-01-02", "signal": -1, "target": 0},
        {"timestamp": "2026-01-03", "signal": 2, "target": 1},
        {"timestamp": "2026-01-04", "signal": 4, "target": 1},
        {"timestamp": "2026-01-05", "signal": 5, "target": 1},
    ]


def config(**overrides: object) -> ExperimentConfig:
    values: dict[str, object] = {
        "feature_fields": ("signal",),
        "train_fraction": 0.6,
        "seed": 42,
        "baseline_enabled": True,
        "baseline_approved": True,
    }
    values.update(overrides)
    return ExperimentConfig(**values)


def test_config_split_classifier_and_metrics_contracts() -> None:
    experiment = config()
    assert experiment.fingerprint()
    partition = temporal_split(records(), experiment)
    assert partition.as_dict()["strategy"] == "ordered-temporal"

    model = CentroidClassifier(("signal",), 1).fit(records()[:4], (0, 0, 1, 1))
    assert model.predict(records()[-2:]) == (True, True)
    assert model.scores(records()[-2:])
    assert model.explain(records()[2])[0]["feature"] == "signal"
    assert model.artifact()["algorithm"] == "nearest-centroid"

    baseline = RulesBaseline(("signal",), 1)
    assert baseline.predict(records()[:2]) == (False, False)
    assert baseline.score(records()[:2], (0, 0)).class_distribution == {
        "negative": 2,
        "positive": 0,
    }
    assert _metrics((True, False), (True, False), (0.9, 0.1)).f1 == 1.0


@pytest.mark.parametrize(
    ("kwargs", "code"),
    [
        ({"experiment_id": " "}, "INVALID_CONFIG"),
        ({"train_fraction": 0}, "INVALID_SPLIT"),
        ({"seed": -1}, "INVALID_SEED"),
        ({"feature_fields": ()}, "NO_FEATURES"),
    ],
)
def test_invalid_configuration_has_stable_error_code(
    kwargs: dict[str, object], code: str
) -> None:
    with pytest.raises(MLPipelineError) as error:
        config(**kwargs)
    assert error.value.code == code


def test_temporal_split_rejects_small_and_malformed_inputs() -> None:
    with pytest.raises(MLPipelineError, match="dos filas"):
        temporal_split(records()[:1], config())
    with pytest.raises(MLPipelineError) as error:
        temporal_split([{"signal": 1, "target": 0}], config())
    assert error.value.code == "INSUFFICIENT_DATA"

    malformed = records()
    del malformed[0]["timestamp"]
    with pytest.raises(MLPipelineError) as error:
        temporal_split(malformed, config())
    assert error.value.code == "MISSING_TIMESTAMP"


def test_run_experiment_is_reproducible_and_contains_non_clinical_limits() -> None:
    first = run_experiment(records(), config())
    second = run_experiment(records(), config())
    assert first.as_dict() == second.as_dict()
    assert first.model_card.state is ExperimentState.EVALUATED
    assert first.model_card.baseline_metrics is not None
    assert "no demuestra validez clínica" in " ".join(first.model_card.limitations)
    assert first.explanations[0]["interpretation_scope"] == (
        "operational, non-causal, non-clinical"
    )
    assert first.as_dict()["environment"]["python"]


def test_run_experiment_rejects_leakage_missing_fields_and_invalid_data() -> None:
    for field in ("target", "future_stock", "outcome_label"):
        with pytest.raises(MLPipelineError) as error:
            run_experiment(records(), config(feature_fields=(field,)))
        assert error.value.code == "INFORMATION_LEAKAGE"

    with pytest.raises(MLPipelineError) as error:
        run_experiment([{"timestamp": "2026-01-01", "target": 0}], config())
    assert error.value.code == "MISSING_FIELD"

    invalid = records()
    invalid[0]["signal"] = "not numeric"
    with pytest.raises(MLPipelineError) as error:
        run_experiment(invalid, config())
    assert error.value.code == "INVALID_TYPE"


def test_baseline_is_explicitly_approval_gated_and_model_fallback_is_degraded() -> None:
    with pytest.raises(MLPipelineError) as error:
        run_experiment(records(), config(baseline_approved=False))
    assert error.value.code == "FALLBACK_NOT_APPROVED"

    with pytest.raises(MLPipelineError) as error:
        run_experiment(records(), config(baseline_enabled=False, model_available=False))
    assert error.value.code == "MODEL_UNAVAILABLE"

    result = run_experiment(
        records(),
        config(model_available=False),
    )
    assert result.model_card.state is ExperimentState.FALLBACK_DEGRADED
    assert result.model_card.fallback_origin == "DETERMINISTIC_FALLBACK"
    assert result.model_card.fallback_cause == "MODEL_UNAVAILABLE"
    assert result.model_card.fallback_version == "baseline-rules-1"
    assert result.artifact["fallback"]["state"] == "FALLBACK_DETERMINISTA"


def test_temporal_overlap_and_one_class_training_are_rejected() -> None:
    overlapping = records()
    overlapping[3]["timestamp"] = overlapping[2]["timestamp"]
    with pytest.raises(MLPipelineError) as error:
        temporal_split(overlapping, config())
    assert error.value.code == "TEMPORAL_OVERLAP"

    with pytest.raises(MLPipelineError) as error:
        CentroidClassifier(("signal",), 1).fit(records()[:2], (0, 0))
    assert error.value.code == "ONE_CLASS_TRAINING"


def test_explanation_contract_is_operational_only() -> None:
    model = CentroidClassifier(("signal",), 1).fit(records()[:4], (0, 0, 1, 1))
    explanation = explain_prediction(
        model,
        records()[2],
        model_id="synthetic-risk:1",
        horizon="2026-01-03",
        source="synthetic",
        limitations=("fixture only",),
    )
    assert explanation["model_id"] == "synthetic-risk:1"
    assert (
        explanation["interpretation_scope"] == "operational, non-causal, non-clinical"
    )


def test_environment_omits_uninstalled_optional_dependency(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from deeppharma_ml import pipeline

    def missing_package(name: str) -> str:
        if name == "pytest":
            raise PackageNotFoundError(name)
        return "1.0"

    monkeypatch.setattr(pipeline, "package_version", missing_package)
    assert "pytest" not in pipeline._environment()["dependencies"]
