# Strategy catalog maintenance

The [starter catalog](catalog.json) holds versioned policy invariants. Additions reviewed after the starter catalog live in [updates](updates/). The first supplement contains the [gym trial rules](updates/2026-12-09-gym-booking.json), derived from the [completed example](../examples/simple-booking-system/ASSESSMENT_REPORT.md).

## Weekly and event-driven review

Review the catalog weekly and when a user requests a strategy addition. Also review when a trusted advisory, incident write-up, or application test identifies a new defensive control worth verifying. Use reviewed sources and preserve the publication or observation date. An AI-proposed rule starts as a hypothesis. Establish its expected behavior from a service contract or authoritative source and check that an application-owned test can measure it before catalog inclusion. Leave the catalog unchanged when a review produces no vetted rule.

For each accepted addition, create a separate `updates/YYYY-MM-DD-<topic>.json` using the version 1 catalog shape in [Workflow formats](../WORKFLOW_FORMATS.md#strategy-catalog-json). Add a corresponding entry below with the source, evidence, and reuse limits. Capture the defensive invariant and tags without including exploit reproduction or offensive automation. A changed invariant gets a new revision. Never rewrite an existing `id@revision`.

For a run, select matching entries from the starter and reviewed supplements, add relevant run-local rules, and copy them unchanged into the run's `strategies.json`. Repeated identical entries may be deduplicated. Conflicting definitions for the same `id@revision` must be resolved before validation. Keep old snapshots and historical results in their original run directories.

| Reviewed | Supplement | Basis | Reuse limits |
| --- | --- | --- | --- |
| 2026-12-09 | [Gym booking](updates/2026-12-09-gym-booking.json) | [Completed sandbox assessment](../examples/simple-booking-system/ASSESSMENT_REPORT.md) | Confirm role, reservation, account, activity, and catalog rules against the current platform contract. |
