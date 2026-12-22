CREATE TABLE IF NOT EXISTS works (
    work_id         TEXT PRIMARY KEY,
    canonical_title TEXT NOT NULL,
    author          TEXT NOT NULL,
    lcc_class       TEXT,
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS expressions (
    expression_id    TEXT PRIMARY KEY,
    work_id          TEXT NOT NULL REFERENCES works(work_id),
    language         TEXT NOT NULL,
    expression_type  TEXT NOT NULL CHECK (expression_type IN ('original','critical','translation','commentary')),
    translator       TEXT,
    edition_note     TEXT NOT NULL,
    license_status   TEXT NOT NULL CHECK (license_status IN ('public_domain','open_license','restricted','owned_unverified')),
    license_evidence TEXT NOT NULL,
    source_url       TEXT,
    full_text        TEXT,
    full_text_len    INTEGER,
    full_text_sha256 TEXT,
    created_at       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS passages (
    passage_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    expression_id   TEXT NOT NULL REFERENCES expressions(expression_id),
    logical_passage TEXT NOT NULL,
    body            TEXT NOT NULL,
    char_start      INTEGER NOT NULL,
    char_end        INTEGER NOT NULL,
    CHECK (char_end > char_start)
);
CREATE INDEX IF NOT EXISTS idx_passages_exp_logical ON passages(expression_id, logical_passage);

CREATE TABLE IF NOT EXISTS alignments (
    alignment_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    logical_passage      TEXT NOT NULL,
    source_expression_id TEXT NOT NULL REFERENCES expressions(expression_id),
    target_expression_id TEXT NOT NULL REFERENCES expressions(expression_id),
    confidence           REAL NOT NULL DEFAULT 1.0,
    reviewed_by          TEXT,
    UNIQUE (logical_passage, source_expression_id, target_expression_id)
);

CREATE TABLE IF NOT EXISTS topic_coordinates (
    topic_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    canonical_topic TEXT NOT NULL,
    stance         TEXT NOT NULL CHECK (stance IN ('support','oppose','neutral','unspecified')),
    urn            TEXT NOT NULL,
    target_ref     TEXT NOT NULL,
    rationale      TEXT NOT NULL,
    review_status  TEXT NOT NULL CHECK (review_status IN ('draft','approved','rejected')),
    created_at     TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_topic_approved ON topic_coordinates(review_status, canonical_topic);

CREATE TABLE IF NOT EXISTS topic_aliases (
    alias_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id   INTEGER NOT NULL REFERENCES topic_coordinates(topic_id),
    alias_text TEXT NOT NULL,
    alias_type TEXT NOT NULL CHECK (alias_type IN ('exact','keyword','question')),
    UNIQUE (topic_id, alias_text)
);
CREATE INDEX IF NOT EXISTS idx_alias_text ON topic_aliases(alias_text);

CREATE TABLE IF NOT EXISTS gap_records (
    gap_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_query  TEXT NOT NULL,
    route      TEXT NOT NULL,
    reason     TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS ingest_audits (
    audit_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id   TEXT NOT NULL,
    step       TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    action     TEXT NOT NULL,
    detail     TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS schema_meta (
    version    INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE VIRTUAL TABLE IF NOT EXISTS passages_fts USING fts5(
    body,
    content='passages',
    content_rowid='passage_id',
    tokenize='trigram'
);

CREATE TRIGGER IF NOT EXISTS passages_ai AFTER INSERT ON passages BEGIN
    INSERT INTO passages_fts(rowid, body) VALUES (new.passage_id, new.body);
END;
CREATE TRIGGER IF NOT EXISTS passages_ad AFTER DELETE ON passages BEGIN
    INSERT INTO passages_fts(passages_fts, rowid, body) VALUES ('delete', old.passage_id, old.body);
END;
CREATE TRIGGER IF NOT EXISTS passages_au AFTER UPDATE ON passages BEGIN
    INSERT INTO passages_fts(passages_fts, rowid, body) VALUES ('delete', old.passage_id, old.body);
    INSERT INTO passages_fts(rowid, body) VALUES (new.passage_id, new.body);
END;
