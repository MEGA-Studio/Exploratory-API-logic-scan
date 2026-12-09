# Simple booking system

This example packages the gym trial as a runnable sandbox and a completed assessment. The fixture data and account credentials are fictional and specific to this example.

| Artifact | What it shows |
| --- | --- |
| [API reference](API.md) and [endpoint inventory](endpoints.json) | 73 routes for member and admin accounts, branches, classes, events, bookings, registrations, comments, and activity. |
| [Fixtures](fixtures.json) and [unit test plan](UNIT_TEST_PLAN.md) | 486 synthetic records, including 265 activity entries, plus member workflow tests. |
| [Assessment plan](ASSESSMENT_PLAN.md) and [action manifest](assessment-actions.json) | 15 prioritized checks across 36 endpoint IDs, with purposes, controls, and expected facts. |
| [Strategy snapshot](assessment-catalog.json) | The exact strategy revisions evaluated for the gym trial. |
| [Assessment report](ASSESSMENT_REPORT.md) and [sanitized evidence](assessment-evidence.json) | The completed trial's expected-versus-actual results, evidence gaps, and sequences for 199 HTTP calls. |

The historical trial passed all 15 checks using 74 observations. The example gives new runs a concrete reference for how to record evidence. A future platform needs its own contract, approved scope, fixtures, and observed results.
