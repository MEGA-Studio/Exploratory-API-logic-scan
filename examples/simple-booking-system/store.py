"""In-memory gym records and business rules."""

from datetime import datetime, timezone
import hashlib
import hmac
import re
import secrets
import time
from uuid import uuid4


SESSION_TTL = 3600
RESET_TTL = 900
CATALOG = {"branches": "branch", "classes": "class", "events": "event"}
ENROLLMENTS = {"bookings": "class_id", "registrations": "event_id"}
TARGETS = {"bookings": "classes", "registrations": "events"}
OCCUPIED = {"confirmed", "checked_in"}


class ApiError(Exception):
    def __init__(self, status, code):
        super().__init__(code)
        self.status = status
        self.code = code


def identifier(kind):
    return f"{kind}-{uuid4().hex}"


def password_hash(password, salt=None):
    salt = secrets.token_hex(16) if salt is None else salt
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 120_000)
    return f"{salt}:{digest.hex()}"


def password_matches(password, stored):
    return hmac.compare_digest(password_hash(password, stored.split(":")[0]), stored)


def clean_text(value, field, limit, allow_empty=False):
    if (not isinstance(value, str) or len(value.strip()) > limit
            or (not allow_empty and not value.strip())
            or any(0xD800 <= ord(char) <= 0xDFFF for char in value)):
        raise ApiError(400, f"invalid_{field}")
    return value.strip()


def clean_password(value):
    if (not isinstance(value, str) or not 10 <= len(value) <= 128
            or any(0xD800 <= ord(char) <= 0xDFFF for char in value)):
        raise ApiError(400, "invalid_password")
    return value


class GymStore:
    def __init__(self, fixtures, deliver_reset):
        self.records = {name: {row["id"]: row for row in rows} for name, rows in fixtures.items()}
        self.sessions = {}
        self.resets = {}
        self.deliver_reset = deliver_reset

    def table(self, name):
        return self.records[name]

    def get(self, name, record_id, *, owner=None):
        record = self.table(name).get(record_id)
        if record is None or (owner is not None and record["member_id"] != owner):
            kind = CATALOG.get(name, name.removesuffix("s"))
            raise ApiError(404, f"{kind}_not_found")
        return record

    def log(self, actor, action, target_type, target_id, subject=None):
        record_id = identifier("activity")
        self.table("activities")[record_id] = {
            "id": record_id, "occurred_at": datetime.now(timezone.utc).isoformat(),
            "actor_id": actor, "subject_id": subject or actor, "action": action,
            "target_type": target_type, "target_id": target_id,
        }

    def activities(self, member_id=None):
        return [
            row for row in reversed(self.table("activities").values())
            if member_id is None or row["actor_id"] == member_id or row["subject_id"] == member_id
        ]

    def account_for_email(self, email, role=None):
        return next((
            row for row in self.table("users").values()
            if row["email"] == email and (role is None or row["role"] == role)
        ), None)

    @staticmethod
    def profile(user):
        return {key: user[key] for key in ("id", "name", "email", "role", "active")}

    def create_user(self, data, actor=None):
        email = clean_text(data["email"], "email", 254).casefold()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ApiError(400, "invalid_email")
        if self.account_for_email(email):
            raise ApiError(409, "email_in_use")
        user = {
            "id": identifier("member"), "name": clean_text(data["name"], "name", 100),
            "email": email, "role": "member", "active": True,
            "password_hash": password_hash(clean_password(data["password"])),
        }
        self.table("users")[user["id"]] = user
        self.log(actor or user["id"], "user.create", "user", user["id"], user["id"])
        return user

    def member(self, user_id):
        user = self.get("users", user_id)
        if user["role"] != "member":
            raise ApiError(404, "user_not_found")
        return user

    def update_user(self, user, name, actor):
        if not user["active"]:
            raise ApiError(409, "user_inactive")
        user["name"] = clean_text(name, "name", 100)
        self.log(actor, "user.update", "user", user["id"], user["id"])
        return self.profile(user)

    def deactivate_user(self, user, actor):
        if user["active"]:
            user["active"] = False
            user_id = user["id"]
            self.revoke(user_id)
            for name in ENROLLMENTS:
                for row in self.table(name).values():
                    if row["member_id"] == user_id and row["status"] == "confirmed":
                        self.cancel_enrollment(name, row, actor)
            self.log(actor, "user.deactivate", "user", user_id, user_id)
        return self.profile(user)

    def login(self, data, role):
        email = clean_text(data["email"], "email", 254).casefold()
        password = data["password"]
        user = self.account_for_email(email, role)
        stored = user["password_hash"] if user else self.table("users")["admin-morgan"]["password_hash"]
        if (not isinstance(password, str) or len(password) > 128
                or any(0xD800 <= ord(char) <= 0xDFFF for char in password)
                or not password_matches(password, stored) or not user or not user["active"]):
            raise ApiError(401, "invalid_credentials")
        now = time.monotonic()
        self.sessions = {token: session for token, session in self.sessions.items() if session[1] > now}
        token = secrets.token_urlsafe(32)
        self.sessions[token] = (user["id"], now + SESSION_TTL)
        self.log(user["id"], "session.login", "user", user["id"])
        account_key = "member" if role == "member" else "admin"
        return {
            "token": token, "token_type": "Bearer", "expires_in": SESSION_TTL,
            account_key: {"id": user["id"], "name": user["name"]},
        }

    def authenticate(self, authorization, role):
        scheme, _, token = authorization.partition(" ")
        session = self.sessions.get(token) if scheme.lower() == "bearer" else None
        if not session or session[1] <= time.monotonic():
            raise ApiError(401, "session_required")
        user = self.get("users", session[0])
        if not user["active"]:
            raise ApiError(401, "session_required")
        if user["role"] != role:
            raise ApiError(403, "role_required")
        return user["id"], token

    def logout(self, actor, token):
        del self.sessions[token]
        self.log(actor, "session.logout", "user", actor)
        return {"status": "ok"}

    def revoke(self, user_id):
        self.sessions = {token: session for token, session in self.sessions.items() if session[0] != user_id}
        self.resets.pop(user_id, None)

    def set_password(self, user, password, action):
        user["password_hash"] = password_hash(clean_password(password))
        self.revoke(user["id"])
        self.log(user["id"], action, "user", user["id"])
        return {"status": "ok"}

    def change_password(self, user, data):
        current = data["current_password"]
        if (not isinstance(current, str) or len(current) > 128
                or any(0xD800 <= ord(char) <= 0xDFFF for char in current)
                or not password_matches(current, user["password_hash"])):
            raise ApiError(401, "invalid_credentials")
        return self.set_password(user, data["new_password"], "password.update")

    def forgot_password(self, data, role):
        email = clean_text(data["email"], "email", 254).casefold()
        user = self.account_for_email(email, role)
        if user and user["active"]:
            token = secrets.token_urlsafe(32)
            digest = hashlib.sha256(token.encode()).digest()
            self.resets[user["id"]] = (digest, time.monotonic() + RESET_TTL)
            self.deliver_reset(role, user["email"], token)
            self.log(user["id"], "password.reset_requested", "user", user["id"])
        return {"status": "accepted"}

    def reset_password(self, data, role):
        email = clean_text(data["email"], "email", 254).casefold()
        token = clean_text(data["reset_token"], "reset_token", 128)
        user = self.account_for_email(email, role)
        reset = self.resets.get(user["id"]) if user and user["active"] else None
        if not reset or reset[1] <= time.monotonic() or not hmac.compare_digest(
            reset[0], hashlib.sha256(token.encode()).digest()
        ):
            raise ApiError(400, "invalid_reset_token")
        return self.set_password(user, data["new_password"], "password.reset")

    def active_enrollments(self, name, target_id):
        return [
            row for row in self.table(name).values()
            if row[ENROLLMENTS[name]] == target_id and row["status"] in OCCUPIED
        ]

    def catalog_view(self, name, row):
        if name == "branches":
            return row
        enrollments = "bookings" if name == "classes" else "registrations"
        available = row["capacity"] - len(self.active_enrollments(enrollments, row["id"]))
        return {**row, "available_spots": available}

    def save_catalog(self, name, data, actor, record_id=None):
        row = {"name": clean_text(data["name"], "name", 100)}
        kind = CATALOG[name]
        if name == "branches":
            row["address"] = clean_text(data["address"], "address", 200)
        else:
            self.get("branches", data["branch_id"])
            starts_at = clean_text(data["starts_at"], "starts_at", 40)
            try:
                start = datetime.fromisoformat(starts_at)
                if start.utcoffset() is None or "T" not in starts_at:
                    raise ValueError
            except ValueError:
                raise ApiError(400, "invalid_starts_at") from None
            capacity = data["capacity"]
            if type(capacity) is not int or not 1 <= capacity <= 1000:
                raise ApiError(400, "invalid_capacity")
            enrollments = "bookings" if name == "classes" else "registrations"
            if record_id and capacity < len(self.active_enrollments(enrollments, record_id)):
                raise ApiError(409, "capacity_below_enrollment")
            row.update(branch_id=data["branch_id"], starts_at=starts_at, capacity=capacity)
        if record_id:
            self.get(name, record_id)
        row["id"] = record_id or identifier(kind)
        self.table(name)[row["id"]] = row
        self.log(actor, f"{kind}.{'update' if record_id else 'create'}", kind, row["id"])
        return self.catalog_view(name, row)

    def delete_catalog(self, name, record_id, actor):
        self.get(name, record_id)
        kind = CATALOG[name]
        if name == "branches":
            referenced = any(
                row["branch_id"] == record_id
                for table in ("classes", "events") for row in self.table(table).values()
            )
        else:
            table = "bookings" if name == "classes" else "registrations"
            referenced = any(row[ENROLLMENTS[table]] == record_id for row in self.table(table).values())
        referenced = referenced or any(
            row["target_type"] == kind and row["target_id"] == record_id
            for row in self.table("comments").values()
        )
        if referenced:
            raise ApiError(409, "record_in_use")
        del self.table(name)[record_id]
        self.log(actor, f"{kind}.delete", kind, record_id)
        return {"status": "deleted"}

    @staticmethod
    def enrollment_view(row, include_member=False):
        return {key: value for key, value in row.items() if key != "member_id" or include_member}

    def list_enrollment(self, name, member_id=None):
        return [
            self.enrollment_view(row, include_member=member_id is None)
            for row in self.table(name).values() if member_id is None or row["member_id"] == member_id
        ]

    def reserve(self, name, target_id, member_id, exclude=None):
        target = self.get(TARGETS[name], target_id)
        active = [row for row in self.active_enrollments(name, target_id) if row["id"] != exclude]
        if any(row["member_id"] == member_id for row in active):
            raise ApiError(409, f"duplicate_{name.removesuffix('s')}")
        if len(active) >= target["capacity"]:
            raise ApiError(409, f"{CATALOG[TARGETS[name]]}_full")

    def create_enrollment(self, name, data, actor, owner):
        target_field = ENROLLMENTS[name]
        if not self.member(owner)["active"]:
            raise ApiError(409, "user_inactive")
        row = {target_field: data[target_field], "member_id": owner, "status": "confirmed"}
        if name == "registrations":
            row["note"] = clean_text(data["note"], "note", 300, allow_empty=True)
        self.reserve(name, data[target_field], owner)
        kind = name.removesuffix("s")
        row["id"] = identifier(kind)
        self.table(name)[row["id"]] = row
        self.log(actor, f"{kind}.create", kind, row["id"], owner)
        return row

    def update_enrollment(self, name, row, data, actor):
        kind = name.removesuffix("s")
        if row["status"] != "confirmed":
            raise ApiError(409, f"{kind}_not_confirmed")
        if name == "bookings":
            self.reserve(name, data["class_id"], row["member_id"], exclude=row["id"])
            row["class_id"] = data["class_id"]
        else:
            row["note"] = clean_text(data["note"], "note", 300, allow_empty=True)
        self.log(actor, f"{kind}.update", kind, row["id"], row["member_id"])
        return row

    def cancel_enrollment(self, name, row, actor):
        kind = name.removesuffix("s")
        if row["status"] == "checked_in":
            raise ApiError(409, "booking_checked_in")
        if row["status"] == "confirmed":
            row["status"] = "cancelled"
            self.log(actor, f"{kind}.cancel", kind, row["id"], row["member_id"])
        return row

    def check_in(self, row, actor):
        if row["status"] == "cancelled":
            raise ApiError(409, "booking_not_confirmed")
        if row["status"] == "confirmed":
            row["status"] = "checked_in"
            self.log(actor, "booking.check_in", "booking", row["id"])
        return self.enrollment_view(row)

    def comment_view(self, row):
        return {
            "id": row["id"], "text": row["text"],
            "author_name": self.get("users", row["member_id"])["name"],
        }

    def comments(self, name, target_id):
        self.get(name, target_id)
        return [
            self.comment_view(row) for row in self.table("comments").values()
            if row["target_type"] == CATALOG[name] and row["target_id"] == target_id
        ]

    def comment(self, name, target_id, comment_id, owner=None):
        self.get(name, target_id)
        row = self.get("comments", comment_id, owner=owner)
        if row["target_type"] != CATALOG[name] or row["target_id"] != target_id:
            raise ApiError(404, "comment_not_found")
        return row

    def save_comment(self, name, target_id, text, actor, comment_id=None):
        self.get(name, target_id)
        text = clean_text(text, "text", 500)
        if comment_id:
            row = self.comment(name, target_id, comment_id, actor)
            row["text"] = text
        else:
            row = {
                "id": identifier("comment"), "text": text, "member_id": actor,
                "target_type": CATALOG[name], "target_id": target_id,
            }
            self.table("comments")[row["id"]] = row
        self.log(actor, "comment.update" if comment_id else "comment.create", "comment", row["id"])
        return self.comment_view(row)

    def delete_comment(self, name, target_id, comment_id, actor):
        self.comment(name, target_id, comment_id, actor)
        del self.table("comments")[comment_id]
        self.log(actor, "comment.delete", "comment", comment_id)
        return {"status": "deleted"}
