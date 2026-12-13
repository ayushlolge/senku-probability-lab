# Senku V0.1a · Acceptance scenarios

Companion to the revision 4 specification. All rows are planned tests. None has been run against the application. Use synthetic data. For each run record build, device, observed behaviour, pass/fail and evidence. These examples are disclosed fixtures and cannot be used as unseen learner tests.

## A. The maths behind the scenes

| ID | Given and action | Required observation |
|---|---|---|
| M01 | Reference N=10,000, p=1%, s=99%, f=1% | tp=99, fn=1, fp=99, tn=9,801. Alert posterior 1/2. Reverse 99/100. Joint 99/10,000 |
| M02 | Increase only prevalence to 10% | 990, 10, 90, 8,910 in canonical order. Posterior 11/12. Reverse unchanged |
| M03 | Increase only false alarms to 2% | 99, 1, 198, 9,702. True share 1/3. False share 2/3. Rejected by legacy prevalence-only contrast |
| M04 | Change both rates or change neither on a committed contrast | Reject without evidence. Explore may reset to reference |
| M05 | Set challenge k=10, 11 and 12 | 30, 33 and 36 false alerts. Above, exactly at and below 75% respectively |
| M06 | s=f=0 | No alerts. Conditional given alert is undefined. Never display zero percent for it |
| M07 | p=0 with s=99% and f=1% | Sensitivity setting remains 99%. Conditional given fraud is undefined |
| M08 | N=10, p=1/3, s=1/2, f=1/4 | tp=5/3, fn=5/3, fp=5/3, tn=5. Posterior 1/2. No premature rounding |
| M09 | Submit 1/2, 0.5 and 50% on separate identical practice tasks | Same exact numerical result. Bare 50 asks for units. 0.5% is 1/200 |
| M10 | Submit 1/0, NaN, 1+1, scientific notation or excessive text | Reject safely. No scored attempt. For 1/3 at two percent decimals accept 33.33% and reject 33.34% |

## B. What the learner experiences

| ID | Given and action | Required observation |
|---|---|---|
| L01 | Inspect and deselect all four cells, switch views and undo | No scored action until commitment. Correct groups remain unmarked |
| L02 | Choose tp over tp+fp and submit 50% | Pool, overlap and value supported. No false-alert misconception label. Offer fresh challenge when ready |
| L03 | Choose fp over tp+fp and submit 50% | Value matches and pool supported. Overlap contradicts target. Confirm meaning. Replay against M03 after prediction |
| L04 | Type 50% without selecting any groups | Numerical evidence only. Ask for a construction. Do not invent numerator |
| L05 | Predict 99%, select tp+fn as denominator | Probe reversed conditions before teaching. The number alone is insufficient |
| L06 | Predict 99%, then correctly construct 99/198 but still enter 99% | Check percent conversion. Preserve pool and overlap credit |
| L07 | Put numerator first, then denominator. Repeat in reverse order | Identical final criteria. First valid commit preserved for each |
| L08 | Select all outcomes, then use both allotted probes without resolving | At most two probes. Offer direct teaching. Changing views cannot reset the budget |
| L09 | Ask for the answer immediately | Deliver a verified explanation, tag supplied steps, allow fresh practice |
| L10 | Correct an unintended selection or voice interpretation | Preserve first record and dispute. Suppress disputed inference. No permanent cognitive label |
| L11 | Ask about a group while halfway through a draft | Resolve the correct slot, answer or clarify, restore draft and focus. Record any supplied mathematical help |
| L12 | Hit the mission target without explaining it | Record practice performance only. Ask for explanation or move on |
| L13 | Press stop during narration, close controls, receive next turn | Current speech stops. Next authorized reply speaks if enabled. Old turn cannot speak after task change |
| L14 | Deny microphone permission and enable reduced motion | Full keyboard journey available. No dependence on speech or animation completion |
| L15 | Use a 360 px screen, high zoom, keyboard and table view | Named targets, visible focus and reachable controls. No reliance on colour, drag or horizontal page scrolling |

## C. Integrity, assessment and operations

| ID | Given and action | Required observation |
|---|---|---|
| S01 | Replay same committed request after lost reply | Same receipt, one revision increment, one observation per committed criterion |
| S02 | Reuse event ID with changed request | Conflict. No second write |
| S03 | Submit concurrently from two tabs at one revision | Exactly one new revision. Other request conflicts unless identical retry |
| S04 | Send foreign session, old task, swapped slot with equal snapshot, stale overlay | Deny or discard as applicable. No scoring or rendering on wrong task |
| S05 | Simulate database failure before commit, then reopen | Previous consistent revision and no partial evidence. Retry safe |
| S06 | Restart after committed SQLite turn | Restore same public view without old speech. In-memory stage explicitly lacks restart recovery |
| S07 | Inspect prediction and contrast before commitment | No derived target in JSON, DOM, labels, canvas, queued speech, cached view or preloaded comparison |
| S08 | Enter check after solution reveal, then use back or repeat | Fresh form and neutral view. No prior solution speech, overlays, history or live feedback |
| S09 | Commit first item and reload | Same set, locked first item, no grading cue. Finish once and only then reveal results |
| S10 | Request help during check, first cancel, then confirm | Cancel preserves independence. Confirm retires the set before teaching. No independent completion |
| S11 | Exhaust fresh bank or lose prior history | Offer labelled practice or unknown exposure. No invented unseen status |
| S12 | Provider returns invalid move, times out or fabricates arithmetic | Approved fallback. No model-selected grade. Independent mode makes zero calls |
| S13 | Return for a delayed task with a different representation | Compute elapsed time, exclude exposed fixtures, preserve separate scores. Missing return is missing data |
| S14 | Delete one session after confirmation | Only owned records and linked data removed. Remaining history cannot certify deleted exposures |
| S15 | Decline transcript retention and inspect logs and database | No raw audio or free-form transcript. Preserve only allowed normalized evidence and metadata |
| S16 | Start simultaneous checks in separate tabs | No duplicate fresh item reservation for the same owner |
| S17 | Compare the consented explanation review with automated criteria | Unreviewed reasoning stays pending. Numeric success does not silently complete conceptual review |

**Release blockers.** Any incorrect mathematical result, hidden answer disclosed early, assisted success recorded as independent, cross-session mix-up, inaccessible mandatory action or lost committed evidence prevents release. A recurring control misunderstanding triggers another usability iteration.
