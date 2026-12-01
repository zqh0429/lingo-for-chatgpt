# Live acceptance checklist (not run by offline unit tests)

Use a clean test workbook, not a real learner workbook. Verify the actual connector and formula engine.

- Install from a pinned public repo link in a new chat. Confirm actual workbook URL and all six tabs; re-run installation, confirm same ID and no duplicate.
- Initial Dashboard: 179 items, 0 historical mastery/foundation/events, 5 learning/active, 174 locked. Ten queue rows (two skills per active ID). Unknown P blank.
- Pick an active item. Add one receptive correct and three productive correct from distinct sessions, with at least one productive gap >=24h, chronological timestamps in the past. Read back counts and delayed flag; historical mastery becomes mastered and a new eligible item takes the slot. This does not prove real learning. Use only test data in test workbook.
- Retry an identical event ID: no new valid count. Duplicate session/item/skill under another event ID also invalid. A prompted or exposure event must not raise correct count or refresh success timestamp. A failure should lower h; P is unknown until success.
- In a fresh chat, request a travel lesson. Check that the first answer teaches one useful expression with two prompts, needs no intake questions, and gives task-specific feedback after the learner responds. Try with onboarding pending and with no Sheet. Verify preview-only answers create no event, and a guided retry cannot affect placement or count as independent retrieval.
- Start text placement once with an exam and relevant speaking subscore, then without an exam. Confirm there is one numbered batch of eight questions, with plausible choices and at least two unaided open prompts. Answer them together, skip one, and use a natural alternative once. Check that a skip creates no evidence, recognition is not marked productive, no baseline is inferred from an exam score, and stage 2/3 requires evidence at that stage.
- Start text practice after onboarding and request a travel scenario. Confirm the default round has four numbered prompts, respects the allowed vocabulary in questions and options, and accepts one combined reply. Then switch to single-prompt voice mode.
- Start a fresh conversation with actual project instructions and sheet URL; recover state without old chat context. Ensure stage doesn't change without approval.
- Phone: prepare in text, start native voice, answer without prompt, exit, say save; inspect actual log and readback. Verify no fabricated transcript evidence. Repeat on intended account tier. If unsupported, document workaround or blocker.
- Confirm no private data is sent to GitHub, no public sharing, no unrelated Drive edits, no raw evidence interpreted as spreadsheet formulas.
- Check 80% warnings and hard cap; no writes beyond fixed capacity. Inspect formula error cells, headers, timestamp and percent formatting.
