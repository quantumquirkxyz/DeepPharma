"""Registry-publication boundary; persistence remains owned by API adapters."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .provenance import content_digest


@dataclass(frozen=True, slots=True)
class PublicationCandidate:
    name: str
    version: str
    artifact_digest: str
    model_card: Mapping[str, Any]


def prepare_publication(
    *,
    name: str,
    version: str,
    artifact: Mapping[str, Any],
    model_card: Mapping[str, Any],
) -> PublicationCandidate:
    """Prepare an immutable publication request; does not publish or activate a model."""
    return PublicationCandidate(
        name, version, content_digest(artifact), dict(model_card)
    )
