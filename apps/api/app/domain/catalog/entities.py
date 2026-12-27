from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogEntry:
    """A public catalog entry independent of persistence or HTTP schemas."""

    id: int
    name: str
