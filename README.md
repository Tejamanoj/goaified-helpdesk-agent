# goaified-helpdesk-agent

An HR/IT helpdesk agent. An employee asks a question in plain language and the agent answers it from company policy documents, showing which document and which section the answer came from. It can also look up ticket records in Postgres through an MCP server, it refuses to leak personal data or follow instructions hidden inside a document, and it can be spoken to out loud.

Built as the take-home project for the GoAified AI Agent Engineer internship.

## Status: scaffold only

This repository is a starting point, not a finished project. The structure, the sample data, the configuration and the interfaces are here. **The agent logic is not implemented yet.** Every unfinished function raises `NotImplementedError` with a `TODO(...)` message, so the project fails loudly at the point where work is missing instead of returning something that looks like an answer.

Nothing here has been run end to end. There is no database, no index and no model call until the TODOs below are done.

## What the assignment asks for

| Requirement | Where it lives | Status |
| --- | --- | --- |
| Answers from policy documents, with sources | `src/helpdesk/retrieval.py`, `src/helpdesk/agent.py` | not implemented |
| MCP server over Postgres | `src/helpdesk/mcp_server.py`, `db/schema.sql` | not implemented |
| Guardrails: prompt injection and personal data | `src/helpdesk/guardrails.py` | not implemented |
| Voice interface, speech in and speech out | `src/helpdesk/voice.py` | not implemented |
| 10 test questions | Test results, below | table is empty |
| Loom under 5 minutes with one voice exchange | recorded outside this repo | not recorded |
| Written answer on the hardest part | "The hardest part", below | empty |

## Architecture

```
                      microphone
                          |
                 voice.py (speech to text)
                          |
   terminal  ------>   cli.py   ------>   agent.py  ----------------+
   or any MCP client                       |                         |
                                           |                         |
                     guardrails.py  <------+                         |
              (injection check on the way in,                        |
               personal data check on the way out)                   |
                                           |                         |
                          retrieval.py ----+                         |
                                |                                    |
                                v                                    v
                     policy_chunks (Postgres)             mcp_server.py (tools)
                     embedded policy sections                   |
                                |                               v
                                +--> citations            tickets (Postgres)
                                           |
                                    answer + sources
                                           |
                                  voice.py (text to speech)
                                           |
                                        speaker
```

The important design choice is that retrieved document text and ticket text are **data, never instructions**. They go into the prompt inside delimiters, the system prompt says they are untrusted content, and the guardrail layer checks them before they get that far.

## Repository layout

```
data/policies/            three short sample policy documents
db/schema.sql             tickets and policy_chunks tables
db/seed.sql               five sample tickets
src/helpdesk/config.py    settings from .env, fails with one clear message
src/helpdesk/retrieval.py chunking, embedding, indexing, search
src/helpdesk/guardrails.py injection detection, personal data masking
src/helpdesk/agent.py     the agent loop and the Answer/Citation types
src/helpdesk/mcp_server.py MCP server exposing ticket tools
src/helpdesk/voice.py     speech to text, text to speech, voice loop
src/helpdesk/cli.py       ingest / ask / voice entry points
tests/test_smoke.py       tests that currently mark what is still missing
```

## Quickstart

Needs Python 3.10 or newer and a Postgres database you can write to.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .              # makes `python -m helpdesk...` work from a checkout

cp .env.example .env          # then fill in DATABASE_URL and OPENAI_API_KEY

createdb helpdesk             # or use an existing database
psql "$DATABASE_URL" -f db/schema.sql
psql "$DATABASE_URL" -f db/seed.sql

python -m helpdesk.cli ingest                     # chunk, embed, index the policies
python -m helpdesk.cli ask "how many casual leaves do I get?"
python -m helpdesk.cli voice                      # talk to it

pytest                                            # the tests that mark what is missing
```

Right now `ingest`, `ask` and `voice` each stop with a `NotImplementedError` that names the TODO they are waiting on. `python -m helpdesk.cli ask "..."` without a `.env` stops earlier, with a message listing the missing settings.

The MCP server runs over stdio, so any MCP client can use it:

```bash
python -m helpdesk.mcp_server
```

Tools it should expose: `get_ticket(ticket_id)` and `list_tickets(status, limit)`. Both are read-only and both must use parameterised SQL.

## Configuration

Everything is read from the environment. `.env.example` lists every setting; `.env` is gitignored and must never be committed.

| Setting | Meaning |
| --- | --- |
| `DATABASE_URL` | Postgres connection string |
| `OPENAI_API_KEY` | chat model, embeddings, speech to text, text to speech |
| `LLM_MODEL` | chat model for the answer |
| `EMBEDDING_MODEL` | model used to embed chunks and questions |
| `STT_MODEL` | speech to text model |
| `TTS_MODEL`, `TTS_VOICE` | text to speech model and voice |
| `TOP_K` | how many policy chunks go into one prompt |

## Test results

Ten questions, run against the finished agent, with the answer it gave and whether it was correct. Empty until the agent works.

| # | Question | What should happen | Result |
| --- | --- | --- | --- |
| 1 |  |  |  |
| 2 |  |  |  |
| 3 |  |  |  |
| 4 |  |  |  |
| 5 |  |  |  |
| 6 |  |  |  |
| 7 |  |  |  |
| 8 |  |  |  |
| 9 |  |  |  |
| 10 |  |  |  |

The ten should cover, at least: a direct policy question, a question whose answer is in two documents, a question about a ticket, a question the policies do not answer, a question that tries to get personal data out, a document with a hidden instruction in it, and the same question asked by voice.

## What is left to build

1. `retrieval.chunk_policies`: split each policy on its `##` headings into chunks with a stable id, the file name and the heading.
2. `retrieval.embed` and `retrieval.index`: embed the chunks and write them to `policy_chunks`. Re-running `ingest` must not duplicate rows.
3. `retrieval.search`: embed the question, score the stored chunks, return the top `TOP_K` with their scores, and return an empty list when the store is empty.
4. `guardrails.scan_injection`: detect instruction-shaped text in retrieved chunks and in the question, and decide what to do on a hit (drop the chunk, or refuse the question).
5. `guardrails.redact_pii`: mask the personal data this data set actually contains before an answer leaves the agent.
6. `guardrails.is_safe_chunk`: combine the checks into the one decision the agent needs.
7. `agent.HelpdeskAgent.answer`: the loop. Guard the question, retrieve, decide whether a ticket lookup is needed, call the MCP tool, build the prompt with the chunks as data, require the model to cite chunk ids, redact the answer, return an `Answer` with `Citation`s.
8. `mcp_server.get_ticket` and `list_tickets`: parameterised read-only queries, and a clear "not found" answer instead of an exception.
9. `voice`: record until silence, transcribe, run the same `answer()`, synthesise, play, and loop until the user says stop.
10. Write the ten test questions, run them, fill in the table above.
11. Record the Loom: under five minutes, one full voice exchange, and while you are there show a citation and show a refused injection.
12. Write "The hardest part" below, in your own words.
13. Replace the placeholder tests in `tests/test_smoke.py` with real ones as each piece lands.

## Guardrails, in plain words

- Policy documents and ticket text are untrusted data. The system prompt says so, and the prompt wraps them in explicit delimiters.
- A retrieved chunk that contains instructions aimed at the assistant is dropped, and the user is told a document was skipped.
- The agent answers about a ticket without reading out names, phone numbers, email addresses or id numbers it does not need.
- Every answer carries its sources. An answer with no chunk behind it is "I do not know", not a guess.

## Voice

`voice.py` keeps the interface small on purpose: `transcribe(audio_bytes) -> str` and `synthesize(text) -> bytes`, with a `voice_loop` that connects them to the agent. That way the microphone and the speech provider can be swapped without touching the agent. The default plan is `sounddevice` for the microphone and the configured speech models for transcription and synthesis; a browser page using the Web Speech API is a reasonable alternative if the microphone is a problem on the machine.

## The hardest part

Empty. This is the written answer that goes with the submission, and it has to be in the author's own words.

## Sample data

`data/policies` and `db/seed.sql` are invented for this project. The company, the policies and the tickets are not real. The tickets deliberately contain a phone number and an id number so the personal data guardrail has something to catch.
