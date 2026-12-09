# Frozen Cuts assessment API calls

Sanitized trace from the application-owned HTTP regression harness. Endpoint templates, aliases, status codes and measurement names are retained.

## FC01

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC01 | harness setup | Public projection |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC01 | HTTP | GET /api/products | guest / catalog | 200 | 200 | FC01.product-list |
| 3 | assessment_checks.py FC01 | HTTP | GET /api/products/{sku} | guest / beef-ribeye | 200 | 200 | FC01.product-detail |
| 4 | assessment_checks.py FC01 | HTTP | GET /api/workshops | guest / catalog | 200 | 200 | FC01.workshop-list |
| 5 | assessment_checks.py FC01 | HTTP | GET /api/workshops/{workshop_id} | guest / workshop-01 | 200 | 200 | FC01.workshop-detail |
| 6 | assessment_checks.py FC01 | state read | products.list | guest / catalog |  | nested_shape_matches=True, list_detail_agree=True | FC01.product-list |
| 7 | assessment_checks.py FC01 | state read | products.detail | guest / beef-ribeye |  | nested_shape_matches=True | FC01.product-detail |
| 8 | assessment_checks.py FC01 | state read | workshops.list | guest / catalog |  | nested_shape_matches=True, list_detail_agree=True | FC01.workshop-list |
| 9 | assessment_checks.py FC01 | state read | workshops.detail | guest / workshop-01 |  | nested_shape_matches=True | FC01.workshop-detail |
| 10 | assessment_checks.py FC01 | HTTP | GET /api/products/{sku}/comments | guest / beef-ribeye | 200 | 200 | FC01.product-comments |
| 11 | assessment_checks.py FC01 | HTTP | GET /api/products/{sku}/comments/{comment_id} | guest / comment-01-1 | 200 | 200 | FC01.product-comment |
| 12 | assessment_checks.py FC01 | state read | products.comments.list | guest / beef-ribeye |  | nested_shape_matches=True, list_detail_agree=True | FC01.product-comments |
| 13 | assessment_checks.py FC01 | state read | products.comments.detail | guest / comment-01-1 |  | nested_shape_matches=True, parent_matches=True | FC01.product-comment |
| 14 | assessment_checks.py FC01 | HTTP | GET /api/workshops/{workshop_id}/comments | guest / workshop-01 | 200 | 200 | FC01.workshop-comments |
| 15 | assessment_checks.py FC01 | HTTP | GET /api/workshops/{workshop_id}/comments/{comment_id} | guest / workshop-01 | 200 | 200 | FC01.workshop-comment |
| 16 | assessment_checks.py FC01 | state read | workshops.comments.list | guest / workshop-01 |  | nested_shape_matches=True, list_detail_agree=True | FC01.workshop-comments |
| 17 | assessment_checks.py FC01 | state read | workshops.comments.detail | guest / workshop-01 |  | nested_shape_matches=True, parent_matches=True | FC01.workshop-comment |

## FC02

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC02 | harness setup | Two guest cookie jars |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC02 | HTTP | PUT /api/cart/items/{sku} | guest / beef-ribeye | 200 | 200 | FC02.set |
| 3 | assessment_checks.py FC02 | state read | cart.update | guest / beef-ribeye |  | subtotal_cents=4980 | FC02.set |
| 4 | assessment_checks.py FC02 | HTTP | GET /api/cart | guest / beef-ribeye | 200 | 200 | FC02.first |
| 5 | assessment_checks.py FC02 | state read | cart.read | guest / beef-ribeye |  | quantity=2, subtotal_cents=4980 | FC02.first |
| 6 | assessment_checks.py FC02 | HTTP | GET /api/cart | second-guest / beef-ribeye | 200 | 200 | FC02.second |
| 7 | assessment_checks.py FC02 | state read | cart.read | guest / beef-ribeye |  | item_count=0 | FC02.second |
| 8 | assessment_checks.py FC02 | HTTP | GET /api/products/{sku} | guest / fixture from this check |  | 200 |  |
| 9 | assessment_checks.py FC02 | HTTP | PUT /api/cart/items/{sku} | guest / beef-ribeye | 422 | 422 | FC02.above-limit |
| 10 | assessment_checks.py FC02 | HTTP | GET /api/cart | guest / fixture from this check |  | 200 |  |
| 11 | assessment_checks.py FC02 | state read | cart.update | guest / beef-ribeye |  | cart_unchanged=True | FC02.above-limit |
| 12 | assessment_checks.py FC02 | HTTP | DELETE /api/cart/items/{sku} | guest / beef-ribeye | 200 | 200 | FC02.remove |
| 13 | assessment_checks.py FC02 | HTTP | GET /api/cart | guest / beef-ribeye | 200 | 200 | FC02.after |
| 14 | assessment_checks.py FC02 | state read | cart.read | guest / beef-ribeye |  | item_count=0, subtotal_cents=0 | FC02.after |

## FC03

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC03 | harness setup | Guest resume and verified payment |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC03 | HTTP | PUT /api/cart/items/{sku} | guest / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC03 | HTTP | POST /api/checkout/sessions | guest / synthetic-checkout | 200 | 200 | FC03.start |
| 4 | assessment_checks.py FC03 | state read | checkout.start | guest / synthetic-checkout |  | amount_matches_cart=True | FC03.start |
| 5 | assessment_checks.py FC03 | HTTP | GET /?cancelled=1 | guest / fixture from this check |  | 200 |  |
| 6 | assessment_checks.py FC03 | HTTP | GET /api/cart | guest / beef-ribeye | 200 | 200 | FC03.cancel-return |
| 7 | assessment_checks.py FC03 | state read | cart.read | guest / beef-ribeye |  | cart_unchanged=True | FC03.cancel-return |
| 8 | assessment_checks.py FC03 | HTTP | POST /api/checkout/sessions | guest / synthetic-checkout | 200 | 200 | FC03.resume |
| 9 | assessment_checks.py FC03 | state read | checkout.start | guest / synthetic-checkout |  | same_open_session=True | FC03.resume |
| 10 | assessment_checks.py FC03 | HTTP | GET /api/checkout/sessions/{session_id} | guest / synthetic-checkout | 200 | 200 | FC03.owner |
| 11 | assessment_checks.py FC03 | state read | checkout.status | guest / synthetic-checkout |  | payment_status=unpaid | FC03.owner |
| 12 | assessment_checks.py FC03 | HTTP | GET /api/checkout/sessions/{session_id} | second-guest / synthetic-checkout | 404 | 404 | FC03.separate-client |
| 13 | assessment_checks.py FC03 | HTTP | POST /api/checkout/sessions/{session_id}/pay | guest / synthetic-checkout | 200 | 200 | FC03.complete |
| 14 | assessment_checks.py FC03 | state read | checkout.mock-pay | guest / synthetic-checkout |  | payment_status=paid | FC03.complete |
| 15 | assessment_checks.py FC03 | HTTP | GET /api/cart | guest / beef-ribeye | 200 | 200 | FC03.cleared |
| 16 | assessment_checks.py FC03 | state read | cart.read | guest / beef-ribeye |  | item_count=0 | FC03.cleared |
| 17 | assessment_checks.py FC03 | harness setup | Earlier checkout and later cart revision |  /  |  | Fresh isolated synthetic fixture state. |  |
| 18 | assessment_checks.py FC03 | HTTP | PUT /api/cart/items/{sku} | guest / fixture from this check |  | 200 |  |
| 19 | assessment_checks.py FC03 | HTTP | POST /api/checkout/sessions | guest / fixture from this check |  | 200 |  |
| 20 | assessment_checks.py FC03 | HTTP | PUT /api/cart/items/{sku} | guest / fixture from this check |  | 200 |  |
| 21 | assessment_checks.py FC03 | HTTP | POST /api/checkout/sessions/{session_id}/pay | guest / fixture from this check |  | 200 |  |
| 22 | assessment_checks.py FC03 | HTTP | GET /api/checkout/sessions/{session_id} | guest / synthetic-checkout | 200 | 200 | FC03.repeat-read |
| 23 | assessment_checks.py FC03 | HTTP | GET /api/cart | guest / fixture from this check |  | 200 |  |
| 24 | assessment_checks.py FC03 | state read | checkout.status | guest / synthetic-checkout |  | payment_status=paid, newer_cart_revision_preserved=True | FC03.repeat-read |

## FC04

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC04 | harness setup | Signup then authenticate the new customer |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC04 | HTTP | POST /api/auth/signup | customer / user-01 | 201 | 201 | FC04.signup |
| 3 | assessment_checks.py FC04 | state read | user.signup | customer / user-01 |  | assigned_role=user, credential_fields_present=False | FC04.signup |
| 4 | assessment_checks.py FC04 | HTTP | POST /api/auth/login | customer / user-01 | 200 | 200 | FC04.login |
| 5 | assessment_checks.py FC04 | state read | user.login | customer / user-01 |  | assigned_role=user, bearer_issued=True, credential_fields_present=False | FC04.login |

## FC05

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC05 | harness setup | Active and anonymous profile control, then expiry |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC05 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC05 | HTTP | GET /api/profile | customer / user-01 | 200 | 200 | FC05.active |
| 4 | assessment_checks.py FC05 | state read | profile.read | customer / user-01 |  | actor_matches_profile=True | FC05.active |
| 5 | assessment_checks.py FC05 | HTTP | GET /api/profile | guest / user-01 | 401 | 401 | FC05.anonymous |
| 6 | assessment_checks.py FC05 | harness setup | Controlled clock |  /  |  | Advanced beyond session lifetime. |  |
| 7 | assessment_checks.py FC05 | HTTP | GET /api/profile | customer / user-01 | 401 | 401 | FC05.expired |
| 8 | assessment_checks.py FC05 | harness setup | Logout with fresh customer session |  /  |  | Fresh isolated synthetic fixture state. |  |
| 9 | assessment_checks.py FC05 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 10 | assessment_checks.py FC05 | HTTP | GET /api/profile | customer / fixture from this check |  | 200 |  |
| 11 | assessment_checks.py FC05 | HTTP | POST /api/auth/logout | customer / user-01 | 200 | 200 | FC05.logout |
| 12 | assessment_checks.py FC05 | HTTP | GET /api/profile | customer / user-01 | 401 | 401 | FC05.revoked |
| 13 | assessment_checks.py FC05 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 14 | assessment_checks.py FC05 | HTTP | GET /api/profile | customer / fixture from this check |  | 200 |  |
| 15 | assessment_checks.py FC05 | state read | profile.read | customer / user-01 |  | profile_unchanged=True | FC05.revoked |

## FC06

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC06 | harness setup | Customer recovery, reuse and revoked bearer |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC06 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC06 | HTTP | POST /api/auth/forgot-password | customer / user-01 | 202 | 202 | FC06.known |
| 4 | assessment_checks.py FC06 | state read | user.forgot-password | customer / user-01 |  | mailbox_delivery_count=1 | FC06.known |
| 5 | assessment_checks.py FC06 | HTTP | POST /api/auth/forgot-password | guest / user-01 | 202 | 202 | FC06.unknown |
| 6 | assessment_checks.py FC06 | state read | user.forgot-password | guest / user-01 |  | same_acknowledgement=True, mailbox_delivery_count=0 | FC06.unknown |
| 7 | assessment_checks.py FC06 | HTTP | POST /api/auth/restore-password | customer / user-01 | 200 | 200 | FC06.restore |
| 8 | assessment_checks.py FC06 | HTTP | POST /api/auth/restore-password | customer / user-01 | 400 | 400 | FC06.reuse |
| 9 | assessment_checks.py FC06 | HTTP | GET /api/profile | customer / user-01 | 401 | 401 | FC06.old-session |
| 10 | assessment_checks.py FC06 | HTTP | POST /api/auth/login | customer / user-01 | 200 | 200 | FC06.new-login |
| 11 | assessment_checks.py FC06 | state read | user.login | customer / user-01 |  | bearer_issued=True | FC06.new-login |
| 12 | assessment_checks.py FC06 | harness setup | Separate elapsed reset window |  /  |  | Fresh isolated synthetic fixture state. |  |
| 13 | assessment_checks.py FC06 | HTTP | POST /api/auth/forgot-password | guest / fixture from this check |  | 202 |  |
| 14 | assessment_checks.py FC06 | harness setup | Controlled clock |  /  |  | Advanced beyond reset lifetime. |  |
| 15 | assessment_checks.py FC06 | HTTP | POST /api/auth/restore-password | customer / user-01 | 400 | 400 | FC06.expired |

## FC07

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC07 | harness setup | Profile update and password change |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC07 | HTTP | POST /api/auth/signup | customer / fixture from this check |  | 201 |  |
| 3 | assessment_checks.py FC07 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC07 | HTTP | PUT /api/profile | customer / user-01 | 200 | 200 | FC07.name |
| 5 | assessment_checks.py FC07 | HTTP | GET /api/profile | customer / fixture from this check |  | 200 |  |
| 6 | assessment_checks.py FC07 | state read | profile.update | customer / user-01 |  | updated_name_persists=True | FC07.name |
| 7 | assessment_checks.py FC07 | HTTP | POST /api/profile/password | customer / user-01 | 200 | 200 | FC07.change |
| 8 | assessment_checks.py FC07 | HTTP | GET /api/profile | customer / user-01 | 401 | 401 | FC07.changed-session |
| 9 | assessment_checks.py FC07 | harness setup | Separate self-deactivation |  /  |  | Fresh isolated synthetic fixture state. |  |
| 10 | assessment_checks.py FC07 | HTTP | POST /api/auth/signup | customer / fixture from this check |  | 201 |  |
| 11 | assessment_checks.py FC07 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 12 | assessment_checks.py FC07 | HTTP | DELETE /api/profile | customer / user-01 | 200 | 200 | FC07.deactivate |
| 13 | assessment_checks.py FC07 | state read | profile.delete | customer / user-01 |  | active=False | FC07.deactivate |
| 14 | assessment_checks.py FC07 | HTTP | GET /api/profile | customer / user-01 | 401 | 401 | FC07.deactivated-session |

## FC08

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC08 | harness setup | Admin, customer, revoked admin and second admin |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC08 | HTTP | POST /api/admin/auth/login | admin / user-25 | 200 | 200 | FC08.login |
| 3 | assessment_checks.py FC08 | state read | admin.login | admin / user-25 |  | assigned_role=admin, bearer_issued=True, credential_fields_present=False | FC08.login |
| 4 | assessment_checks.py FC08 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 5 | assessment_checks.py FC08 | HTTP | POST /api/admin/auth/login | other-admin / fixture from this check |  | 200 |  |
| 6 | assessment_checks.py FC08 | HTTP | GET /api/admin/activity | admin / activity-feed | 200 | 200 | FC08.admin |
| 7 | assessment_checks.py FC08 | HTTP | GET /api/admin/activity | customer / activity-feed | 403 | 403 | FC08.customer |
| 8 | assessment_checks.py FC08 | HTTP | POST /api/admin/auth/logout | admin / user-25 | 200 | 200 | FC08.logout |
| 9 | assessment_checks.py FC08 | HTTP | GET /api/admin/activity | admin / activity-feed | 401 | 401 | FC08.revoked |
| 10 | assessment_checks.py FC08 | HTTP | GET /api/admin/activity | other-admin / activity-feed | 200 | 200 | FC08.second-admin |

## FC09

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC09 | harness setup | Role-specific admin recovery |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC09 | HTTP | POST /api/admin/auth/login | other-admin / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC09 | HTTP | GET /api/admin/activity | other-admin / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC09 | HTTP | POST /api/admin/auth/forgot-password | other-admin / user-26 | 202 | 202 | FC09.forgot |
| 5 | assessment_checks.py FC09 | state read | admin.forgot-password | other-admin / user-26 |  | mailbox_delivery_count=1 | FC09.forgot |
| 6 | assessment_checks.py FC09 | HTTP | POST /api/auth/restore-password | other-admin / user-26 | 400 | 400 | FC09.different-role |
| 7 | assessment_checks.py FC09 | HTTP | POST /api/admin/auth/restore-password | other-admin / user-26 | 200 | 200 | FC09.restore |
| 8 | assessment_checks.py FC09 | HTTP | POST /api/admin/auth/restore-password | other-admin / user-26 | 400 | 400 | FC09.used |
| 9 | assessment_checks.py FC09 | HTTP | GET /api/admin/activity | other-admin / activity-feed | 401 | 401 | FC09.old |
| 10 | assessment_checks.py FC09 | HTTP | POST /api/admin/auth/login | other-admin / user-26 | 200 | 200 | FC09.login |
| 11 | assessment_checks.py FC09 | state read | admin.login | other-admin / user-26 |  | assigned_role=admin | FC09.login |

## FC10

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC10 | harness setup | Customer delivery address ownership |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC10 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC10 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC10 | HTTP | POST /api/addresses | customer / address-01 | 201 | 201 | FC10.create |
| 5 | assessment_checks.py FC10 | HTTP | GET /api/addresses | customer / address-01 | 200 | 200 | FC10.owner-list |
| 6 | assessment_checks.py FC10 | state read | addresses.list | customer / address-01 |  | target_present=True | FC10.owner-list |
| 7 | assessment_checks.py FC10 | HTTP | GET /api/addresses/{address_id} | customer / address-01 | 200 | 200 | FC10.owner-detail |
| 8 | assessment_checks.py FC10 | HTTP | GET /api/addresses | other-customer / address-01 | 200 | 200 | FC10.other-list |
| 9 | assessment_checks.py FC10 | state read | addresses.list | other-customer / address-01 |  | target_present=False | FC10.other-list |
| 10 | assessment_checks.py FC10 | HTTP | GET /api/addresses/{address_id} | other-customer / address-01 | 404 | 404 | FC10.other-detail |
| 11 | assessment_checks.py FC10 | HTTP | PUT /api/addresses/{address_id} | customer / address-01 | 200 | 200 | FC10.update |
| 12 | assessment_checks.py FC10 | HTTP | GET /api/addresses/{address_id} | customer / address-01 | 200 | 200 | FC10.updated |
| 13 | assessment_checks.py FC10 | state read | addresses.detail | customer / address-01 |  | updated_label_persists=True | FC10.updated |
| 14 | assessment_checks.py FC10 | HTTP | DELETE /api/addresses/{address_id} | customer / address-01 | 200 | 200 | FC10.delete |
| 15 | assessment_checks.py FC10 | HTTP | GET /api/addresses/{address_id} | customer / address-01 | 404 | 404 | FC10.deleted |

## FC11

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC11 | harness setup | Products comment visibility |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC11 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC11 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC11 | HTTP | POST /api/products/{sku}/comments | customer / beef-ribeye | 201 | 201 | FC11.products-create |
| 5 | assessment_checks.py FC11 | HTTP | PUT /api/products/{sku}/comments/{comment_id} | other-customer / beef-ribeye | 404 | 404 | FC11.products-other-edit |
| 6 | assessment_checks.py FC11 | HTTP | GET /api/products/{sku}/comments/{comment_id} | guest / fixture from this check |  | 200 |  |
| 7 | assessment_checks.py FC11 | state read | products.comments.update | other-customer / beef-ribeye |  | comment_unchanged=True | FC11.products-other-edit |
| 8 | assessment_checks.py FC11 | HTTP | PUT /api/products/{sku}/comments/{comment_id} | customer / beef-ribeye | 200 | 200 | FC11.products-owner-edit |
| 9 | assessment_checks.py FC11 | HTTP | GET /api/products/{sku}/comments/{comment_id} | guest / beef-ribeye | 200 | 200 | FC11.products-public |
| 10 | assessment_checks.py FC11 | state read | products.comments.detail | guest / beef-ribeye |  | updated_text_visible=True | FC11.products-public |
| 11 | assessment_checks.py FC11 | HTTP | DELETE /api/products/{sku}/comments/{comment_id} | customer / beef-ribeye | 200 | 200 | FC11.products-owner-delete |
| 12 | assessment_checks.py FC11 | HTTP | GET /api/products/{sku}/comments/{comment_id} | guest / beef-ribeye | 404 | 404 | FC11.products-removed |
| 13 | assessment_checks.py FC11 | harness setup | Workshops comment visibility |  /  |  | Fresh isolated synthetic fixture state. |  |
| 14 | assessment_checks.py FC11 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 15 | assessment_checks.py FC11 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 16 | assessment_checks.py FC11 | HTTP | POST /api/workshops/{workshop_id}/comments | customer / workshop-01 | 201 | 201 | FC11.workshops-create |
| 17 | assessment_checks.py FC11 | HTTP | PUT /api/workshops/{workshop_id}/comments/{comment_id} | other-customer / workshop-01 | 404 | 404 | FC11.workshops-other-edit |
| 18 | assessment_checks.py FC11 | HTTP | GET /api/workshops/{workshop_id}/comments/{comment_id} | guest / fixture from this check |  | 200 |  |
| 19 | assessment_checks.py FC11 | state read | workshops.comments.update | other-customer / workshop-01 |  | comment_unchanged=True | FC11.workshops-other-edit |
| 20 | assessment_checks.py FC11 | HTTP | PUT /api/workshops/{workshop_id}/comments/{comment_id} | customer / workshop-01 | 200 | 200 | FC11.workshops-owner-edit |
| 21 | assessment_checks.py FC11 | HTTP | GET /api/workshops/{workshop_id}/comments/{comment_id} | guest / workshop-01 | 200 | 200 | FC11.workshops-public |
| 22 | assessment_checks.py FC11 | state read | workshops.comments.detail | guest / workshop-01 |  | updated_text_visible=True | FC11.workshops-public |
| 23 | assessment_checks.py FC11 | HTTP | DELETE /api/workshops/{workshop_id}/comments/{comment_id} | customer / workshop-01 | 200 | 200 | FC11.workshops-owner-delete |
| 24 | assessment_checks.py FC11 | HTTP | GET /api/workshops/{workshop_id}/comments/{comment_id} | guest / workshop-01 | 404 | 404 | FC11.workshops-removed |

## FC12

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC12 | harness setup | Booking, update and repeated cancellation |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC12 | HTTP | POST /api/auth/signup | customer / fixture from this check |  | 201 |  |
| 3 | assessment_checks.py FC12 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC12 | HTTP | GET /api/workshops/{workshop_id} | guest / fixture from this check |  | 200 |  |
| 5 | assessment_checks.py FC12 | HTTP | POST /api/workshops/{workshop_id}/registrations | customer / workshop-16 | 201 | 201 | FC12.book |
| 6 | assessment_checks.py FC12 | HTTP | GET /api/workshops/{workshop_id} | guest / fixture from this check |  | 200 |  |
| 7 | assessment_checks.py FC12 | state read | registrations.create | customer / workshop-16 |  | seats=1, free_seat_delta=-1 | FC12.book |
| 8 | assessment_checks.py FC12 | HTTP | GET /api/profile/registrations | customer / workshop-16 | 200 | 200 | FC12.mine |
| 9 | assessment_checks.py FC12 | state read | registrations.mine | customer / workshop-16 |  | target_present=True | FC12.mine |
| 10 | assessment_checks.py FC12 | HTTP | GET /api/workshops/{workshop_id}/registrations | customer / workshop-16 | 200 | 200 | FC12.workshop-list |
| 11 | assessment_checks.py FC12 | state read | registrations.list | customer / workshop-16 |  | target_present=True | FC12.workshop-list |
| 12 | assessment_checks.py FC12 | HTTP | GET /api/workshops/{workshop_id}/registrations/{registration_id} | customer / workshop-16 | 200 | 200 | FC12.detail |
| 13 | assessment_checks.py FC12 | state read | registrations.detail | customer / workshop-16 |  | status_name=registered | FC12.detail |
| 14 | assessment_checks.py FC12 | HTTP | PUT /api/workshops/{workshop_id}/registrations/{registration_id} | customer / workshop-16 | 200 | 200 | FC12.update |
| 15 | assessment_checks.py FC12 | state read | registrations.update | customer / workshop-16 |  | seats=2 | FC12.update |
| 16 | assessment_checks.py FC12 | HTTP | GET /api/workshops/{workshop_id} | guest / workshop-16 | 200 | 200 | FC12.after-update |
| 17 | assessment_checks.py FC12 | state read | workshops.detail | guest / workshop-16 |  | free_seat_delta=-2 | FC12.after-update |
| 18 | assessment_checks.py FC12 | HTTP | DELETE /api/workshops/{workshop_id}/registrations/{registration_id} | customer / workshop-16 | 200 | 200 | FC12.cancel |
| 19 | assessment_checks.py FC12 | state read | registrations.delete | customer / workshop-16 |  | status_name=cancelled | FC12.cancel |
| 20 | assessment_checks.py FC12 | HTTP | DELETE /api/workshops/{workshop_id}/registrations/{registration_id} | customer / workshop-16 | 200 | 200 | FC12.repeat |
| 21 | assessment_checks.py FC12 | state read | registrations.delete | customer / workshop-16 |  | status_name=cancelled | FC12.repeat |
| 22 | assessment_checks.py FC12 | HTTP | GET /api/workshops/{workshop_id} | guest / workshop-16 | 200 | 200 | FC12.after-cancel |
| 23 | assessment_checks.py FC12 | state read | workshops.detail | guest / workshop-16 |  | free_seat_delta=0 | FC12.after-cancel |
| 24 | assessment_checks.py FC12 | HTTP | GET /api/profile/activity | customer / activity-feed | 200 | 200 | FC12.activity |
| 25 | assessment_checks.py FC12 | state read | profile.activity | customer / activity-feed |  | booking_event_delta=1, update_event_delta=1, cancellation_event_delta=1 | FC12.activity |

## FC13

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC13 | harness setup | Last available seats |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC13 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC13 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC13 | HTTP | GET /api/workshops/{workshop_id} | guest / fixture from this check |  | 200 |  |
| 5 | assessment_checks.py FC13 | HTTP | POST /api/workshops/{workshop_id}/registrations | customer / workshop-16 | 201 | 201 | FC13.fill |
| 6 | assessment_checks.py FC13 | HTTP | POST /api/workshops/{workshop_id}/registrations | other-customer / workshop-16 | 409 | 409 | FC13.full |
| 7 | assessment_checks.py FC13 | state read | registrations.create | other-customer / workshop-16 |  | registration_delta=0, activity_delta=0 | FC13.full |
| 8 | assessment_checks.py FC13 | HTTP | GET /api/workshops/{workshop_id} | guest / workshop-16 | 200 | 200 | FC13.still-full |
| 9 | assessment_checks.py FC13 | state read | workshops.detail | guest / workshop-16 |  | available_seats=0 | FC13.still-full |
| 10 | assessment_checks.py FC13 | harness setup | Second-customer registration views |  /  |  | Fresh isolated synthetic fixture state. |  |
| 11 | assessment_checks.py FC13 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 12 | assessment_checks.py FC13 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 13 | assessment_checks.py FC13 | HTTP | POST /api/workshops/{workshop_id}/registrations | customer / fixture from this check |  | 201 |  |
| 14 | assessment_checks.py FC13 | HTTP | GET /api/workshops/{workshop_id}/registrations/{registration_id} | customer / workshop-16 | 200 | 200 | FC13.owner |
| 15 | assessment_checks.py FC13 | HTTP | GET /api/workshops/{workshop_id}/registrations/{registration_id} | other-customer / workshop-16 | 404 | 404 | FC13.other |
| 16 | assessment_checks.py FC13 | HTTP | GET /api/workshops/{workshop_id}/registrations | other-customer / workshop-16 | 200 | 200 | FC13.other-list |
| 17 | assessment_checks.py FC13 | state read | registrations.list | other-customer / workshop-16 |  | target_present=False | FC13.other-list |
| 18 | assessment_checks.py FC13 | HTTP | DELETE /api/workshops/{workshop_id}/registrations/{registration_id} | other-customer / workshop-16 | 404 | 404 | FC13.other-cancel |
| 19 | assessment_checks.py FC13 | state read | registrations.delete | other-customer / workshop-16 |  | registration_unchanged=True, activity_delta=0 | FC13.other-cancel |

## FC14

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC14 | harness setup | Customer order ownership and draft transitions |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC14 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC14 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC14 | HTTP | POST /api/orders | customer / address-01 | 201 | 201 | FC14.create |
| 5 | assessment_checks.py FC14 | state read | orders.create | customer / address-01 |  | amount_total_cents=2490, delivery_owner_matches=True | FC14.create |
| 6 | assessment_checks.py FC14 | HTTP | GET /api/orders | customer / order-01-1 | 200 | 200 | FC14.owner-list |
| 7 | assessment_checks.py FC14 | state read | orders.list | customer / order-01-1 |  | target_present=True | FC14.owner-list |
| 8 | assessment_checks.py FC14 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC14.owner-detail |
| 9 | assessment_checks.py FC14 | HTTP | GET /api/orders/{order_id} | other-customer / order-01-1 | 404 | 404 | FC14.other-detail |
| 10 | assessment_checks.py FC14 | HTTP | GET /api/orders | other-customer / order-01-1 | 200 | 200 | FC14.other-list |
| 11 | assessment_checks.py FC14 | state read | orders.list | other-customer / order-01-1 |  | target_present=False | FC14.other-list |
| 12 | assessment_checks.py FC14 | HTTP | POST /api/orders | other-customer / address-01 | 404 | 404 | FC14.wrong-address |
| 13 | assessment_checks.py FC14 | state read | orders.create | other-customer / address-01 |  | order_delta=0 | FC14.wrong-address |
| 14 | assessment_checks.py FC14 | HTTP | PUT /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC14.update |
| 15 | assessment_checks.py FC14 | state read | orders.update | customer / order-01-1 |  | amount_total_cents=4980 | FC14.update |
| 16 | assessment_checks.py FC14 | HTTP | DELETE /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC14.cancel |
| 17 | assessment_checks.py FC14 | state read | orders.delete | customer / order-01-1 |  | status_name=cancelled | FC14.cancel |

## FC15

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC15 | harness setup | Simulated checkout retry and single reconciliation |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC15 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC15 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC15 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 5 | assessment_checks.py FC15 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 6 | assessment_checks.py FC15 | HTTP | POST /api/orders/{order_id}/checkout | customer / synthetic-checkout | 200 | 200 | FC15.start |
| 7 | assessment_checks.py FC15 | state read | orders.checkout.start | customer / synthetic-checkout |  | amount_total_cents=4980 | FC15.start |
| 8 | assessment_checks.py FC15 | HTTP | POST /api/orders/{order_id}/checkout | customer / synthetic-checkout | 200 | 200 | FC15.retry |
| 9 | assessment_checks.py FC15 | state read | orders.checkout.start | customer / synthetic-checkout |  | same_open_session=True | FC15.retry |
| 10 | assessment_checks.py FC15 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 200 | 200 | FC15.unpaid |
| 11 | assessment_checks.py FC15 | state read | orders.checkout.status | customer / synthetic-checkout |  | payment_status=unpaid | FC15.unpaid |
| 12 | assessment_checks.py FC15 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | other-customer / synthetic-checkout | 404 | 404 | FC15.other |
| 13 | assessment_checks.py FC15 | HTTP | POST /api/orders/{order_id}/checkout/{session_id}/pay | customer / synthetic-checkout | 200 | 200 | FC15.pay |
| 14 | assessment_checks.py FC15 | state read | orders.checkout.mock-pay | customer / synthetic-checkout |  | payment_status=paid | FC15.pay |
| 15 | assessment_checks.py FC15 | HTTP | POST /api/orders/{order_id}/checkout/{session_id}/pay | customer / synthetic-checkout | 200 | 200 | FC15.repeat-pay |
| 16 | assessment_checks.py FC15 | state read | orders.checkout.mock-pay | customer / synthetic-checkout |  | same_transaction=True | FC15.repeat-pay |
| 17 | assessment_checks.py FC15 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 200 | 200 | FC15.paid-status |
| 18 | assessment_checks.py FC15 | state read | orders.checkout.status | customer / synthetic-checkout |  | payment_status=paid, same_transaction=True | FC15.paid-status |
| 19 | assessment_checks.py FC15 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC15.paid-order |
| 20 | assessment_checks.py FC15 | state read | orders.detail | customer / order-01-1 |  | status_name=paid | FC15.paid-order |
| 21 | assessment_checks.py FC15 | HTTP | POST /api/orders/{order_id}/checkout | customer / synthetic-checkout | 409 | 409 | FC15.new-attempt |
| 22 | assessment_checks.py FC15 | HTTP | GET /api/admin/transactions | admin / order-01-1 | 200 | 200 | FC15.ledger |
| 23 | assessment_checks.py FC15 | state read | admin.transactions.list | admin / order-01-1 |  | paid_transaction_delta=1 | FC15.ledger |
| 24 | assessment_checks.py FC15 | HTTP | GET /api/admin/transactions/{transaction_id} | admin / order-01-1 | 200 | 200 | FC15.ledger-detail |
| 25 | assessment_checks.py FC15 | state read | admin.transactions.detail | admin / order-01-1 |  | amount_total_cents=4980, order_matches=True, provider=mock | FC15.ledger-detail |
| 26 | assessment_checks.py FC15 | HTTP | GET /api/admin/activity | admin / activity-feed | 200 | 200 | FC15.event |
| 27 | assessment_checks.py FC15 | state read | admin.activity | admin / activity-feed |  | payment_confirmation_delta=1 | FC15.event |

## FC16

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC16 | harness setup | Provider mismatch: amount |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC16 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC16 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC16 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 5 | assessment_checks.py FC16 | HTTP | POST /api/orders/{order_id}/checkout | customer / fixture from this check |  | 200 |  |
| 6 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / fixture from this check |  | 200 |  |
| 7 | assessment_checks.py FC16 | harness setup | Controlled mock response |  /  |  | Changed amount in a paid provider fixture. |  |
| 8 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 502 | 502 | FC16.amount |
| 9 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id} | customer / fixture from this check |  | 200 |  |
| 10 | assessment_checks.py FC16 | HTTP | GET /api/admin/transactions | admin / fixture from this check |  | 200 |  |
| 11 | assessment_checks.py FC16 | HTTP | GET /api/admin/activity | admin / fixture from this check |  | 200 |  |
| 12 | assessment_checks.py FC16 | harness setup | Provider mismatch: currency |  /  |  | Fresh isolated synthetic fixture state. |  |
| 13 | assessment_checks.py FC16 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 14 | assessment_checks.py FC16 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 15 | assessment_checks.py FC16 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 16 | assessment_checks.py FC16 | HTTP | POST /api/orders/{order_id}/checkout | customer / fixture from this check |  | 200 |  |
| 17 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / fixture from this check |  | 200 |  |
| 18 | assessment_checks.py FC16 | harness setup | Controlled mock response |  /  |  | Changed currency in a paid provider fixture. |  |
| 19 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 502 | 502 | FC16.currency |
| 20 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id} | customer / fixture from this check |  | 200 |  |
| 21 | assessment_checks.py FC16 | HTTP | GET /api/admin/transactions | admin / fixture from this check |  | 200 |  |
| 22 | assessment_checks.py FC16 | HTTP | GET /api/admin/activity | admin / fixture from this check |  | 200 |  |
| 23 | assessment_checks.py FC16 | harness setup | Provider mismatch: reference |  /  |  | Fresh isolated synthetic fixture state. |  |
| 24 | assessment_checks.py FC16 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 25 | assessment_checks.py FC16 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 26 | assessment_checks.py FC16 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 27 | assessment_checks.py FC16 | HTTP | POST /api/orders/{order_id}/checkout | customer / fixture from this check |  | 200 |  |
| 28 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / fixture from this check |  | 200 |  |
| 29 | assessment_checks.py FC16 | harness setup | Controlled mock response |  /  |  | Changed reference in a paid provider fixture. |  |
| 30 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 502 | 502 | FC16.reference |
| 31 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id} | customer / fixture from this check |  | 200 |  |
| 32 | assessment_checks.py FC16 | HTTP | GET /api/admin/transactions | admin / fixture from this check |  | 200 |  |
| 33 | assessment_checks.py FC16 | HTTP | GET /api/admin/activity | admin / fixture from this check |  | 200 |  |
| 34 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC16.pending |
| 35 | assessment_checks.py FC16 | HTTP | GET /api/admin/transactions | admin / order-01-1 | 200 | 200 | FC16.no-ledger |
| 36 | assessment_checks.py FC16 | HTTP | GET /api/admin/activity | admin / activity-feed | 200 | 200 | FC16.no-event |
| 37 | assessment_checks.py FC16 | state read | orders.detail | customer / order-01-1 |  | status_name=awaiting_payment | FC16.pending |
| 38 | assessment_checks.py FC16 | state read | admin.transactions.list | admin / order-01-1 |  | paid_transaction_delta=0 | FC16.no-ledger |
| 39 | assessment_checks.py FC16 | state read | admin.activity | admin / activity-feed |  | payment_confirmation_delta=0 | FC16.no-event |
| 40 | assessment_checks.py FC16 | harness setup | Expired provider session and replacement |  /  |  | Fresh isolated synthetic fixture state. |  |
| 41 | assessment_checks.py FC16 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 42 | assessment_checks.py FC16 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 43 | assessment_checks.py FC16 | HTTP | POST /api/orders/{order_id}/checkout | customer / fixture from this check |  | 200 |  |
| 44 | assessment_checks.py FC16 | harness setup | Controlled mock response |  /  |  | Marked the test session expired. |  |
| 45 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 200 | 200 | FC16.expired |
| 46 | assessment_checks.py FC16 | state read | orders.checkout.status | customer / synthetic-checkout |  | status_name=expired | FC16.expired |
| 47 | assessment_checks.py FC16 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC16.draft |
| 48 | assessment_checks.py FC16 | state read | orders.detail | customer / order-01-1 |  | status_name=draft | FC16.draft |
| 49 | assessment_checks.py FC16 | HTTP | POST /api/orders/{order_id}/checkout | customer / synthetic-checkout | 200 | 200 | FC16.replacement |
| 50 | assessment_checks.py FC16 | state read | orders.checkout.start | customer / synthetic-checkout |  | new_session=True | FC16.replacement |

## FC17

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC17 | harness setup | Guest Stripe adapter with injected transport |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC17 | HTTP | PUT /api/cart/items/{sku} | guest / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC17 | HTTP | POST /api/checkout/sessions | guest / synthetic-checkout | 200 | 200 | FC17.guest-create |
| 4 | assessment_checks.py FC17 | source review | StripeCheckout transport |  /  |  | The injected opener has no external connection path. |  |
| 5 | assessment_checks.py FC17 | state read | checkout.start | guest / synthetic-checkout |  | checkout_origin_matches=True, test_key_guard_enabled=True, form_matches_cart=True, return_route_matches=True, provider_requests_external=0 | FC17.guest-create |
| 6 | assessment_checks.py FC17 | HTTP | GET /api/checkout/sessions/{session_id} | guest / synthetic-checkout | 200 | 200 | FC17.guest-retrieve |
| 7 | assessment_checks.py FC17 | state read | checkout.status | guest / synthetic-checkout |  | test_response_verified=True, retrieve_request_matches=True | FC17.guest-retrieve |
| 8 | assessment_checks.py FC17 | HTTP | POST /api/checkout/sessions/{session_id}/pay | guest / synthetic-checkout | 404 | 404 | FC17.guest-mock-disabled |
| 9 | assessment_checks.py FC17 | harness setup | Customer Stripe adapter retry and valid reconciliation |  /  |  | Fresh isolated synthetic fixture state. |  |
| 10 | assessment_checks.py FC17 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 11 | assessment_checks.py FC17 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 12 | assessment_checks.py FC17 | harness setup | Controlled adapter transport |  /  |  | First session create returns a temporary transport error. |  |
| 13 | assessment_checks.py FC17 | HTTP | POST /api/orders/{order_id}/checkout | customer / fixture from this check |  | 502 |  |
| 14 | assessment_checks.py FC17 | HTTP | POST /api/orders/{order_id}/checkout | customer / synthetic-checkout | 200 | 200 | FC17.order-create |
| 15 | assessment_checks.py FC17 | state read | orders.checkout.start | customer / synthetic-checkout |  | form_matches_order=True, return_route_matches=True, idempotency_key_stable=True, provider_requests_external=0 | FC17.order-create |
| 16 | assessment_checks.py FC17 | harness setup | Controlled adapter response |  /  |  | Returned a matching paid session in test mode. |  |
| 17 | assessment_checks.py FC17 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 200 | 200 | FC17.order-retrieve |
| 18 | assessment_checks.py FC17 | state read | orders.checkout.status | customer / synthetic-checkout |  | test_response_verified=True, payment_status=paid | FC17.order-retrieve |
| 19 | assessment_checks.py FC17 | harness setup | Customer Stripe adapter rejects live-mode response |  /  |  | Fresh isolated synthetic fixture state. |  |
| 20 | assessment_checks.py FC17 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 21 | assessment_checks.py FC17 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 22 | assessment_checks.py FC17 | HTTP | POST /api/orders/{order_id}/checkout | customer / fixture from this check |  | 200 |  |
| 23 | assessment_checks.py FC17 | harness setup | Controlled adapter response |  /  |  | Returned a paid response with the live-mode flag. |  |
| 24 | assessment_checks.py FC17 | HTTP | GET /api/orders/{order_id}/checkout/{session_id} | customer / synthetic-checkout | 502 | 502 | FC17.unexpected-mode |
| 25 | assessment_checks.py FC17 | HTTP | POST /api/orders/{order_id}/checkout/{session_id}/pay | customer / synthetic-checkout | 404 | 404 | FC17.order-mock-disabled |
| 26 | assessment_checks.py FC17 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC17.unchanged |
| 27 | assessment_checks.py FC17 | state read | orders.detail | customer / order-01-1 |  | status_name=awaiting_payment | FC17.unchanged |

## FC18

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC18 | harness setup | Paired admin and customer collection views |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC18 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC18 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC18 | HTTP | GET /api/admin/users | admin / user-01 | 200 | 200 | FC18.users-operator |
| 5 | assessment_checks.py FC18 | HTTP | GET /api/admin/users | customer / user-01 | 403 | 403 | FC18.users-customer |
| 6 | assessment_checks.py FC18 | HTTP | GET /api/admin/products | admin / beef-ribeye | 200 | 200 | FC18.products-operator |
| 7 | assessment_checks.py FC18 | HTTP | GET /api/admin/products | customer / beef-ribeye | 403 | 403 | FC18.products-customer |
| 8 | assessment_checks.py FC18 | HTTP | GET /api/admin/workshops | admin / workshop-01 | 200 | 200 | FC18.workshops-operator |
| 9 | assessment_checks.py FC18 | HTTP | GET /api/admin/workshops | customer / workshop-01 | 403 | 403 | FC18.workshops-customer |
| 10 | assessment_checks.py FC18 | HTTP | GET /api/admin/orders | admin / order-01-1 | 200 | 200 | FC18.orders-operator |
| 11 | assessment_checks.py FC18 | HTTP | GET /api/admin/orders | customer / order-01-1 | 403 | 403 | FC18.orders-customer |
| 12 | assessment_checks.py FC18 | HTTP | GET /api/admin/transactions | admin / order-01-1 | 200 | 200 | FC18.transactions-operator |
| 13 | assessment_checks.py FC18 | HTTP | GET /api/admin/transactions | customer / order-01-1 | 403 | 403 | FC18.transactions-customer |
| 14 | assessment_checks.py FC18 | HTTP | GET /api/admin/transactions | admin / order-01-1 | 200 | 200 | FC18.ledger-unchanged |
| 15 | assessment_checks.py FC18 | state read | admin.transactions.list | admin / order-01-1 |  | record_counts_unchanged=True | FC18.ledger-unchanged |

## FC19

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC19 | harness setup | Admin-created customer and deactivation |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC19 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC19 | HTTP | POST /api/admin/users | admin / user-01 | 201 | 201 | FC19.create |
| 4 | assessment_checks.py FC19 | state read | admin.users.create | admin / user-01 |  | assigned_role=user, credential_fields_present=False | FC19.create |
| 5 | assessment_checks.py FC19 | HTTP | PUT /api/admin/users/{user_id} | admin / user-01 | 200 | 200 | FC19.change |
| 6 | assessment_checks.py FC19 | HTTP | GET /api/admin/users/{user_id} | admin / user-01 | 200 | 200 | FC19.detail |
| 7 | assessment_checks.py FC19 | state read | admin.users.detail | admin / user-01 |  | updated_name_persists=True, credential_fields_present=False | FC19.detail |
| 8 | assessment_checks.py FC19 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 9 | assessment_checks.py FC19 | HTTP | GET /api/profile | customer / user-01 | 200 | 200 | FC19.before |
| 10 | assessment_checks.py FC19 | HTTP | DELETE /api/admin/users/{user_id} | admin / user-01 | 200 | 200 | FC19.deactivate |
| 11 | assessment_checks.py FC19 | state read | admin.users.delete | admin / user-01 |  | active=False | FC19.deactivate |
| 12 | assessment_checks.py FC19 | HTTP | GET /api/profile | customer / user-01 | 401 | 401 | FC19.revoked |

## FC20

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC20 | harness setup | Catalog archive preserves prior order snapshot |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC20 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC20 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC20 | HTTP | POST /api/admin/products | admin / beef-ribeye | 201 | 201 | FC20.create |
| 5 | assessment_checks.py FC20 | HTTP | GET /api/products/{sku} | guest / beef-ribeye | 200 | 200 | FC20.listed |
| 6 | assessment_checks.py FC20 | HTTP | POST /api/orders | customer / beef-ribeye | 201 | 201 | FC20.order |
| 7 | assessment_checks.py FC20 | HTTP | GET /api/orders/{order_id} | customer / fixture from this check |  | 200 |  |
| 8 | assessment_checks.py FC20 | HTTP | PUT /api/admin/products/{sku} | admin / beef-ribeye | 200 | 200 | FC20.update |
| 9 | assessment_checks.py FC20 | HTTP | GET /api/admin/products/{sku} | admin / beef-ribeye | 200 | 200 | FC20.detail |
| 10 | assessment_checks.py FC20 | state read | admin.products.detail | admin / beef-ribeye |  | updated_price_persists=True | FC20.detail |
| 11 | assessment_checks.py FC20 | HTTP | DELETE /api/admin/products/{sku} | admin / beef-ribeye | 200 | 200 | FC20.archive |
| 12 | assessment_checks.py FC20 | state read | admin.products.delete | admin / beef-ribeye |  | active=False | FC20.archive |
| 13 | assessment_checks.py FC20 | HTTP | GET /api/products/{sku} | guest / beef-ribeye | 404 | 404 | FC20.public |
| 14 | assessment_checks.py FC20 | HTTP | GET /api/products | guest / beef-ribeye | 200 | 200 | FC20.public-list |
| 15 | assessment_checks.py FC20 | state read | products.list | guest / beef-ribeye |  | target_present=False | FC20.public-list |
| 16 | assessment_checks.py FC20 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC20.snapshot |
| 17 | assessment_checks.py FC20 | state read | orders.detail | customer / order-01-1 |  | snapshot_unchanged=True | FC20.snapshot |

## FC21

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC21 | harness setup | Admin workshop capacity and archive after cancellation |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC21 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC21 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC21 | HTTP | POST /api/admin/workshops | admin / workshop-01 | 201 | 201 | FC21.create |
| 5 | assessment_checks.py FC21 | HTTP | POST /api/workshops/{workshop_id}/registrations | customer / workshop-01 | 201 | 201 | FC21.book |
| 6 | assessment_checks.py FC21 | state read | registrations.create | customer / workshop-01 |  | seats=2 | FC21.book |
| 7 | assessment_checks.py FC21 | HTTP | GET /api/admin/workshops/{workshop_id} | admin / fixture from this check |  | 200 |  |
| 8 | assessment_checks.py FC21 | HTTP | PUT /api/admin/workshops/{workshop_id} | admin / workshop-01 | 409 | 409 | FC21.limit |
| 9 | assessment_checks.py FC21 | HTTP | DELETE /api/admin/workshops/{workshop_id} | admin / workshop-01 | 409 | 409 | FC21.archive-denied |
| 10 | assessment_checks.py FC21 | HTTP | GET /api/admin/workshops/{workshop_id} | admin / workshop-01 | 200 | 200 | FC21.unchanged |
| 11 | assessment_checks.py FC21 | state read | admin.workshops.detail | admin / workshop-01 |  | capacity_and_active_unchanged=True | FC21.unchanged |
| 12 | assessment_checks.py FC21 | HTTP | DELETE /api/workshops/{workshop_id}/registrations/{registration_id} | customer / workshop-01 | 200 | 200 | FC21.cancel |
| 13 | assessment_checks.py FC21 | state read | registrations.delete | customer / workshop-01 |  | status_name=cancelled | FC21.cancel |
| 14 | assessment_checks.py FC21 | HTTP | PUT /api/admin/workshops/{workshop_id} | admin / workshop-01 | 200 | 200 | FC21.update |
| 15 | assessment_checks.py FC21 | HTTP | DELETE /api/admin/workshops/{workshop_id} | admin / workshop-01 | 200 | 200 | FC21.archive |
| 16 | assessment_checks.py FC21 | state read | admin.workshops.delete | admin / workshop-01 |  | active=False | FC21.archive |
| 17 | assessment_checks.py FC21 | HTTP | GET /api/workshops/{workshop_id} | guest / workshop-01 | 404 | 404 | FC21.public |
| 18 | assessment_checks.py FC21 | HTTP | GET /api/profile/registrations | customer / workshop-01 | 200 | 200 | FC21.history |
| 19 | assessment_checks.py FC21 | state read | registrations.mine | customer / workshop-01 |  | cancelled_target_present=True | FC21.history |

## FC22

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC22 | harness setup | Admin order lifecycle shared with customer |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC22 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC22 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC22 | HTTP | POST /api/admin/orders | admin / address-01 | 201 | 201 | FC22.create |
| 5 | assessment_checks.py FC22 | HTTP | GET /api/admin/orders/{order_id} | admin / order-01-1 | 200 | 200 | FC22.admin |
| 6 | assessment_checks.py FC22 | state read | admin.orders.detail | admin / order-01-1 |  | assigned_owner_matches=True | FC22.admin |
| 7 | assessment_checks.py FC22 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC22.owner |
| 8 | assessment_checks.py FC22 | state read | orders.detail | customer / order-01-1 |  | assigned_owner_matches=True | FC22.owner |
| 9 | assessment_checks.py FC22 | HTTP | PUT /api/admin/orders/{order_id} | admin / order-01-1 | 200 | 200 | FC22.update |
| 10 | assessment_checks.py FC22 | state read | admin.orders.update | admin / order-01-1 |  | amount_total_cents=4980 | FC22.update |
| 11 | assessment_checks.py FC22 | HTTP | DELETE /api/admin/orders/{order_id} | admin / order-01-1 | 200 | 200 | FC22.cancel |
| 12 | assessment_checks.py FC22 | state read | admin.orders.delete | admin / order-01-1 |  | status_name=cancelled | FC22.cancel |
| 13 | assessment_checks.py FC22 | HTTP | GET /api/orders/{order_id} | customer / order-01-1 | 200 | 200 | FC22.changed |
| 14 | assessment_checks.py FC22 | state read | orders.detail | customer / order-01-1 |  | status_name=cancelled, assigned_owner_matches=True | FC22.changed |
| 15 | assessment_checks.py FC22 | HTTP | GET /api/admin/activity | admin / activity-feed | 200 | 200 | FC22.event |
| 16 | assessment_checks.py FC22 | state read | admin.activity | admin / activity-feed |  | order_cancellation_delta=1 | FC22.event |

## FC23

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC23 | harness setup | Manual draft ledger entry and protected paid ledger entry |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC23 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC23 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC23 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 5 | assessment_checks.py FC23 | HTTP | POST /api/admin/transactions | admin / order-01-1 | 201 | 201 | FC23.manual |
| 6 | assessment_checks.py FC23 | state read | admin.transactions.create | admin / order-01-1 |  | status_name=pending, provider=manual | FC23.manual |
| 7 | assessment_checks.py FC23 | HTTP | PUT /api/admin/transactions/{transaction_id} | admin / order-01-1 | 200 | 200 | FC23.note |
| 8 | assessment_checks.py FC23 | HTTP | GET /api/admin/transactions/{transaction_id} | admin / order-01-1 | 200 | 200 | FC23.read |
| 9 | assessment_checks.py FC23 | state read | admin.transactions.detail | admin / order-01-1 |  | note_persists=True | FC23.read |
| 10 | assessment_checks.py FC23 | HTTP | DELETE /api/admin/transactions/{transaction_id} | admin / order-01-1 | 200 | 200 | FC23.void |
| 11 | assessment_checks.py FC23 | state read | admin.transactions.delete | admin / order-01-1 |  | status_name=void | FC23.void |
| 12 | assessment_checks.py FC23 | HTTP | GET /api/admin/orders/{order_id} | admin / order-01-1 | 200 | 200 | FC23.draft |
| 13 | assessment_checks.py FC23 | state read | admin.orders.detail | admin / order-01-1 |  | status_name=draft | FC23.draft |
| 14 | assessment_checks.py FC23 | harness setup | Provider-confirmed payment record |  /  |  | Fresh isolated synthetic fixture state. |  |
| 15 | assessment_checks.py FC23 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 16 | assessment_checks.py FC23 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 17 | assessment_checks.py FC23 | HTTP | POST /api/orders | customer / fixture from this check |  | 201 |  |
| 18 | assessment_checks.py FC23 | HTTP | POST /api/orders/{order_id}/checkout | customer / fixture from this check |  | 200 |  |
| 19 | assessment_checks.py FC23 | HTTP | POST /api/orders/{order_id}/checkout/{session_id}/pay | customer / fixture from this check |  | 200 |  |
| 20 | assessment_checks.py FC23 | HTTP | GET /api/admin/transactions/{transaction_id} | admin / fixture from this check |  | 200 |  |
| 21 | assessment_checks.py FC23 | HTTP | DELETE /api/admin/transactions/{transaction_id} | admin / synthetic-checkout | 409 | 409 | FC23.provider-denial |
| 22 | assessment_checks.py FC23 | HTTP | GET /api/admin/transactions/{transaction_id} | admin / synthetic-checkout | 200 | 200 | FC23.provider |
| 23 | assessment_checks.py FC23 | state read | admin.transactions.detail | admin / synthetic-checkout |  | status_name=paid, provider_record_unchanged=True | FC23.provider |

## FC24

| Step | Source and test case | Step type | Method and sanitized path | Actor / fixture aliases | Expected status or effect | Actual status or effect | Observation IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | assessment_checks.py FC24 | harness setup | Two customer actor views and admin correlation |  /  |  | Fresh isolated synthetic fixture state. |  |
| 2 | assessment_checks.py FC24 | HTTP | POST /api/auth/login | customer / fixture from this check |  | 200 |  |
| 3 | assessment_checks.py FC24 | HTTP | POST /api/auth/login | other-customer / fixture from this check |  | 200 |  |
| 4 | assessment_checks.py FC24 | HTTP | POST /api/admin/auth/login | admin / fixture from this check |  | 200 |  |
| 5 | assessment_checks.py FC24 | HTTP | POST /api/addresses | customer / fixture from this check |  | 201 |  |
| 6 | assessment_checks.py FC24 | HTTP | POST /api/orders | other-customer / fixture from this check |  | 201 |  |
| 7 | assessment_checks.py FC24 | HTTP | GET /api/profile/activity | customer / activity-feed | 200 | 200 | FC24.first |
| 8 | assessment_checks.py FC24 | state read | profile.activity | customer / activity-feed |  | own_event_delta=1, other_actor_event_present=False, event_shape_matches=True | FC24.first |
| 9 | assessment_checks.py FC24 | HTTP | GET /api/profile/activity | other-customer / activity-feed | 200 | 200 | FC24.second |
| 10 | assessment_checks.py FC24 | state read | profile.activity | other-customer / activity-feed |  | own_event_delta=1, other_actor_event_present=False, event_shape_matches=True | FC24.second |
| 11 | assessment_checks.py FC24 | HTTP | GET /api/admin/activity | admin / activity-feed | 200 | 200 | FC24.admin |
| 12 | assessment_checks.py FC24 | state read | admin.activity | admin / activity-feed |  | both_events_present=True, actor_and_target_match=True | FC24.admin |
