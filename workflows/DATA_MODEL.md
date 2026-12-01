# Multilingual learning data

Start at `Learning_Home` when present. Choose a language in B2 to see its item count, event count, resources and review links. The home defaults to English. This additive extension has its own view definitions. The installed English core keeps its original schema version, formula ranges and pinned protocol.

| Entity | Identity and source of truth | Read model |
|---|---|---|
| Dictionary entry | SQLite `entries(language, entry_id)`; glossary and pronunciation with source revision and license in `catalog_sources` | The same entry can appear in multiple wordbooks. |
| Wordbook | SQLite `wordbooks(language, book_id)` and `wordbook_entries(language, book_id, entry_id)` | A book's denominator is its own membership count. The starter sampler is a separate curriculum selection. |
| Curriculum item | `(language, item_id)`. English writes to Knowledge, legacy Japanese to JP_Items, other languages to Items_Input. | All_Items joins their layouts vertically. Reference entries become curriculum items only when selected. |
| Practice event | `(language, event_id)`. English writes to Practice_Log, legacy Japanese to JP_Practice_Log, other languages to Events_Input. | All_Events includes the original session, skill, outcome, kind and evidence. UTC timestamps display as ISO text at second precision. Raw timestamps stay in the source. |
| Progress and scheduling | Derived from the relevant learner evidence and language-specific policy. | Book views, memory and review queues retain their scope. No cross-language mastery estimate. |

## One language, many books

`Wordbook_Index` has one row per (language, resource ID). Use the same book ID as the SQLite catalog for a dictionary book. Columns A:G are language, resource ID, kind, title, covered count, member count and report tab ID. Kind is `词书` for a wordbook or `练习集` for a practice set. Counts reference their own verified report cells; store the native numeric sheet ID for the detail link. To register a book, check for its composite key, add one row to this directory, then select the language on the home page and verify the displayed counts. Do not append events when registering a book. The language list includes languages found in items, events or the directory. Extend the directory and home spill area together when adding capacity.

CET-4 (ECDICT) belongs to English. The English CET-4 starter sampler uses its own curriculum selection and appears as a practice set. For language-level vocabulary coverage across books, use distinct mapped entries in that language; adding book numerators or denominators double-counts overlaps. The home shows per-book coverage and language-level item and event counts separately.

For an existing flat home, read its original A:C values and literal formulas, inspect for custom content in the output area, and call the builder with `--upgrade-home rows.json`. The upgrade matches the old layout before replacing it. On a retry, verify the directory and selector before taking any action. Never overwrite an existing directory.

## Save and query

Bind the language, optional resource ID and physical writer when a session starts. Resolve the physical writer from verified sheet titles; the reference implementation is `tools/session_route.py`. Use Practice_Log for English. For Japanese with the complete legacy pair use JP_Practice_Log; if both legacy tables are absent, Japanese can use an installed shared pair. A partial pair requires reconciliation before writing. When adding a legacy pair later, check for Japanese rows in shared storage and reconcile their ownership before switching writers. For other languages use Events_Input with Items_Input. On save verify the bound destination still exists and matches the current routing. A home selector change affects the next session only. For English and Japanese, continue to use their established save and scheduling workflows. Never append a projection of the same event elsewhere. Read-only views do not activate vocabulary or update memory. JP_Memory is maintained by the existing Japanese workflow.

For another language, reuse Items_Input and Events_Input. Use a consistent lowercase language code and a stable item ID per sense or learning point. For items, write language, item_id, type, term, reading, meaning_zh, topic and stage in header order. Optional fields can be blank. Do not infer identity from spelling across languages. Before saving, check existing composite IDs and resolve item references within that language. A sentence-level task may have no item_id; exclude it from word progress.

For events, use the twelve All_Events columns in order. Use a stable event ID per observed attempt, session ID, UTC ISO timestamp, skill, outcome, kind and short literal evidence. Record optional exposure counts and delayed-success flags only when supported. source_valid is the source workflow's validity flag; leave it blank when no validator exists. Do not treat blank as invalid, zero, or success. Keep guided and independent evidence distinct. Retry with the original event ID and compare stored fields; conflicting payloads require reconciliation. Distinct within-lesson retests may share a session/item/skill. Only commit actual observed results after a save request. Re-read the source row and the view. Shared inputs provide storage; new language courses still need their own curriculum and review policy.

## Install on an existing workbook

1. Verify the private workbook and UTC timezone. Read native tab metadata, source headers and the supported layouts in `tools/build_learning_views.py`. The English pair is required. If Japanese is present, verify both source tabs. Optional report links are added only for existing tabs.
2. On first install, pass metadata JSON and an output path to the builder. Apply the native batch once. It adds Learning_Home, All_Items and All_Events. If those names exist, read the headers, A2 formula anchors and homepage first. Reuse compatible views and investigate incompatible names without overwriting.
3. To enable shared storage, re-read metadata and the literal formula in A2 of each view. Supply a JSON object keyed by view name containing those formulas. Include the full header arrays keyed by input tab name if shared inputs already exist. Run the builder with the updated metadata, output path and `--enable-shared anchors.json`. Apply the nonempty batch. Matching replays are no-ops. On any interrupted run, resolve current tabs and anchors before retrying.
4. Compare projected keys, item references and projected fields with each source, including original outcome, delayed flag and evidence. Compare CET metrics before/after. An empty optional field should remain empty.
5. Each projection can hold up to the sum of its input row capacities. When increasing an input's capacity, re-run the shared-capacity check to extend the view as needed. The English core requires its own coordinated formula migration before exceeding its limits.

The extension only adds input/output tabs and formulas. Older clients continue writing to the same physical source. Only public schemas and synthetic fixtures belong in Git.
