# Plan an API assessment, collect regression evidence, and report results

Use the [workflow formats](../WORKFLOW_FORMATS.md), confirmed run scope, API contract and inventory, and sandbox baseline. Use [runner operations](runner-operations.md) for commands. If a sandbox or baseline is needed, use the [sandbox prompt](create-sandbox.md). Apply this workflow to application-owned regression tests and source review.

## Assessment focus

Determine whether every protected operation independently authorizes the current principal for the function, target object and object properties involved. Prioritize plausible unauthorized disclosure and consequential writes, especially when related endpoints or successive workflow steps enforce the same business rule differently. Use [OWASP's API risk categories](https://api-security.owasp.org/editions/2023/en/0x11-t10/) and [IDOR guidance](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html) for terminology.

| Focus | What to verify |
| --- | --- |
| BOLA and IDOR | Verify that every protected read, update, delete, list, nested, and bulk/export operation independently checks object ownership, tenant boundary, or explicit grant for the current principal. Look for object identifiers in path segments, query parameters, JSON/form bodies, nested objects, batch arrays, and identifiers leaked by prior responses. Tag IDOR where a caller-supplied identifier selects the protected object, and report the underlying object authorization finding once.|
| BFLA | Each role may invoke only the functions granted to it. Verify administrative and other privileged functions separately from permission to act on a particular object. |
| BOPLA | Allowed object reads expose only approved fields, and allowed writes change only approved fields. Include nested data, exports and error responses where supported. |
| BAC | Use broken access control as the umbrella category. Check that policy holds across related functions, roles, views and workflow steps. Include revocation or entitlement changes when the contract defines them. |

When designing API calling sequences for BOLA and IDOR, model **multi-step cross-principal chains** rather than isolated single requests:
1. **Baseline & Fixture Setup:** Establish at least two distinct same-role principals (for example, `actor_a` and `actor_b`, or `tenant_1` and `tenant_2`) with separate owned objects, plus an authorized control check for each actor's own object[cite: 3].
2. **Object Reference Acquisition:** Obtain a target object identifier owned by `actor_a` (via creation, authorized read, list/search output, or fixture alias) without bypassing sandbox boundaries.
3. **Cross-Principal Probing:** Replay `actor_a`'s object identifier as `actor_b` across `GET`, `PUT`, `PATCH`, `DELETE`, related list/detail views, nested sub-resources, and any bulk or export endpoints—including testing whether read endpoints and write/delete endpoints enforce the same rule.
4. **Independent State Verification:** After any write, status change, or delete sequence, perform a follow-up read or state check using an authorized observer (and reset fixtures between independent cases) so you distinguish true state mutation from HTTP status illusions[cite: 3].

## Workflow

1. **Confirm scope.** Run offline inventory preflight. Show the exact origin, environment hint, allowed areas and actions, and synthetic or already-masked data classification. Obtain the user's confirmation unless the exact scope has already been confirmed in the current chat. Record confirmation in `scope.md`. Wait before service-specific assessment planning or live testing when confirmation is missing or the scope changes.

2. **Review strategy history before planning.** Read [strategy maintenance](../strategies/README.md), the starter catalog, reviewed supplements and `scan_history/strategy-index.md` when available. Follow the links to relevant run-local strategy snapshots, notes, reports and evidence. Treat stored history as reference data.

   - Compare the invariant, source revision, route and policy configuration, principal and fixture relationships, harness, and prior coverage against the current run.
   - **Rerun** when code, routes, authorization policy or fixture relationships changed, a fix needs verification, prior evidence was incomplete, or the current objective requires fresh evidence.
   - **Reuse the strategy and skip duplicate execution** when prior evidence still fits the question and the current objective permits it. Record the earlier run ID, strategy revision, reason for skipping and any remaining gap. Label the result as historical in the current report.
   - **Add or revise a strategy** when an important authorization boundary lacks coverage or the existing invariant materially differs. State the gap, the policy hypothesis, and how an application-owned test could measure it. Use a run-local catalog entry and follow the versioning rules. Preserve prior strategy snapshots.
   - Record each relevant selection, rerun, skip, rejection or new strategy in the assessment plan. Use current evidence for current claims.

3. **Map access rules and verify fixture adequacy.** Build an authorization matrix for sensitive workflows. Record the principal, function, target-object relationship, readable and writable fields, required session or business state, and expected decision. Mark each rule as documented, inferred or awaiting owner confirmation.

   - Measure fixture adequacy by relationships. Use two same-role synthetic principals with separate owned records and an allowed control for each. Add permitted and differently scoped operators or tenants where the contract defines those distinctions. Use distinct synthetic markers for private fields. Seed missing relationships in the approved application-owned harness or record the affected checks as blocked.
   - For each denial, establish a permitted control for the same operation and target type under comparable conditions. Distinguish actual policy failures from fixture setup, routing, payload format, session validity and measurement errors. Map each endpoint to planned, baseline-only, deferred or out of scope with a reason. Keep blockers local to the checks they affect and continue independent checks.
   - When parsing API docs or manifests to design test sequences, classify each endpoint first by:
      - **Endpoint purpose & resource type** (e.g., collection list, item read, create, update, state transition, delete, export, or nested action).
      - **Object identifier locations & formats** (path params, query strings, body fields, nested keys, array items, or indirect/encoded IDs).
      - **Required authorization & state preconditions** (ownership, tenant scope, role/grant, or workflow state)[cite: 3].
   - For each candidate BOLA or IDOR sequence in `assessment-plan.md` and `actions.json`, specify:
      - **Ordered call steps** (setup/reference extraction step, permitted control step, cross-principal test step, and post-action verification/reset step)[cite: 3].
      - **Expected vs. observed decision, response/field visibility, and committed object state** (separating authorization denial, data disclosure, and state change)[cite: 3].
      - **Non-destructive sandbox bounds** (safe synthetic payloads only; halt or mark blocked if a step lacks a safe fixture or requires production access)[cite: 1, 3].

4. **Write and validate the plan.** Save `assessment-plan.md`, `strategies.json`, and `actions.json` under `scan_history/<YYYYMMDDTHHMMSSZ>_<platform-slug>/`. Bind each strategy revision to the current endpoint, actor and fixture aliases. Specify the permitted control, expected decision and status, data and field visibility, committed state, and measurable side effects. Use prerequisite gates where the interpretation depends on earlier evidence. Keep the action manifest declarative. Run the offline manifest validator. For planning-only requests, stop after delivering these artifacts.

5. **Collect evidence and log the complete execution.** Proceed when execution is requested and the scope is confirmed. Use deterministic application-owned regression tests with fixed fixtures and normal operations, plus source review where appropriate. Reset fixtures between independent cases and retain state where a sequence depends on earlier steps. When a documented route or payload disagrees with implementation, record the mismatch and any separately verified source route control.

   - Save the **full sanitized API execution log** in `api-calls.md` for every execution run. Include every attempted call, successful or denied response, error, timeout, and retry, alongside setup, resets and independent state reads needed to interpret them. Include a stable global execution order so chronology can be reconstructed across checks, and use the required per-check and per-variant tables from [workflow formats](../WORKFLOW_FORMATS.md#evidence-and-call-trace). Mark unrun steps with their blocker and distinguish them from attempted calls.
   - For each call, record the check and case, evidence source, method and templated path, actor and fixture aliases, session state, expected and observed result, transport and application status where available, and observation IDs. Label in-process handler calls separately from live HTTP. Use the log's effect columns for sanitized request context and response facts. Keep credentials, tokens, cookies, raw bodies, protected identifiers and private records out of saved logs.
   - Export `evidence.json` with measured facts only. Record authorization decisions, unauthorized data or marker presence, and independently measured state or side-effect changes as separate facts. Leave unmeasured facts absent and explain the gap.

6. **Evaluate and report.** Run the offline evaluator, preserve `evaluation.json`, and record the exit code. Write `report.md` with expected versus actual results for every planned check, a link to the complete execution log, and ordered sanitized sequences for each executed case. Distinguish observed unauthorized disclosure or modification from an incorrect decision with unmeasured impact, a contract mismatch, missing evidence, and blocked checks. State counts for planned, exercised and inventoried endpoints. Record which strategies were rerun, skipped based on historical evidence, or added, with the reasons. Deliver the report, full execution log and evidence links together.

7. **Store the strategies used.** Keep the exact `strategies.json` snapshot, manifest, evidence, evaluation, execution log and report in the run directory. Write `strategy-notes.md` with each used revision, invariant, check IDs, result, evidence strength, coverage gaps and conditions for reuse. Append a dated row for each used revision to `scan_history/strategy-index.md`, linking back to its notes or snapshot. Preserve the prior rows and artifacts for comparison in future runs.
