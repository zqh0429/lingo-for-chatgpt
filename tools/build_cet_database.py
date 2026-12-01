#!/usr/bin/env python3
"""Build a local CET-4-tagged SQLite lexicon from the pinned ECDICT CSV."""

import argparse
import csv
import hashlib
import sqlite3
from pathlib import Path

SOURCE = "https://github.com/skywind3000/ECDICT"
REVISION = "39cfb9672c0906b63569e0453c2e6abfb9ab182a"
CSV_SHA256 = "d1ecbdf9ee2b920afb6f430ca6b6bb9f559588cf0dff86e04bd255f9390843cc"


def positive_rank(text):
    return int(text) if text.isdigit() and int(text) > 0 else None


def build(source, license_path, output):
    with source.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != CSV_SHA256:
        raise ValueError(f"Expected the pinned ECDICT CSV (SHA-256 {CSV_SHA256})")
    notice = license_path.read_text(encoding="utf-8")
    if "MIT License" not in notice or "Copyright (c) 2025 Linwei" not in notice:
        raise ValueError("Pass the LICENSE from the pinned ECDICT revision")
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = []
        for row in csv.DictReader(stream):
            if "cet4" not in row["tag"].split():
                continue
            word = row["word"].strip()
            translation = row["translation"].replace(r"\n", "\n").strip()
            rows.append((word.casefold(), word, row["phonetic"].strip() or None,
                         translation, row["tag"], positive_rank(row["bnc"]),
                         positive_rank(row["frq"])))

    if not rows or any(not key or not gloss for key, _, _, gloss, *_ in rows):
        raise ValueError("A nonempty word and Chinese gloss are required")
    with output.open("xb"):
        pass
    try:
        with sqlite3.connect(output) as db:
            db.execute("PRAGMA foreign_keys = ON")
            db.executescript(Path(__file__).with_name("catalog.sql").read_text(encoding="utf-8"))
            db.execute("INSERT INTO catalog_sources VALUES (?,?,?,?,?)",
                       ("ecdict-pinned", SOURCE, REVISION, digest, notice))
            db.execute("INSERT INTO wordbooks VALUES (?,?,?,?,?)",
                       ("en", "cet4-ecdict", "CET-4 · ECDICT",
                        "ECDICT entries with the exact cet4 tag", "ecdict-pinned"))
            db.executemany("""
                INSERT INTO entries
                (language, entry_id, word, phonetic, meaning_zh, source_id, source_tags,
                 bnc_rank, coca_rank) VALUES ('en',?,?,?,?, 'ecdict-pinned',?,?,?)
            """, rows)
            db.executemany("INSERT INTO wordbook_entries VALUES ('en','cet4-ecdict',?)",
                           ((row[0],) for row in rows))
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("SQLite integrity check failed")
    except Exception:
        output.unlink()
        raise
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("license", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(f"Created {build(args.csv, args.license, args.output)} entries in {args.output}")


if __name__ == "__main__":
    main()
