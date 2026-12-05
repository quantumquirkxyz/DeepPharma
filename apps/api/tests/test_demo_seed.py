import os

os.environ.setdefault("SECRET_KEY", "test-only-key-with-at-least-32-bytes")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import token_response
from app.database import Base
from app.demo_seed import DEMO_USERNAME, dev_mode_enabled, seed_demo_data
from app.models import (
    AlertaDesabastecimiento,
    InventarioActual,
    PrediccionRiesgo,
    Usuario,
)


@pytest.fixture
def demo_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def test_demo_seed_requires_explicit_dev_mode(monkeypatch):
    monkeypatch.delenv("DEV_MODE", raising=False)
    assert dev_mode_enabled() is False
    monkeypatch.setenv("DEV_MODE", "true")
    assert dev_mode_enabled() is True


def test_demo_seed_assigns_scope_and_populates_cu03_cu04(demo_session):
    result = seed_demo_data(demo_session, password="local-test-password")

    user = demo_session.query(Usuario).filter_by(username=DEMO_USERNAME).one()
    assert result["username"] == DEMO_USERNAME
    assert result["password"] == "local-test-password"
    assert [center.nombre for center in user.centros] == ["Centro de Salud Demo"]
    assert demo_session.query(InventarioActual).count() == 3
    assert demo_session.query(PrediccionRiesgo).count() == 3
    assert demo_session.query(AlertaDesabastecimiento).count() == 2

    # Re-running the explicit seed is safe and does not duplicate fixtures.
    second = seed_demo_data(demo_session, password="local-test-password")
    assert second["inventory_rows"] == 0
    assert second["prediction_rows"] == 0
    assert demo_session.query(InventarioActual).count() == 3


def test_demo_user_can_login_with_seeded_credentials(demo_session):
    seed_demo_data(demo_session, password="local-test-password")

    user = token_response(
        type("Form", (), {"username": DEMO_USERNAME, "password": "local-test-password"})(),
        demo_session,
    )

    assert user["token_type"] == "bearer"
    assert user["access_token"]
