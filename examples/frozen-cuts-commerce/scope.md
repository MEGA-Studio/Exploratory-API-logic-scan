# Scope

This is the historical scope of the packaged trial. Confirm the scope for a fresh live run.

| Field | Value |
| --- | --- |
| Platform and run ID | Frozen Cuts commerce, `20261209T054841Z_frozen-meat-commerce-sandbox` |
| Exact HTTP(S) origin and preflight hint | `http://127.0.0.1:8786`, `loopback-looking` |
| Target mode (new mock, disposable clone, or existing isolated sandbox) | Expanded disposable copy of the prior Frozen Cuts sandbox with mock checkout and opt-in Stripe test mode |
| Allowed API families and actions | Guest catalog and cart, customer authentication and password reset, profile and addresses, product and workshop comments, workshop registrations, order lifecycle and simulated payment, customer history, admin authentication and user/product/workshop/order/transaction CRUD with admin activity |
| Approved origins for harness instances, including whether temporary loopback ports are included | The approved loopback origin only. The harness uses a separate temporary mailbox directory and no temporary ports. |
| Exclusions | External Stripe calls, live payments, and real identities or addresses. Hosted Stripe verification is deferred pending separate authorization. |
| Data class (synthetic or already masked) and source alias | Synthetic catalog and guest data from `catalog-seed`. Linked business records and history from `commerce-seed` (`sandbox/seed.py` and `sandbox/fixtures/`). The HTTP harness uses synthetic fixture logins and generates transient passwords, bearer tokens and reset messages. |
| Actor roles and tenant relationships, with aliases only | Guest visitors, customers with individually owned resources, operators with the separate admin role. One synthetic storefront. |
| Confirmation state, confirmation timestamp if known, and a concise record of what the user confirmed | On 2026-12-09 the user selected “Approve expanded loopback baseline” and later “Approve this planning scope” for the same loopback origin and synthetic data. Planning includes guest, customer and admin flows, workshop lifecycle, mock checkout and an offline Stripe adapter. The user then explicitly authorized execution of the 24 planned checks with the simulator and offline Stripe adapter, with hosted verification deferred. |
