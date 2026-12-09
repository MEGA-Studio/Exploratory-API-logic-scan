"""Unit tests for the member workflows in UNIT_TEST_PLAN.md."""

from pathlib import Path
import json
import unittest
from unittest.mock import patch

from store import ApiError, GymStore, RESET_TTL, SESSION_TTL


FIXTURES = Path(__file__).with_name("fixtures.json")
ALEX = "member-alex"
JAMIE = "member-jamie"
MORGAN = "admin-morgan"
EMAIL = "alex@example.test"
PASSWORD = "AlexDemo-2026"
NEW_PASSWORD = "AlexNext-2026"


class MemberStoreTest(unittest.TestCase):
    def setUp(self):
        self.deliveries = []
        self.gym = GymStore(
            json.loads(FIXTURES.read_text(encoding="utf-8")),
            lambda *message: self.deliveries.append(message),
        )

    def assert_error(self, status, code, action, *args, **kwargs):
        with self.assertRaises(ApiError) as error:
            action(*args, **kwargs)
        self.assertEqual((error.exception.status, error.exception.code), (status, code))

    def login(self, password=PASSWORD):
        return self.gym.login({"email": EMAIL, "password": password}, "member")

    def authenticate(self, token):
        return self.gym.authenticate(f"Bearer {token}", "member")

    def available(self, table, record_id):
        return self.gym.catalog_view(table, self.gym.get(table, record_id))["available_spots"]

    def actions_for(self, target_id):
        return [row["action"] for row in self.gym.activities() if row["target_id"] == target_id]

    def test_u01_browse_public_catalogs(self):
        for table, expected_count in (("branches", 6), ("classes", 30), ("events", 18)):
            with self.subTest(table=table):
                rows = self.gym.table(table)
                self.assertEqual(len(rows), expected_count)
                first = next(iter(rows.values()))
                view = self.gym.catalog_view(table, first)
                expected = {"id", "name", "address"} if table == "branches" else {
                    "id", "name", "branch_id", "starts_at", "capacity", "available_spots",
                }
                self.assertEqual(set(view), expected)
                if table != "branches":
                    self.assertIn(view["branch_id"], self.gym.table("branches"))
                comments = self.gym.comments(table, first["id"])
                self.assertTrue(comments)
                self.assertEqual(set(comments[0]), {"id", "text", "author_name"})
        self.assertEqual(self.available("classes", "yoga-101"), 1)
        self.assertEqual(self.available("classes", "spin-201"), 0)

    def test_u02_signup_and_profile(self):
        details = {"name": "Casey Demo", "email": " Casey@Example.Test ", "password": "CaseyStart-2026"}
        created = self.gym.create_user(details)
        self.assertEqual(self.gym.profile(created), {
            "id": created["id"], "name": "Casey Demo", "email": "casey@example.test",
            "role": "member", "active": True,
        })
        self.assertEqual(self.gym.member(created["id"]), created)
        counts = (len(self.gym.table("users")), len(self.gym.activities()))
        self.assert_error(409, "email_in_use", self.gym.create_user, details)
        self.assertEqual((len(self.gym.table("users")), len(self.gym.activities())), counts)
        self.assertEqual(self.actions_for(created["id"]), ["user.create"])

    def test_u03_login_logout_and_expiry(self):
        with patch("store.time.monotonic", return_value=100) as clock:
            before = len(self.gym.activities(ALEX))
            self.assert_error(401, "invalid_credentials", self.login, "wrong")
            self.assertEqual(self.gym.sessions, {})
            self.assertEqual(len(self.gym.activities(ALEX)), before)
            first = self.login()
            second = self.login()
            self.assertEqual(first["member"], {"id": ALEX, "name": "Alex Tan"})
            self.assertEqual((first["token_type"], first["expires_in"]), ("Bearer", SESSION_TTL))
            self.assertNotEqual(first["token"], second["token"])
            self.assertEqual(self.authenticate(first["token"]), (ALEX, first["token"]))
            self.gym.logout(ALEX, first["token"])
            self.assert_error(401, "session_required", self.authenticate, first["token"])
            clock.return_value = 100 + SESSION_TTL - 1
            self.assertEqual(self.authenticate(second["token"]), (ALEX, second["token"]))
            clock.return_value = 100 + SESSION_TTL
            self.assert_error(401, "session_required", self.authenticate, second["token"])

    def test_u04_profile_and_password_change(self):
        member = self.gym.member(ALEX)
        session = self.login()["token"]
        second_session = self.login()["token"]
        updated = self.gym.update_user(member, "  Alex Updated  ", ALEX)
        self.assertEqual((updated["name"], updated["email"], updated["role"]), ("Alex Updated", EMAIL, "member"))
        self.gym.forgot_password({"email": EMAIL}, "member")
        pending = self.deliveries[-1][2]
        change = {"current_password": "wrong", "new_password": NEW_PASSWORD}
        self.assert_error(401, "invalid_credentials", self.gym.change_password, member, change)
        self.assertEqual(self.authenticate(session), (ALEX, session))
        self.gym.change_password(member, {**change, "current_password": PASSWORD})
        for token in (session, second_session):
            self.assert_error(401, "session_required", self.authenticate, token)
        self.assert_error(400, "invalid_reset_token", self.gym.reset_password, {
            "email": EMAIL, "reset_token": pending, "new_password": "AnotherDemo-2026",
        }, "member")
        self.assert_error(401, "invalid_credentials", self.login)
        self.assertEqual(self.login(NEW_PASSWORD)["member"]["name"], "Alex Updated")
        self.assertEqual(self.actions_for(ALEX).count("password.update"), 1)

    def test_u05_password_recovery_lifecycle(self):
        existing_session = self.login()["token"]
        with patch("store.time.monotonic", return_value=100):
            expected = self.gym.forgot_password({"email": "missing@example.test"}, "member")
            self.assertEqual(self.deliveries, [])
            self.assertEqual(self.gym.forgot_password({"email": EMAIL}, "member"), expected)
            role, email, older = self.deliveries[-1]
            self.assertEqual((role, email, expected), ("member", EMAIL, {"status": "accepted"}))
            self.gym.forgot_password({"email": EMAIL}, "member")
            fields = {"email": EMAIL, "reset_token": older, "new_password": NEW_PASSWORD}
            self.assert_error(400, "invalid_reset_token", self.gym.reset_password, fields, "member")
            fields["reset_token"] = self.deliveries[-1][2]
            self.assertEqual(self.gym.reset_password(fields, "member"), {"status": "ok"})
            self.assert_error(400, "invalid_reset_token", self.gym.reset_password, fields, "member")
        self.assert_error(401, "session_required", self.authenticate, existing_session)
        self.assertEqual(self.login(NEW_PASSWORD)["member"]["id"], ALEX)
        self.assertEqual(self.actions_for(ALEX).count("password.reset"), 1)

    def test_u06_password_recovery_expiry(self):
        with patch("store.time.monotonic", return_value=100) as clock:
            self.gym.forgot_password({"email": EMAIL}, "member")
            clock.return_value = 100 + RESET_TTL
            self.assert_error(400, "invalid_reset_token", self.gym.reset_password, {
                "email": EMAIL, "reset_token": self.deliveries[-1][2], "new_password": NEW_PASSWORD,
            }, "member")
        self.assertEqual(self.login()["member"]["id"], ALEX)
        self.assertNotIn("password.reset", self.actions_for(ALEX))

    def test_u07_deactivate_profile_and_preserve_history(self):
        session = self.login()["token"]
        pending = self.gym.get("bookings", "booking-alex-yoga")
        attended = self.gym.create_enrollment("bookings", {"class_id": "strength-301"}, ALEX, ALEX)
        self.gym.check_in(attended, ALEX)
        registration = self.gym.create_enrollment(
            "registrations", {"event_id": "event-03", "note": ""}, ALEX, ALEX
        )
        event_before = self.available("events", "event-03")
        self.gym.forgot_password({"email": EMAIL}, "member")
        reset_token = self.deliveries[-1][2]
        member = self.gym.member(ALEX)
        self.assertFalse(self.gym.deactivate_user(member, ALEX)["active"])
        self.gym.deactivate_user(member, ALEX)
        self.assertEqual((pending["status"], attended["status"], registration["status"]),
                         ("cancelled", "checked_in", "cancelled"))
        self.assertEqual(self.available("classes", "yoga-101"), 2)
        self.assertEqual(self.available("classes", "strength-301"), 2)
        self.assertEqual(self.available("events", "event-03"), event_before + 1)
        self.assert_error(401, "session_required", self.authenticate, session)
        self.assert_error(401, "invalid_credentials", self.login)
        self.assert_error(400, "invalid_reset_token", self.gym.reset_password, {
            "email": EMAIL, "reset_token": reset_token, "new_password": NEW_PASSWORD,
        }, "member")
        self.assertEqual(self.actions_for(pending["id"]).count("booking.cancel"), 1)
        self.assertEqual(self.actions_for(attended["id"])[0], "booking.check_in")
        self.assertEqual(self.actions_for(ALEX).count("user.deactivate"), 1)

    def test_u08_comment_lifecycle(self):
        for table, target in (("branches", "branch-central"), ("classes", "yoga-101"), ("events", "event-01")):
            with self.subTest(table=table):
                before = self.gym.comments(table, target)
                created = self.gym.save_comment(table, target, "Good session", ALEX)
                comment_id = created["id"]
                self.assertEqual(set(created), {"id", "text", "author_name"})
                self.assertEqual(created["author_name"], "Alex Tan")
                self.assertIn(created, self.gym.comments(table, target))
                self.assert_error(
                    404, "comment_not_found", self.gym.save_comment, table, target, "Edit", JAMIE, comment_id
                )
                self.assert_error(404, "comment_not_found", self.gym.delete_comment, table, target, comment_id, JAMIE)
                edited = self.gym.save_comment(table, target, "Good session today", ALEX, comment_id)
                self.assertEqual(edited["text"], "Good session today")
                self.assertEqual(self.gym.delete_comment(table, target, comment_id, ALEX), {"status": "deleted"})
                self.assertEqual(self.gym.comments(table, target), before)
                self.assert_error(404, "comment_not_found", self.gym.comment, table, target, comment_id)
                self.assertEqual(self.actions_for(comment_id), ["comment.delete", "comment.update", "comment.create"])

    def test_u09_booking_capacity_visibility_and_cancellation(self):
        data = {"class_id": "yoga-101"}
        booked = self.gym.create_enrollment("bookings", data, JAMIE, JAMIE)
        self.assertEqual(self.available("classes", "yoga-101"), 0)
        member_view = self.gym.enrollment_view(booked)
        self.assertEqual(set(member_view), {"id", "class_id", "status"})
        self.assertIn(member_view, self.gym.list_enrollment("bookings", JAMIE))
        self.assertNotIn(member_view, self.gym.list_enrollment("bookings", ALEX))
        self.assert_error(404, "booking_not_found", self.gym.get, "bookings", booked["id"], owner=ALEX)
        self.assert_error(409, "duplicate_booking", self.gym.create_enrollment, "bookings", data, JAMIE, JAMIE)
        self.assert_error(409, "class_full", self.gym.create_enrollment, "bookings", data, "member-01", "member-01")
        for _ in range(2):
            self.assertEqual(self.gym.cancel_enrollment("bookings", booked, JAMIE)["status"], "cancelled")
            self.assertEqual(self.available("classes", "yoga-101"), 1)
        self.assertEqual(self.actions_for(booked["id"]), ["booking.cancel", "booking.create"])

    def test_u10_reschedule_and_check_in(self):
        row = self.gym.get("bookings", "booking-alex-yoga", owner=ALEX)
        self.assert_error(409, "class_full", self.gym.update_enrollment, "bookings", row, {"class_id": "spin-201"}, ALEX)
        self.assertEqual((row["class_id"], self.available("classes", "yoga-101")), ("yoga-101", 1))
        self.gym.update_enrollment("bookings", row, {"class_id": "strength-301"}, ALEX)
        self.assertEqual(self.available("classes", "yoga-101"), 2)
        self.assertEqual(self.available("classes", "strength-301"), 2)
        for _ in range(2):
            self.assertEqual(self.gym.check_in(row, ALEX)["status"], "checked_in")
        self.assert_error(409, "booking_checked_in", self.gym.cancel_enrollment, "bookings", row, ALEX)
        self.assert_error(
            409, "booking_not_confirmed", self.gym.update_enrollment, "bookings", row, {"class_id": "yoga-101"}, ALEX
        )
        self.assertEqual(self.available("classes", "strength-301"), 2)
        self.assertEqual(self.actions_for(row["id"])[:2], ["booking.check_in", "booking.update"])
        self.assertEqual(self.actions_for(row["id"]).count("booking.check_in"), 1)

    def test_u11_event_registration_lifecycle(self):
        event_id = "event-03"
        event = self.gym.get("events", event_id)
        event["capacity"] = len(self.gym.active_enrollments("registrations", event_id)) + 1
        data = {"event_id": event_id, "note": ""}
        row = self.gym.create_enrollment("registrations", data, ALEX, ALEX)
        self.assertEqual(self.available("events", event_id), 0)
        self.assertIn(self.gym.enrollment_view(row), self.gym.list_enrollment("registrations", ALEX))
        self.assert_error(404, "registration_not_found", self.gym.get, "registrations", row["id"], owner=JAMIE)
        self.assert_error(409, "duplicate_registration", self.gym.create_enrollment, "registrations", data, ALEX, ALEX)
        self.assert_error(409, "event_full", self.gym.create_enrollment, "registrations", data, JAMIE, JAMIE)
        updated = self.gym.update_enrollment("registrations", row, {"note": "First workshop"}, ALEX)
        self.assertEqual((updated["note"], updated["event_id"], updated["status"]), ("First workshop", event_id, "confirmed"))
        for _ in range(2):
            self.gym.cancel_enrollment("registrations", row, ALEX)
            self.assertEqual(self.available("events", event_id), 1)
        self.assert_error(
            409, "registration_not_confirmed", self.gym.update_enrollment, "registrations", row, {"note": "Late"}, ALEX
        )
        self.assertEqual(self.actions_for(row["id"]), ["registration.cancel", "registration.update", "registration.create"])

    def test_u12_member_activity_projection(self):
        self.login()
        note = "Private registration note"
        registration = self.gym.create_enrollment(
            "registrations", {"event_id": "event-03", "note": note}, ALEX, ALEX
        )
        self.gym.cancel_enrollment("registrations", registration, MORGAN)
        self.gym.update_user(self.gym.member(JAMIE), "Jamie Updated", JAMIE)
        feed = self.gym.activities(ALEX)
        recent = feed[:3]
        self.assertEqual(
            [row["action"] for row in recent], ["registration.cancel", "registration.create", "session.login"]
        )
        self.assertEqual((recent[0]["actor_id"], recent[0]["subject_id"]), (MORGAN, ALEX))
        for row in feed:
            self.assertIn(ALEX, (row["actor_id"], row["subject_id"]))
            self.assertEqual(set(row), {"id", "occurred_at", "actor_id", "subject_id", "action", "target_type", "target_id"})
        data = json.dumps(feed)
        self.assertNotIn(note, data)
        self.assertNotIn(PASSWORD, data)


if __name__ == "__main__":
    unittest.main()
