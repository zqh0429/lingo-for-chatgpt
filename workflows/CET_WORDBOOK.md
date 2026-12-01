# CET-4 word database

The catalog uses the exact `cet4` tag in [ECDICT](https://github.com/skywind3000/ECDICT/tree/39cfb9672c0906b63569e0453c2e6abfb9ab182a), an MIT-licensed English–Chinese dictionary. This is a reference wordbook rather than an official exam syllabus. The database stores the source revision, CSV digest, and complete upstream license in `metadata`. It contains no learner data.

To reproduce the SQLite database, obtain `ecdict.csv` and `LICENSE` from the revision above and run:

```sh
python3 tools/build_cet_database.py /path/to/ecdict.csv /path/to/LICENSE lingo-cet4.sqlite3
```

The SQLite word key is the case-folded spelling. Each record includes the source spelling, phonetic transcription if available, Chinese gloss, tags, and available BNC and COCA ranks. This data can serve as the read-only catalog for the optional `CET4_Wordbook` view. Keep the report denominator limited to the catalog and link only term-level activity supported by existing valid learner events. Label missing evidence distinctly from incorrect answers. Keep the original sample, learner IDs, and event history intact.

For a learner who wants to practice words from the catalog, select a small batch and use the normal syllabus and evidence rules. The catalog does not automatically activate all of its words in the active learning queue.

Catalog schema 2 separates dictionary entries, upstream revisions, books and book membership. See [the multilingual data model](DATA_MODEL.md). Consumers using the original `words` or `metadata` read queries retain the CET-4 scope. Rebuild into a fresh file, compare both views in both directions against the previous dictionary, and check SQLite integrity and foreign keys before replacing a distributed copy. Enable foreign keys on every writer connection.
