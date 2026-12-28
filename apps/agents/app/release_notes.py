"""Human-review-only release-notes drafting graph.

This module deliberately contains no repository, filesystem, process, GitHub,
or release-management integration. Its only tool returns text.
"""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field


class PullRequestMetadata(BaseModel):
    """Typed, caller-supplied metadata used as the sole source of evidence."""

    model_config = ConfigDict(extra="forbid")

    repository: str = Field(min_length=1)
    number: int = Field(gt=0)
    title: str = Field(min_length=1)
    description: str = ""
    files_changed: list[str] = Field(default_factory=list)
    linked_issue: int | None = Field(default=None, gt=0)
    commits: list[str] = Field(default_factory=list)
    checks: list[str] = Field(default_factory=list)
    failed_checks: list[str] = Field(default_factory=list)
    status: str = "ready"
    trace_id: str = Field(min_length=1)
    correlation_id: str = Field(min_length=1)


class ReleaseNotesRequest(BaseModel):
    metadata: PullRequestMetadata


class ReleaseNotesState(TypedDict):
    metadata: PullRequestMetadata
    draft: str


def draft_changelog_entry(text: str) -> str:
    """Return the supplied draft text, without writing or publishing it."""

    return text


# The registry is intentionally explicit and intentionally contains one tool.
TOOL_REGISTRY = {"draft_changelog_entry": draft_changelog_entry}


def _review_reasons(metadata: PullRequestMetadata) -> list[str]:
    reasons: list[str] = []
    if not metadata.description.strip():
        reasons.append("PR description is missing.")
    if not metadata.files_changed:
        reasons.append("files changed metadata is missing.")
    if metadata.linked_issue is None:
        reasons.append("linked issue metadata is missing.")
    if not metadata.commits:
        reasons.append("commit metadata is missing.")
    if not metadata.checks:
        reasons.append("verification checks metadata is missing.")
    if metadata.failed_checks:
        reasons.append("failed checks: " + ", ".join(metadata.failed_checks) + ".")
    if metadata.status.strip().lower() not in {"ready", "merged", "closed"}:
        reasons.append(f"conflicting PR status: {metadata.status}.")
    if metadata.status.strip().lower() == "failed":
        reasons.append("PR status conflicts with release readiness.")
    return reasons


def _render_draft(metadata: PullRequestMetadata) -> str:
    reasons = _review_reasons(metadata)
    review = "REVIEW NEEDED" if reasons else "READY FOR HUMAN REVIEW"
    issue = f"#{metadata.linked_issue}" if metadata.linked_issue else "not supplied"
    files = (
        ", ".join(metadata.files_changed) if metadata.files_changed else "not supplied"
    )
    commits = ", ".join(metadata.commits) if metadata.commits else "not supplied"
    checks = ", ".join(metadata.checks) if metadata.checks else "not supplied"
    description = metadata.description.strip() or "not supplied"
    evidence = (
        "\n".join(f"- {reason}" for reason in reasons)
        if reasons
        else "- No metadata conflict detected; human approval is still required."
    )
    return (
        f"## {review}\n\n"
        f"### Changelog draft\n\n"
        f"- PR: {metadata.repository}#{metadata.number} — {metadata.title}\n"
        f"- Description: {description}\n"
        f"- Linked issue: {issue}\n"
        f"- Files changed: {files}\n"
        f"- Commits: {commits}\n"
        f"- Checks: {checks}\n\n"
        "### Evidence and limitations\n\n"
        "- Source: typed PR metadata supplied to this request.\n"
        f"- Trace: `{metadata.trace_id}`; correlation: `{metadata.correlation_id}`.\n"
        "- This is a copy/paste draft only. It does not prove deployment, "
        "clinical validity, approval, or release publication.\n"
        "- A human must verify all claims and perform any approved write outside "
        "this graph.\n\n"
        "### Review flags\n\n"
        f"{evidence}\n"
    )


def _draft_node(state: ReleaseNotesState) -> dict[str, str]:
    return {
        "draft": TOOL_REGISTRY["draft_changelog_entry"](
            _render_draft(state["metadata"])
        )
    }


def build_release_notes_graph():
    """Build a graph whose only callable tool returns draft text."""

    builder = StateGraph(ReleaseNotesState)
    builder.add_node("draft_changelog_entry", _draft_node)
    builder.add_edge(START, "draft_changelog_entry")
    builder.add_edge("draft_changelog_entry", END)
    return builder.compile()


def invoke_release_notes(metadata: PullRequestMetadata) -> str:
    result = build_release_notes_graph().invoke({"metadata": metadata, "draft": ""})
    return result["draft"]
