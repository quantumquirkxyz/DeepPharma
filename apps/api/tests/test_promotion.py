"""Append-only promotion audit fixtures for issue #69."""

from __future__ import annotations

import pytest

from app.promotion import (
    PromotionAuditRecorder,
    PromotionEvent,
    _append_event,
    calculate_promotion_event_hash,
)


def test_append_event_records_required_fields():
    recorder = PromotionAuditRecorder()
    event = _append_event(
        recorder,
        actor="admin.1",
        action="disable",
        scope="ml.model.risk",
        outcome="ok",
        trace_id="trace-promotion-1",
        reason="kill switch activation",
    )
    assert event.actor == "admin.1"
    assert event.action == "disable"
    assert event.scope == "ml.model.risk"
    assert event.outcome == "ok"
    assert event.trace_id == "trace-promotion-1"
    assert event.reason == "kill switch activation"
    assert event.timestamp
    assert event.integrity_hash


def test_append_event_returns_chained_hash():
    recorder = PromotionAuditRecorder()
    first = _append_event(
        recorder,
        actor="a",
        action="enable",
        scope="s",
        outcome="ok",
        trace_id="t1",
    )
    second = _append_event(
        recorder,
        actor="a",
        action="disable",
        scope="s",
        outcome="ok",
        trace_id="t2",
    )
    assert second.previous_hash == first.integrity_hash
    assert len(recorder) == 2


def test_calculate_promotion_event_hash_is_deterministic():
    event = PromotionEvent(
        actor="a",
        action="enable",
        scope="s",
        outcome="ok",
        trace_id="t",
        previous_hash="prev",
    )
    assert calculate_promotion_event_hash(event) == calculate_promotion_event_hash(
        event
    )
    mutated = PromotionEvent(
        actor="a",
        action="enable",
        scope="s",
        outcome="denied",
        trace_id="t",
        previous_hash="prev",
    )
    assert calculate_promotion_event_hash(mutated) != calculate_promotion_event_hash(
        event
    )


def test_recorder_rejects_mutation():
    recorder = PromotionAuditRecorder()
    _append_event(
        recorder, actor="a", action="enable", scope="s", outcome="ok", trace_id="t"
    )
    with pytest.raises(RuntimeError):
        recorder.clear()
    with pytest.raises(AttributeError):
        recorder.events[0].actor = "changed"


def test_verify_chain_detects_tampering():
    recorder = PromotionAuditRecorder()
    _append_event(
        recorder, actor="a", action="enable", scope="s", outcome="ok", trace_id="t1"
    )
    _append_event(
        recorder, actor="a", action="disable", scope="s", outcome="ok", trace_id="t2"
    )
    assert recorder.verify_chain() is True
    tampered = PromotionEvent(
        actor="a",
        action="enable",
        scope="s",
        outcome="tampered",
        trace_id="t1",
        previous_hash=None,
        integrity_hash=recorder._events[0].integrity_hash,
    )
    recorder._events[0] = tampered
    assert recorder.verify_chain() is False
