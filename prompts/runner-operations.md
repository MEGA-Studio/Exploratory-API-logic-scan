# Runner operations for Codex and Claude Code

Use Python 3.10+ from the assessment workspace. The offline runner reads local JSON and makes no HTTP requests. The sandbox and assessment prompts govern when the agent can start a listener or run application HTTP tests.

## Bundled gym example

```sh
gym_example='examples/simple-booking-system'
python3 -B -m tools.review preflight "$gym_example/endpoints.json"
python3 -B -m tools.review validate "$gym_example/endpoints.json" "$gym_example/assessment-actions.json" --catalog "$gym_example/assessment-catalog.json"
python3 -B -m tools.review evaluate "$gym_example/endpoints.json" "$gym_example/assessment-actions.json" "$gym_example/assessment-evidence.json" --catalog "$gym_example/assessment-catalog.json"
python3 -B -m unittest discover -s tests
```

Expect 15 passing checks when reevaluating the gym trial's saved evidence. This step uses no HTTP calls. For a confirmed live gym example run, use test discovery against `examples/simple-booking-system` from the repo root. The gym integration tests use [the REST helper](../tools/rest_client.py) for individual requests against their temporary loopback server.

## Service-specific run

Substitute the approved run directory and run only the operations needed for the current stage.

```sh
assessment_run='scan_history/<YYYYMMDDTHHMMSSZ>_<platform-slug>'
python3 -B -m tools.review preflight "$assessment_run/endpoints.json"
python3 -B -m tools.review validate "$assessment_run/endpoints.json" "$assessment_run/actions.json" --catalog "$assessment_run/strategies.json"
python3 -B -m tools.review evaluate "$assessment_run/endpoints.json" "$assessment_run/actions.json" --catalog "$assessment_run/strategies.json" "$assessment_run/evidence.json" > "$assessment_run/evaluation.json"
```

Capture the evaluator exit status. A result of `0` means clean, `1` means at least one mismatch, `2` means invalid input, and `3` means inconclusive or blocked checks without a mismatch. If the evaluator rejects input and emits no JSON, record the error in the operator notes and report affected checks as unevaluated. Remove any empty evaluation file produced by the redirection.

## Operator notes

Keep exact commands, working directories, run statuses, and the reproducible sandbox start/reset/test procedure in the run-local `operator-notes.md`. Record host and fixture assumptions, and use placeholders for secrets. Keep reader-facing README files, plans, and reports focused on scope, test behavior, expected and observed results, ordered API calls, and evidence gaps.
