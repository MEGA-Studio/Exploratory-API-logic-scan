"""Route definitions shared by the HTTP server and endpoint inventory."""

from dataclasses import dataclass, field
import re

from store import CATALOG, ENROLLMENTS


PROFILE = ("id", "name", "email", "role", "active")
ACTIVITY = ("activities",)
COMMENT = ("id", "text", "author_name")
CATALOG_FIELDS = {
    "branches": ("name", "address"),
    "classes": ("name", "branch_id", "starts_at", "capacity"),
    "events": ("name", "branch_id", "starts_at", "capacity"),
}


@dataclass(frozen=True)
class Route:
    id: str
    method: str
    path: str
    access: str
    body: tuple
    response: tuple
    status: int
    handler: object
    policies: tuple
    params: tuple = field(init=False)
    pattern: re.Pattern = field(init=False, repr=False)

    def __post_init__(self):
        slots = re.findall(r"\{([a-z_]+)\}", self.path)
        pattern = re.escape(self.path)
        for slot in slots:
            pattern = pattern.replace(re.escape("{" + slot + "}"), f"(?P<{slot}>[a-z0-9-]+)")
        object.__setattr__(self, "params", tuple(slots))
        object.__setattr__(self, "pattern", re.compile(pattern))

    def inventory(self):
        policies = [*self.policies]
        if self.access in {"member", "admin"}:
            policies.append("session_validity")
        if self.access == "admin":
            policies.append("role_scope")
        return {
            "id": self.id, "method": self.method, "path": self.path, "path_params": self.params,
            "query_params": [], "body_fields": self.body, "response_fields": self.response,
            "policies": sorted(set(policies)),
        }


ROUTES = []


def route(endpoint, method, path, access, body, response, handler, *, status=200, policies=()):
    ROUTES.append(Route(endpoint, method, path, access, body, response, status, handler, policies))


def get(endpoint, path, response, handler, *, policies=("public_projection",)):
    route(endpoint, "GET", path, "public", (), response, handler, policies=policies)


def post(endpoint, path, access, body, response, handler, *, status=200, policies=()):
    route(endpoint, "POST", path, access, body, response, handler, status=status, policies=policies)


def account_routes(role, prefix):
    id_prefix = "" if role == "member" else "admin_"
    post(id_prefix + "login", prefix + "/login", "public", ("email", "password"),
         ("token", "token_type", "expires_in", role),
         lambda ctx: ctx.store.login(ctx.data, role), policies=("session_validity",))
    post(id_prefix + "logout", prefix + "/logout", role, (), ("status",),
         lambda ctx: ctx.store.logout(ctx.actor, ctx.token))
    post(id_prefix + "password_forgot", prefix + "/password/forgot", "public", ("email",), ("status",),
         lambda ctx: ctx.store.forgot_password(ctx.data, role), status=202)
    post(id_prefix + "password_reset", prefix + "/password/reset", "public",
         ("email", "reset_token", "new_password"), ("status",),
         lambda ctx: ctx.store.reset_password(ctx.data, role), policies=("session_validity",))


def catalog_routes(table, kind):
    path = "/" + table
    fields = CATALOG_FIELDS[table]
    view = ("id", *fields, *(("available_spots",) if table != "branches" else ()))
    get(kind + "_list", path, (table,),
        lambda ctx: {table: [ctx.store.catalog_view(table, row) for row in ctx.store.table(table).values()]})
    get(kind + "_detail", path + "/{target_id}", view,
        lambda ctx, target_id: ctx.store.catalog_view(table, ctx.store.get(table, target_id)),
        policies=("public_projection", "workflow_state") if kind != "branch" else ("public_projection",))

    admin = "/admin" + path
    post(f"admin_{kind}_list", admin, "admin", (), (table,),
         lambda ctx: {table: [ctx.store.catalog_view(table, row) for row in ctx.store.table(table).values()]})
    post(f"admin_{kind}_detail", admin + "/{target_id}", "admin", (), view,
         lambda ctx, target_id: ctx.store.catalog_view(table, ctx.store.get(table, target_id)))
    post(f"admin_{kind}_create", admin + "/create", "admin", fields, view,
         lambda ctx: ctx.store.save_catalog(table, ctx.data, ctx.actor), status=201)
    post(f"admin_{kind}_update", admin + "/{target_id}/update", "admin", fields, view,
         lambda ctx, target_id: ctx.store.save_catalog(table, ctx.data, ctx.actor, target_id),
         policies=("workflow_state",))
    post(f"admin_{kind}_delete", admin + "/{target_id}/delete", "admin", (), ("status",),
         lambda ctx, target_id: ctx.store.delete_catalog(table, target_id, ctx.actor),
         policies=("workflow_state",))

    comments = path + "/{target_id}/comments"
    get(f"{kind}_comment_list", comments, ("comments",),
        lambda ctx, target_id: {"comments": ctx.store.comments(table, target_id)})
    get(f"{kind}_comment_detail", comments + "/{comment_id}", COMMENT,
        lambda ctx, target_id, comment_id: ctx.store.comment_view(ctx.store.comment(table, target_id, comment_id)))
    post(f"{kind}_comment_create", comments, "member", ("text",), COMMENT,
         lambda ctx, target_id: ctx.store.save_comment(table, target_id, ctx.data["text"], ctx.actor), status=201)
    post(f"{kind}_comment_update", comments + "/{comment_id}/update", "member", ("text",), COMMENT,
         lambda ctx, target_id, comment_id: ctx.store.save_comment(
             table, target_id, ctx.data["text"], ctx.actor, comment_id
         ), policies=("object_scope",))
    post(f"{kind}_comment_delete", comments + "/{comment_id}/delete", "member", (), ("status",),
         lambda ctx, target_id, comment_id: ctx.store.delete_comment(table, target_id, comment_id, ctx.actor),
         policies=("object_scope",))


def enrollment_routes(table, *, admin=False):
    kind = table.removesuffix("s")
    path = "/" + table
    record = path + "/{" + kind + "_id}"
    endpoint = kind
    access = "member"
    target = ENROLLMENTS[table]
    create_fields = (target,) if table == "bookings" else (target, "note")
    update_fields = (target,) if table == "bookings" else ("note",)
    view = ("id", target, "status", *(("note",) if table == "registrations" else ()))
    owner_tags = ("object_scope", "workflow_state")
    if admin:
        path = "/admin" + path
        record = "/admin" + record
        endpoint = "admin_" + kind
        access = "admin"
        create_fields += ("member_id",)
        view += ("member_id",)
        owner_tags = ("workflow_state",)

    def row(ctx, params):
        return ctx.store.get(table, params[kind + "_id"], owner=None if admin else ctx.actor)

    def list_records(ctx):
        return {table: ctx.store.list_enrollment(table, None if admin else ctx.actor)}

    def create(ctx):
        owner = ctx.data["member_id"] if admin else ctx.actor
        return ctx.store.enrollment_view(ctx.store.create_enrollment(table, ctx.data, ctx.actor, owner), admin)

    post(endpoint + "_list", path if admin else "/me" + path, access, (), (table,), list_records,
         policies=owner_tags)
    post(endpoint + "_detail", record, access, (), view,
         lambda ctx, **params: ctx.store.enrollment_view(row(ctx, params), admin), policies=owner_tags)
    post(endpoint + "_create", path + ("/create" if admin else ""), access, create_fields, view, create,
         status=201, policies=owner_tags)
    post(endpoint + "_update", record + "/update", access, update_fields, view,
         lambda ctx, **params: ctx.store.enrollment_view(
             ctx.store.update_enrollment(table, row(ctx, params), ctx.data, ctx.actor), admin
         ), policies=owner_tags)
    post(endpoint + ("_delete" if admin else "_cancel"), record + ("/delete" if admin else "/cancel"),
         access, (), view, lambda ctx, **params: ctx.store.enrollment_view(
             ctx.store.cancel_enrollment(table, row(ctx, params), ctx.actor), admin
         ), policies=owner_tags)


def my_account(ctx):
    return ctx.store.get("users", ctx.actor)


get("health", "/health", ("status",), lambda ctx: {"status": "ok"})
account_routes("member", "")
account_routes("admin", "/admin")
post("signup", "/signup", "public", ("name", "email", "password"), PROFILE,
     lambda ctx: ctx.store.profile(ctx.store.create_user(ctx.data)), status=201)
post("profile_read", "/me/profile", "member", (), PROFILE, lambda ctx: ctx.store.profile(my_account(ctx)),
     policies=("object_scope",))
post("profile_update", "/me/profile/update", "member", ("name",), PROFILE,
     lambda ctx: ctx.store.update_user(my_account(ctx), ctx.data["name"], ctx.actor), policies=("object_scope",))
post("profile_delete", "/me/profile/delete", "member", (), PROFILE,
     lambda ctx: ctx.store.deactivate_user(my_account(ctx), ctx.actor), policies=("object_scope",))
post("password_update", "/me/password/update", "member", ("current_password", "new_password"), ("status",),
     lambda ctx: ctx.store.change_password(my_account(ctx), ctx.data))
post("member_activity", "/me/activity", "member", (), ACTIVITY,
     lambda ctx: {"activities": ctx.store.activities(ctx.actor)}, policies=("object_scope",))
post("admin_activity", "/admin/activity", "admin", (), ACTIVITY,
     lambda ctx: {"activities": ctx.store.activities()})
post("admin_user_list", "/admin/users", "admin", (), ("users",),
     lambda ctx: {"users": [ctx.store.profile(row) for row in ctx.store.table("users").values()
                            if row["role"] == "member"]})
post("admin_user_detail", "/admin/users/{user_id}", "admin", (), PROFILE,
     lambda ctx, user_id: ctx.store.profile(ctx.store.member(user_id)))
post("admin_user_create", "/admin/users/create", "admin", ("name", "email", "password"), PROFILE,
     lambda ctx: ctx.store.profile(ctx.store.create_user(ctx.data, ctx.actor)), status=201)
post("admin_user_update", "/admin/users/{user_id}/update", "admin", ("name",), PROFILE,
     lambda ctx, user_id: ctx.store.update_user(ctx.store.member(user_id), ctx.data["name"], ctx.actor))
post("admin_user_delete", "/admin/users/{user_id}/delete", "admin", (), PROFILE,
     lambda ctx, user_id: ctx.store.deactivate_user(ctx.store.member(user_id), ctx.actor))

for table, kind in CATALOG.items():
    catalog_routes(table, kind)

enrollment_routes("bookings")
enrollment_routes("registrations")
enrollment_routes("bookings", admin=True)
post("class_check_in", "/bookings/{booking_id}/check-in", "member", (), ("id", "class_id", "status"),
     lambda ctx, booking_id: ctx.store.check_in(
         ctx.store.get("bookings", booking_id, owner=ctx.actor), ctx.actor
     ), policies=("object_scope", "workflow_state"))

# Specific paths such as /admin/classes/create take precedence over /admin/classes/{target_id}.
ROUTES.sort(key=lambda item: len(item.params))
