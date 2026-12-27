from dataclasses import dataclass

from app.application.catalog.use_cases import list_health_centers, list_medicines
from app.domain.catalog.entities import CatalogEntry


@dataclass
class FakeCatalogRepository:
    medicine_entries: list[CatalogEntry]
    center_entries: list[CatalogEntry]

    def medicines(self, limit: int) -> list[CatalogEntry]:
        return self.medicine_entries[:limit]

    def health_centers(self, center_ids: set[int], limit: int) -> list[CatalogEntry]:
        return [entry for entry in self.center_entries if entry.id in center_ids][
            :limit
        ]


def test_list_medicines_uses_application_repository_boundary() -> None:
    repository = FakeCatalogRepository(
        medicine_entries=[
            CatalogEntry(id=1, name="A"),
            CatalogEntry(id=2, name="B"),
        ],
        center_entries=[],
    )

    result = list_medicines(
        db=None,
        center_ids={10},
        limit=1,
        repository=repository,
    )

    assert result == [CatalogEntry(id=1, name="A")]


def test_list_health_centers_applies_authorized_center_boundary() -> None:
    repository = FakeCatalogRepository(
        medicine_entries=[],
        center_entries=[
            CatalogEntry(id=10, name="Authorized"),
            CatalogEntry(id=20, name="Denied"),
        ],
    )

    result = list_health_centers(
        db=None,
        center_ids={10},
        limit=100,
        repository=repository,
    )

    assert result == [CatalogEntry(id=10, name="Authorized")]


def test_catalog_use_case_returns_empty_without_authorized_centers() -> None:
    repository = FakeCatalogRepository(
        medicine_entries=[CatalogEntry(id=1, name="A")],
        center_entries=[CatalogEntry(id=10, name="Center")],
    )

    assert list_medicines(None, set(), 100, repository) == []
    assert list_health_centers(None, set(), 100, repository) == []
