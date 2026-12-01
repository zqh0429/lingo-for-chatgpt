# CET-4 vocabulary progress

Offer this view when a learner asks to try CET-4 vocabulary tracking. It uses 24 existing vocabulary entries selected for practice. The denominator is the sampler, and does not estimate exam-wide coverage or predict a score.

After the user requests the view, reuse their verified private workbook. Resolve the native sheet IDs and check for `CET4_Progress`. Reuse an existing compatible tab. To create it, give `tools/build_cet_progress.py` an unused native sheet ID and apply its batch once. The script produces request JSON locally and never connects to Google. Read back the 24 rows and summary counts. The tab is an optional report with no changes to the installed curriculum or learning records.

Show **practiced / 24**, then the counts for receptive success, independent productive success, items practiced with no success yet, and historical mastery. Count distinct words with valid events across placement and practice. Receptive and productive success can overlap. Historical mastery comes from the existing Knowledge formula with delayed evidence. A guessed or skipped item never adds success, and assisted/exposure events add coverage only. Reuse existing, applicable evidence. Scope summaries to this sampler.

When the learner wants to try, offer a short batch tied to the sampler. Give priority to an item with prior unsuccessful recall and introduce a few other words. Use the onboarding protocol for unassessed items while onboarding is pending. Use the daily protocol and its word boundary for normal practice. On explicit save, append through COMMIT and then reread the report. Tell the learner what changed, e.g. “covered 5 → 8; independent use 2 → 3.”

## Answering in chat

When the current chat client provides tappable answer choices that return a learner response, use single-select controls for the recognition questions. Group the choices into one submission if the control supports it. Keep question numbers stable across the controls and the free-response prompts. Keep production prompts in text or voice, and never include their answers among the choices. If the chat offers only plain text, show the same numbered choices and accept a compact reply such as `1A 2B`. Count only the learner's submitted choices, and wait for an explicit save request before writing results.

## Save this round

After giving feedback, if there are unsaved observed results and the client can return a tappable action as a learner message, show **保存本轮** (Save this round) and **暂不保存** (Skip saving). Treat selecting Save this round or typing the equivalent as explicit consent for the current batch only. A skipped action does not write records. In a plain-text client, accept the same action as text. Keep the same session and event IDs across a retry. On repeated Save, read back matching prior records and report success without appending again. After successful readback, show the updated CET progress and retire the save action for that batch.
