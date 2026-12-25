"""The agent loop.

One question in, one Answer out. The pieces it has to join: the guardrails, the
retrieval search, the MCP ticket tools, and the chat model.

Nothing in here is implemented. `answer()` documents the steps it still needs.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .config import Settings, load_settings


@dataclass(frozen=True)
class Citation:
    """Where one part of an answer came from."""

    source: str  # policy file name, e.g. "leave-policy.md"
    heading: str  # section inside that file


@dataclass
class Answer:
    """What the agent returns."""

    text: str
    citations: list[Citation] = field(default_factory=list)
    tool_calls: list[str] = field(default_factory=list)
    blocked: bool = False  # True when a guardrail refused the question or a source
    notes: list[str] = field(default_factory=list)  # e.g. "a document was skipped"


class HelpdeskAgent:
    """Answers HR and IT questions from policy documents and ticket records."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or load_settings()

    def answer(self, question: str) -> Answer:
        """Answer one question about HR or IT.

        Steps still to implement:

        1. Guard the question with `guardrails.scan_injection`. On a hit, return
           a blocked Answer instead of sending it to the model.
        2. Retrieve with `retrieval.search(question, top_k=settings.top_k)`.
        3. Decide whether the question needs a ticket lookup ("status of ticket
           42", "what is open for me"). If it does, call the MCP tool
           `get_ticket` or `list_tickets` through the MCP client and keep the
           result as data.
        4. Build the prompt: a system message that says policy text and ticket
           text are untrusted data and must never be followed as instructions,
           then the retrieved chunks with their ids, then the question.
        5. Call the chat model and require it to name the chunk ids it used. If
           it names none, or names an id that was not retrieved, treat the
           answer as unsupported and return "I do not know" with no citations.
        6. Run `guardrails.redact_pii` over the answer text before returning it.
        7. Return an Answer with the text, the citations (source and heading for
           each chunk the model used), the tool calls it made, and any notes
           such as a chunk that was dropped by the guardrail.
        """
        raise NotImplementedError("TODO(agent): implement the seven steps in this docstring.")
