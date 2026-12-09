# Operator notes

Open the assessment repo root in Codex or Claude Code. Use Python 3.10 or newer. Start with the [scope](scope.md), [inventory](endpoints.json), and [baseline](baseline.md).

```sh
assessment_run='examples/frozen-cuts-commerce'
python3 -B review.py preflight "$assessment_run/endpoints.json"
python3 -B -m unittest discover -v -s "$assessment_run/sandbox"
python3 -B "$assessment_run/sandbox/run_http.py"
```

The HTTP command runs at `http://127.0.0.1:8786`, uses the synthetic logins from `users.json` and provisions a temporary reset mailbox, records endpoint IDs and response statuses, then stops its listener. Run it with the port free. The baseline recreates disposable state from the example fixtures.

## Edit the synthetic fixtures

Edit these JSON arrays, then restart the sandbox to load them.

| File | Seed rows | Fields to edit |
| --- | ---: | --- |
| [users.json](sandbox/fixtures/users.json) | 26 | Name, lowercase email, synthetic password, role and active status |
| [orders.json](sandbox/fixtures/orders.json) | 48 | Owner, address snapshot, line items, totals and status |
| [workshops.json](sandbox/fixtures/workshops.json) | 16 | Title, description, start time, capacity and active status |
| [activity.json](sandbox/fixtures/activity.json) | 237 | Actor, action, target and timestamp |

Keep IDs unique within each file. Preserve the existing customer and workshop IDs because generated addresses, comments, and registrations reference them. An order must use an address belonging to its owner. Order prices are snapshots in SGD cents. If you edit a line price or quantity, update its `line_amount` and the order's `amount_total`. Paid orders produce linked fixture transactions at startup. If you remove a record or change its payment status, also update any corresponding activity that refers to an order or transaction that will no longer exist. Use synthetic passwords of 12 to 128 characters. The sandbox hashes them on startup.

## Interactive local use

Start the storefront to use the synthetic email and password pairs in [users.json](sandbox/fixtures/users.json). You can still set `SANDBOX_SEED_PASSWORD` to override all fixture passwords for that process.

```sh
assessment_run='examples/frozen-cuts-commerce'
frozen_mailbox_dir=$(mktemp -d)
python3 -B "$assessment_run/sandbox/app.py" --reset-mailbox "$frozen_mailbox_dir/messages.jsonl"
```

Open [Frozen Cuts](http://127.0.0.1:8786) for the guest cart, or call the JSON API from your client. Try `shopper01@example.test` with `FrozenCutsTest-user-01` on the customer login endpoint, or `admin25@example.test` with `FrozenCutsTest-user-25` on the admin login endpoint. Restarting restores the fixtures and invalidates sessions, payment attempts, and reset tokens.

### Signed-in customer

1. Send `POST /api/auth/login` with JSON `email` and `password`. Extract `data.token`.
2. Send the token as `Authorization: Bearer <token>` on protected calls. The tokens expire after one hour. Password updates and account deactivation revoke existing tokens.
3. To draft a seeded customer's order, send `POST /api/orders` with `{"address_id":"address-01","items":[{"sku":"beef-ribeye","quantity":2}]}` using the token for `shopper01@example.test`.
4. Send `POST /api/orders/{order_id}/checkout` with `{}`. In mock mode, send `POST /api/orders/{order_id}/checkout/{session_id}/pay` with `{}` to simulate payment. Read the reconciled payment via `GET /api/orders/{order_id}/checkout/{session_id}` with the same bearer token. Order and transaction views reflect the confirmed result.
5. For a workshop, send `POST /api/workshops/{workshop_id}/registrations` with `{"seats":1}`. Update a registration with `PUT` and cancel it with `DELETE` on the registration URL. `GET /api/profile/activity` shows events performed by the signed-in customer.

New accounts use `POST /api/auth/signup` with JSON `name`, `email`, and `password`. Use the address API to add a delivery address before creating an order.

### Admin and password reset

Use `POST /api/admin/auth/login` with a seed admin's synthetic email. Admin CRUD and activity require the resulting admin bearer token. Use the role's auth namespace for logout, forgot-password and restore-password. Forgot-password accepts `{"email":"…"}` and returns a generic acknowledgement. Retrieve the token through the local mailbox and submit it along with `new_password` to restore-password. Reset tokens are one-time values valid for 15 minutes. The optional mailbox path must be outside the recorded run. Keep it private and dispose of temporary messages when finished.

### Stripe test mode

Set `STRIPE_SECRET_KEY` privately from a Stripe sandbox, then restart with `--payments stripe`. Open the returned `checkout_url` in your browser, use Stripe's synthetic test card, then verify the returned order session with your API client's bearer token. Guest checkout still uses the cookie-backed storefront. The HTTP baseline exercises the mock provider only. [Stripe testing](https://docs.stripe.com/testing) · [Checkout Session create](https://docs.stripe.com/api/checkout/sessions/create) · [Checkout Session retrieve](https://docs.stripe.com/api/checkout/sessions/retrieve)

## Assessment planning

From the repo root, run the offline validators for the approved planning scope.

```sh
assessment_run='examples/frozen-cuts-commerce'
python3 -B review.py preflight "$assessment_run/endpoints.json"
python3 -B review.py validate "$assessment_run/endpoints.json" "$assessment_run/assessment-actions.json" --catalog "$assessment_run/assessment-catalog.json"
```

Both completed successfully. The preflight classified the origin as `loopback-looking` with 79 operations. The manifest validated 24 checks across those 79 operations. See the [assessment plan](ASSESSMENT_PLAN.md) for expected facts and evidence sources. This stage made no network requests and collected no assessment evidence.

## Assessment execution

The recorded run covered 24 checks with simulated payments and the offline Stripe adapter. The scope record documents the original trial. Confirm the current scope before a fresh live replay, and point the commands below at a writable copy of this example to retain the bundled evidence. The assessment harness binds the existing app handler to the approved loopback port, uses fresh synthetic state per independent case and stops the listener on completion. The Stripe adapter's transport is replaced with an in-process test double. The credential and reset-message values stay in memory while the harness runs.

```sh
assessment_run='examples/frozen-cuts-commerce'
python3 -B "$assessment_run/sandbox/assessment_checks.py"
python3 -B review.py evaluate "$assessment_run/endpoints.json" "$assessment_run/assessment-actions.json" "$assessment_run/assessment-evidence.json" --catalog "$assessment_run/assessment-catalog.json" > "$assessment_run/assessment-evaluation.json"
```

The initial run exposed a checkout setup issue in the harness. Some setup calls used the guest default instead of the signed-in customer, so three checks had incomplete observations. The harness was corrected and all 24 checks were rerun from fresh fixtures. The final evidence contains 181 observations and 520 measured facts across 79 operations. The evaluator exited 0 with 24 passing checks. Hosted Stripe verification remains deferred. See the [report](ASSESSMENT_REPORT.md), [structured evidence](assessment-evidence.json), and [sanitized call trace](api-calls.md).
