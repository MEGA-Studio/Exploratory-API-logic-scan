# Gym API reference

The base URL is `http://127.0.0.1:8765`. Path placeholders are record IDs. All POST requests take a JSON object with exactly the listed fields. Send `{}` for POST rows with an empty body. Public GETs have no request body. No routes take query parameters. The [endpoint inventory](endpoints.json) uses the same endpoint IDs as these tables.

After login, send `Authorization: Bearer <token>` on member or admin routes. Tokens expire after one hour. Member and admin tokens apply to their own role. Sign-up, login and password recovery are the public POST routes.

| Synthetic actor | Role | Email | Password |
| --- | --- | --- | --- |
| `guest` | Public visitor | | |
| `alex` | Member | `alex@example.test` | `AlexDemo-2026` |
| `jamie` | Member | `jamie@example.test` | `JamieDemo-2026` |
| `member01` through `member24` | Member | `member01@example.test` through `member24@example.test` | `GymMember-2026` |
| `morgan` | Admin | `morgan@example.test` | `MorganAdmin-2026` |

## Accounts and activity

| Endpoint ID | Method | Path | Access | JSON fields | Success and response fields |
| --- | --- | --- | --- | --- | --- |
| `login` | POST | `/login` | Public | `email`, `password` | `200` · `token`, `token_type`, `expires_in`, `member` |
| `logout` | POST | `/logout` | Member | None | `200` · `status` |
| `member_activity` | POST | `/me/activity` | Member | None | `200` · `activities` |
| `password_update` | POST | `/me/password/update` | Member | `current_password`, `new_password` | `200` · `status` |
| `profile_read` | POST | `/me/profile` | Member | None | `200` · `id`, `name`, `email`, `role`, `active` |
| `profile_delete` | POST | `/me/profile/delete` | Member | None | `200` · `id`, `name`, `email`, `role`, `active` |
| `profile_update` | POST | `/me/profile/update` | Member | `name` | `200` · `id`, `name`, `email`, `role`, `active` |
| `password_forgot` | POST | `/password/forgot` | Public | `email` | `202` · `status` |
| `password_reset` | POST | `/password/reset` | Public | `email`, `reset_token`, `new_password` | `200` · `status` |
| `signup` | POST | `/signup` | Public | `name`, `email`, `password` | `201` · `id`, `name`, `email`, `role`, `active` |

## Branches, classes and events

| Endpoint ID | Method | Path | Access | JSON fields | Success and response fields |
| --- | --- | --- | --- | --- | --- |
| `branch_list` | GET | `/branches` | Public | None | `200` · `branches` |
| `branch_detail` | GET | `/branches/{target_id}` | Public | None | `200` · `id`, `name`, `address` |
| `branch_comment_list` | GET | `/branches/{target_id}/comments` | Public | None | `200` · `comments` |
| `branch_comment_create` | POST | `/branches/{target_id}/comments` | Member | `text` | `201` · `id`, `text`, `author_name` |
| `branch_comment_detail` | GET | `/branches/{target_id}/comments/{comment_id}` | Public | None | `200` · `id`, `text`, `author_name` |
| `branch_comment_delete` | POST | `/branches/{target_id}/comments/{comment_id}/delete` | Member | None | `200` · `status` |
| `branch_comment_update` | POST | `/branches/{target_id}/comments/{comment_id}/update` | Member | `text` | `200` · `id`, `text`, `author_name` |
| `class_list` | GET | `/classes` | Public | None | `200` · `classes` |
| `class_detail` | GET | `/classes/{target_id}` | Public | None | `200` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |
| `class_comment_list` | GET | `/classes/{target_id}/comments` | Public | None | `200` · `comments` |
| `class_comment_create` | POST | `/classes/{target_id}/comments` | Member | `text` | `201` · `id`, `text`, `author_name` |
| `class_comment_detail` | GET | `/classes/{target_id}/comments/{comment_id}` | Public | None | `200` · `id`, `text`, `author_name` |
| `class_comment_delete` | POST | `/classes/{target_id}/comments/{comment_id}/delete` | Member | None | `200` · `status` |
| `class_comment_update` | POST | `/classes/{target_id}/comments/{comment_id}/update` | Member | `text` | `200` · `id`, `text`, `author_name` |
| `event_list` | GET | `/events` | Public | None | `200` · `events` |
| `event_detail` | GET | `/events/{target_id}` | Public | None | `200` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |
| `event_comment_list` | GET | `/events/{target_id}/comments` | Public | None | `200` · `comments` |
| `event_comment_create` | POST | `/events/{target_id}/comments` | Member | `text` | `201` · `id`, `text`, `author_name` |
| `event_comment_detail` | GET | `/events/{target_id}/comments/{comment_id}` | Public | None | `200` · `id`, `text`, `author_name` |
| `event_comment_delete` | POST | `/events/{target_id}/comments/{comment_id}/delete` | Member | None | `200` · `status` |
| `event_comment_update` | POST | `/events/{target_id}/comments/{comment_id}/update` | Member | `text` | `200` · `id`, `text`, `author_name` |
| `health` | GET | `/health` | Public | None | `200` · `status` |

## Bookings and event registrations

| Endpoint ID | Method | Path | Access | JSON fields | Success and response fields |
| --- | --- | --- | --- | --- | --- |
| `booking_create` | POST | `/bookings` | Member | `class_id` | `201` · `id`, `class_id`, `status` |
| `booking_detail` | POST | `/bookings/{booking_id}` | Member | None | `200` · `id`, `class_id`, `status` |
| `booking_cancel` | POST | `/bookings/{booking_id}/cancel` | Member | None | `200` · `id`, `class_id`, `status` |
| `class_check_in` | POST | `/bookings/{booking_id}/check-in` | Member | None | `200` · `id`, `class_id`, `status` |
| `booking_update` | POST | `/bookings/{booking_id}/update` | Member | `class_id` | `200` · `id`, `class_id`, `status` |
| `booking_list` | POST | `/me/bookings` | Member | None | `200` · `bookings` |
| `registration_list` | POST | `/me/registrations` | Member | None | `200` · `registrations` |
| `registration_create` | POST | `/registrations` | Member | `event_id`, `note` | `201` · `id`, `event_id`, `status`, `note` |
| `registration_detail` | POST | `/registrations/{registration_id}` | Member | None | `200` · `id`, `event_id`, `status`, `note` |
| `registration_cancel` | POST | `/registrations/{registration_id}/cancel` | Member | None | `200` · `id`, `event_id`, `status`, `note` |
| `registration_update` | POST | `/registrations/{registration_id}/update` | Member | `note` | `200` · `id`, `event_id`, `status`, `note` |

## Admin accounts and activity

| Endpoint ID | Method | Path | Access | JSON fields | Success and response fields |
| --- | --- | --- | --- | --- | --- |
| `admin_activity` | POST | `/admin/activity` | Admin | None | `200` · `activities` |
| `admin_login` | POST | `/admin/login` | Public | `email`, `password` | `200` · `token`, `token_type`, `expires_in`, `admin` |
| `admin_logout` | POST | `/admin/logout` | Admin | None | `200` · `status` |
| `admin_password_forgot` | POST | `/admin/password/forgot` | Public | `email` | `202` · `status` |
| `admin_password_reset` | POST | `/admin/password/reset` | Public | `email`, `reset_token`, `new_password` | `200` · `status` |
| `admin_user_list` | POST | `/admin/users` | Admin | None | `200` · `users` |
| `admin_user_create` | POST | `/admin/users/create` | Admin | `name`, `email`, `password` | `201` · `id`, `name`, `email`, `role`, `active` |
| `admin_user_detail` | POST | `/admin/users/{user_id}` | Admin | None | `200` · `id`, `name`, `email`, `role`, `active` |
| `admin_user_delete` | POST | `/admin/users/{user_id}/delete` | Admin | None | `200` · `id`, `name`, `email`, `role`, `active` |
| `admin_user_update` | POST | `/admin/users/{user_id}/update` | Admin | `name` | `200` · `id`, `name`, `email`, `role`, `active` |

## Admin catalog and booking management

| Endpoint ID | Method | Path | Access | JSON fields | Success and response fields |
| --- | --- | --- | --- | --- | --- |
| `admin_booking_list` | POST | `/admin/bookings` | Admin | None | `200` · `bookings` |
| `admin_booking_create` | POST | `/admin/bookings/create` | Admin | `class_id`, `member_id` | `201` · `id`, `class_id`, `status`, `member_id` |
| `admin_booking_detail` | POST | `/admin/bookings/{booking_id}` | Admin | None | `200` · `id`, `class_id`, `status`, `member_id` |
| `admin_booking_delete` | POST | `/admin/bookings/{booking_id}/delete` | Admin | None | `200` · `id`, `class_id`, `status`, `member_id` |
| `admin_booking_update` | POST | `/admin/bookings/{booking_id}/update` | Admin | `class_id` | `200` · `id`, `class_id`, `status`, `member_id` |
| `admin_branch_list` | POST | `/admin/branches` | Admin | None | `200` · `branches` |
| `admin_branch_create` | POST | `/admin/branches/create` | Admin | `name`, `address` | `201` · `id`, `name`, `address` |
| `admin_branch_detail` | POST | `/admin/branches/{target_id}` | Admin | None | `200` · `id`, `name`, `address` |
| `admin_branch_delete` | POST | `/admin/branches/{target_id}/delete` | Admin | None | `200` · `status` |
| `admin_branch_update` | POST | `/admin/branches/{target_id}/update` | Admin | `name`, `address` | `200` · `id`, `name`, `address` |
| `admin_class_list` | POST | `/admin/classes` | Admin | None | `200` · `classes` |
| `admin_class_create` | POST | `/admin/classes/create` | Admin | `name`, `branch_id`, `starts_at`, `capacity` | `201` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |
| `admin_class_detail` | POST | `/admin/classes/{target_id}` | Admin | None | `200` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |
| `admin_class_delete` | POST | `/admin/classes/{target_id}/delete` | Admin | None | `200` · `status` |
| `admin_class_update` | POST | `/admin/classes/{target_id}/update` | Admin | `name`, `branch_id`, `starts_at`, `capacity` | `200` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |
| `admin_event_list` | POST | `/admin/events` | Admin | None | `200` · `events` |
| `admin_event_create` | POST | `/admin/events/create` | Admin | `name`, `branch_id`, `starts_at`, `capacity` | `201` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |
| `admin_event_detail` | POST | `/admin/events/{target_id}` | Admin | None | `200` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |
| `admin_event_delete` | POST | `/admin/events/{target_id}/delete` | Admin | None | `200` · `status` |
| `admin_event_update` | POST | `/admin/events/{target_id}/update` | Admin | `name`, `branch_id`, `starts_at`, `capacity` | `200` · `id`, `name`, `branch_id`, `starts_at`, `capacity`, `available_spots` |

## Response records

| Record | JSON fields and behavior |
| --- | --- |
| Login | `token`, `token_type` set to `Bearer`, `expires_in` set to `3600`, and `member` or `admin` containing `id` and `name` |
| Profile / admin user | `id`, `name`, `email`, `role`, `active` |
| Branch | `id`, `name`, `address` |
| Class or event | `id`, `name`, `branch_id`, `starts_at`, integer `capacity`, integer `available_spots` |
| Comment | `id`, `text`, `author_name` |
| Booking | `id`, `class_id`, `status`. Admin responses also include `member_id`. |
| Registration | `id`, `event_id`, `status`, `note` |
| Activity | `id`, `occurred_at`, `actor_id`, `subject_id`, `action`, `target_type`, `target_id`. Activity feeds return newest entries first. |
| Generic acknowledgement | `status` equal to `ok`, `accepted` for a password-reset request, or `deleted` for a hard delete |
| Error | `error` containing a machine-readable code |

Plural response fields contain arrays of the respective records. User signup and admin user creation require a name, a unique email and a password of 10–128 characters. Profile and admin user updates accept a display name. Catalog dates are ISO 8601 timestamps with an explicit UTC offset. Capacity is an integer from 1 to 1,000. Comment text supports 1–500 characters. Registration notes support up to 300 characters and may be empty.

## State transitions

| Workflow | Contract |
| --- | --- |
| Password recovery | POST the account email to the appropriate member or admin forgot route. Every well-formed request returns `202`. For an active account in that role, the server prints the synthetic reset token in its local terminal. POST the email, `reset_token`, and `new_password` to the corresponding reset route within 15 minutes. Issuing a new token replaces the old one. A successful reset consumes the token and revokes the account's sessions. |
| Password change and logout | Changing a password requires the current password and revokes the account's sessions and pending reset. Logout revokes the bearer token used for that request. |
| Profile and admin user deletion | Deactivates the member, revokes sessions and pending resets, and cancels confirmed bookings and registrations. Checked-in bookings and historical records are preserved. Admin user operations manage member accounts. Morgan is the seeded admin. |
| Comments | Anyone can read. Signed-in members can publish on any branch, class, or event and can edit or delete their own comments. |
| Bookings | One active booking per member per class. A confirmed booking can be moved to a class with a free spot. Cancellation retains the record and releases one spot. Repeat cancellation preserves capacity and adds no cancellation activity. |
| Class check-in | The owner can check in against a confirmed booking. Repeated check-in is idempotent. A checked-in booking still holds a spot and cannot be cancelled or moved. The mock has no time window for check-in. |
| Event registrations | One active registration per member per event. Updating a registration edits its note. Cancellation retains the record and releases one spot. |
| Admin catalog | Branches with classes or events, and catalog records with comments or enrollment history, cannot be deleted. Capacity cannot be reduced below occupancy. Admin booking deletion follows the same cancellation rules as member cancellation. |
| Activity | Mutations, sign-in, sign-out and password actions append entries. Member activity shows entries performed by or involving that member. Admin activity includes all entries. The feed omits passwords, tokens and registration notes. |

## Error codes

| Status | Codes and conditions |
| --- | --- |
| `400` | `invalid_body`, `invalid_content_length`, `invalid_json`, `invalid_reset_token`, or `invalid_<field>` for validation |
| `401` | `invalid_credentials` for failed sign-in or incorrect current password, `session_required` for a missing, invalid, expired or revoked session |
| `403` | `role_required` for a session of the wrong role |
| `404` | `route_not_found` or `<entity>_not_found`. Owner-only operations also use `404` for another member's record. |
| `405` | `method_not_allowed`, with supported method or methods in the `Allow` header |
| `409` | `duplicate_booking`, `class_full`, `booking_not_confirmed`, `booking_checked_in`, `duplicate_registration`, `event_full`, `registration_not_confirmed`, `email_in_use`, `user_inactive`, `capacity_below_enrollment`, `record_in_use` |
| `413` | `body_too_large` for bodies over 4,096 bytes |
| `415` | `json_required` for POST requests without `Content-Type: application/json` |
