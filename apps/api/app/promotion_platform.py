"""Feature-flagged promotion-platform contract scaffolding.

This module deliberately prepares contract responses only. It does not serve
models, evaluate canaries, publish to a registry, persist proposals, or mutate
runtime model state.
"""

from __future__ import annotations

import os
from enum import StrEnum
from uuid import uuid4

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field


class PromotionState(StrEnum):
    PROPOSED = "PROPOSED"
    APPROVED = "APPROVED"
    PROMOTING = "PROMOTING"
    ACTIVE = "ACTIVE"
    ROLLED_BACK = "ROLLED_BACK"
    REJECTED = "REJECTED"


PROMOTION_TRANSITIONS: dict[PromotionState, tuple[PromotionState, ...]] = {
    PromotionState.PROPOSED: (PromotionState.APPROVED, PromotionState.REJECTED),
    PromotionState.APPROVED: (
        PromotionState.PROMOTING,
        PromotionState.REJECTED,
    ),
    PromotionState.PROMOTING: (PromotionState.ACTIVE, PromotionState.ROLLED_BACK),
    PromotionState.ACTIVE: (PromotionState.ROLLED_BACK,),
    PromotionState.ROLLED_BACK: (),
    PromotionState.REJECTED: (),
}


class PromotionRequest(BaseModel):
    model_id: str = Field(min_length=1)
    model_version: str = Field(min_length=1)
    model_card_ref: str = Field(
        min_length=1,
        description="Required model-card reference before future promotion.",
    )
    artifact_digest: str = Field(min_length=1)
    trace_id: str | None = None
    correlation_id: str | None = None
    fallback_model_id: str = "baseline-rules-1"
    rollback_target: str = "baseline-rules-1"


class PromotionProposal(BaseModel):
    proposal_id: str
    state: PromotionState
    model_id: str
    model_version: str
    model_card_ref: str
    artifact_digest: str
    trace_id: str
    correlation_id: str
    fallback_model_id: str
    rollback_target: str
    hooks: tuple[str, ...] = (
        "human_approval_required",
        "canary_evaluation_not_implemented",
        "external_registry_publication_not_implemented",
        "rollback_to_fallback",
    )


def promotion_platform_enabled() -> bool:
    """Return whether the opt-in contract routes may be mounted."""

    return os.getenv("PROMOTION_PLATFORM_ENABLED", "").lower() in {
        "1",
        "true",
        "yes",
    }


def transition_promotion(
    current: PromotionState, target: PromotionState
) -> PromotionState:
    """Validate a future lifecycle transition without executing it."""

    if target not in PROMOTION_TRANSITIONS[current]:
        raise ValueError(f"Invalid promotion transition: {current} -> {target}")
    return target


def create_promotion_proposal(
    payload: PromotionRequest, *, trace_id: str, correlation_id: str
) -> PromotionProposal:
    """Create an in-memory proposal contract; no promotion side effect occurs."""

    return PromotionProposal(
        proposal_id=str(uuid4()),
        state=PromotionState.PROPOSED,
        model_id=payload.model_id,
        model_version=payload.model_version,
        model_card_ref=payload.model_card_ref,
        artifact_digest=payload.artifact_digest,
        trace_id=payload.trace_id or trace_id,
        correlation_id=payload.correlation_id or correlation_id,
        fallback_model_id=payload.fallback_model_id,
        rollback_target=payload.rollback_target,
    )


def create_promotion_router() -> APIRouter:
    router = APIRouter(prefix="/api/v1/promotion", tags=["promotion-platform"])

    @router.get("/contract")
    def promotion_contract() -> dict[str, object]:
        return {
            "feature_flag": "PROMOTION_PLATFORM_ENABLED",
            "default_enabled": False,
            "states": [state.value for state in PromotionState],
            "transitions": {
                state.value: [target.value for target in targets]
                for state, targets in PROMOTION_TRANSITIONS.items()
            },
            "required_preconditions": ["model_card_ref", "human_approval"],
            "side_effects": {
                "model_serving": False,
                "canary_evaluation": False,
                "external_registry_publication": False,
            },
        }

    @router.post("/proposals", response_model=PromotionProposal)
    def propose_promotion(
        payload: PromotionRequest, request: Request
    ) -> PromotionProposal:
        trace_id = getattr(
            request.state, "trace_id", request.headers.get("X-Trace-Id", str(uuid4()))
        )
        correlation_id = getattr(
            request.state,
            "correlation_id",
            request.headers.get("X-Correlation-Id", str(uuid4())),
        )
        return create_promotion_proposal(
            payload,
            trace_id=trace_id,
            correlation_id=correlation_id,
        )

    return router
