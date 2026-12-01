PRAGMA user_version = 2;

CREATE TABLE catalog_sources (
    source_id TEXT PRIMARY KEY NOT NULL,
    url TEXT NOT NULL,
    revision TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    license_text TEXT NOT NULL,
    UNIQUE (url, revision, sha256)
);
CREATE TABLE entries (
    language TEXT NOT NULL,
    entry_id TEXT NOT NULL,
    word TEXT NOT NULL,
    phonetic TEXT,
    meaning_zh TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES catalog_sources,
    source_tags TEXT NOT NULL,
    bnc_rank INTEGER,
    coca_rank INTEGER,
    PRIMARY KEY (language, entry_id)
);
CREATE INDEX entries_bnc_rank ON entries(language, bnc_rank);
CREATE TABLE wordbooks (
    language TEXT NOT NULL,
    book_id TEXT NOT NULL,
    title TEXT NOT NULL,
    selection TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES catalog_sources,
    PRIMARY KEY (language, book_id)
);
CREATE TABLE wordbook_entries (
    language TEXT NOT NULL,
    book_id TEXT NOT NULL,
    entry_id TEXT NOT NULL,
    PRIMARY KEY (language, book_id, entry_id),
    FOREIGN KEY (language, book_id) REFERENCES wordbooks,
    FOREIGN KEY (language, entry_id) REFERENCES entries
);
CREATE INDEX entry_books ON wordbook_entries(language, entry_id);

-- Keep the published v1 read interface scoped to the original book.
CREATE VIEW words AS
SELECT e.entry_id AS word_id, e.word, e.phonetic, e.meaning_zh,
       e.source_tags, e.bnc_rank, e.coca_rank
FROM wordbook_entries m JOIN entries e USING (language, entry_id)
WHERE m.language = 'en' AND m.book_id = 'cet4-ecdict';

CREATE VIEW metadata AS
WITH book AS (
    SELECT * FROM wordbooks JOIN catalog_sources USING (source_id)
    WHERE language = 'en' AND book_id = 'cet4-ecdict'
)
SELECT 'source' AS key, url AS value FROM book
UNION ALL SELECT 'source_revision', revision FROM book
UNION ALL SELECT 'source_csv_sha256', sha256 FROM book
UNION ALL SELECT 'source_license', license_text FROM book
UNION ALL SELECT 'selection', selection FROM book
UNION ALL SELECT 'word_count', CAST(count(*) AS TEXT) FROM words;
