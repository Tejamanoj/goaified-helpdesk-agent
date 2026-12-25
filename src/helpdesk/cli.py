"""Command line entry points.

    python -m helpdesk.cli ingest
    python -m helpdesk.cli ask "how many casual leaves do I get?"
    python -m helpdesk.cli voice
"""

from __future__ import annotations

import argparse
import sys

from .config import ConfigError, load_settings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="helpdesk", description="HR/IT helpdesk agent")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="chunk, embed and index the policy documents")
    ingest.add_argument("--policy-dir", default="data/policies", help="folder with .md policy documents")

    ask = sub.add_parser("ask", help="ask one question and print the answer with its sources")
    ask.add_argument("question", help="the question, in quotes")

    sub.add_parser("voice", help="talk to the agent through the microphone")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        settings = load_settings()
    except ConfigError as exc:
        print(f"configuration problem:\n{exc}", file=sys.stderr)
        return 2

    try:
        if args.command == "ingest":
            from .retrieval import chunk_policies, index, load_policies

            paths = load_policies(args.policy_dir)
            print(f"found {len(paths)} policy documents in {args.policy_dir}")
            chunks = chunk_policies(paths)
            written = index(settings, chunks)
            print(f"indexed {written} chunks")
            return 0

        if args.command == "ask":
            from .agent import HelpdeskAgent

            answer = HelpdeskAgent(settings).answer(args.question)
            print(answer.text)
            if answer.citations:
                print("\nsources:")
                for citation in answer.citations:
                    print(f"  - {citation.source} / {citation.heading}")
            else:
                print("\nsources: none")
            for note in answer.notes:
                print(f"note: {note}")
            return 0 if not answer.blocked else 1

        if args.command == "voice":
            from .agent import HelpdeskAgent
            from .voice import voice_loop

            voice_loop(HelpdeskAgent(settings))
            return 0

    except NotImplementedError as exc:
        print(f"not implemented yet: {exc}", file=sys.stderr)
        return 3

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
