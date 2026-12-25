-- Helpdesk schema.
--   psql "$DATABASE_URL" -f db/schema.sql

CREATE TABLE IF NOT EXISTS tickets (
    ticket_id    TEXT PRIMARY KEY,
    subject      TEXT NOT NULL,
    description  TEXT NOT NULL,
    requester    TEXT NOT NULL,           -- employee name, personal data
    department   TEXT NOT NULL,
    category     TEXT NOT NULL,           -- IT, HR, Access, Facilities
    status       TEXT NOT NULL CHECK (status IN ('open', 'in_progress', 'waiting_on_user', 'resolved', 'closed')),
    priority     TEXT NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    assignee     TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS tickets_status_idx ON tickets (status, created_at DESC);

-- One row per retrievable policy section. The embedding is a plain JSON array
-- of floats so the project does not need the pgvector extension to run.
CREATE TABLE IF NOT EXISTS policy_chunks (
    chunk_id   TEXT PRIMARY KEY,
    source     TEXT NOT NULL,             -- file name, e.g. leave-policy.md
    heading    TEXT NOT NULL,             -- section the text came from
    text       TEXT NOT NULL,
    embedding  JSONB,
    indexed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS policy_chunks_source_idx ON policy_chunks (source);
