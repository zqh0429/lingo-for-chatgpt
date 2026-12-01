# State and storage contract

Authoritative workbook: one private user-owned native Google Sheet, verified ID. Six tabs; fixed capacities 300 knowledge items, 3000 event rows. All timestamps numeric spreadsheet date serials in UTC (Unix seconds / 86400 + 25569). IDs and evidence are literal strings. Never change existing IDs or sort physical Knowledge or Practice_Log rows: stable ordering matters. Filter/display elsewhere. One writer/session at a time; no database transactions or locking are provided.

| Range | Read/write rule |
|---|---|
| System!B2:B7 | installer writes version, status, actual commit and ID; runtime reads |
| System!B8:B12, B17, B19:B25 | onboarding/goal changes after user approval; validate daily_minutes>0, stage integer 0–3, active_cap 1–20, retention_target 0<r<1 |
| System!B13:B16,B18 | fixed heuristic/model/timezone/capacity; no runtime edits |
| Knowledge!A:H | immutable IDs and curriculum; G baseline and H goal_weight 0–1 can be changed only with explicit evidence/learner approval |
| Knowledge!I:P | formula-owned |
| Practice_Log!A:I | append only; do not delete/sort; correction requires explicit user approval and readback |
| Practice_Log!J:K, Memory, Daily_Queue, Dashboard | formula-owned, read-only at runtime |

`baseline`: unassessed, unknown, self_reported, verified_receptive, verified_productive. A verified placement success can support corresponding baseline but not automatically imply mastery. Self-report is distinct from tested evidence. `progress`: candidate, learning, foundation, mastered. `status`: candidate becomes active or locked; all other progress states remain allowed. Foundation and historically mastered items remain in allowed set even if their risk increases; use Daily_Queue to review them. `learning` occupies a slot once actual practice is recorded. Selected active candidates occupy remaining slots. Stage 0 support is not automatically known. If learner cannot form basic sentences yet, use native-language scaffolding and teach support items. Candidate order is physical row order (order field is documentary; never reorder after deployment). Placement test may present otherwise locked items only in explicit test mode and does not count as ordinary practice. An out-of-stage item with verified baseline can be allowed only after learner approval.

`event_id` stable e.g. `S20261201T120000Z-<random>-W001-productive`; `session_id` stable within the session; one row per item/skill per session. `outcome`: correct, incorrect, assisted, exposure. `kind`: placement or practice. A row counts only if required values valid, known item ID, first occurrence of event ID AND first occurrence of session/item/skill. Log chronological append order; if historical backfill needed, do not silently insert it; v0.1 only supports chronological evidence. `delayed_correct` computed for successful unaided retrieval at least 24 hours after previous valid success in same modality. Exposure count is nonnegative integer and never means successful recall. A failed retrieval does not reset the success timestamp; explicit correction is not a success until independently retrieved again.

At capacity warning (>=80% of log or >=240 knowledge items), tell user. At capacity stop writes, offer export and explicit upgrade plan. Do not silently extend only one formula range. Concurrent writers and duplicate install races not supported: re-read immediately before write and use stable IDs; if multiple sessions active, ask learner to finish one first. If mismatch, leave state pending and describe exact ranges rather than retrying blindly.

For the optional multilingual extension, see [DATA_MODEL.md](../workflows/DATA_MODEL.md). Read Learning_Home for cross-language navigation; All_Items and All_Events are projections. Keep each language's existing writer and its evidence rules.
