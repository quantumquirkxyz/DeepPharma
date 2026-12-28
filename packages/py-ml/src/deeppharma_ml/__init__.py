"""Synthetic, deterministic ML pipeline interfaces."""

from .drift import compare_drift
from .evaluation import evaluate_predictions
from .ingestion import (
    DatasetProvenance,
    DatasetSchema,
    DatasetState,
    ValidationResult,
    validate_dataset,
)
from .pipeline import (
    CentroidClassifier,
    ExperimentConfig,
    ExperimentResult,
    ExperimentState,
    Metrics,
    MLPipelineError,
    ModelCard,
    RulesBaseline,
    TemporalPartition,
    dataset_hash,
    run_experiment,
    temporal_split,
)
from .registry import PublicationCandidate, prepare_publication
from .stages import (
    PIPELINE_STAGES,
    DriftMonitor,
    FeatureSet,
    RegistryPublisher,
    Stage,
    TrainingArtifact,
    engineer_features,
)
from .training import train_classifier

__all__ = [
    "PIPELINE_STAGES",
    "CentroidClassifier",
    "DatasetProvenance",
    "DatasetSchema",
    "DatasetState",
    "DriftMonitor",
    "ExperimentConfig",
    "ExperimentResult",
    "ExperimentState",
    "FeatureSet",
    "MLPipelineError",
    "Metrics",
    "ModelCard",
    "PublicationCandidate",
    "RegistryPublisher",
    "RulesBaseline",
    "Stage",
    "TemporalPartition",
    "TrainingArtifact",
    "ValidationResult",
    "compare_drift",
    "dataset_hash",
    "engineer_features",
    "evaluate_predictions",
    "prepare_publication",
    "run_experiment",
    "temporal_split",
    "train_classifier",
    "validate_dataset",
]
