# Frozen Cuts commerce baseline

The approved mock listener ran on `http://127.0.0.1:8786` and stopped when verification completed. Preflight accepted 79 operations, five actor aliases and 29 representative fixture aliases. The alias inventory references the fixture set, which contains 250 business records and 237 linked historical events loaded on every restart. No external provider calls were made.

## Fixtures

| Entity | Seeded records |
| --- | ---: |
| Customers | 24 |
| Admins | 2 |
| Frozen-meat products | 16 |
| Workshops | 16 |
| Delivery addresses | 24 |
| Product and workshop comments | 48 |
| Registrations | 48 |
| Orders | 48 |
| Payment transactions | 24 |
| **Business records** | **250** |
| **Historical activity events** | **237** |

Historical actions include account creation, delivery address creation, booking, cancellation, commenting, order creation and cancellation, and payment confirmation. Each historical event links to an actor and target. Live sandbox operations append activity as they complete.

## Acceptance gates

| Requirement | Target | Observed | Evidence | Disposition |
| --- | --- | --- | --- | --- |
| Implemented API operations | 40 across eight functional areas | 79 operations verified, all eight areas covered | [API contract](API.md) and HTTP coverage below | met |
| Accounts and ownership | 18 seeded accounts with ordinary users and an operator | 24 separate customer accounts and two admin accounts, plus guest access | [User fixtures](sandbox/fixtures/users.json), H14–H25 | met |
| Business fixtures | 120 across three related entity types | 250 total, 224 outside account records, with eight populated entity types | Fixture counts and unit referential integrity checks | met |
| Activity fixtures | 100 across at least five action types | 237 across eight action types | Fixture integrity unit test, H17, H20 | met |
| End-to-end workflows | Three, with two state changes | Registration/cancellation, order/payment, customer password reset and additional workflows passed | H13, H17, H20 | met |
| Unit baseline | 10 passing cases | 22 passed | `python3 -B -m unittest discover -v -s sandbox` | met |
| HTTP baseline | 10 passing cases | 25 passed | `python3 -B sandbox/run_http.py` | met |

## Results

| Case or suite | Layer | Passed | Failed | Skipped | Actual outcome | Gap |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Guest cart and Stripe adapter | unit | 12 | 0 | 0 | Catalog, cart behavior and Stripe request serialization passed | Stripe used in-process transport |
| Expanded commerce | unit | 10 | 0 | 0 | Fixture integrity, authentication, seat accounting and order payment rules passed | none |
| Guest | HTTP integration | 10 | 0 | 0 | Storefront assets, catalog, guest cart and mock checkout passed | Browser rendering unverified |
| Expanded commerce | HTTP integration | 15 | 0 | 0 | Fixture-backed customer and admin logins, comments, workshops, registrations, orders, mock payment, admin CRUD and activity passed | External Stripe checkout unverified |

## Operation coverage

| Endpoint ID | HTTP case ID | Observed status or state | Verification status |
| --- | --- | --- | --- |
| addresses.create | H18 | 201 | verified |
| addresses.delete | H18 | 200 | verified |
| addresses.detail | H18 | 200 | verified |
| addresses.list | H18 | 200 | verified |
| addresses.update | H18 | 200 | verified |
| admin.activity | H20 | 200 | verified |
| admin.forgot-password | H14 | 202 | verified |
| admin.login | H14, H20, H21, H22, H23, H24, H25 | 200 | verified |
| admin.logout | H14 | 200 | verified |
| admin.orders.create | H24 | 201 | verified |
| admin.orders.delete | H24 | 200 | verified |
| admin.orders.detail | H24 | 200 | verified |
| admin.orders.list | H24 | 200 | verified |
| admin.orders.update | H24 | 200 | verified |
| admin.products.create | H22 | 201 | verified |
| admin.products.delete | H22 | 200 | verified |
| admin.products.detail | H22 | 200 | verified |
| admin.products.list | H22 | 200 | verified |
| admin.products.update | H22 | 200 | verified |
| admin.restore-password | H14 | 200 | verified |
| admin.transactions.create | H25 | 201 | verified |
| admin.transactions.delete | H25 | 200 | verified |
| admin.transactions.detail | H20, H25 | 200 | verified |
| admin.transactions.list | H25 | 200 | verified |
| admin.transactions.update | H25 | 200 | verified |
| admin.users.create | H21 | 201 | verified |
| admin.users.delete | H21 | 200 | verified |
| admin.users.detail | H21 | 200 | verified |
| admin.users.list | H21 | 200 | verified |
| admin.users.update | H21 | 200 | verified |
| admin.workshops.create | H23 | 201 | verified |
| admin.workshops.delete | H23 | 200 | verified |
| admin.workshops.detail | H23 | 200 | verified |
| admin.workshops.list | H23 | 200 | verified |
| admin.workshops.update | H23 | 200 | verified |
| cart.read | H01, H02, H03, H04, H05, H06, H07, H08, H09, H10 | 200 | verified |
| cart.remove | H04 | 200 | verified |
| cart.update | H03, H04, H07, H08, H09, H10 | 200 | verified |
| checkout.mock-pay | H08 | 200 | verified |
| checkout.start | H07, H08, H09, H10 | 200 | verified |
| checkout.status | H08 | 200 | verified |
| orders.checkout.mock-pay | H20 | 200 | verified |
| orders.checkout.start | H20 | 200 | verified |
| orders.checkout.status | H20 | 200 | verified |
| orders.create | H19, H20 | 201 | verified |
| orders.delete | H19 | 200 | verified |
| orders.detail | H19, H20 | 200 | verified |
| orders.list | H19 | 200 | verified |
| orders.update | H19 | 200 | verified |
| products.comments.create | H15 | 201 | verified |
| products.comments.delete | H15 | 200 | verified |
| products.comments.detail | H15 | 200 | verified |
| products.comments.list | H15 | 200 | verified |
| products.comments.update | H15 | 200 | verified |
| products.detail | H02 | 200 | verified |
| products.list | H02 | 200 | verified |
| profile.activity | H11, H17 | 200 | verified |
| profile.change-password | H12 | 200 | verified |
| profile.delete | H12 | 200 | verified |
| profile.read | H11 | 200 | verified |
| profile.update | H11 | 200 | verified |
| registrations.create | H17 | 201 | verified |
| registrations.delete | H17 | 200 | verified |
| registrations.detail | H17 | 200 | verified |
| registrations.list | H17 | 200 | verified |
| registrations.mine | H17 | 200 | verified |
| registrations.update | H17 | 200 | verified |
| user.forgot-password | H13 | 202 | verified |
| user.login | H11, H12, H13, H15, H16, H17, H18, H19, H20, H21, H22, H23, H24, H25 | 200 | verified |
| user.logout | H11 | 200 | verified |
| user.restore-password | H13 | 200 | verified |
| user.signup | H11, H12, H13, H17 | 201 | verified |
| workshops.comments.create | H16 | 201 | verified |
| workshops.comments.delete | H16 | 200 | verified |
| workshops.comments.detail | H16 | 200 | verified |
| workshops.comments.list | H16 | 200 | verified |
| workshops.comments.update | H16 | 200 | verified |
| workshops.detail | H16, H17 | 200 | verified |
| workshops.list | H16 | 200 | verified |
