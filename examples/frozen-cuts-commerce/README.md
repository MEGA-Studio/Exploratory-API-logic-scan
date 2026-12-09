# Frozen Cuts commerce

This example packages a runnable frozen-meat storefront, customer and admin APIs, and a completed local assessment. The sandbox includes a guest cart, bearer-token login, comments, workshop registrations, delivery addresses, orders, and checkout. All records and fixture passwords are synthetic.

| Artifact | What it shows |
| --- | --- |
| [API reference](API.md) and [endpoint inventory](endpoints.json) | 79 operations across guest, customer, and admin workflows |
| [Editable fixtures](sandbox/fixtures/) and [unit test plan](UNIT_TEST_PLAN.md) | 250 linked business records and 237 activity events, with unit and HTTP baseline cases |
| [Assessment plan](ASSESSMENT_PLAN.md), [action manifest](assessment-actions.json), and [strategy catalog](assessment-catalog.json) | 24 planned checks and their expected observations |
| [Assessment report](ASSESSMENT_REPORT.md), [evidence](assessment-evidence.json), and [API call trace](api-calls.md) | The completed trial with 181 observations, 520 measured facts, and all 24 checks passing |
| [Operator notes](operator-notes.md) | Local startup, fixture editing, login, payment simulation, and test commands |

The trial used simulated payments and an offline transport for the Stripe adapter. Hosted Stripe verification remains deferred. The [scope](scope.md) records the original trial's authorization.

## Verify the packaged evidence

From the repository root, use Python 3.10 or later. Reevaluation reads the saved evidence entirely offline. The last command runs the sandbox unit tests.

```sh
frozen_example='examples/frozen-cuts-commerce'
python3 -B -m tools.review preflight "$frozen_example/endpoints.json"
python3 -B -m tools.review validate "$frozen_example/endpoints.json" "$frozen_example/assessment-actions.json" --catalog "$frozen_example/assessment-catalog.json"
python3 -B -m tools.review evaluate "$frozen_example/endpoints.json" "$frozen_example/assessment-actions.json" "$frozen_example/assessment-evidence.json" --catalog "$frozen_example/assessment-catalog.json"
python3 -B -m unittest discover -s "$frozen_example/sandbox"
```

## Start a local sandbox

After confirming the loopback scope for your run, start the sandbox from the repository root:

```sh
python3 -B examples/frozen-cuts-commerce/sandbox/app.py
```

Open [Frozen Cuts](http://127.0.0.1:8786). The app defaults to mock payments and reloads the JSON seed data when restarted. Login examples and the optional local password-reset mailbox are described in the [operator notes](operator-notes.md).

To collect fresh assessment evidence, copy this example to a writable run directory and use the assessment commands in that copy. The harness writes a new evidence file and API trace alongside the copied manifest.
