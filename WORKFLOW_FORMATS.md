# Workflow artifact formats

Use UTF-8 Markdown and JSON. Keep filenames and table headers stable so a later chat can read the run. JSON object schemas below list required fields. Use only the stated fields in JSON files consumed by the [offline evaluator](tools/review.py), exact JSON types, and unique object keys. Use empty arrays for applicable collections with no entries. Keep paths relative inside run documents and use stable, non-sensitive aliases across artifacts.

## Run directory

Create `scan_history/<YYYYMMDDTHHMMSSZ>_<platform-slug>/`. Use a UTC start timestamp and a lowercase, hyphen-separated platform slug. Never overwrite a previous run when starting a new one. Resume an existing run only when the user selects it and the confirmed scope still applies. A planned run can be resumed for collection and evaluation after execution is requested. Keep the shared local index at `scan_history/strategy-index.md`.

| Stage | File within the run | Contents |
| --- | --- | --- |
| Intake | `scope.md` | Exact origin, environment and data confirmation, and scope boundaries |
| Intake | `api-contract.md` | Normalized API tables with source and contract gaps |
| Intake | `endpoints.json` | Machine-readable endpoint inventory |
| Setup | `sandbox/` | Local mock or disposable clone and its reproducible fixture/test setup, when created for this run |
| Baseline | `unit-test-plan.md` | Case IDs, expected outcomes and fixture setup written before testing |
| Baseline | `baseline.md` | Actual test results and coverage limits |
| Operator use | `operator-notes.md` | Sandbox start/reset procedure, test commands and runner diagnostics for the agent |
| Planning | `assessment-plan.md` | Prioritized checks, expected evidence and coverage map |
| Planning | `strategies.json` | Snapshot of the strategy revisions used by this run |
| Planning | `actions.json` | Evidence assertions and prerequisite order |
| Evidence | `api-calls.md` | Ordered, sanitized call and setup trace |
| Evidence | `evidence.json` | Observed facts with manifest bindings |
| Evaluation | `evaluation.json` | Unedited stdout from the offline evaluator when it produces JSON |
| Reporting | `report.md` | Expected versus actual, evidence gaps and call sequences per check |
| History | `strategy-notes.md` | Run results and reuse constraints per versioned strategy |

Store only supplied or approved sanitized input copies under the run's `inputs/` or the repo's ignored `inputs/`. Refer to source aliases in shared summaries. Keep credential stores, tokens, protected identity mappings, and raw input data outside these artifacts. Do not create placeholder evidence, call traces, or result files during a planning-only run.

## Scope and intake

Write `scope.md` with a two-column table headed `Field | Value`. Use these fields in order:

1. Platform and run ID
2. Exact HTTP(S) origin and preflight hint
3. Target mode (new mock, disposable clone, or existing isolated sandbox)
4. Allowed API families and actions
5. Approved origins for harness instances, including whether temporary loopback ports are included
6. Exclusions
7. Data class (synthetic or already masked) and source alias
8. Actor roles and tenant relationships, with aliases only
9. Confirmation state, confirmation timestamp if known, and a concise record of what the user confirmed

Preflight is an offline naming heuristic, so keep its hint distinct from the user's confirmation. When confirmation is pending, record `pending` and stop at the pre-confirmation boundaries in the prompts.

Use these sections in `api-contract.md`:

| Section | Required table columns in order |
| --- | --- |
| Endpoints | Endpoint ID, Method, Path template, Access, Path fields, Query fields, Body fields, Success status and response shape, Documented error statuses, Policy tags, Source reference, Contract state |
| Response shapes | Shape ID, Field or nested path, JSON type, Required, Meaning |
| Actor aliases | Actor alias, Role, Tenant or owner relationship |
| Fixture aliases | Fixture alias, Entity, Owner or tenant alias, Initial state |
| Functional scope | Functional area, Endpoint IDs, Disposition, Reason |
| Contract gaps | Endpoint ID or scope, Missing or conflicting rule, Source reference, Impact, Resolution |

For each route, use `documented`, `confirmed assumption`, or `open` in Contract state. Preserve source field names, types, nesting, methods, and documented status codes. Use a document alias with page, section, heading, OpenAPI operation ID, or source declaration as the reference. Use `none` only where absence is known and `unknown` where evidence is missing. Do not convert unknown methods, paths, access rules, or response fields into facts. List incomplete routes in the contract and omit them from the actionable inventory when required schema fields cannot be established. Confirm mock-specific assumptions before relying on them for assertions.

### Endpoint inventory JSON

`endpoints.json` is a version 1 object with `version` (integer `1`), `service` (stable platform slug), `root_url` (exact HTTP(S) origin without credentials, query, fragment, or base path), `actors` and `fixtures` (arrays of unique nonempty alias strings), and `endpoints` (nonempty array of endpoint objects). An API base path, if any, belongs in each route template.

Each endpoint object has `id` (unique nonempty string), `method` (upper-case HTTP method supported by the runner), `path` (origin-relative path template with `{placeholder}` syntax), and arrays of unique nonempty strings for `path_params`, `query_params`, `body_fields`, `response_fields`, and `policies`. Path parameters must exactly equal the template placeholder names. Response fields are the top-level success response field names. Put nested response schemas in the contract. Non-object response shapes require a documented, accurate normalization before writing projections. Record the offline inventory preflight result in `scope.md`. See [inventory example](examples/simple-booking-system/endpoints.json).

## Baseline

Use `Case ID | User action | Endpoint IDs | Actor / fixture aliases | Preconditions | Expected status and state | Expected side effects` in `unit-test-plan.md`. Map every documented method-and-path pair to a named unit case. In the case or its linked test definition, identify the designated path and query values, request body, actor and session, and fixture state as applicable. Fill state and side effects where meaningful, and use `not applicable` only when they do not apply.

In `baseline.md`, record the source or mock revision, fixture counts by entity and activity, and any mock assumptions. Include a completion table headed `Requirement | Target | Observed | Evidence | Disposition` for the sandbox prompt's numeric and functional gates. Disposition is `met`, `gap`, or `approved exception`. State the approval or shortfall and link to the relevant inventory, fixture count, or named tests. Include one row per case or named suite using `Case or suite | Layer | Passed | Failed | Skipped | Actual outcome | Gap`. Use `unit` or `HTTP integration` for the layer. Distinguish `not run` from `skipped` and avoid counting an earlier run as current. Record any HTTP calls material to the baseline in the application-owned test output or a sanitized trace.

Record unit coverage in a separate table with `Endpoint ID | Unit case ID | Observed status or state | Verification status`. Map HTTP operation coverage with `Endpoint ID | HTTP case ID | Observed status or state | Verification status`. Group multiple operations under the same case ID when an end-to-end test exercises them. Count only operations with a verified result toward the operation gate.

## Assessment plan

Use these sections in `assessment-plan.md`:

| Section | Required table columns in order |
| --- | --- |
| Prioritized checks | Check ID, Priority, Strategy ID and revision, Purpose, Endpoint IDs, Actor and fixture aliases, Preconditions and allowed control, Expected decision and status, Expected state and side effects, Required observations, Baseline and gaps |
| Coverage | Endpoint ID, Disposition, Linked check IDs or reason |
| Open decisions | Question, Source reference, Affected check IDs, Owner decision needed |

Each manifest check has one row. Purpose names the actor, operation, relevant target relationship, and policy being verified. Use `P0`, `P1`, or `P2` and explain the priority when uncertain. Coverage includes every inventoried endpoint once, with disposition `planned`, `baseline-only`, `deferred`, or `out of scope`. Distinguish direct observed facts, earlier baseline context, and expected behavior. Add prerequisites for positive controls when they are required to interpret a denial. Split independent cases when another case would mutate the same fixture.

### Strategy catalog JSON

`strategies.json` has `version: 1` and `strategies`, a list of objects with `id` (nonempty string without `@`), `revision` (positive integer), `policies` (nonempty array of unique nonempty tag strings), and `invariant` (a nonempty, reusable policy statement). The pair `id@revision` is unique. Match a strategy only if its invariant applies and every required policy tag is declared on one or more selected endpoints. Copy applicable revisions of the [starter catalog](strategies/catalog.json) and [reviewed supplements](strategies/README.md) verbatim into the run snapshot. Preserve prior revisions. A materially different invariant gets a new revision or a new strategy ID. Keep platform-specific tactics, record IDs, and results in the run plan or strategy notes.

### Action manifest JSON

`actions.json` has `version: 1`, `service` (same as inventory), and a nonempty `checks` array. Each check contains `id` (unique string), `strategy` (run catalog `id@revision`), `endpoints` (nonempty list of unique inventory endpoint IDs), `depends_on` (unique IDs of earlier checks), and `assertions` (nonempty array). Every selected endpoint needs at least one assertion.

Each assertion contains exactly `observation`, `actor`, `fixture`, `endpoint`, `field`, `op`, and `expected`. The first six values are strings. Actor and fixture must be inventory aliases, and endpoint must be selected by the check. Each observation ID binds to one actor, fixture, and endpoint tuple throughout the manifest.

| Field | Operator | Expected value |
| --- | --- | --- |
| `decision` | `eq` | `allow` or `deny` |
| `returned_fields` | `subset` | Unique field names exactly matching the endpoint's documented top-level allowlist |
| Other facts | `eq` | JSON string, integer, or Boolean of the same type as the exported fact |

For optional and nested fields, record a separate named shape or presence Boolean when the contract supports it. Define where every fact comes from. Measure state and side effects independently when a status alone cannot establish the invariant. Validate the manifest offline against the run's catalog snapshot. See [manifest example](examples/simple-booking-system/assessment-actions.json).

## Evidence and call trace

`evidence.json` has `version: 1`, the same `service`, and an `observations` object keyed by manifest observation ID. Each observation has `actor`, `fixture`, and `endpoint` matching the manifest tuple exactly, and a `facts` object keyed by fact name. Use actual JSON primitives or, for observed `returned_fields`, an array of unique nonempty field strings. Keep unobserved facts or observations absent. Do not fill an unknown fact with the expected value, `null`, or an empty list. Export only manifest facts, using the same units and types. Use named aggregate or Boolean facts for measurements that would expose raw records. Record source provenance in the trace, outside the evaluator JSON. See [evidence example](examples/simple-booking-system/assessment-evidence.json).

In `api-calls.md`, use a heading per check and variant. Preserve actual order within each variant. Use `Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs`. Step type is `HTTP`, `harness setup`, `state read`, or `source review`. Use endpoint templates or synthetic fixture aliases in reported paths. Show session labels such as `owner live session` without token values. Describe the sanitized action and measured result. Keep raw bodies, cookies, secrets and sensitive identifiers outside the trace. Label unrun steps and their blocker.

## Evaluation and Markdown report

Evaluate the evidence offline against the run's catalog snapshot and save the evaluator's JSON unchanged. The evaluator assigns `blocked` when a prerequisite did not pass. For an unblocked check, a concrete mismatch takes precedence over missing evidence. List missing facts separately even when the overall check fails.

Use these sections in `report.md`:

| Section | Required content |
| --- | --- |
| Scope and provenance | Run ID, exact confirmed origin and any test-harness origin range, data class, source and test baseline, evaluator exit code and artifact links |
| Expected versus actual | Table headed `Check ID | Purpose | Expected | Actual | Evidence | Result`, one row per planned check |
| Evidence gaps | Table headed `Check ID | Missing or invalid fact | Cause or blocked prerequisite | Impact | Follow-up`. State explicitly when all planned facts were present. |
| API sequences and observations | One heading for each check with the ordered sanitized verification and setup steps from `api-calls.md`, and a table `Observation ID | Expected facts | Actual facts | Result` |
| Coverage and conclusion | Counts for planned and assessed endpoint IDs, completed observations, pass, fail, inconclusive, blocked, and any not-run checks. Describe findings, remaining explanations, and the boundary of the claims. |

Join each expected value from `actions.json` with the actual fact in `evidence.json` using observation, binding, and field. Use `evaluation.json` for the official disposition. Label missing facts `missing evidence`, and distinguish `not run` from evaluator statuses. Never present a baseline run or a structurally validated plan as a current measured result. Every check gets a report section even if no call was made.

## Strategy history

Use `Strategy ID and revision | Invariant and policy tags | Check IDs | Current result | Coverage limits | Reuse conditions` in run-local `strategy-notes.md`.

Append a dated row per used strategy revision to `scan_history/strategy-index.md` using `Run ID | Platform | Strategy ID and revision | Invariant | Policy tags | Result | Reuse limits | Relative artifact link`. Link the dated catalog snapshot or strategy notes. Keep historical rows and revision references stable. In a new chat, read the index and the linked invariant, then select only those patterns that fit the new platform contract, actors, and fixtures. Do not carry forward prior observations or conclusions as current evidence. The ignored history stays on the user's machine. Publish reviewed additions in separate supplement files as described in the [strategy maintenance guide](strategies/README.md).
