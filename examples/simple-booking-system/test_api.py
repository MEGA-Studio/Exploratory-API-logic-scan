"""Exercise the gym API over HTTP with fresh fixture state per test."""

from threading import Thread
import unittest

from app import GymServer
from tools.rest_client import NO_BODY, request


class GymApiTest(unittest.TestCase):
    def setUp(self):
        self.deliveries = []
        self.server = GymServer(0, lambda *message: self.deliveries.append(message), quiet=True)
        self.addCleanup(self.server.server_close)
        thread = Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02})
        self.addCleanup(thread.join)
        thread.start()
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, body=None, token=None, expected=200):
        origin = f"http://127.0.0.1:{self.server.server_port}"
        response = request(origin, method, path, token=token, json_body=NO_BODY if body is None else body)
        data = response.json()
        self.assertEqual(response.status, expected, data.get("error", str(response.status)))
        self.assertEqual(response.headers.get("Content-Type"), "application/json")
        return data, response.headers

    def login(self, alias, password, role="member"):
        path = "/login" if role == "member" else "/admin/login"
        data, _ = self.request("POST", path, {"email": f"{alias}@example.test", "password": password})
        self.assertEqual(data["token_type"], "Bearer")
        self.assertEqual(data["expires_in"], 3600)
        self.assertEqual(set(data[role]), {"id", "name"})
        return data["token"]

    def bookings(self, token):
        data, _ = self.request("POST", "/me/bookings", {}, token)
        return data["bookings"]

    def available(self, class_id):
        data, _ = self.request("GET", f"/classes/{class_id}")
        return data["available_spots"]

    def test_public_routes(self):
        data, _ = self.request("GET", "/health")
        self.assertEqual(data, {"status": "ok"})
        data, _ = self.request("GET", "/classes")
        classes = data["classes"]
        self.assertEqual(len(classes), 30)
        for item in classes:
            self.assertEqual(set(item), {"id", "name", "branch_id", "starts_at", "capacity", "available_spots"})
        self.assertEqual(self.available("yoga-101"), 1)
        self.assertEqual(self.available("spin-201"), 0)
        self.request("GET", "/classes/unknown", expected=404)

    def test_method_contract(self):
        for path in ("/login", "/me/bookings", "/bookings", "/bookings/booking-alex-yoga/cancel"):
            with self.subTest(path=path):
                _, headers = self.request("GET", path, expected=405)
                self.assertEqual(headers["Allow"], "POST")
        for path in ("/health", "/classes", "/classes/yoga-101"):
            with self.subTest(path=path):
                _, headers = self.request("POST", path, {}, expected=405)
                self.assertEqual(headers["Allow"], "GET")

    def test_login_and_required_session(self):
        data, _ = self.request(
            "POST", "/login", {"email": "alex@example.test", "password": "wrong"}, expected=401
        )
        self.assertEqual(data, {"error": "invalid_credentials"})
        for path, body in (
            ("/me/bookings", {}),
            ("/bookings", {"class_id": "yoga-101"}),
            ("/bookings/booking-alex-yoga/cancel", {}),
        ):
            with self.subTest(path=path):
                self.request("POST", path, body, expected=401)
        self.request("POST", "/me/bookings", {}, "invalid", expected=401)

    def test_member_views_and_booking_ownership(self):
        alex = self.login("alex", "AlexDemo-2026")
        jamie = self.login("jamie", "JamieDemo-2026")
        self.assertEqual(self.bookings(alex), [
            {"id": "booking-alex-yoga", "class_id": "yoga-101", "status": "confirmed"}
        ])
        self.assertEqual([item["id"] for item in self.bookings(jamie)], ["booking-jamie-spin"])
        denied, _ = self.request("POST", "/bookings/booking-alex-yoga/cancel", {}, jamie, 404)
        missing, _ = self.request("POST", "/bookings/unknown/cancel", {}, jamie, 404)
        self.assertEqual(denied, missing)
        self.assertEqual(self.bookings(alex)[0]["status"], "confirmed")
        self.assertEqual(self.available("yoga-101"), 1)

    def test_capacity_booking_and_cancellation(self):
        alex = self.login("alex", "AlexDemo-2026")
        jamie = self.login("jamie", "JamieDemo-2026")
        data, _ = self.request("POST", "/bookings", {"class_id": "spin-201"}, alex, 409)
        self.assertEqual(data, {"error": "class_full"})
        data, _ = self.request("POST", "/bookings", {"class_id": "yoga-101"}, jamie, 201)
        self.assertEqual(self.available("yoga-101"), 0)
        self.assertIn(data, self.bookings(jamie))
        duplicate, _ = self.request("POST", "/bookings", {"class_id": "yoga-101"}, jamie, 409)
        self.assertEqual(duplicate, {"error": "duplicate_booking"})
        path = f"/bookings/{data['id']}/cancel"
        for _ in range(2):
            cancelled, _ = self.request("POST", path, {}, jamie)
            self.assertEqual(cancelled, {**data, "status": "cancelled"})
            self.assertEqual(self.available("yoga-101"), 1)
        self.assertIn(cancelled, self.bookings(jamie))
        self.request("POST", "/bookings", {"class_id": "yoga-101"}, jamie, 201)
        self.assertEqual(self.available("yoga-101"), 0)

    def test_body_validation(self):
        self.request("POST", "/login", {"email": "alex@example.test"}, expected=400)
        token = self.login("alex", "AlexDemo-2026")
        self.request("POST", "/me/bookings", token=token, expected=415)
        self.request("POST", "/me/bookings", {"member_id": "member-jamie"}, token, 400)
        self.request("POST", "/bookings", {"class_id": 123}, token, 400)
        self.request("POST", "/bookings", {"class_id": "x" * 4097}, token, 413)
        self.request("POST", "/bookings", {"class_id": "unknown"}, token, 404)

    def post(self, path, token=None, body=None, expected=200):
        return self.request("POST", path, body if body is not None else {}, token, expected)[0]

    def get(self, path, expected=200):
        return self.request("GET", path, expected=expected)[0]

    def test_public_catalogs_and_comment_crud(self):
        alex = self.login("alex", "AlexDemo-2026")
        jamie = self.login("jamie", "JamieDemo-2026")
        cases = (("branches", "branch-central", 6), ("events", "event-01", 18), ("classes", "yoga-101", 30))
        for catalog, target_id, count in cases:
            with self.subTest(catalog=catalog):
                self.assertEqual(len(self.get(f"/{catalog}")[catalog]), count)
                detail = f"/{catalog}/{target_id}"
                self.assertEqual(self.get(detail)["id"], target_id)
                comments = f"{detail}/comments"
                seeded = self.get(comments)["comments"]
                self.assertTrue(seeded)
                self.post(comments, body={"text": "Member only"}, expected=401)
                created = self.post(comments, alex, {"text": "Great session"}, 201)
                self.assertEqual(set(created), {"id", "text", "author_name"})
                comment_path = f'{comments}/{created["id"]}'
                self.assertEqual(self.get(comment_path), created)
                self.post(comment_path + "/update", jamie, {"text": "Different member"}, 404)
                updated = self.post(comment_path + "/update", alex, {"text": "Great session today"})
                self.assertEqual(self.get(comment_path), updated)
                self.assertIn(updated, self.get(comments)["comments"])
                self.post(comment_path + "/delete", jamie, expected=404)
                self.post(comment_path + "/delete", alex)
                self.get(comment_path, 404)
                self.assertEqual(self.get(comments)["comments"], seeded)
                _, headers = self.request("DELETE", comments, expected=405)
                self.assertEqual(set(headers["Allow"].split(", ")), {"GET", "POST"})

    def test_registration_crud(self):
        alex = self.login("alex", "AlexDemo-2026")
        jamie = self.login("jamie", "JamieDemo-2026")
        event = "/events/event-03"
        before = self.get(event)["available_spots"]
        registration = self.post("/registrations", alex, {"event_id": "event-03", "note": ""}, 201)
        self.assertEqual(self.get(event)["available_spots"], before - 1)
        self.assertIn(registration, self.post("/me/registrations", alex)["registrations"])
        path = f'/registrations/{registration["id"]}'
        self.assertEqual(self.post(path, alex), registration)
        self.post(path, jamie, expected=404)
        duplicate = self.post("/registrations", alex, {"event_id": "event-03", "note": ""}, 409)
        self.assertEqual(duplicate["error"], "duplicate_registration")
        self.post(path + "/update", jamie, {"note": "Other user"}, 404)
        self.assertEqual(self.post(path + "/update", alex, {"note": "First visit"})["note"], "First visit")
        self.post(path + "/cancel", jamie, expected=404)
        for _ in range(2):
            self.assertEqual(self.post(path + "/cancel", alex)["status"], "cancelled")
            self.assertEqual(self.get(event)["available_spots"], before)
        self.post(path + "/update", alex, {"note": "Too late"}, 409)

    def test_reschedule_and_check_in(self):
        alex = self.login("alex", "AlexDemo-2026")
        jamie = self.login("jamie", "JamieDemo-2026")
        path = "/bookings/booking-alex-yoga"
        self.assertEqual(self.post(path, alex)["class_id"], "yoga-101")
        self.post(path, jamie, expected=404)
        self.post(path + "/update", alex, {"class_id": "spin-201"}, 409)
        self.assertEqual(self.post(path, alex)["class_id"], "yoga-101")
        self.post(path + "/update", alex, {"class_id": "strength-301"})
        self.assertEqual(self.available("yoga-101"), 2)
        self.assertEqual(self.available("strength-301"), 2)
        self.post(path + "/check-in", jamie, expected=404)
        for _ in range(2):
            self.assertEqual(self.post(path + "/check-in", alex)["status"], "checked_in")
        self.post(path + "/cancel", alex, expected=409)
        self.post(path + "/update", alex, {"class_id": "yoga-101"}, 409)
        self.assertEqual(self.available("strength-301"), 2)
        activities = self.post("/me/activity", alex)["activities"]
        self.assertEqual(sum(item["action"] == "booking.check_in" and
                             item["target_id"] == "booking-alex-yoga" for item in activities), 1)
        self.assertTrue(all("member-alex" in (item["actor_id"], item["subject_id"]) for item in activities))

    def test_signup_profile_password_and_logout(self):
        signup = {"name": "Casey Demo", "email": "casey@example.test", "password": "CaseyStart-2026"}
        created = self.post("/signup", body=signup, expected=201)
        self.assertEqual(set(created), {"id", "name", "email", "role", "active"})
        self.post("/signup", body=signup, expected=409)
        token = self.login("casey", "CaseyStart-2026")
        self.assertEqual(self.post("/me/profile", token), created)
        updated = self.post("/me/profile/update", token, {"name": "Casey Updated"})
        self.assertEqual(updated["name"], "Casey Updated")
        password_fields = {"current_password": "wrong", "new_password": "CaseyNext-2026"}
        self.post("/me/password/update", token, password_fields, 401)
        self.post("/me/password/update", token, {**password_fields, "current_password": signup["password"]})
        self.post("/me/profile", token, expected=401)
        token = self.login("casey", "CaseyNext-2026")
        self.post("/logout", token)
        self.post("/me/profile", token, expected=401)
        reopened = self.login("casey", "CaseyNext-2026")
        self.post("/bookings", reopened, {"class_id": "yoga-101"}, 201)
        self.post("/registrations", reopened, {"event_id": "event-03", "note": ""}, 201)
        self.assertFalse(self.post("/me/profile/delete", reopened)["active"])
        self.assertEqual(self.available("yoga-101"), 1)
        self.post("/me/profile", reopened, expected=401)
        self.post("/login", body={"email": signup["email"], "password": "CaseyNext-2026"}, expected=401)

    def test_password_reset_for_both_roles(self):
        for role, alias, password, protected in (
            ("member", "alex", "AlexDemo-2026", "/me/profile"),
            ("admin", "morgan", "MorganAdmin-2026", "/admin/users"),
        ):
            with self.subTest(role=role):
                prefix = "" if role == "member" else "/admin"
                wrong_prefix = "/admin" if role == "member" else ""
                session = self.login(alias, password, role)
                email = f"{alias}@example.test"
                deliveries = len(self.deliveries)
                self.assertEqual(
                    self.post(prefix + "/password/forgot", body={"email": "unknown@example.test"}, expected=202),
                    {"status": "accepted"},
                )
                self.assertEqual(len(self.deliveries), deliveries)
                self.post(prefix + "/password/forgot", body={"email": email}, expected=202)
                delivered_role, delivered_email, reset_token = self.deliveries[-1]
                self.assertEqual((delivered_role, delivered_email), (role, email))
                self.post(prefix + "/password/forgot", body={"email": email}, expected=202)
                fields = {"email": email, "reset_token": reset_token, "new_password": "NewPassword-2026"}
                self.post(prefix + "/password/reset", body=fields, expected=400)
                fields["reset_token"] = self.deliveries[-1][2]
                self.post(wrong_prefix + "/password/reset", body=fields, expected=400)
                self.post(prefix + "/password/reset", body=fields)
                self.post(prefix + "/password/reset", body=fields, expected=400)
                self.post(protected, session, expected=401)
                self.post(prefix + "/login", body={"email": email, "password": password}, expected=401)
                new_session = self.login(alias, "NewPassword-2026", role)
                self.post(protected, new_session)
                self.post(prefix + "/logout", new_session)
                self.post(protected, new_session, expected=401)

    def test_admin_catalog_crud_and_role_boundaries(self):
        alex = self.login("alex", "AlexDemo-2026")
        self.post("/admin/login", body={"email": "alex@example.test", "password": "AlexDemo-2026"}, expected=401)
        admin = self.login("morgan", "MorganAdmin-2026", "admin")
        self.post("/admin/classes", expected=401)
        self.post("/admin/classes", alex, expected=403)
        self.post("/me/profile", admin, expected=403)
        branch = self.post("/admin/branches/create", admin, {"name": "Trial Gym", "address": "99 Example Walk"}, 201)
        branch_path = f'/admin/branches/{branch["id"]}'
        self.assertIn(branch, self.post("/admin/branches", admin)["branches"])
        self.assertEqual(self.post(branch_path, admin), branch)
        branch_fields = {"name": "Trial Gym Updated", "address": branch["address"]}
        self.assertEqual(self.post(branch_path + "/update", admin, branch_fields)["name"], branch_fields["name"])
        fields = {"name": "Trial Slot", "starts_at": "2030-05-01T08:00:00+08:00",
                  "branch_id": branch["id"], "capacity": 5}
        for table in ("classes", "events"):
            with self.subTest(table=table):
                base = f"/admin/{table}"
                self.post(base + "/create", admin, {**fields, "capacity": True}, 400)
                row = self.post(base + "/create", admin, fields, 201)
                path = f'{base}/{row["id"]}'
                self.assertIn(row, self.post(base, admin)[table])
                self.assertEqual(self.post(path, admin), row)
                self.post(branch_path + "/delete", admin, expected=409)
                updated = self.post(path + "/update", admin, {**fields, "capacity": 2})
                self.assertEqual(updated["available_spots"], 2)
                self.assertEqual(self.get(f'/{table}/{row["id"]}'), updated)
                self.post(path + "/delete", admin)
                self.get(f'/{table}/{row["id"]}', 404)
        self.post(branch_path + "/delete", admin)
        self.get(f'/branches/{branch["id"]}', 404)
        self.post("/admin/classes/yoga-101/delete", admin, expected=409)

    def test_admin_user_and_booking_crud(self):
        admin = self.login("morgan", "MorganAdmin-2026", "admin")
        user = self.post("/admin/users/create", admin, {
            "name": "Robin Admin Fixture", "email": "robin@example.test", "password": "RobinStart-2026",
        }, 201)
        user_path = f'/admin/users/{user["id"]}'
        self.assertIn(user, self.post("/admin/users", admin)["users"])
        self.assertEqual(self.post(user_path, admin), user)
        self.assertEqual(self.post(user_path + "/update", admin, {"name": "Robin Updated"})["name"], "Robin Updated")
        self.post("/admin/users/admin-morgan/delete", admin, expected=404)
        robin = self.login("robin", "RobinStart-2026")
        booking = self.post("/admin/bookings/create", admin, {"member_id": user["id"], "class_id": "yoga-101"}, 201)
        path = f'/admin/bookings/{booking["id"]}'
        self.assertEqual(self.post(path, admin), booking)
        self.assertIn(booking, self.post("/admin/bookings", admin)["bookings"])
        self.assertIn(booking["id"], [row["id"] for row in self.bookings(robin)])
        self.assertEqual(self.post(path + "/update", admin, {"class_id": "strength-301"})["class_id"], "strength-301")
        self.assertEqual(self.post(path + "/delete", admin)["status"], "cancelled")
        self.assertFalse(self.post(user_path + "/delete", admin)["active"])
        self.post("/me/profile", robin, expected=401)
        self.post("/admin/bookings/create", admin, {"member_id": user["id"], "class_id": "yoga-101"}, 409)
        rows = self.post("/admin/activity", admin)["activities"]
        self.assertTrue(any(row["actor_id"] == "admin-morgan" and row["subject_id"] == user["id"]
                            and row["action"] == "booking.cancel" for row in rows))
        self.assertGreater(len(rows), 265)


if __name__ == "__main__":
    unittest.main()
