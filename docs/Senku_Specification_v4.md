# Senku Probability Lab · Product and engineering specification

**Revision 4.0 · 13 December 2026 · Proposed implementation baseline for V0.1a**

Owner — Ayush · Audience — product, teaching, engineering and evaluation

Deliverable — design only. No application change, deployment or learner study is implied.

## Decision in one page

Build a single shared mathematical workspace in which a learner can make a claim, express it with mathematical objects, test it in a changed world, repair it, and later use the idea without the workspace. The teacher can interrupt with a useful question, demonstrate a step on request and hand back control. A learner can interrupt the teacher just as easily.

**First product test.** Two learners both type 50%. One counts genuine alerts. The other counts false alerts. Senku must preserve the identity of each chosen group, respect a learner who says the selection was accidental, and choose a useful next move. Later both learners face a fresh problem without hints. If the product cannot distinguish those journeys, adding more subjects or a more fluent voice will conceal the problem.

| Decision | Default for the first release | Revisit when |
|---|---|---|
| Audience | One consenting adult undergraduate per local installation, English, basic percentages, desktop first and touch usable | Before collecting multi-user data |
| Subject | Conditional probability and Bayes, synthetic detector plus fresh non-detector tasks | Independent transfer and teacher usability reviewed |
| Experience | One persistent board, short contextual dialogue, editable voice and keyboard parity | Learners repeatedly need another representation |
| Teaching | Reviewed deterministic moves, explicit uncertainty, immediate worked example on request | Unsupported questions demonstrably block learning |
| Architecture | Single FastAPI process, Python 3.11+, Pydantic v2, Fraction, browser JS modules, SVG/Canvas plus HTML, SQLite | A measured constraint justifies a change |
| Assessment | Separate independent checks and later review, no model calls or answer-bearing scenes | Supervised pilot has a privacy and security design |
| Success | Independent construction and explanation on unfamiliar delayed tasks | Compare with an equally clear worked lesson |
| Exclusions | Public service, login, textbook ingestion, model training, realtime duplex voice, full syllabus, universal renderer | Separate product decisions |

**Source and authority.** The supplied Senku Master Project Context, Part I §§1–12 and A03/A04 handoff describe package 0.1.0a4. V3 supplies the teaching priorities. The Two 50s design study supplies a new false-alarm experiment. This revision proposes how to reconcile them. It keeps decisions D01–D07. Historical estimates, the 38 reported passing tests and repository names below remain unverified because the ZIP could not be downloaded for inspection. At baseline review, document deviations before changing contracts. All new routes, fields, thresholds and behaviours below are proposed.

**Reading guide.** §§1–4 define what the learner sees. §§5–9 define mathematics, services, contracts and storage. §§10–13 cover assessment, operations, validation and release. The companion scenario matrix supplies named examples for review and later testing.

## 1. Experience contract

### 1.1 The screen

The board occupies the largest continuous area. A short line above it states the live question in ordinary words. A pinned assumption strip names population, prevalence, detection rate and false alarm rate, with locks on fixed inputs. The main scene shows the detector, groups or table as the task requires. A narrow comparison drawer opens only when needed. At the bottom, one teacher turn, a text field, microphone, speaker, stop, repeat and an obvious next action. History and learning evidence open on demand. No dashboard competes with the lesson.

| Area | Learner can | Senku can | Constraint |
|---|---|---|---|
| Board | Inspect, select, drag, use keyboard, undo drafts, reset view | Point to permitted objects, filter, replay and change scale | Teaching overlays never overwrite the learner’s original selection |
| Fraction | Assign named groups to numerator and denominator in either order | Echo the rule and ask which question it answers | No automatic completion of the missing group |
| Dialogue | Ask, interrupt, disagree, request a worked example, resume | Speak one short idea and offer control | Preserve draft, focus and task when interrupted |
| Comparison | Pin a world and predict a change | Display aligned before and after groups following commitment | Label which variable moved and which stayed fixed |
| Evidence | Review what was done alone or with help and dispute a record | Suggest a next activity with its reason | No personality label or ungrounded mastery score |

On phones, stack the views and keep the reference label visible. Provide a 360 px layout without horizontal page scrolling, large touch targets, keyboard-visible focus, pattern and text as well as colour, a table equivalent, reduced motion, and a quiet live region for final scene changes. The keyboard alternative is select a group, then choose its destination. All drag operations have this equivalent. Keep group order and identity stable when switching views. A normalized tray explicitly names its denominator. Dot sizes describe the scale within a view. Never compare mismatched scales without labels. Schematic paths show routes only.

### 1.2 First complete teaching episode

1. **Invite a claim.** “A detector flags a payment. How sure are you it’s fraud?” Show the stated rates. Let the learner estimate, use the experiment directly or request a demonstration. Confidence and explanation are optional. Skipping is unknown evidence.
2. **Build the population.** On run, animate the routing of example markers. Reveal the four expected counts simultaneously with the accessible table. Let the learner inspect any group freely. Ask “Which payments could this alert have come from?”
3. **Build a rule.** Learner places named groups above and below a line. The board echoes “fraud alerts out of all alerts” when that is what the learner selected. It echoes other selections just as faithfully. Show authored labels without correctness styling. Commit both sets together or one at a time. Ask for the numeric result separately before displaying any computed quotient.
4. **Respond to the evidence.** If both 99s are ambiguous, ask which group the learner meant. If they knowingly chose false alerts, preserve their rule and change the false alarm rate. If the pool is wrong instead, compare the two reference populations. If only conversion is wrong, freeze the correct construction and work on units.
5. **Return control.** “Can you change just the false alarms until three out of every four alerts are real?” Allow manipulation. Ask why the threshold works. Completing the slider challenge is practice.
6. **Connect representations.** Let the learner place the same groups in a blank table. During teaching, show how each group becomes a term in the formula. On request, pause and replay the mapping. Fade prefilled cells in a fresh instance.
7. **Transfer and review.** Close the teaching board before a separate check. Offer a fresh rate-only problem and a changed conditioning problem. After the complete set is submitted, show a concise record of independent and supplied steps. Offer a different delayed task on return.

These are available moves. A fluent learner can jump directly to a fresh check. A beginner can watch one worked example before a comparison. The product should reward neither speed nor extra dialogue.

### 1.3 Sample interruption

**Learner** — “Why did those orange ones come back?”

**Senku** — “Do you mean the legitimate payments that triggered the detector?” The referenced tray gets a neutral outline only if permitted.

**Learner** — “Yes. I thought we removed them.”

**Senku** — “We removed transactions without an alert. These had an alert. Would you like to replay just their path?”

**Action** — On consent, replay the legitimate-to-flagged route, preserve the original draft, record assistance for the pool criterion and return focus to the learner’s last control. A new independent check needs a fresh item.

If there are two plausible referents, request a selection. If the question is unsupported, say so briefly and offer the known options. No arbitrary scene generation. In the first build, authored intents cover “why this group”, “what changed”, “repeat”, “show one step”, “show the solution”, “let me try” and “I meant something else”.

## 2. State, workflow and ownership

Keep three concepts distinct. **Mode** sets the help policy. **Phase** describes the teaching move. **View** describes a visual representation. Switching from dots to a table does not advance the lesson. Existing phases remain predict, construct, teach, contrast, explore, transfer and review. Practice uses mode practice with construct or contrast. A diagnostic probe is a pending subtask, not a new phase.

```mermaid
flowchart TD
  P[Predict or skip] --> B[Build a rule]
  B --> D{Evidence sufficient?}
  D -->|Ambiguous| Q[One focused probe]
  Q --> D
  D -->|Needs help or budget exhausted| T[Teach one step]
  D -->|Ready| F[Fresh practice]
  T --> F
  F -->|Needs a contrast| C[Predict and change one input]
  C --> F
  F -->|Ready or requested| I[Independent set]
  I -->|Help requested| X[Close and retire set]
  X --> T
  I -->|Final commit| R[Review]
  R --> L[Delayed new task]
```

| Mode | Allowed actions | Exit and recovery |
|---|---|---|
| Guided | Predict, skip, construct, ask, probe, demonstrate, change view | Practice, free exploration or explicit independent check |
| Explore | Change permitted parameters, run, compare, reset | Return to pinned task and draft. Record overlapping disclosures. If a solution was exposed, offer a new task |
| Practice | Construct, calculate, predict, request help, revise | More practice or independent check. Aided success remains aided |
| Independent | Enter/edit private drafts, commit item, neutral accessibility, leave for teaching | Submit all items or explicitly abandon remaining set. No exploration, scoring cues or content help in mode |
| Review | See evidence, dispute an interpretation, revisit a completed teaching turn | New practice or delayed fresh check. No changes to historic scoring inputs |

**Finite rules.** An episode begins at the first unresolved commitment and ends on resolution, explicit teaching, abandonment or replacement by a fresh task. At most two diagnostic prompts across the episode. After the second response, teach or continue with uncertainty. Never reset this counter through view changes. Neutral syntax clarification does not consume a probe. Two repeated input failures offer another input method. Voluntary exploration can continue until the learner returns. No automated endless probe, practice or contrast loop. Always expose “show me”, “move on” and “pause” in teaching.

**State ownership.** Browser owns temporary hover, local drag, draft arithmetic, pending request and speech playback. Server owns legal actions, session revision, content versions, attempt status, public givens, private solutions, exposures, intervention history and authorized views. In-memory sessions survive a page refresh with the same live process and valid session handle. SQLite adds restart recovery. Unsubmitted drafts survive an in-page detour, not a guaranteed reload. State this on pause. Always restore committed work first.

## 3. Teaching policy and learner evidence

### 3.1 Decision order

1. Validate session, task, mode, scene and action. Reject invalid structure without scoring.
2. Respect stop, accessibility, disagreement, clarification and explicit requests for help. In independent mode, confirm leaving before offering mathematical help.
3. Commit the first valid response for each criterion with an immutable copy of its prior help. Treat unsent drafts as exploration.
4. Compare semantic group sets and exact numeric results separately. If observations conflict, store both. A number alone never establishes the chosen rule.
5. Choose the smallest useful probe. Prefer an authored case where plausible rules predict clearly different values. If no case distinguishes them, ask for a construction or leave the explanation unresolved.
6. Deliver one verified teaching move or advance. Record newly exposed facts only against affected criteria. Never change a previous independent response to assisted because of later feedback.

| Observation | Alternative worth checking | Move | Fresh check |
|---|---|---|---|
| Uses all frauds as pool | Reversal or misread instruction | Ask for the two reversed pools. Hold the overlap fixed | Change condition or table orientation |
| Includes all outcomes | Ignored evidence or tried to select a background | Ask what is impossible after an alert. Offer text table | Condition on no alert |
| Only detected frauds in pool | Omitted false alerts or confused slots | Trace one legitimate alert after confirmation | New detector with unequal alert counts |
| Correct pool, false alerts as numerator | Answered complement or accidental choice | Confirm the named rule, then double false alarm rate | Require both numerator identity and explanation |
| Correct fraction, incorrect percentage | Rounding or unit conversion | Ask for exact fraction, then work on conversion alone | Different fraction with stated precision |
| Unchanged posterior prediction | Prior neglected or assumed sensitivity was the target | Keep detector fixed, change prevalence, compare source populations | Ask about changed prevalence in new setting |
| Fluent construction and explanation | May still rely on a familiar diagram | Skip demonstration and offer a changed representation | Unseen case |
| Disputed interpretation | Input error or language ambiguity | Confirm intended objects. Append correction and suppress disputed inference | Let the learner retry without a label |

### 3.2 Evidence and adaptation

Use four stable skills — cond.reference_set, cond.joint_event, bayes.compute and bayes.compare. Criteria include pool, overlap, fraction, units, direction and mechanism. Explanations link to the relevant skill. Numeric correctness, construction, explanation, representation, context, delayed performance, confidence and help are different fields. Only the first four skills drive routing initially. Avoid inferential claims about intelligence, personality or fixed learning style.

| Level | Content delivered | Example |
|---|---|---|
| H0 | No mathematical help | Read the original prompt, enlarge, explain a control |
| H1 | Conceptual prompt | Ask what information was already observed |
| H2 | Targeted cue | Trace a particular false alert or isolate a subquestion |
| H3 | Worked step | Build the denominator for the learner |
| H4 | Solution | Reveal a full ratio and evaluation |

For each criterion, retain the maximum prior level and the ordered fact IDs. Tag overlays, spoken turns, table autofill, worked steps and default selections. Count an issued solution as exposed conservatively even if playback fails. Accessibility reading of already visible information adds no help. A learner-generated rule reflected verbatim adds none. Distinguish H0 guided work from a genuine independent assessment.

**Profile projection.** For each skill show the latest undisputed observation, representation, support and next proposed action. No observations → unknown. Guided or helped evidence only → practising. An independent accepted criterion → demonstrated on this task. A different family plus representation or condition with independent success → transferred in these cases. Later independent check after the planned interval → retained on that check. A subsequent contradictory observation → revisit with context. These statements describe observations, not universal mastery. Preserve the history when the summary changes. Recompute after disputes, excluding the disputed inference and retaining the original activity.

**Explanation rubric.** Award separate observations for identifying the given event, naming the overlap and explaining exclusions or the changed population. A structured construction supports only what it actually shows. Free text may trigger clarification. Until reviewed by a person, ambiguous prose remains unscored. A model cannot certify an explanation. If no reviewer is available, report the conceptual score as pending and the verified construction separately.

## 4. Mathematical content and authoring

For population N, prevalence p, sensitivity s and false positive rate f, the expected counts in canonical order are tp = Nps, fn = Np(1−s), fp = N(1−p)f, tn = N(1−p)(1−f). A learner’s numerator and denominator are sets of these identifiers. The correct denominator set is the given event B. The correct numerator is A ∩ B. The conditional is the mass of the intersection divided by the mass of B, undefined when B has zero mass. Semantic grading checks the specified event cells even when counts coincide. Avoid zero-mass ambiguities on routine construction tasks. Use special boundary tasks for undefined cases.

| World | N | p | s | f | tp / fn / fp / tn counts | Fraud given alert |
|---|---:|---:|---:|---:|---|---|
| Reference | 10,000 | 1% | 99% | 1% | 99 / 1 / 99 / 9,801 | 1/2 |
| Prevalence contrast | 10,000 | 10% | 99% | 1% | 990 / 10 / 90 / 8,910 | 11/12 |
| False alarm contrast | 10,000 | 1% | 99% | 2% | 99 / 1 / 198 / 9,702 | 1/3 |
| Design boundary | 10,000 | 1% | 99% | 1/300 | 99 / 1 / 33 / 9,867 | 3/4 |

**Two distinct contracts.** Preserve existing prevalence-only validate_contrast and the old CommitContrast. Add a lesson-only contrast definition with server-selected changed_field, fixed fields and allowed destination. A false_positive_rate change cannot pass the prevalence validator. Reject any second changed field or identical inputs in a committed contrast. A learner may return to the original world during exploration. Keep the original immutable selection when replaying against a second world. Explicitly label the learner’s rule and the mathematical question separately.

**Challenge.** Fix N, p and s at reference values. Let k range over integers 0 through 100. Set fp = 3k and f = 3k/9900 exactly. The goal 99/(99+3k) ≥ 3/4 holds for k ≤ 11. The largest allowed number of false alerts is 33. Keep the displayed rounded percent out of the computation. A correct slider position alone cannot establish mechanism.

**Selecting a revealing experiment.** Start with a reviewed list of pairs of rules and single-input changes. Only replay a learner rule after the learner identifies the objects. Filter candidates with changed targets, invalid parameters, undefined predictions, hidden assessment content or multiple changed inputs. Prefer distinct values at displayed precision, simple counts, then the smallest conceptual change. Break ties by stable content ID. If none remains, ask for the pool directly. Example — the reference makes tp/(tp+fp) and fp/(tp+fp) equal. The 2% false alarm world yields one third and two thirds. A 50% response alone never identifies either rule.

**Numeric policy.** Use exact Fraction values and canonical reduced strings. Use the handoff’s current integer bounds for WorldParams, 1 through 1,000,000,000. Limit visual markers independently. Expected counts may be fractional. Never round them before division. Keep sampled draws out of authoritative grading. Accept a bounded decimal, fraction, or explicit percent. A bare 50 is invalid probability input. A count belongs in a count field. Reject malformed input, zero denominators, scientific notation and executable expressions. At most 128 characters per numerical submission, 12 digits per integer part, 8 decimal places for new lesson inputs. Exact fractions or decimals require equality. Rounded percentages require a prompt-declared precision from 0 to 6 places and exact half-up rounding. Only explicitly enabled undefined tasks accept “undefined”.

**Content package.** Each typed Python family declares ID, version, learning objectives, public givens, representation, generation bounds, input schema, hidden solution, criterion scorers, hint ladder, approved fact IDs, contrast pairs, target scene IDs, exclusion list, and review examples. Separate teaching, practice, validation and unseen pools. Each immutable instance records its version, parameters, exact solution and exposure fingerprint. Fixtures shown in any project document are developer examples. Never recycle them as unseen tests.

**Publication checklist.** A second math review checks totals, conditioning, reversed target, probabilities at boundaries, semantic labels, rounding and prompt ambiguity. Enumerate all small parameter menus automatically. Confirm an equivalent table and keyboard route, valid alternative construction order, disclosure tags, independent variant and a known wrong trace. Version changes to facts, prompts, grading or meaning. Preserve old versions for active sessions or close explicitly and offer a fresh session.

## 5. System architecture

```mermaid
flowchart TD
  UI[Board, table, speech and input] --> API[FastAPI lesson routes]
  API --> K[Authoritative turn reducer]
  K --> C[Typed tasks and exact graders]
  C --> K
  K --> E[Evidence and teaching policy]
  E --> F[Reviewed facts and moves]
  F --> P[Public projection]
  P --> S[Atomic session store]
  S --> UI
  F -. Optional teaching only .-> A[Language adapter]
  A --> V[Validate or fall back]
  V --> P
```

**Rule of authority.** The reducer is a pure transition from validated state, event and explicit dependencies to proposed next state, evidence and a permitted teaching plan. The orchestrator supplies time, IDs, chosen content, storage and optional model output. Replay uses the recorded inputs and approved response. Never regenerate history through a new model call.

| Proposed location under senku/ | Responsibility | Dependency boundary |
|---|---|---|
| app.py, lesson_api.py | Static mounts, health, session and turn routes | Transport only. Enforce origin, size, ownership |
| contracts.py, lesson_contracts.py | Preserve schema 0.1a and introduce strict lesson schema lesson.v1 | Public and private types separate. Forbid unknown fields |
| math_engine.py, curriculum/bayes.py | Exact arithmetic, families, reference cases, typed contrasts | Pure functions. No HTTP or model dependency |
| learning/reducer.py, policy.py, evidence.py under learning/ | Phase guards, first attempts, probe choice, profile projection | Inputs and outputs replayable |
| tutor/facts.py, scripted.py, adapter.py under tutor/ | Approved statements, language intents, optional provider | No authority to grade, mutate or choose hidden tasks |
| scenes.py, lesson_projection.py | Keep legacy teaching builder. Project only authorized lesson fields | Never serialize private state and then redact it |
| store/memory.py, sqlite.py and migrations under store/ | Same interface for create, load, lookup receipt, compare-and-swap commit and delete | Transaction owns entire accepted turn |
| static/lesson/ | Shell, board, fraction, table, input, network, speech and history modules | No answer bank. No direct database or provider access |
| tests/ and evals/ at repo root | Regression, math, turn traces, browser flows, human rubric | Exclude all private fixtures from static files |

**Compatibility.** Keep /studio and POST /api/v1/teaching/scene as an explicitly answer-bearing sandbox in development. Keep /prototype as an archived reference. The new /lesson uses only lesson endpoints. Keep GET /api/v1/health and /api/v1/contracts for baseline verification. In check-only runs disable the sandbox, archives, developer examples and documentation routes, and use a clean browser view. Local access to source still makes this unsuitable for formal examination.

**Rendering.** Use DOM controls and semantic tables for every action. SVG carries stable paths and group IDs. Canvas is optional for dense dot trays with bounded rendering work. Stable object addressing uses slot, object_id and snapshot_id. The handoff’s detector supports clear, highlight, filter and animate_sort. Do not emit focus until rendered and tested. Group-to-fraction binding is a new lesson component. Render a complete authorized view first and then optional one-shot animation. On refresh, render the final state without replaying old speech or effects.

## 6. Public API and protocol

All routes below are proposed. JSON over same-origin HTTP. Use a validated opaque local installation cookie, HttpOnly and SameSite=Strict, to bind sessions to one browser profile. Persist its hash for restart recovery. Use HTTPS and Secure cookies before any remote use. IDs and snapshot hashes do not grant access. For a fresh profile, set the installation cookie on loading /lesson. A reset clears owned local learning records on explicit confirmation.

| Route under /api/v1/lesson | Request | Result |
|---|---|---|
| POST /sessions | Client-generated creation UUID, lesson ID, locale and requested starting mode | 201 with revision 0 and first public view. Same owner and creation ID returns same session without duplicating it |
| GET /sessions | Owner cookie only | Resume choices with last activity and due checks, no private prompts |
| GET /sessions/{sid} | Owner cookie | 200 current authorized view including legal actions, no one-shot effects |
| POST /sessions/{sid}/turns | Strict lesson event | 200 committed receipt or typed error |
| GET /sessions/{sid}/progress | Owner cookie | Evidence summary with pending explanations. Suppress in-set correctness |
| DELETE /sessions/{sid} | Explicit deletion after local confirmation | 204, delete dependent records. Warn that deleted exposure history cannot support unseen claims |

Bound lesson bodies to 16 KiB UTF-8, text to 4,000 characters, numeric input to 128 characters and selections to four unique known cells. Preserve the 8,192-byte legacy scene limit. Restrict content type, require exact route/body session agreement and validate with strict JSON types. Require nonnegative integer revisions. The following example is illustrative. The repeated hexadecimal hash stands for a server-issued snapshot.

```json
{
  "schema_version": "lesson.v1",
  "session_id": "ses_demo",
  "event_id": "5b6520a5-e630-4139-9229-626b1170b4e3",
  "expected_revision": 4,
  "task_instance_id": "task_demo",
  "event": {
    "type": "commit_rule",
    "scene": {
      "slot": "reference",
      "object_id": "detector",
      "snapshot_id": "snap_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    },
    "condition": ["tp", "fp"],
    "joint": ["fp"]
  }
}
```

The corresponding receipt below illustrates an already confirmed group choice before any numerical feedback. The view contains the two available semantic roles and all four public groups even if only two are selected. Field omissions are intentional when a phase does not authorize a value.

```json
{
  "schema_version": "lesson.v1",
  "session_id": "ses_demo",
  "event_id": "5b6520a5-e630-4139-9229-626b1170b4e3",
  "revision": 5,
  "task_instance_id": "task_demo",
  "mode": "guided",
  "phase": "construct",
  "view": {
    "slot": "reference",
    "object_id": "detector",
    "snapshot_id": "snap_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "counts": {"tp":"99","fn":"1","fp":"99","tn":"9801"},
    "selection": {"condition":["tp","fp"],"joint":["fp"]}
  },
  "turn": {"text":"You chose false alerts out of all alerts. Is that the rule you meant?"},
  "allowed_actions": ["confirm_rule","commit_rule","ask_tutor","request_help","pause"],
  "effects": []
}
```

For comparison views include an additional bound reference beside the active view. Every count has an exact string and a trusted semantic label via the shared cell dictionary. Include population kind and dot scale when rendering dots. In independent mode return only givens, input type, prompt, permitted learner work and neutral navigation. The examples illustrate a lesson endpoint, not valid payloads for the old scene endpoint.

| Event family | Minimum payload and guard | Effect |
|---|---|---|
| predict, skip, run_detector | Estimate with units or explicit action, matching phase | Store prediction or skip, release authorized counts on run |
| select_groups, commit_rule, confirm_rule | Scene and role plus cells, or both sets. Confirmation refers to last pending rule | Preserve either order. Only deliberate commit counts. Confirm or supersede disputed interpretation |
| submit_answer, explain | Answer or bounded text, optional structured relationship | Separate numerical result from reasoning. Never treat prose as authoritative math |
| commit_contrast | Offered contrast ID, reference and candidate snapshot IDs, direction or unsure | Server resolves destination. Reveal comparison after commitment |
| explore, return, change_world | Approved world option or challenge integer k, current binding | Save detour and restore draft. Only permitted in teaching or practice |
| ask_tutor, request_help, resume, pause | Typed or confirmed voice text, optional permitted object, or help depth | Respond with a validated move, suspend or resume |
| start_check, commit_item, leave_check, finish_set | Offered set, current response, or explicit exit confirmation | Lock committed items. Finalize once. No feedback between items |
| dispute, next_task | Prior owned evidence ID or offered transition | Append dispute and recalculate summary, or advance |

**Errors.** 400 malformed JSON, 413 oversized, 415 wrong content type, 422 typed validation or ambiguous units, 404 missing or foreign session, 403 forbidden action or origin, 409 stale revision, mismatched task or snapshot, or conflicting event ID, 503 storage unavailable. Return a stable error code, safe message, retryability and recovery action. No stack traces or hidden answers. For neutral validation failure, do not score or increment revision. For a mathematically wrong but valid selection, commit the observation and return 200. After a conflict fetch current state and require a fresh commitment if the scene changed.

## 7. Persistence, concurrency and failure recovery

### Turn lifecycle

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as Lesson API
  participant S as Store
  participant K as Reducer
  participant T as Optional tutor
  B->>A: Committed event with expected revision
  A->>S: Check owner and prior receipt under session lock
  alt Identical committed retry
    S-->>A: Stored receipt
  else New valid event
    A->>K: State, bindings and validated event
    K-->>A: Evidence and permitted move
    opt Eligible teaching turn
      A->>T: Minimal authorized context
      T-->>A: Proposal or timeout
    end
    A->>S: Commit validated view and state if revision matches
    S-->>A: Committed receipt or conflict
  end
  A-->>B: Authorized response or safe recovery
```

Only one committed request per session in the UI. Local preview and stop remain responsive. On send, keep the same event ID and exact request for retries. An HTTP abort never proves the server rolled back. Reconcile by receipt or GET before resubmitting. Do not play a duplicate effect, apply an older revision, or restore a teaching response over a check. Cache no lesson HTTP responses. On session, phase or task change, clear unauthorized DOM, undo history, pending audio and stale handlers.

Use one process-local asynchronous lock per session. Acquire after owner validation. Check existing receipt before expected revision. Hash canonical validated JSON including revision and envelope, normalizing set order. Same ID and hash returns the original receipt. Same ID with different hash conflicts. A returned old receipt cannot replace a more recent UI state. Use a short transaction to compare-and-swap the session revision, append event and rows, store receipt and commit. On row-count mismatch, roll back and reconcile. No SQLite write transaction spans network I/O. Offloaded operations open, use and close a connection in the same thread. Handle cancellation by letting the commit settle and checking the receipt. Always release locks. Atomic receipts guarantee one accepted transition, not exactly one external provider charge after a crash.

### SQLite layout at A07

Keep five tables. IDs are opaque text, timestamps UTC, revisions integers and validated JSON is versioned. Enable foreign keys per connection. Store database outside static roots. Use a short busy timeout, parameterized statements and an explicit transaction. Apply versioned migrations with a tested pre-migration backup and rollback procedure. Use SQLite user_version for the schema revision.

| Table | Required data | Integrity and access |
|---|---|---|
| sessions | id, owner_hash, creation_id, creation_hash, lesson_id, content_version, state_version, revision, mode, state_json, public_view_json, due_at, created_at, updated_at | Primary id. Unique owner_hash plus creation_id. Index owner_hash and updated_at. Private state holds active task, solution, budget, detour, exposures and set queue |
| events | id, session_id, client_event_id, request_hash, revision_after, task_id, kind, event_json, response_json, created_at | Unique session plus client event and session plus revision. Store normalized action and receipt together |
| attempts | id, event_id, task_id, family_version, criterion_id, ordinal, answer_json, grader_version, outcome, help_before, mode, committed_at | Unique task, criterion and ordinal with globally unique task IDs. Several criteria may share one event. First valid ordinal is one |
| evidence | id, event_id, attempt_id optional, skill_id, criterion_id, observation, source, representation, help_level, fact_ids, context_json, supersedes_id optional, created_at | Index skill and event. Supports, contradicts, uncertain or pending review. Disputes append a linked correction |
| model_calls | id, event_id, provider, model_version, prompt_version, elapsed_ms, input_tokens, output_tokens, validation_result, fallback_reason, created_at | Optional, zero in independent mode. Record operational metadata without raw prompts or audio |

Events reference sessions. Attempts, evidence and model calls reference events. Delete session data by transaction with cascading dependents. Keep event IDs, task references and dispute targets scoped to their owner. Aggregate across owned sessions for progress and exposure checks. In a single-user installation, serialize new check reservations under an owner-level lock before session lock and recheck reserved fingerprints inside the transaction. Release locks in reverse order. This prevents two tabs starting the same unseen form.

**Privacy default.** No raw audio storage. Keep normalized mathematical selections and approved intent IDs. Do not persist free-form transcripts by default. If a person will review explanations, obtain consent to retain those responses, provide deletion, and state the review window before collection. Otherwise use ephemeral text and keep prose assessment pending. Hash request bodies for retry checks and avoid writing raw bodies to logs. Treat local data as private, not encrypted by default. Deleting the only exposure record or losing the installation cookie breaks continuity. Mark prior exposure unknown and avoid verified-unseen claims. Before any hosted pilot define identity, access controls, retention period, consent, backup deletion and incident handling separately.

## 8. Voice, language and scene synchronization

**Device contract.** Speaker opt-in once per page. Stop cancels current speech and queued utterances without muting subsequent replies. Mute persists through the current page. Repeat reads only the current permitted turn. Closing the control panel does not mute. Start microphone only on deliberate input, stop speech first, show an editable transcript and require confirmation before mathematical commitments. Default English recognition locale en-IN with typed fallback. Warn before opt-in that recognition may use a browser service. Unsupported, offline or denied recognition leaves every task usable.

**Turn timing.** Apply the new authorized DOM and table first. Bind each optional cue to revision, task, scene and fact ID. Start narration when its referenced object is visible. Reduced motion skips interpolation. Never require audio completion to unlock the next step. On interruption cancel animation and leave the final authorized state. Audio failure displays the same text and does not resubmit the turn. In independent mode disable tutor speech, replay and voice commands. Preserve screen reader access to the exact prompt and controls.

**Bounded language adapter, after A09.** Enable only in a local opt-in teaching configuration. The deterministic policy chooses permissible intents, moves, referenced objects and approved facts. Send minimum necessary question context and approved labels. Exclude private scores, keys, assessment prompts, raw audio and persistent identifiers. Treat text as untrusted. The provider proposes an intent, clarification or allowed fact sequence. Render numbers, mathematics and spoken claims from approved templates. No provider-generated executable markup, SQL, code, new parameters or arbitrary drawing commands.

Reject an invalid envelope, illegal move, unsupported required fact, stale binding or timeout as a whole. Remove invalid optional overlays or facts independently only when the remaining response is coherent. Use the scripted fallback on any dependency failure. Limit to one request per eligible committed turn, a proposed four-second timeout, and no automatic paid retries. Default provider calls and spend are zero. Before enabling, specify a per-session cap, model, secret handling, retention terms and actual input/output rates. Cost = input tokens × input rate + output tokens × output rate + any explicitly selected audio service. Measure benefit on the same scripted cases before rollout.

## 9. Protection and disclosure

| Stage | May show | Must withhold |
|---|---|---|
| Prediction | Givens, question and learner’s own estimate | Solved counts, answer ratio, correct highlights and voice hints |
| Construction | Neutral four outcomes, released counts, self-selected groups | Preselected correct sets, automatic result and feedback on uncommitted drafts |
| Probe | One authorized question and the learner’s preserved rule | Hidden hypothesis labels, full answer unless requested |
| Contrast prediction | Pinned reference, announced changed input and question | Derived active counts, direction, computed posterior and answer-shaped animation |
| Teaching | Verified facts and tagged demonstrations | Unsupported diagnosis, unrelated assessment data |
| Independent | Original prompt, input specification, self-authored work and neutral navigation | Solutions, grading predicates, seeds, diagnostic overlays, live scoring, explanations, suggested N or table for rate-only items |
| Review | Completed set outcomes and explanations, evidence provenance | Future holdouts and unrelated learners’ records |

Apply these rules to JSON, DOM, SVG titles, Canvas labels, accessible names, live regions, audio, history, static bundles, error messages and cached views. Build allowlisted responses from typed fields. Do not merely hide answers in a collapsed component. Keep private content, project notes, tests and database outside web roots. Bind to loopback, reject unauthorized Host and Origin, use same-origin requests, explicit request bounds, text rendering instead of raw HTML, restrictive resource policy and no open cross-origin access. Check a malicious pasted question cannot inject a command. This is a learning safeguard on a learner-controlled machine.

## 10. Independent learning and evaluation

Set A contains two fresh items from distinct reviewed families. One is rate-only without population, diagram or formula hint. The second changes the conditioning event or representation. Ask for a result and a short account of how it was constructed. Accept equivalent learner-chosen population sizes and correct rate-based methods. Keep canonical semantic work separate from a learner’s optional scratch representation. Do not force a table or prefabricated denominator choices onto the rate-only item. Where a solution cannot be verified structurally, grade the numeric component only and queue conceptual review if consented.

Before showing an item, reserve its family/version/parameter fingerprint and mark exposure when issued. Exclude known fixtures, teaching variants and prior exposures. Rewording alone is insufficient. If no new form is available, offer explicitly labelled practice. A fresh set may be requested even without completing the teaching route.

Each committed item is locked, with a neutral receipt. Prompt format errors may be clarified without implying correctness. Suppress scores until finish_set. Resume an interrupted set with the same issued items and remaining work. On help request explain the consequence and offer to continue unaided or leave. On confirmed exit, close and retire the form before teaching. Preserve prior item observations with an incomplete-set flag. Never score the set as independent completion. A later check uses a fresh form.

**Delayed review.** Offer an alternate form after 48–72 hours on the next return, without an external notification. Record actual elapsed time. Late attempts are marked late and missed attempts missing. A restart before persistence cannot support verified retention. Do not make the learner wait to continue general practice.

**Primary outcome.** For each delayed learner with a valid completed form, count success when both unfamiliar cases have correct unassisted pool and intersection plus a reviewer-confirmed explanation of the relevant relationship. Report numerator and denominator, enrolled count, returns, missing reviews, incomplete attempts and late responses separately. Numeric accuracy, assistance, transfer by representation, time spent, false teaching interventions and UI blocks are secondary. Missing evidence stays missing.

**Formative round.** Observe five consenting adults of mixed prior knowledge. Ask them to think aloud. Record whether they can identify the current question, distinguish inspect from submit, tell what moved, interrupt speech, repair a choice and explain the final rule. Any leaked answer, wrong mathematics or assisted action described as independent blocks release. Two similar interface breakdowns trigger redesign before further diagnosis. Five sessions are a usability round only.

**Later comparison.** Randomly assign a worked visual explanation or a replay of the learner’s rule with prediction. Match topic, available time, final explanation and assessment forms. Balance baseline knowledge, use an assessor unaware of assignment, define a meaningful target difference and sample size before recruitment, and report uncertainty and attrition. If extra interaction adds time without useful learning, reserve it for unresolved cases.

## 11. Verification and operational targets

Targets are proposals, not measurements. Capture device, browser, server version and dataset. On a named reference laptop aim for local scripted turn p95 below 300 ms over 100 warm turns with the provider disabled. A draft adjustment should update within 100 ms without network grading. Record cold start separately. Never send a request per animation frame. Measure both a normal window and 360 px width. Check real browser-to-loopback HTTP, keyboard, phone layout, actual microphone denial, actual audio interruption, and a screen reader. A simulated browser bridge alone is insufficient.

| Layer | Required checks |
|---|---|
| Exact math | Counts sum to N, nonnegative counts, normalization, complement identity when defined, conditional boundary, exact rounding, reference and both contrasts |
| Contracts | Extra fields, oversized bodies, invalid slots, unsupported actions, equal snapshots in different slots, forged revisions and owner isolation |
| Turn traces | Equal-count trap, same 99% with two routes, both construction orders, probe limit, self-correction, interruption, help detour, fluent shortcut, no evidence for drafts |
| Projection | For every phase inspect serialized keys, actual rendered content, ARIA and queued speech. Use per-phase allowlists as well as canary private facts |
| Store | Concurrent tabs, retry after lost reply, conflicting ID, process restart, failed transaction, cancellation, content upgrade and deletion |
| Browser | Reduce motion, touch and keyboard equivalence, denied microphone, persistent speaker, stale speech, back navigation, final-set feedback timing |
| Human | Review mathematical content and observe whether students can explain a changed world without interface coaching |

**Failures and operations.** Show a recoverable connection state with draft preserved in memory. On a lost reply retry the same committed envelope. On invalid local configuration fall back to scripted mode. On storage failure never show a successful grade before commit. On migration failure retain the backup and refuse writes until restored. If a content version cannot be restored, show an explicit restart choice. Logs use pseudonymous event references, latency, route, error code and fallback reason. No transcript, hidden answers or provider secrets in logs. Track release versions in health output without exposing environment variables.

## 12. Work packages and exit decisions

Do not schedule by a date until the baseline can be reproduced. Execute in this order. Each increment must remain demonstrable without a paid model.

| ID | Deliverable | Depends on | Exit demonstration |
|---|---|---|---|
| B0 | Restore A03/A04 in a working tree, record archive hash, inspect dependencies, reproduce tests and browser baseline | Source access | Inventory matches or differences documented. Legacy studio still runs |
| A05.1 | Lesson shell, in-memory session, typed commit and allowlisted projection | B0 | Explore four groups, commit once, retry once, see one response without leaked result |
| A05.2 | Two-slot named fraction and exact per-criterion scoring | A05.1 | Different numerator identities survive equal numbers and alternate order |
| A06.1 | First scripted paths for complement, reversal, arithmetic, ambiguous input and fluency | A05.2 | Same numerical answer produces different justified next moves. No early diagnosis |
| A06.2 | Separate false-alarm experiment, prevalence contrast, mission, optional explanation and visual fading | A06.1 | Predict, replay the original rule, meet boundary, rebuild without cues |
| A06.3 | Voice parity, accessible table, interruption and evidence review | A06.2 | Keyboard and touch reach the same committed states, audio cancels correctly |
| U1 | Formative walkthrough and fixes | A06.3 | Observe learners and record blockers with no efficacy claims |
| A07 | SQLite migration, restart, exposure ledger, deletion and delayed scheduling | A06.3 | Replay and recovery tests pass. Evidence survives restart |
| A09 | Protected independent set and review | A07 and U1 fixes | No disclosure or model calls. Fresh set and delayed route work |
| A08 | Optional constrained language adapter | A09 and documented unmet questions | Improves a named dialogue gap while preserving grading and disclosure, else keep disabled |
| A10–A11 | Mathematical review, device testing, evidence report and release decision | A09 and any enabled adapter | Known failures and learner outcomes documented. Choose revise, expand or stop |

**Definition of done for the first review.** Show a live session where the learner selects false alerts as the numerator and all alerts as the denominator. Save the exact groups, confirm the choice, double only the false alarm rate after prediction, and show the original rule now counts two thirds while the requested share is one third. Preserve the original commitment when corrected. Run again with real alerts selected and verify Senku does not falsely diagnose the same mistake. Show one arithmetic-only route and a direct worked-example request. End with an asymmetric, unassisted task. Label any pre-A09 check as formative.

## 13. Decisions to revisit and expansion

| Risk | Evidence to collect | Response |
|---|---|---|
| The experience feels like a spoken quiz | Repeated prompts without board activity, student asks to take over | Remove redundant questions and give control sooner |
| A student guesses the goal by sliding | Correct target but cannot reconstruct why | Require an explanation for conceptual credit and test a new context |
| Too many representations compete | Learner cannot identify which population a graphic represents | Show one view, introduce the second only for a specific mapping |
| Scripts fail to answer natural questions | Consent-based tally of unsupported intents | Add reviewed facts first and evaluate the bounded adapter on recurring gaps |
| Content takes too long to author | Time per reviewed family and repeated code | Extract shared task patterns after the second distinct concept |
| An attractive interface masks dependency | High guided completion, weak delayed transfer | Improve fading and independent reconstruction before expanding |

**Later domain test.** Reuse comparison and evidence rules on independence, then on a linear transformation. Two matrices diag(2,2) and diag(2,1) both map (1,0) to (2,0). Ask the learner to construct a vector separating them. Reuse commitment, prediction, assistance history and review. Supply a new vector renderer and verifier. Defer a generic subject engine until this second implementation exposes concrete common requirements.

**Decision record.** R4 keeps the current single-process stack, teacher-controlled facts, explicit semantic actions and opt-in voice. It adds a false alarm contrast alongside the old prevalence validator, criterion-level evidence with conservative exposure tracking, an explicit separation between exploration and commitment, and an assessment-first ordering before optional model integration. The exact pilot size, latency targets, review interval and local identity scheme are working defaults. No provider, paid infrastructure, launch date or learning-effect claim has been selected.
