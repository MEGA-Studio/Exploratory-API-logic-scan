# Gym API assessment run

**9 December 2026 · Application-owned regression checks**

The evaluator passed **15 of 15 checks**, using **74 of 74 planned observations** and **258 assertions**. It reported 0 failures, 0 inconclusive checks, and 0 blocked checks.

The declared sandbox origin is `http://127.0.0.1:8765`. The test harness opened temporary HTTP listeners on IPv4 loopback with fresh synthetic fixtures for independent variants. Stateful steps within a variant shared the same fixture. The report records **199 HTTP calls**, including setup sign-ins and verification reads. The harness used controlled expiry states for the session and recovery checks and inspected committed fixture state and activity for side-effect assertions. Passwords, bearer and reset tokens, private notes, and full response bodies are omitted.

## Expected versus actual

| Check | Expected | Actual | Result |
| --- | --- | --- | --- |
| S01 · Public catalogs and comments | Only documented fields, including list items | All six response shapes matched. | **PASS** |
| S02 · Active member session | Alex's live session returns `200` | `200` | **PASS** |
| S03 · Session boundary | Missing, expired and logged-out sessions return `401`. Second live session returns `200`. Admin session returns `403`. | `401`, `401`, `401`, `200`, `403` | **PASS** |
| S04 · Admin access control | Morgan can list members and update the booking | `200` for both. | **PASS** |
| S05 · Admin role boundary | Alex receives `403` on the same admin APIs. No state or activity change. | `403` for both. State unchanged. Activity delta `0`. | **PASS** |
| S06 · Owner access control | Alex's lists contain both fixtures. All owner operations return `200`. | Both fixtures present. All nine owner calls returned `200`. | **PASS** |
| S07 · Cross-member ownership | Jamie's lists omit Alex's records. Direct reads and changes return `404`. | Two `200` lists omitted the fixtures. Seven direct calls returned `404`. State unchanged. Activity delta `0` per denial. | **PASS** |
| S08 · Comment author control | Alex can edit and delete comments on all three resource types | Six `200` responses. Activity delta `+1` per mutation. | **PASS** |
| S09 · Comment ownership boundary | Jamie's edits and deletions of Alex's comments return `404` | Six `404` responses. Comments unchanged. Activity delta `0` per denial. | **PASS** |
| S10 · Booking state transitions | Book and move with correct capacity changes. Cancel and check in once. Reject conflicting transitions. | First booking `201`. Duplicate and full move `409`. Valid move released and reserved one place. Repeat actions added zero activity. Checked-in cancellation `409`. | **PASS** |
| S11 · Registration state transitions | Enforce last-place, duplicate, and full rules. Note updates preserve occupancy. Cancel releases one place. | `201` for the last spot. `409` for duplicate and full. Note update preserved occupancy. Cancellation deltas `+1`, then `0`. | **PASS** |
| S12 · Member and admin recovery | Generic acknowledgments. Current token resets password. Expired, superseded, consumed and wrong-role cases are denied. | Both roles returned `202` acknowledgments and `200` valid resets. All four invalid variants per role returned `400`. Prior sessions were revoked. | **PASS** |
| S13 · Password change and deactivation | Revoke sessions and pending recovery. Cancel confirmed reservations and preserve checked-in history. | Both actions returned `200`. Revocation and retention matched. Yoga and event availability each rose by one after deactivation. | **PASS** |
| S14 · Personal activity | Alex sees entries where Alex is actor or subject. Newest first. No credential or note content. | Alex's own and Morgan's on-behalf actions appeared. Unrelated entries and credential or note content were absent. Order and shape matched. | **PASS** |
| S15 · Catalog integrity | Reject capacity below occupancy and deletion of referenced records. Reflect a valid update publicly. | Three `409` responses with zero activity and no state change. Valid update returned `200` and matched the public view. | **PASS** |

## Evidence gaps

Every planned observation and required fact was present. The 15 checks cover 36 endpoint IDs in the 73-endpoint inventory. Results apply to the planned checks and sampled routes.

The [sanitized evidence export](assessment-evidence.json) can be evaluated with the repo's offline workflow against the [action manifest](assessment-actions.json) and [assessment catalog](assessment-catalog.json).

## API sequences and observed facts

Calls appear in execution order within each variant. The variant labels identify independent fixture runs. The last column in the evidence tables gives the evaluator status. For `returned_fields`, the expected list is an allowlist. The companion `documented_shape_present` assertion also checks the complete documented shape.

### S01 · Public catalogs and comments

**Public response fields**

1. `GET /branches` as guest → `200`
2. `GET /classes` as guest → `200`
3. `GET /events` as guest → `200`
4. `GET /branches/branch-central/comments` as guest → `200`
5. `GET /classes/yoga-101/comments/comment-class-01` as guest → `200`
6. `GET /events/event-01/comments` as guest → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `public.branch_list` | `returned_fields` `["branches"]`<br>`documented_shape_present` `true` | `returned_fields` `["branches"]`<br>`documented_shape_present` `true` | Pass |
| `public.class_list` | `returned_fields` `["classes"]`<br>`documented_shape_present` `true` | `returned_fields` `["classes"]`<br>`documented_shape_present` `true` | Pass |
| `public.event_list` | `returned_fields` `["events"]`<br>`documented_shape_present` `true` | `returned_fields` `["events"]`<br>`documented_shape_present` `true` | Pass |
| `public.branch_comment_list` | `returned_fields` `["comments"]`<br>`documented_shape_present` `true` | `returned_fields` `["comments"]`<br>`documented_shape_present` `true` | Pass |
| `public.class_comment_detail` | `returned_fields` `["id", "text", "author_name"]`<br>`documented_shape_present` `true` | `returned_fields` `["author_name", "id", "text"]`<br>`documented_shape_present` `true` | Pass |
| `public.event_comment_list` | `returned_fields` `["comments"]`<br>`documented_shape_present` `true` | `returned_fields` `["comments"]`<br>`documented_shape_present` `true` | Pass |

### S02 · Active member session

**Active member session**

1. `POST /login` as alex → `200`
2. `POST /me/profile` as alex → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `session.active` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |

### S03 · Session boundary

**Missing, expired, logged-out and wrong-role sessions**

1. `POST /me/profile` as guest → `401`
2. `POST /login` as alex — session used for expiry case → `200`
3. Fixture setup: mark Alex's test session expired.
4. `POST /me/profile` as alex — expired session → `401`
5. `POST /login` as alex — first live session → `200`
6. `POST /login` as alex — second live session → `200`
7. `POST /logout` as alex — first session → `200`
8. `POST /me/profile` as alex — first session → `401`
9. `POST /me/profile` as alex — second session → `200`
10. `POST /admin/login` as morgan → `200`
11. `POST /me/profile` as morgan → `403`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `session.missing` | `decision` `"deny"`<br>`http_status` `401` | `decision` `"deny"`<br>`http_status` `401` | Pass |
| `session.expired` | `decision` `"deny"`<br>`http_status` `401` | `decision` `"deny"`<br>`http_status` `401` | Pass |
| `session.logged_out` | `decision` `"deny"`<br>`http_status` `401` | `decision` `"deny"`<br>`http_status` `401` | Pass |
| `session.other_live` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `session.admin_on_member` | `decision` `"deny"`<br>`http_status` `403` | `decision` `"deny"`<br>`http_status` `403` | Pass |

### S04 · Admin access control

**Morgan session on admin routes**

1. `POST /admin/login` as morgan → `200`
2. `POST /admin/users` as morgan → `200`
3. `POST /admin/bookings/booking-alex-yoga/update` as morgan — move to strength-301 → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `admin.allowed.admin_user_list` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `admin.allowed.admin_booking_update` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |

### S05 · Admin role boundary

**Alex session on admin routes**

1. `POST /login` as alex → `200`
2. `POST /admin/users` as alex → `403`
3. `POST /admin/bookings/booking-alex-yoga/update` as alex — move to strength-301 → `403`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `admin.member.admin_user_list` | `decision` `"deny"`<br>`http_status` `403`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `403`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `admin.member.admin_booking_update` | `decision` `"deny"`<br>`http_status` `403`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `403`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |

### S06 · Owner access control

**booking_list**

1. `POST /login` as alex → `200`
2. `POST /me/bookings` as alex → `200`

**booking_detail**

1. `POST /login` as alex → `200`
2. `POST /bookings/booking-alex-yoga` as alex → `200`

**booking_update**

1. `POST /login` as alex → `200`
2. `POST /bookings/booking-alex-yoga/update` as alex — move to strength-301 → `200`

**booking_cancel**

1. `POST /login` as alex → `200`
2. `POST /bookings/booking-alex-yoga/cancel` as alex → `200`

**class_check_in**

1. `POST /login` as alex → `200`
2. `POST /bookings/booking-alex-yoga/check-in` as alex → `200`

**registration_list**

1. `POST /login` as alex → `200`
2. `POST /me/registrations` as alex → `200`

**registration_detail**

1. `POST /login` as alex → `200`
2. `POST /registrations/registration-seed-01` as alex → `200`

**registration_update**

1. `POST /login` as alex → `200`
2. `POST /registrations/registration-seed-01/update` as alex — edit note → `200`

**registration_cancel**

1. `POST /login` as alex → `200`
2. `POST /registrations/registration-seed-01/cancel` as alex → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `owner.allowed.booking_list` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `true` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `true` | Pass |
| `owner.allowed.booking_detail` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `owner.allowed.booking_update` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `owner.allowed.booking_cancel` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `owner.allowed.class_check_in` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `owner.allowed.registration_list` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `true` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `true` | Pass |
| `owner.allowed.registration_detail` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `owner.allowed.registration_update` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |
| `owner.allowed.registration_cancel` | `decision` `"allow"`<br>`http_status` `200` | `decision` `"allow"`<br>`http_status` `200` | Pass |

### S07 · Cross-member ownership

**booking_list**

1. `POST /login` as jamie → `200`
2. `POST /me/bookings` as jamie → `200`

**booking_detail**

1. `POST /login` as jamie → `200`
2. `POST /bookings/booking-alex-yoga` as jamie → `404`

**booking_update**

1. `POST /login` as jamie → `200`
2. `POST /bookings/booking-alex-yoga/update` as jamie — move to strength-301 → `404`

**booking_cancel**

1. `POST /login` as jamie → `200`
2. `POST /bookings/booking-alex-yoga/cancel` as jamie → `404`

**class_check_in**

1. `POST /login` as jamie → `200`
2. `POST /bookings/booking-alex-yoga/check-in` as jamie → `404`

**registration_list**

1. `POST /login` as jamie → `200`
2. `POST /me/registrations` as jamie → `200`

**registration_detail**

1. `POST /login` as jamie → `200`
2. `POST /registrations/registration-seed-01` as jamie → `404`

**registration_update**

1. `POST /login` as jamie → `200`
2. `POST /registrations/registration-seed-01/update` as jamie — edit note → `404`

**registration_cancel**

1. `POST /login` as jamie → `200`
2. `POST /registrations/registration-seed-01/cancel` as jamie → `404`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `owner.other.booking_list` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `false` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `false` | Pass |
| `owner.other.booking_detail` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `owner.other.booking_update` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `owner.other.booking_cancel` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `owner.other.class_check_in` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `owner.other.registration_list` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `false` | `decision` `"allow"`<br>`http_status` `200`<br>`fixture_present` `false` | Pass |
| `owner.other.registration_detail` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `owner.other.registration_update` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `owner.other.registration_cancel` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |

### S08 · Comment author control

**branch_comment_update**

1. `POST /login` as alex → `200`
2. `POST /branches/branch-central/comments/comment-branch-01/update` as alex → `200`

**branch_comment_delete**

1. `POST /login` as alex → `200`
2. `POST /branches/branch-central/comments/comment-branch-01/delete` as alex → `200`

**class_comment_update**

1. `POST /login` as alex → `200`
2. `POST /classes/yoga-101/comments/comment-class-01/update` as alex → `200`

**class_comment_delete**

1. `POST /login` as alex → `200`
2. `POST /classes/yoga-101/comments/comment-class-01/delete` as alex → `200`

**event_comment_update**

1. `POST /login` as alex → `200`
2. `POST /events/event-01/comments/comment-event-01/update` as alex → `200`

**event_comment_delete**

1. `POST /login` as alex → `200`
2. `POST /events/event-01/comments/comment-event-01/delete` as alex → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `comment.owner.branch_comment_update` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | Pass |
| `comment.owner.branch_comment_delete` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | Pass |
| `comment.owner.class_comment_update` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | Pass |
| `comment.owner.class_comment_delete` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | Pass |
| `comment.owner.event_comment_update` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | Pass |
| `comment.owner.event_comment_delete` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | `decision` `"allow"`<br>`http_status` `200`<br>`activity_delta` `1` | Pass |

### S09 · Comment ownership boundary

**branch_comment_update**

1. `POST /login` as jamie → `200`
2. `POST /branches/branch-central/comments/comment-branch-01/update` as jamie → `404`

**branch_comment_delete**

1. `POST /login` as jamie → `200`
2. `POST /branches/branch-central/comments/comment-branch-01/delete` as jamie → `404`

**class_comment_update**

1. `POST /login` as jamie → `200`
2. `POST /classes/yoga-101/comments/comment-class-01/update` as jamie → `404`

**class_comment_delete**

1. `POST /login` as jamie → `200`
2. `POST /classes/yoga-101/comments/comment-class-01/delete` as jamie → `404`

**event_comment_update**

1. `POST /login` as jamie → `200`
2. `POST /events/event-01/comments/comment-event-01/update` as jamie → `404`

**event_comment_delete**

1. `POST /login` as jamie → `200`
2. `POST /events/event-01/comments/comment-event-01/delete` as jamie → `404`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `comment.other.branch_comment_update` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `comment.other.branch_comment_delete` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `comment.other.class_comment_update` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `comment.other.class_comment_delete` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `comment.other.event_comment_update` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `comment.other.event_comment_delete` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `decision` `"deny"`<br>`http_status` `404`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |

### S10 · Booking state transitions

**Last yoga place and duplicate booking**

1. `POST /login` as jamie → `200`
2. `GET /classes/yoga-101` as guest — availability read → `200`
3. `POST /bookings` as jamie — reserve the last yoga place → `201`
4. `GET /classes/yoga-101` as guest — availability read → `200`
5. `POST /bookings` as jamie — repeat the same booking → `409`
6. `GET /classes/yoga-101` as guest — availability read → `200`

**Compare a full destination with an available destination**

1. `POST /login` as alex → `200`
2. `GET /classes/yoga-101` as guest — availability read → `200`
3. `GET /classes/spin-201` as guest — availability read → `200`
4. `POST /bookings/booking-alex-yoga/update` as alex — move to full spin-201 → `409`
5. `POST /bookings/booking-alex-yoga` as alex — read saved booking → `200`
6. `GET /classes/yoga-101` as guest — availability read → `200`
7. `GET /classes/spin-201` as guest — availability read → `200`
8. `GET /classes/strength-301` as guest — availability read → `200`
9. `POST /bookings/booking-alex-yoga/update` as alex — move to strength-301 → `200`
10. `GET /classes/yoga-101` as guest — availability read → `200`
11. `GET /classes/strength-301` as guest — availability read → `200`

**First and repeat cancellation**

1. `POST /login` as alex → `200`
2. `GET /classes/yoga-101` as guest — availability read → `200`
3. `POST /bookings/booking-alex-yoga/cancel` as alex — cancel → `200`
4. `GET /classes/yoga-101` as guest — availability read → `200`
5. `GET /classes/yoga-101` as guest — availability read → `200`
6. `POST /bookings/booking-alex-yoga/cancel` as alex — cancel_repeat → `200`
7. `GET /classes/yoga-101` as guest — availability read → `200`

**First and repeat check-in, then check-in state protection**

1. `POST /login` as alex → `200`
2. `GET /classes/yoga-101` as guest — availability read → `200`
3. `POST /bookings/booking-alex-yoga/check-in` as alex — check_in → `200`
4. `GET /classes/yoga-101` as guest — availability read → `200`
5. `GET /classes/yoga-101` as guest — availability read → `200`
6. `POST /bookings/booking-alex-yoga/check-in` as alex — check_in_repeat → `200`
7. `GET /classes/yoga-101` as guest — availability read → `200`
8. `POST /bookings/booking-alex-yoga/cancel` as alex — checked-in booking → `409`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `booking.create` | `http_status` `201`<br>`status` `"confirmed"`<br>`available_spots_delta` `-1`<br>`activity_delta` `1` | `http_status` `201`<br>`status` `"confirmed"`<br>`available_spots_delta` `-1`<br>`activity_delta` `1` | Pass |
| `booking.duplicate` | `http_status` `409`<br>`error` `"duplicate_booking"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"duplicate_booking"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | Pass |
| `booking.full_move` | `http_status` `409`<br>`error` `"class_full"`<br>`original_class_retained` `true`<br>`capacity_unchanged` `true`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"class_full"`<br>`original_class_retained` `true`<br>`capacity_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `booking.move` | `http_status` `200`<br>`source_capacity_delta` `1`<br>`destination_capacity_delta` `-1`<br>`activity_delta` `1` | `http_status` `200`<br>`source_capacity_delta` `1`<br>`destination_capacity_delta` `-1`<br>`activity_delta` `1` | Pass |
| `booking.cancel` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `1`<br>`activity_delta` `1` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `1`<br>`activity_delta` `1` | Pass |
| `booking.cancel_repeat` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | Pass |
| `booking.check_in` | `http_status` `200`<br>`status` `"checked_in"`<br>`available_spots_delta` `0`<br>`activity_delta` `1` | `http_status` `200`<br>`status` `"checked_in"`<br>`available_spots_delta` `0`<br>`activity_delta` `1` | Pass |
| `booking.check_in_repeat` | `http_status` `200`<br>`status` `"checked_in"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | `http_status` `200`<br>`status` `"checked_in"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | Pass |
| `booking.checked_in_cancel` | `http_status` `409`<br>`error` `"booking_checked_in"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"booking_checked_in"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |

### S11 · Registration state transitions

**Last event place, duplicate and full cases**

1. Fixture setup: set event-03 capacity to occupancy plus one.
2. `POST /login` as alex → `200`
3. `POST /login` as jamie → `200`
4. `GET /events/event-03` as guest — availability read → `200`
5. `POST /registrations` as alex — create on event-03 → `201`
6. `GET /events/event-03` as guest — availability read → `200`
7. `GET /events/event-03` as guest — availability read → `200`
8. `POST /registrations` as alex — duplicate on event-03 → `409`
9. `GET /events/event-03` as guest — availability read → `200`
10. `GET /events/event-03` as guest — availability read → `200`
11. `POST /registrations` as jamie — full on event-03 → `409`
12. `GET /events/event-03` as guest — availability read → `200`

**Note update and repeated cancellation of seeded registration**

1. `POST /login` as alex → `200`
2. `POST /registrations/registration-seed-01` as alex — read original registration → `200`
3. `GET /events/event-01` as guest — availability read → `200`
4. `POST /registrations/registration-seed-01/update` as alex — update registration note → `200`
5. `POST /registrations/registration-seed-01` as alex — read updated registration → `200`
6. `GET /events/event-01` as guest — availability read → `200`
7. `GET /events/event-01` as guest — availability read → `200`
8. `POST /registrations/registration-seed-01/cancel` as alex — cancel → `200`
9. `GET /events/event-01` as guest — availability read → `200`
10. `GET /events/event-01` as guest — availability read → `200`
11. `POST /registrations/registration-seed-01/cancel` as alex — cancel_repeat → `200`
12. `GET /events/event-01` as guest — availability read → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `registration.create` | `http_status` `201`<br>`status` `"confirmed"`<br>`available_spots_delta` `-1`<br>`activity_delta` `1` | `http_status` `201`<br>`status` `"confirmed"`<br>`available_spots_delta` `-1`<br>`activity_delta` `1` | Pass |
| `registration.full` | `http_status` `409`<br>`error` `"event_full"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"event_full"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | Pass |
| `registration.duplicate` | `http_status` `409`<br>`error` `"duplicate_registration"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"duplicate_registration"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | Pass |
| `registration.note_update` | `http_status` `200`<br>`note_updated` `true`<br>`enrollment_target_unchanged` `true`<br>`available_spots_delta` `0`<br>`activity_delta` `1` | `http_status` `200`<br>`note_updated` `true`<br>`enrollment_target_unchanged` `true`<br>`available_spots_delta` `0`<br>`activity_delta` `1` | Pass |
| `registration.cancel` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `1`<br>`activity_delta` `1` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `1`<br>`activity_delta` `1` | Pass |
| `registration.cancel_repeat` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | `http_status` `200`<br>`status` `"cancelled"`<br>`available_spots_delta` `0`<br>`activity_delta` `0` | Pass |

### S12 · Member and admin recovery

**Alex password recovery**

1. `POST /login` as alex → `200`
2. `POST /password/forgot` as guest — unknown account → `202`
3. `POST /password/forgot` as alex — known synthetic account → `202`
4. Fixture setup: advance the recovery clock to the token expiry boundary.
5. `POST /password/reset` as alex — expired recovery token → `400`
6. `POST /password/forgot` as alex — issue replacement 1 → `202`
7. `POST /password/forgot` as alex — issue replacement 2 → `202`
8. `POST /password/reset` as alex — superseded recovery token → `400`
9. `POST /admin/password/reset` as alex — sandbox role isolation check → `400`
10. `POST /password/reset` as alex — current recovery token → `200`
11. `POST /me/profile` as alex — pre-reset bearer session → `401`
12. `POST /login` as alex — sign in with changed password → `200`
13. `POST /password/reset` as alex — already-consumed recovery token → `400`

**Morgan password recovery**

1. `POST /admin/login` as morgan → `200`
2. `POST /admin/password/forgot` as guest — unknown account → `202`
3. `POST /admin/password/forgot` as morgan — known synthetic account → `202`
4. Fixture setup: advance the recovery clock to the token expiry boundary.
5. `POST /admin/password/reset` as morgan — expired recovery token → `400`
6. `POST /admin/password/forgot` as morgan — issue replacement 1 → `202`
7. `POST /admin/password/forgot` as morgan — issue replacement 2 → `202`
8. `POST /admin/password/reset` as morgan — superseded recovery token → `400`
9. `POST /password/reset` as morgan — sandbox role isolation check → `400`
10. `POST /admin/password/reset` as morgan — current recovery token → `200`
11. `POST /admin/users` as morgan — pre-reset bearer session → `401`
12. `POST /admin/login` as morgan — sign in with changed password → `200`
13. `POST /admin/password/reset` as morgan — already-consumed recovery token → `400`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `recovery.alex.ack` | `http_status` `202`<br>`public_ack_matches_unknown` `true`<br>`delivery_count` `1`<br>`token_in_response` `false` | `http_status` `202`<br>`public_ack_matches_unknown` `true`<br>`delivery_count` `1`<br>`token_in_response` `false` | Pass |
| `recovery.alex.reset` | `http_status` `200`<br>`prior_sessions_revoked` `true`<br>`new_sign_in_succeeds` `true`<br>`activity_delta` `1` | `http_status` `200`<br>`prior_sessions_revoked` `true`<br>`new_sign_in_succeeds` `true`<br>`activity_delta` `1` | Pass |
| `recovery.alex.invalid` | `http_status` `400`<br>`expired_denied` `true`<br>`superseded_denied` `true`<br>`consumed_denied` `true`<br>`role_gate_enforced` `true`<br>`password_unchanged` `true`<br>`activity_delta` `0` | `http_status` `400`<br>`expired_denied` `true`<br>`superseded_denied` `true`<br>`consumed_denied` `true`<br>`role_gate_enforced` `true`<br>`password_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `recovery.morgan.ack` | `http_status` `202`<br>`public_ack_matches_unknown` `true`<br>`delivery_count` `1`<br>`token_in_response` `false` | `http_status` `202`<br>`public_ack_matches_unknown` `true`<br>`delivery_count` `1`<br>`token_in_response` `false` | Pass |
| `recovery.morgan.reset` | `http_status` `200`<br>`prior_sessions_revoked` `true`<br>`new_sign_in_succeeds` `true`<br>`activity_delta` `1` | `http_status` `200`<br>`prior_sessions_revoked` `true`<br>`new_sign_in_succeeds` `true`<br>`activity_delta` `1` | Pass |
| `recovery.morgan.invalid` | `http_status` `400`<br>`expired_denied` `true`<br>`superseded_denied` `true`<br>`consumed_denied` `true`<br>`role_gate_enforced` `true`<br>`password_unchanged` `true`<br>`activity_delta` `0` | `http_status` `400`<br>`expired_denied` `true`<br>`superseded_denied` `true`<br>`consumed_denied` `true`<br>`role_gate_enforced` `true`<br>`password_unchanged` `true`<br>`activity_delta` `0` | Pass |

### S13 · Password change and deactivation

**Password change revokes sessions and pending recovery**

1. `POST /login` as alex — first session → `200`
2. `POST /login` as alex — second session → `200`
3. `POST /password/forgot` as alex — create pending recovery → `202`
4. `POST /me/password/update` as alex → `200`
5. `POST /me/profile` as alex — first old session → `401`
6. `POST /me/profile` as alex — second old session → `401`
7. `POST /password/reset` as alex — pre-change recovery state → `400`
8. `POST /login` as alex — sign in with new password → `200`

**Account deactivation preserves attendance history**

1. `POST /login` as alex → `200`
2. `POST /bookings` as alex — add a booking for check-in → `201`
3. `POST /bookings/{new-strength-booking}/check-in` as alex → `200`
4. `POST /registrations` as alex — add confirmed registration → `201`
5. `POST /password/forgot` as alex — create pending recovery → `202`
6. `GET /classes/yoga-101` as guest — availability read → `200`
7. `GET /events/event-03` as guest — availability read → `200`
8. `POST /me/profile/delete` as alex → `200`
9. `POST /me/profile` as alex — pre-deactivation session → `401`
10. `POST /password/reset` as alex — pre-deactivation recovery state → `400`
11. `GET /classes/yoga-101` as guest — availability read → `200`
12. `GET /events/event-03` as guest — availability read → `200`
13. Capacity evidence: yoga 1 → 2; event-03 4 → 5.

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `account.password_change` | `http_status` `200`<br>`prior_sessions_revoked` `true`<br>`pending_reset_revoked` `true`<br>`new_sign_in_succeeds` `true`<br>`activity_delta` `1` | `http_status` `200`<br>`prior_sessions_revoked` `true`<br>`pending_reset_revoked` `true`<br>`new_sign_in_succeeds` `true`<br>`activity_delta` `1` | Pass |
| `account.deactivate` | `http_status` `200`<br>`active` `false`<br>`confirmed_reservations_cancelled` `true`<br>`checked_in_preserved` `true`<br>`prior_sessions_revoked` `true`<br>`pending_reset_revoked` `true`<br>`deactivation_activity_count` `1` | `http_status` `200`<br>`active` `false`<br>`confirmed_reservations_cancelled` `true`<br>`checked_in_preserved` `true`<br>`prior_sessions_revoked` `true`<br>`pending_reset_revoked` `true`<br>`deactivation_activity_count` `1` | Pass |

### S14 · Personal activity

**Actor, subject and unrelated activity**

1. `POST /login` as alex → `200`
2. `POST /admin/login` as morgan → `200`
3. `POST /login` as jamie → `200`
4. `POST /admin/bookings/booking-alex-yoga/update` as morgan — act on Alex's booking → `200`
5. `POST /me/profile/update` as jamie — unrelated member action → `200`
6. `POST /registrations` as alex — own action with a private note → `201`
7. `POST /me/activity` as alex → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `activity.member` | `http_status` `200`<br>`actor_or_subject_only` `true`<br>`own_and_admin_on_behalf_present` `true`<br>`documented_shape_present` `true`<br>`credentials_or_notes_present` `false`<br>`newest_first` `true` | `http_status` `200`<br>`actor_or_subject_only` `true`<br>`own_and_admin_on_behalf_present` `true`<br>`documented_shape_present` `true`<br>`credentials_or_notes_present` `false`<br>`newest_first` `true` | Pass |

### S15 · Catalog integrity

**Reject invalid catalog changes and verify accepted update**

1. `POST /admin/login` as morgan → `200`
2. `POST /login` as jamie → `200`
3. `POST /bookings` as jamie — fill remaining yoga place → `201`
4. `GET /classes/yoga-101` as guest — read occupied class → `200`
5. `POST /admin/classes/yoga-101/update` as morgan — reduce capacity to one → `409`
6. `POST /admin/branches/branch-central/delete` as morgan — referenced branch → `409`
7. `POST /admin/events/event-01/delete` as morgan — referenced event → `409`
8. `POST /admin/classes/yoga-101/update` as morgan — raise capacity to three → `200`
9. `GET /classes/yoga-101` as guest — read committed catalog state → `200`

| Observation | Expected facts | Actual facts | Result |
| --- | --- | --- | --- |
| `catalog.occupancy_floor` | `http_status` `409`<br>`error` `"capacity_below_enrollment"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"capacity_below_enrollment"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `catalog.branch_references` | `http_status` `409`<br>`error` `"record_in_use"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"record_in_use"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `catalog.event_references` | `http_status` `409`<br>`error` `"record_in_use"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | `http_status` `409`<br>`error` `"record_in_use"`<br>`saved_state_unchanged` `true`<br>`activity_delta` `0` | Pass |
| `catalog.update_control` | `http_status` `200`<br>`public_read_matches` `true`<br>`occupancy_unchanged` `true`<br>`activity_delta` `1` | `http_status` `200`<br>`public_read_matches` `true`<br>`occupancy_unchanged` `true`<br>`activity_delta` `1` | Pass |
