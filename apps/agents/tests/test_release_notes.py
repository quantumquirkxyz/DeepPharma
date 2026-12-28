from __future__ import annotations

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.release_notes import (
    TOOL_REGISTRY,
    PullRequestMetadata,
    ReleaseNotesRequest,
    build_release_notes_graph,
    draft_changelog_entry,
    invoke_release_notes,
)


def _metadata(**overrides: object) -> PullRequestMetadata:
    values: dict[str, object] = {
        "repository": "quantumquirkxyz/DeepPharma",
        "number": 156,
        "title": "Add release-notes agent",
        "description": "Drafts evidence for human review.",
        "files_changed": ["apps/agents/app/release_notes.py"],
        "linked_issue": 156,
        "commits": ["abc123"],
        "checks": ["tests", "lint"],
        "trace_id": "trace-156",
        "correlation_id": "correlation-156",
    }
    values.update(overrides)
    return PullRequestMetadata.model_validate(values)


def test_graph_has_exactly_one_text_only_tool() -> None:
    assert TOOL_REGISTRY == {"draft_changelog_entry": draft_changelog_entry}
    assert draft_changelog_entry("copy this") == "copy this"
    graph = build_release_notes_graph()
    assert set(graph.nodes) == {"__start__", "draft_changelog_entry", "__end__"}


def test_complete_metadata_produces_copy_paste_draft_without_mutation() -> None:
    metadata = _metadata()
    before = metadata.model_dump()

    draft = invoke_release_notes(metadata)

    assert "READY FOR HUMAN REVIEW" in draft
    assert "quantumquirkxyz/DeepPharma#156" in draft
    assert "human approval is still required" in draft
    assert metadata.model_dump() == before
    assert "write" in draft.lower()


def test_missing_metadata_is_review_needed_and_does_not_invent_evidence() -> None:
    draft = invoke_release_notes(
        _metadata(
            description="", files_changed=[], linked_issue=None, commits=[], checks=[]
        )
    )

    assert "REVIEW NEEDED" in draft
    assert "PR description is missing." in draft
    assert "files changed metadata is missing." in draft
    assert "linked issue metadata is missing." in draft
    assert "not supplied" in draft


def test_conflicting_status_and_failed_checks_are_review_needed() -> None:
    draft = invoke_release_notes(
        _metadata(status="conflicting", failed_checks=["lint", "tests"])
    )

    assert "REVIEW NEEDED" in draft
    assert "conflicting PR status: conflicting." in draft
    assert "failed checks: lint, tests." in draft


def test_metadata_is_typed_and_rejects_unknown_fields() -> None:
    try:
        ReleaseNotesRequest.model_validate(
            {"metadata": _metadata().model_dump() | {"shell_command": "git status"}}
        )
    except ValidationError as error:
        assert "shell_command" in str(error)
    else:
        raise AssertionError("unknown metadata must be rejected")


def test_route_is_disabled_by_default_and_returns_plain_text_when_enabled(
    monkeypatch,
) -> None:
    client = TestClient(app)
    payload = {"metadata": _metadata().model_dump()}

    disabled = client.post("/api/v1/agents/release-notes", json=payload)
    assert disabled.status_code == 404

    monkeypatch.setenv("RELEASE_NOTES_AGENT_ENABLED", "true")
    enabled = client.post("/api/v1/agents/release-notes", json=payload)
    assert enabled.status_code == 200
    assert enabled.headers["content-type"].startswith("text/plain")
    assert enabled.text.startswith("## READY FOR HUMAN REVIEW")
