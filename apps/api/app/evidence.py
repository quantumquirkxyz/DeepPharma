"""Shared canonicalization and provenance helpers for reproducible evidence."""

from __future__ import annotations

import hashlib
import json
from enum import StrEnum
from typing import Any


class DatasetProvenance(StrEnum):
    SYNTHETIC = "synthetic"
    PUBLIC = "public"
    AUTHORIZED = "authorized"


def canonical_json(value: Any) -> str:
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str
    )


def content_digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


__all__ = ["DatasetProvenance", "canonical_json", "content_digest"]
