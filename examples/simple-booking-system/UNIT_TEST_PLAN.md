# Gym member action unit test plan

The unit suite calls `GymStore` directly. Each case loads fresh synthetic fixtures. The recovery tests capture token delivery in memory and advance a mock clock to test expiry. The suite uses Python's standard library and runs without a server or network access.

| ID | Member action | Fixture and verification |
| --- | --- | --- |
| U01 | Browse branches, classes, events, and comments | Read all three catalogs. Verify branch links and public response fields. Confirm that seed bookings reduce the available yoga and spin spots. |
| U02 | Sign up and view a profile | Create a member, verify email normalization and profile fields, and confirm that duplicate signup leaves the account and activity counts intact. |
| U03 | Sign in, sign out, and let a session expire | Issue two sessions for Alex. Sign out of one, check that the other remains active, then check expiry at the session lifetime boundary. Incorrect credentials must leave session and activity counts intact. |
| U04 | Update profile and change password | Update Alex's display name while preserving the email and role. Reject a wrong current password. Verify that a successful change revokes existing sessions and a pending reset, and that the new password can sign in. |
| U05 | Request and complete password recovery | Compare the response for an existing and an unknown email. Verify that only the known account gets a token, the latest token replaces the previous one, and a successful reset consumes it and revokes the existing session. |
| U06 | Use an expired reset token | Advance to the recovery token's expiry boundary. Verify that the reset fails, the old password still works, and no completed reset activity is recorded. |
| U07 | Deactivate profile | Give Alex a confirmed booking, a checked-in booking, and a confirmed registration. Verify that deactivation cancels pending reservations, keeps the checked-in booking, revokes sessions and resets, and retains history. |
| U08 | Add, read, edit, and delete comments | Repeat the lifecycle on a branch, class, and event. Verify public comment fields, owner-only edits and deletions, and one activity entry for each successful mutation. |
| U09 | Book, view, and cancel a class | Use the last yoga spot. Verify private booking views, duplicate and capacity rules, and that repeated cancellation releases only one spot and records one cancellation. |
| U10 | Reschedule and check in | Try moving Alex's booking to the full spin class, then move it to strength. Verify both capacities. Check in twice, then verify that the checked-in booking cannot be moved or cancelled. |
| U11 | Register, view, edit, and cancel an event registration | Use an event with one available spot. Verify capacity and duplicate rules, visibility to the registrant, note updates, and that cancellation releases the spot only once. |
| U12 | Read personal activity | Verify that a member sees their own actions and changes made to their records, with the newest activity first. Unrelated activity and credential or note contents stay out of the member feed. |

## Acceptance criteria

All 12 unit cases must pass. The HTTP integration suite then verifies API routing and token requirements.
