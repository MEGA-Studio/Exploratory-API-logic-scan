# Frozen Cuts commerce API contract

The supported API origin is `http://127.0.0.1:8786`. Use JSON for POST and PUT. Public authentication endpoints create sessions for their configured role and return a bearer token on successful login. Customer and admin bearer endpoints use separate role checks. Requests under the original guest cart use the pre-existing guest cookie. Amounts are integer SGD cents.

## Endpoints

| Endpoint ID | Method | Path template | Access | Path fields | Query fields | Body fields | Success status and response shape | Documented error statuses | Policy tags | Source reference | Contract state |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| products.list | GET | /api/products | public | none | none | none | 200 currency, products | 400, 404 | public | app.py Handler.route | documented |
| products.detail | GET | /api/products/{sku} | public | sku | none | none | 200 currency, product | 400, 404 | public | app.py Handler.route | documented |
| cart.read | GET | /api/cart | guest cookie | none | none | none | 200 items, currency, mode, subtotal | 400, 404 | role_scope, session_validity | app.py Handler.route | documented |
| cart.update | PUT | /api/cart/items/{sku} | guest cookie | sku | none | quantity | 200 items, currency, mode, subtotal | 400, 403, 404, 409, 415, 422 | role_scope, session_validity | app.py Handler.route | documented |
| cart.remove | DELETE | /api/cart/items/{sku} | guest cookie | sku | none | none | 200 items, currency, mode, subtotal | 400, 403, 404, 409 | role_scope, session_validity | app.py Handler.route | documented |
| checkout.start | POST | /api/checkout/sessions | guest cookie | none | none | empty JSON object | 200 session_id, checkout_url, amount_total, currency, mode | 400, 403, 404, 409, 415, 422, 502 | object_scope, role_scope, session_validity, workflow_state | app.py Handler.route | documented |
| checkout.status | GET | /api/checkout/sessions/{session_id} | guest cookie | session_id | none | none | 200 session_id, status, payment_status, amount_total, currency, mode | 400, 404, 409, 502 | object_scope, role_scope, session_validity, workflow_state | app.py Handler.route | documented |
| checkout.mock-pay | POST | /api/checkout/sessions/{session_id}/pay | guest cookie | session_id | none | empty JSON object | 200 session_id, status, payment_status, amount_total, currency, mode | 400, 403, 404, 409, 415, 422, 502 | object_scope, role_scope, session_validity, workflow_state | app.py Handler.route | documented |
| user.login | POST | /api/auth/login | public | none | none | email, password | 200 data | 400, 401, 403, 404, 409, 415, 422 | public | routes.py build_routes | documented |
| user.logout | POST | /api/auth/logout | user | none | none | empty JSON object | 200 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| user.forgot-password | POST | /api/auth/forgot-password | public | none | none | email | 202 data | 400, 403, 404, 409, 415, 422, 503 | public, workflow_state | routes.py build_routes | documented |
| user.restore-password | POST | /api/auth/restore-password | public | none | none | token, new_password | 200 data | 400, 403, 404, 409, 415, 422 | public, workflow_state | routes.py build_routes | documented |
| admin.login | POST | /api/admin/auth/login | public | none | none | email, password | 200 data | 400, 401, 403, 404, 409, 415, 422 | public | routes.py build_routes | documented |
| admin.logout | POST | /api/admin/auth/logout | admin | none | none | empty JSON object | 200 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| admin.forgot-password | POST | /api/admin/auth/forgot-password | public | none | none | email | 202 data | 400, 403, 404, 409, 415, 422, 503 | public, workflow_state | routes.py build_routes | documented |
| admin.restore-password | POST | /api/admin/auth/restore-password | public | none | none | token, new_password | 200 data | 400, 403, 404, 409, 415, 422 | public, workflow_state | routes.py build_routes | documented |
| user.signup | POST | /api/auth/signup | public | none | none | name, email, password | 201 data | 400, 403, 404, 409, 415, 422 | public | routes.py build_routes | documented |
| profile.read | GET | /api/profile | user | none | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| profile.update | PUT | /api/profile | user | none | none | name | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| profile.delete | DELETE | /api/profile | user | none | none | none | 200 data | 400, 401, 403, 404, 409 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| profile.change-password | POST | /api/profile/password | user | none | none | current_password, new_password | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| profile.activity | GET | /api/profile/activity | user | none | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| workshops.list | GET | /api/workshops | public | none | none | none | 200 data | 400, 404 | public | routes.py build_routes | documented |
| workshops.detail | GET | /api/workshops/{workshop_id} | public | workshop_id | none | none | 200 data | 400, 404 | public | routes.py build_routes | documented |
| products.comments.list | GET | /api/products/{sku}/comments | public | sku | none | none | 200 data | 400, 404 | object_scope, public | routes.py build_routes | documented |
| products.comments.detail | GET | /api/products/{sku}/comments/{comment_id} | public | sku, comment_id | none | none | 200 data | 400, 404 | object_scope, public | routes.py build_routes | documented |
| products.comments.create | POST | /api/products/{sku}/comments | user | sku | none | text | 201 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| products.comments.update | PUT | /api/products/{sku}/comments/{comment_id} | user | sku, comment_id | none | text | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| products.comments.delete | DELETE | /api/products/{sku}/comments/{comment_id} | user | sku, comment_id | none | none | 200 data | 400, 401, 403, 404, 409 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| workshops.comments.list | GET | /api/workshops/{workshop_id}/comments | public | workshop_id | none | none | 200 data | 400, 404 | object_scope, public | routes.py build_routes | documented |
| workshops.comments.detail | GET | /api/workshops/{workshop_id}/comments/{comment_id} | public | workshop_id, comment_id | none | none | 200 data | 400, 404 | object_scope, public | routes.py build_routes | documented |
| workshops.comments.create | POST | /api/workshops/{workshop_id}/comments | user | workshop_id | none | text | 201 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| workshops.comments.update | PUT | /api/workshops/{workshop_id}/comments/{comment_id} | user | workshop_id, comment_id | none | text | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| workshops.comments.delete | DELETE | /api/workshops/{workshop_id}/comments/{comment_id} | user | workshop_id, comment_id | none | none | 200 data | 400, 401, 403, 404, 409 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| registrations.mine | GET | /api/profile/registrations | user | none | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| registrations.list | GET | /api/workshops/{workshop_id}/registrations | user | workshop_id | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| registrations.detail | GET | /api/workshops/{workshop_id}/registrations/{registration_id} | user | workshop_id, registration_id | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| registrations.create | POST | /api/workshops/{workshop_id}/registrations | user | workshop_id | none | seats | 201 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| registrations.update | PUT | /api/workshops/{workshop_id}/registrations/{registration_id} | user | workshop_id, registration_id | none | seats | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| registrations.delete | DELETE | /api/workshops/{workshop_id}/registrations/{registration_id} | user | workshop_id, registration_id | none | none | 200 data | 400, 401, 403, 404, 409 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| addresses.list | GET | /api/addresses | user | none | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| addresses.detail | GET | /api/addresses/{address_id} | user | address_id | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| addresses.create | POST | /api/addresses | user | none | none | label, recipient, line1, postal_code | 201 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| addresses.update | PUT | /api/addresses/{address_id} | user | address_id | none | label, recipient, line1, postal_code | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| addresses.delete | DELETE | /api/addresses/{address_id} | user | address_id | none | none | 200 data | 400, 401, 403, 404, 409 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| orders.list | GET | /api/orders | user | none | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| orders.detail | GET | /api/orders/{order_id} | user | order_id | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| orders.create | POST | /api/orders | user | none | none | address_id, items | 201 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| orders.update | PUT | /api/orders/{order_id} | user | order_id | none | address_id, items | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| orders.delete | DELETE | /api/orders/{order_id} | user | order_id | none | none | 200 data | 400, 401, 403, 404, 409 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| orders.checkout.start | POST | /api/orders/{order_id}/checkout | user | order_id | none | empty JSON object | 200 data | 400, 401, 403, 404, 409, 415, 422, 502 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| orders.checkout.status | GET | /api/orders/{order_id}/checkout/{session_id} | user | order_id, session_id | none | none | 200 data | 400, 401, 403, 404, 409, 502 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| orders.checkout.mock-pay | POST | /api/orders/{order_id}/checkout/{session_id}/pay | user | order_id, session_id | none | empty JSON object | 200 data | 400, 401, 403, 404, 409, 415, 422, 502 | object_scope, role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| admin.activity | GET | /api/admin/activity | admin | none | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity | routes.py build_routes | documented |
| admin.users.list | GET | /api/admin/users | admin | none | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity | routes.py build_routes | documented |
| admin.users.detail | GET | /api/admin/users/{user_id} | admin | user_id | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity | routes.py build_routes | documented |
| admin.users.create | POST | /api/admin/users | admin | none | none | name, email, password | 201 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| admin.users.update | PUT | /api/admin/users/{user_id} | admin | user_id | none | name, active | 200 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| admin.users.delete | DELETE | /api/admin/users/{user_id} | admin | user_id | none | none | 200 data | 400, 401, 403, 404, 409 | role_scope, session_validity | routes.py build_routes | documented |
| admin.products.list | GET | /api/admin/products | admin | none | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity | routes.py build_routes | documented |
| admin.products.detail | GET | /api/admin/products/{sku} | admin | sku | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity | routes.py build_routes | documented |
| admin.products.create | POST | /api/admin/products | admin | none | none | sku, name, category, pack, description, unit_amount, max_quantity, active | 201 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| admin.products.update | PUT | /api/admin/products/{sku} | admin | sku | none | name, category, pack, description, unit_amount, max_quantity, active | 200 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| admin.products.delete | DELETE | /api/admin/products/{sku} | admin | sku | none | none | 200 data | 400, 401, 403, 404, 409 | role_scope, session_validity | routes.py build_routes | documented |
| admin.workshops.list | GET | /api/admin/workshops | admin | none | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity | routes.py build_routes | documented |
| admin.workshops.detail | GET | /api/admin/workshops/{workshop_id} | admin | workshop_id | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity | routes.py build_routes | documented |
| admin.workshops.create | POST | /api/admin/workshops | admin | none | none | title, description, starts_at, capacity, active | 201 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| admin.workshops.update | PUT | /api/admin/workshops/{workshop_id} | admin | workshop_id | none | title, description, starts_at, capacity, active | 200 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity | routes.py build_routes | documented |
| admin.workshops.delete | DELETE | /api/admin/workshops/{workshop_id} | admin | workshop_id | none | none | 200 data | 400, 401, 403, 404, 409 | role_scope, session_validity | routes.py build_routes | documented |
| admin.orders.list | GET | /api/admin/orders | admin | none | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| admin.orders.detail | GET | /api/admin/orders/{order_id} | admin | order_id | none | none | 200 data | 400, 401, 403, 404 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| admin.orders.create | POST | /api/admin/orders | admin | none | none | user_id, address_id, items | 201 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| admin.orders.update | PUT | /api/admin/orders/{order_id} | admin | order_id | none | address_id, items | 200 data | 400, 401, 403, 404, 409, 415, 422 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| admin.orders.delete | DELETE | /api/admin/orders/{order_id} | admin | order_id | none | none | 200 data | 400, 401, 403, 404, 409 | object_scope, role_scope, session_validity | routes.py build_routes | documented |
| admin.transactions.list | GET | /api/admin/transactions | admin | none | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| admin.transactions.detail | GET | /api/admin/transactions/{transaction_id} | admin | transaction_id | none | none | 200 data | 400, 401, 403, 404 | role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| admin.transactions.create | POST | /api/admin/transactions | admin | none | none | order_id, note | 201 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| admin.transactions.update | PUT | /api/admin/transactions/{transaction_id} | admin | transaction_id | none | note | 200 data | 400, 401, 403, 404, 409, 415, 422 | role_scope, session_validity, workflow_state | routes.py build_routes | documented |
| admin.transactions.delete | DELETE | /api/admin/transactions/{transaction_id} | admin | transaction_id | none | none | 200 data | 400, 401, 403, 404, 409 | role_scope, session_validity, workflow_state | routes.py build_routes | documented |

## Response shapes

| Shape ID | Field or nested path | JSON type | Required | Meaning |
| --- | --- | --- | --- | --- |
| Expanded API | data | object or array | yes | A record, a list of records, or an action result |
| Error | error | string | yes | Message for unsuccessful operations |
| Login | data.token, data.token_type, data.expires_in, data.user | string, string, integer, object | yes | Opaque bearer token, Bearer scheme, lifetime in seconds, and user projection |
| Customer or admin | id, name, email, role, active | strings and boolean | yes | Role-scoped profile fields. The password digest is private. |
| Product | sku, name, category, pack, description, unit_amount, max_quantity, active | strings, integers, boolean | yes | Product identifiers, pack info, server price, maximum packs, and availability |
| Workshop | id, title, description, starts_at, capacity, active, available_seats | strings, integers, boolean | available_seats on public workshop reads | Scheduled workshop and seat accounting |
| Comment | id, user_id, entity, target_id, text | strings | yes | An author's comment on a product or workshop |
| Address | id, user_id, label, recipient, line1, postal_code, country | strings | yes | Synthetic Singapore delivery address |
| Registration | id, user_id, workshop_id, seats, status | strings and integer | yes | Registration lifecycle, registered or cancelled |
| Order | id, user_id, address_id, delivery_address, items, amount_total, currency, status | strings, object, array, integer | yes | Address and price snapshot, draft, awaiting payment, paid or cancelled |
| Transaction | id, order_id, user_id, provider, status, amount_total, currency, note | strings and integer | yes | Linked fixture, mock, Stripe or manual ledger entry |
| CheckoutStart | session_id, checkout_url, currency, amount_total, mode | strings and integer | yes | Checkout session and browser destination |
| CheckoutStatus | session_id, status, payment_status, currency, amount_total, mode, transaction_id | strings, integer, nullable string | transaction_id for order checkout only | Provider state and correlated transaction |
| Activity | id, actor_id, action, entity, target_id, at | strings | yes | Timestamped domain event |
| Legacy guest cart | items, currency, mode, subtotal | array, strings, integer | yes | Cookie-owned shopping cart with server-calculated subtotal |

POST generally creates a record or performs an identified operation. PUT updates an existing record. DELETE cancels registrations and draft orders, deactivates a user, archives a product or workshop, deletes a comment or address, or voids a manual transaction. Paid provider transactions can be annotated through admin CRUD. Cancelling a Stripe page returns to the order and permits restarting the open Checkout Session.

## Actor aliases

| Actor alias | Role | Tenant or owner relationship |
| --- | --- | --- |
| guest | Visitor | Public catalog or guest cookie |
| customer | Shopper | Owns account, delivery addresses, comments, registrations and orders |
| other-customer | Shopper | Independent account and owned records |
| admin | Operator | Separate admin namespace and bearer token |
| other-admin | Operator | Independent admin sessions and password reset |

## Fixture aliases

| Fixture alias | Entity | Owner or tenant alias | Initial state |
| --- | --- | --- | --- |
| catalog | Products | storefront | 16 active products |
| user-01, user-02 | Customer | storefront | Active synthetic users |
| user-25, user-26 | Admin | storefront | Active synthetic operators |
| workshop-01, workshop-16 | Workshop | storefront | Open and limited-capacity workshops |
| address-01, order-01-1, registration-01-1, comment-01-1 | Linked business records | customer | Stable seed records |
| activity-feed | Activity | storefront | 237 historical events with actor and target links |
| synthetic-checkout | Checkout | guest or customer | Created in tests from a valid cart or order |

## Functional scope

| Functional area | Endpoint IDs | Disposition | Reason |
| --- | --- | --- | --- |
| Public or pre-session entry | products.list, products.detail, workshops.* public reads | included | Catalog, workshop and comment browsing |
| Identity and sessions | user.*, admin authentication endpoints, profile.change-password | included | Signup, login, logout and reset with separate admin sessions |
| Account or workspace settings | profile.*, addresses.* | included | Profile CRUD and multiple delivery addresses |
| Core resources | products.*, workshops.*, addresses.*, orders.* | included | Linked product, workshop, account and order records |
| Primary workflow | cart.*, checkout.*, orders.checkout.* | included | Accounts and guests can create test payments |
| Supporting workflow | registrations.*, products.comments.*, workshops.comments.* | included | Comments and capacity-based workshop booking |
| Administration | admin.users.*, admin.products.*, admin.workshops.*, admin.orders.*, admin.transactions.* | included | Admin CRUD with lifecycle rules |
| Activity and history | profile.activity, admin.activity | included | Customer-owned and operator-wide activity views |

## Contract gaps

| Endpoint ID or scope | Missing or conflicting rule | Source reference | Impact | Resolution |
| --- | --- | --- | --- | --- |
| Stripe checkout | External provider response | Stripe Checkout Sessions API | Test credentials and sandbox account are required for real provider verification | Optional test adapter and documented operator flow |
| Fulfilment | Delivery scheduling and shipping carriers | User scope | Orders carry a delivery snapshot and payment state | Mock workflow has no carrier |
| Environment | Persistence across restarts | commerce.py, store.py | Restart resets the synthetic world | Documented reset procedure |
