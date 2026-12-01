# Memory model (HLR-inspired, v0.1)

Reference: Settles & Meeder 2016, *A Trainable Spaced Repetition Model for Language Learning*, https://aclanthology.org/P16-1174/. Original HLR fits parameters to observed recall. This implementation uses independently written fixed-parameter log-count features, not a fitted reproduction.

For item i and modality m (receptive/productive), let c,f be counts of valid first independent correct/incorrect events. Assisted and exposure do not count as either. Let t0 be the last independent correct timestamp. Compute

```
h = clamp(2 ** (bias + wc * log2(1+c) + wf * log2(1+f)), 0.25, 365)
P = 2 ** (-max(0, now - t0) / h)
due = t0 - h * log2(target)
```

Dates and h in days; defaults bias=0, wc=1, wf=-0.7, target=.85. When there is no independent success, P and due are blank (unknown), not 0 or 1. Failed attempts decrease half-life but don't reset t0; this is conservative and differs from some review models. Delayed success requires >=24h from prior independent success in same modality; one valid event per session/item/skill. Historical mastery requires >=1 receptive correct, >=3 productive correct, >=1 delayed productive correct. Mastery is a historical milestone, not guaranteed current recall; keep reviewing when P falls below threshold. No calibrated probability claim. User may change retention target within (0,1), but weights are fixed in v0.1.

Priority: due mastered/foundation 2+(1-P); active/learning with no success 1.2, due 1.5+(1-P), otherwise .5; untested foundation .2; all other known non-due 0; locked 0. Eligible priority receives +.1*goal_weight (0..1) only when active/learning, untested or due. Both modalities selected independently; session groups distinct IDs. If overdue backlog large, prioritize review over introducing candidates. Slots: active_cap minus number of actual learning items (minimum 0), fill candidate slots in original curriculum order for stages <= current stage. Once practice logged, remains learning until historical mastery. No forced stage jumps. Formulas operate only within declared capacity.

Limitations: cumulative counts don't fully model recent streaks, interference or spacing; modality scores are correlated; exposure from an LLM is imperfect; no direct data fitting. Future release can fit weights on consented personal data locally or use FSRS; do not export learner data to developer by default. Evaluate calibration (Brier/log loss), delayed recall, target coverage and boundary violations before efficacy claims.
