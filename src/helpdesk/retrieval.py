"""Retrieval over the policy documents.

The idea: split each policy document into chunks, embed each chunk, store the
chunks and their vectors in Postgres, and at question time embed the question
and return the closest chunks with their source file and heading so the answer
can cite them.

What is written: the data classes, the file loading, and the function
signatures. What is not written: chunking, embedding, indexing and search.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import Settings

DEFAULT_POLICY_DIR = Path("data/policies")


@dataclass(frozen=True)
class Chunk:
    """One retrievable piece of a policy document."""

    chunk_id: str
    source: str  # file name, e.g. "leave-policy.md"
    heading: str  # section the text came from
    text: str


@dataclass(frozen=True)
class Retrieved:
    """A chunk returned for a question, with its similarity score."""

    chunk: Chunk
    score: float


def load_policies(policy_dir: str | Path = DEFAULT_POLICY_DIR) -> list[Path]:
    """Return the markdown policy documents in a directory, sorted by name."""
    directory = Path(policy_dir)
    if not directory.is_dir():
        raise FileNotFoundError(f"policy directory not found: {directory}")
    paths = sorted(directory.glob("*.md"))
    if not paths:
        raise FileNotFoundError(f"no .md policy documents in {directory}")
    return paths


def chunk_policies(paths: list[Path]) -> list[Chunk]:
    """Split documents into chunks.

    TODO(chunking): read each document, split it on its "##" headings, and give
    every chunk a stable chunk_id (for example "<file>#<n>"), the file name, the
    heading text and the section body. Keep chunks small enough to fit several
    in one prompt (roughly 500-800 characters is a reasonable start), and do not
    split a section in a way that separates a rule from its exception.
    """
    raise NotImplementedError("TODO(chunking): split the policy documents into chunks.")


def embed(texts: list[str]) -> list[list[float]]:
    """Turn text into vectors with the configured embedding model.

    TODO(embedding): call the embeddings API with settings.embedding_model and
    return one vector per input string, in the same order. Handle the empty list
    case without making a request.
    """
    raise NotImplementedError("TODO(embedding): call the embedding model for these texts.")


def index(settings: Settings, chunks: list[Chunk]) -> int:
    """Embed the chunks and write them to the policy_chunks table.

    TODO(index): embed every chunk text, upsert one row per chunk into
    policy_chunks (chunk_id, source, heading, text, embedding as JSONB), and
    return the number of rows written. Make re-running this safe: re-indexing
    the same documents must not duplicate rows.
    """
    raise NotImplementedError("TODO(index): write the embedded chunks to Postgres.")


def search(settings: Settings, question: str, top_k: int | None = None) -> list[Retrieved]:
    """Return the chunks most relevant to a question, best first.

    TODO(search): embed the question, compare it against the stored chunk
    vectors (cosine similarity is fine; numpy is in requirements.txt), and
    return the top k as Retrieved objects. Return an empty list when the store
    has no chunks. If the best score is very low, the agent should say it does
    not know rather than answering from a weak match, so return the score.
    """
    raise NotImplementedError("TODO(search): score the stored chunks against the question.")
