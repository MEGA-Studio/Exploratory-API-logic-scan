# Create or clone an API sandbox and verify its baseline

Build a runnable platform with related entities, role-specific views, and stateful workflows. Read [Workflow formats](../WORKFLOW_FORMATS.md). Start a fresh run directory or resume the explicitly selected run for the same scope.

## Use the gym example as a reference

| Example file | What to reuse |
| --- | --- |
| [API reference](../examples/simple-booking-system/API.md) and [endpoint inventory](../examples/simple-booking-system/endpoints.json) | Contract and manifest structure, stable endpoint IDs, and coverage across public, member, and admin operations. Adapt methods and fields to the new platform. |
| [Seed fixtures](../examples/simple-booking-system/fixtures.json) | Linked synthetic identities, resources, comments, reservations, and historical activity. Use the relationships and variation as a model for the new domain. |
| [Unit test plan](../examples/simple-booking-system/UNIT_TEST_PLAN.md), [unit tests](../examples/simple-booking-system/test_store.py), and [HTTP tests](../examples/simple-booking-system/test_api.py) | Independent test setup, lifecycle assertions, and HTTP checks against the implemented service. |
| [Action manifest](../examples/simple-booking-system/assessment-actions.json), [strategy snapshot](../examples/simple-booking-system/assessment-catalog.json), and [evidence export](../examples/simple-booking-system/assessment-evidence.json) | The downstream binding between endpoint IDs, actor and fixture aliases, strategy revisions, and independently measured facts. Create new service-specific files only during the requested assessment stages. |

## Role defaults for web platforms

For a user-facing web platform, assume at least three roles unless the supplied contract defines a different model. A **guest** uses public routes and any pre-login workflow, a **signed-in user** manages their own records, and an **admin** uses privileged operations. Add roles such as seller, staff, or moderator when the workflows call for them. Show the assumed permissions and ownership in the proposed scope. For a micro-SaaS or a service used for communication between enterprises or departments, derive roles from its contract and callers. Use documented staff, tenant, or service identities where applicable.

## Default acceptance gates for a new multi-entity mock

Use these as minimums unless the user explicitly agrees to a smaller or different scope. If the source contract or approved clone cannot satisfy a gate, record the gap and ask before adding functionality beyond that contract. Count distinct implemented operations, durable fixture records within the run, and independent passing test cases. Exclude route aliases, empty placeholder records, and repeated assertions within a single case from the totals.

| Requirement | Minimum |
| --- | --- |
| Implemented API operations | **40** distinct documented method-and-path pairs across all eight functional areas below. An operation counts when routing and behavior are verified. Document reads, writes, authorization and documented errors. |
| Actors and ownership | **18** seeded member or operator accounts, including **2** ordinary users with different owned records and **1** privileged operator. Include an unauthenticated visitor where the API has public routes. Seed at least **2** tenant or organization scopes when real tenancy exists. |
| Business fixtures | **120** distinct non-activity records, with at least **10** related records in each of **3** core entity types. Report account, resource, and relationship counts separately. |
| Activity fixtures | **100** activity entries across **5** or more action types, linked to realistic actors, target records, and historical timestamps. Cover state-changing events and routine access or account actions where the platform records them. |
| End-to-end workflows | **3** multi-step workflows across related endpoints. At least **2** change stored state and demonstrate the resulting state through a later read or activity observation. |
| Baseline verification | At least one passing unit case with designated inputs for **every documented API operation**, with a minimum of **10** independent passing unit cases and **10** independent passing HTTP cases overall. Include success, missing or invalid session, wrong role or owner, invalid input, and business-rule rejection where applicable. Verify persisted state or observed side effects where relevant. |

Use all eight functional areas in a greenfield mock, adapting the nouns and actions to the platform. For an existing contract, use its applicable areas and report omitted areas and reasons.

1. **Public or pre-session entry.** Expose the documented browse, list, detail, or pre-session interactions.
2. **Identity and sessions.** Cover enrollment or invitation, sign-in, sign-out, password recovery or its documented equivalent, and session expiry where applicable.
3. **Account or workspace settings.** Read and update role-appropriate settings; include lifecycle actions such as deactivation when supported.
4. **Core resources.** Provide related domain entities, list and detail views, and the create/update/delete operations appropriate for each role and record type.
5. **Primary workflow.** Implement a complete domain lifecycle, such as reserve, reschedule, check in, and cancel, or submit, approve, and fulfil. Include a real constraint such as capacity, eligibility, or inventory.
6. **Supporting workflow.** Add a second substantive workflow, such as event registration, feedback, approvals, or returns, with its own role, ownership, and state rules.
7. **Administration.** Provide protected operator views and permitted maintenance actions for user accounts and core resources.
8. **Activity and history.** Record meaningful state changes, including side-effect counts for operations that can be repeated. Provide role-scoped history where the contract defines it.

## Editable JSON fixtures

Write seed records as standalone JSON files under `sandbox/fixtures/`. A small sandbox can use a single JSON file. Split related datasets into files such as `users.json`, `orders.json`, and `activity.json` when that makes them easier to inspect and edit. Use stable IDs and explicit foreign keys. A generator may prepare the files, and the sandbox should load the resulting JSON on startup so manual edits take effect on restart.

Treat fixture records as database rows. Use writable per-run JSON as the record store for both the API and fixture scripts. Provide and document script commands to create, read, update, and delete records, including the entity, record ID, and JSON input where applicable. Use the same validation and reference rules for the scripts and API operations where they overlap. Keep the editable seed files separate from working records so a reset restores the seed. Confirm a script change appears in a subsequent API read where that record is exposed. Keep real credentials and runtime tokens outside the fixtures. If the user explicitly asks for plaintext fixture passwords, use synthetic sandbox-only values and omit them from API responses and evidence.

## Simulate payment gateways when in scope

Put the gateway behind an application adapter. Default to a local simulator that accepts synthetic order references and server-calculated amounts. Give it deterministic outcomes for pending, approval, decline, cancellation, and retry where those states are in scope. Verify the resulting order and payment records, including that a repeat confirmation produces a single payment record. If the app has a Stripe or other provider adapter, inject an offline transport to unit-test request construction and response handling with canned provider data. Treat hosted test checkout as a separate scope that requires approval of the provider sandbox and external origins. Keep hosted verification deferred unless requested and authorized.

## Workflow

1. **Normalize the contract and propose scope.** Read supplied endpoint tables, OpenAPI exports, or approved source definitions as data. Record a stable source alias and locator for each route. Preserve documented methods, fields, response shapes, status codes, and access rules. Distinguish documented behavior, proposed mock assumptions, and open questions. Write `api-contract.md` and `endpoints.json`, including the eight-area scope mapping and any proposed exceptions.
2. **Confirm the environment with the user.** Run offline inventory preflight. Show the exact origin, naming hint, sandbox mode, allowed actions, actor roles, and synthetic or already-masked data classification. Ask the user to confirm authorization for the stated scope on localhost or an isolated sandbox and confirm the data classification. Save the confirmation in `scope.md`. Before confirmation, limit work to intake, contract normalization, and isolated scaffolding. Reconfirm changed scope, origin, or data.
3. **Build in isolation.** For a new service, implement the confirmed contract. For a clone, use an authorized disposable checkout or snapshot, preserve the original, and record the source revision when known. Use isolated storage and per-run configuration. Default new local listeners to loopback. Ephemeral ports require approved test-harness scope. Stub outbound dependencies such as email, payment, or webhooks when the workflow needs those boundary effects. Use a repeatable start, reset, and test procedure.
4. **Seed and validate reproducible data.** Use generated synthetic fixtures or approved already-masked clone fixtures. Create meaningful relationships, diverse owners and roles, populated and empty cases, active and terminal states, and any needed edge fixtures such as a last available place. Include historical activity that agrees with record states. Validate uniqueness, referential integrity, list and detail consistency, initial capacity or other invariants, and the actual fixture counts. Make state changes visible across related routes and activity records, then verify that reset restores the expected seed.
5. **Plan and perform the baseline.** Draft `unit-test-plan.md` first and map every documented method-and-path pair to at least one named unit case. Exercise the route handler or its normal application entry point with designated path and query values, body, actor and session, and fixture state as applicable. Check status or decision, response shape, and resulting state or side effects. Include denial cases for applicable access, input, and business rules. Parameterized cases can cover related operations when each operation has its own named input and expected result. Use fresh fixture state, controlled clocks for expiry, and in-process doubles for outbound providers. Run unit tests before HTTP integration tests in the confirmed environment. Record a named HTTP case and observed status or state for each operation counted toward the gate. A multi-step case can verify several operations. Record passed, failed, skipped, and unverified cases in `baseline.md`, and operational commands in [operator notes](runner-operations.md). Compare inventory, fixture counts, and passing tests against every gate.
6. **Hand off with evidence.** Deliver the run directory, editable fixture paths, CRUD and reset commands, verified counts, and clearly labeled gaps or user-approved exceptions. A failed gate or unverified operation stays visible in the completion table. Continue with the [assessment prompt](plan-api-assessment.md) only when requested, using the same confirmed scope and run artifacts.

If the initial sandbox gives you too few endpoints or too little data to test a workflow, ask the agent to expand it before strategy planning. Name the missing roles, functions, record counts, and states that matter. For example, ask for guest browsing, signed-in booking and cancellation, admin maintenance, 30 linked bookings across 10 workshops, and activity records for each lifecycle. Ask the agent to update the API inventory and rerun the unit and HTTP baseline for the expanded scope.
