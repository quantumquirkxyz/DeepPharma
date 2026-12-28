import os

from fastapi import FastAPI
from fastapi.testclient import TestClient

os.environ.setdefault("SECRET_KEY", "promotion-platform-test-secret")

from app.main import app
from app.promotion_platform import (
    PromotionState,
    create_promotion_router,
    promotion_platform_enabled,
    transition_promotion,
)


def test_promotion_platform_is_disabled_by_default(monkeypatch) -> None:
    monkeypatch.delenv("PROMOTION_PLATFORM_ENABLED", raising=False)
    assert promotion_platform_enabled() is False
    assert "/api/v1/promotion/contract" not in app.openapi()["paths"]
    assert "/api/v1/promotion/proposals" not in app.openapi()["paths"]


def test_manually_enabled_contract_exposes_states_and_no_runtime_side_effects(
    monkeypatch,
) -> None:
    monkeypatch.setenv("PROMOTION_PLATFORM_ENABLED", "true")
    assert promotion_platform_enabled() is True

    enabled_app = FastAPI()
    enabled_app.include_router(create_promotion_router())
    client = TestClient(enabled_app)

    contract = client.get("/api/v1/promotion/contract")
    assert contract.status_code == 200
    assert contract.json()["default_enabled"] is False
    assert contract.json()["required_preconditions"] == [
        "model_card_ref",
        "human_approval",
    ]
    assert contract.json()["side_effects"] == {
        "model_serving": False,
        "canary_evaluation": False,
        "external_registry_publication": False,
    }

    proposal = client.post(
        "/api/v1/promotion/proposals",
        json={
            "model_id": "synthetic-risk",
            "model_version": "1",
            "model_card_ref": "docs/architecture/model-cards.md#baseline-rules-1",
            "artifact_digest": "a" * 64,
        },
        headers={"X-Trace-Id": "trace-test", "X-Correlation-Id": "correlation-test"},
    )
    assert proposal.status_code == 200
    body = proposal.json()
    assert body["state"] == "PROPOSED"
    assert body["trace_id"] == "trace-test"
    assert body["correlation_id"] == "correlation-test"
    assert body["fallback_model_id"] == "baseline-rules-1"
    assert "external_registry_publication_not_implemented" in body["hooks"]


def test_model_card_reference_is_required_for_manual_proposal() -> None:
    enabled_app = FastAPI()
    enabled_app.include_router(create_promotion_router())
    response = TestClient(enabled_app).post(
        "/api/v1/promotion/proposals",
        json={
            "model_id": "synthetic-risk",
            "model_version": "1",
            "artifact_digest": "a" * 64,
        },
    )
    assert response.status_code == 422


def test_transition_contract_allows_approval_and_rollback_only_as_declared() -> None:
    assert (
        transition_promotion(PromotionState.PROPOSED, PromotionState.APPROVED)
        is PromotionState.APPROVED
    )
    assert (
        transition_promotion(PromotionState.ACTIVE, PromotionState.ROLLED_BACK)
        is PromotionState.ROLLED_BACK
    )
