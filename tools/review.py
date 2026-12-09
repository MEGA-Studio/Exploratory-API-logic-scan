"""Evaluate API policy regression evidence from application-owned tests."""

import argparse
from collections import Counter
import ipaddress
import json
from pathlib import Path
import re
from string import Formatter
from urllib.parse import urlsplit


BINDING_FIELDS = ("actor", "fixture", "endpoint")
OUTCOMES = ("pass", "fail", "inconclusive", "blocked")
DEFAULT_CATALOG = Path(__file__).resolve().parents[1] / "strategies" / "catalog.json"
HTTP_METHODS = {"GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_document(path):
    document = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    require(isinstance(document, dict) and type(document.get("version")) is int
            and document["version"] == 1, "expected a version 1 JSON object")
    return document


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON object key")
        result[key] = value
    return result


def names(values, label):
    require(isinstance(values, list) and all(isinstance(value, str) and value for value in values),
            f"{label} must be a list of nonempty strings")
    require(len(values) == len(set(values)), f"{label} contains duplicates")
    return set(values)


def classify_root(root_url):
    """Return a naming hint without resolving or contacting the host."""
    require(isinstance(root_url, str) and not any(c.isspace() for c in root_url)
            and "\\" not in root_url, "invalid root URL")
    url = urlsplit(root_url)
    require(url.scheme in {"http", "https"} and url.hostname
            and url.username is None and url.password is None
            and "?" not in root_url and "#" not in root_url
            and url.path in {"", "/"} and not url.netloc.endswith(":"),
            "root URL must be an HTTP(S) origin without credentials, query, or fragment")
    try:
        port = url.port
    except ValueError:
        raise ValueError("invalid root URL port") from None
    require(port is None or port > 0, "invalid root URL port")
    host = url.hostname.rstrip(".")
    try:
        is_loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        is_loopback = host == "localhost"
    if is_loopback:
        return "loopback-looking"
    if host.split(".")[0] in {"sandbox", "staging", "dev", "test"}:
        return "non-production naming hint"
    return "unknown environment"


def validate_endpoint(endpoint):
    require(endpoint["method"] in HTTP_METHODS, "invalid endpoint method")
    route = endpoint["path"]
    require(isinstance(route, str) and route.startswith("/") and not route.startswith("//")
            and not any(character.isspace() or character in "?#\\" for character in route),
            "endpoint path must be an origin-relative route template")
    placeholders = set()
    for _, field, spec, conversion in Formatter().parse(route):
        if field is not None:
            require(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", field) and not spec and not conversion,
                    "invalid route placeholder")
            placeholders.add(field)
    require(names(endpoint["path_params"], "path parameters") == placeholders,
            "path parameters must match route placeholders")
    for key in ("query_params", "body_fields", "response_fields", "policies"):
        names(endpoint[key], key)


def load_inventory(path):
    inventory = read_document(path)
    require(isinstance(inventory["service"], str) and inventory["service"],
            "service must be a nonempty name")
    classify_root(inventory["root_url"])
    for key in ("actors", "fixtures"):
        names(inventory[key], key)
    endpoints = inventory["endpoints"]
    require(isinstance(endpoints, list) and endpoints, "inventory needs at least one endpoint")
    names([endpoint["id"] for endpoint in endpoints], "endpoint IDs")
    for endpoint in endpoints:
        validate_endpoint(endpoint)
    return inventory


def load_catalog(path):
    strategies = {}
    for strategy in read_document(path)["strategies"]:
        strategy_id, revision = strategy["id"], strategy["revision"]
        require(isinstance(strategy_id, str) and strategy_id and "@" not in strategy_id
                and type(revision) is int and revision > 0, "invalid strategy ID or revision")
        key = f"{strategy_id}@{revision}"
        require(key not in strategies, "duplicate strategy revision")
        require(names(strategy["policies"], "strategy policies"), "strategy needs policy tags")
        strategies[key] = strategy
    return strategies


def validate_plan(inventory, plan, catalog):
    require(plan["service"] == inventory["service"], "action manifest names a different service")
    endpoints = {endpoint["id"]: endpoint for endpoint in inventory["endpoints"]}
    actors, fixtures = set(inventory["actors"]), set(inventory["fixtures"])
    checks = plan["checks"]
    require(isinstance(checks, list) and checks, "action manifest needs at least one check")
    names([check["id"] for check in checks], "check IDs")
    seen = set()
    observation_bindings = {}
    for check in checks:
        selected = names(check["endpoints"], "check endpoints")
        require(selected and selected <= endpoints.keys(), "unknown or missing check endpoints")
        dependencies = names(check["depends_on"], "check dependencies")
        require(dependencies <= seen, "dependencies must refer to earlier checks")
        strategy = catalog.get(check["strategy"])
        require(strategy is not None, "unknown strategy revision")
        tags = {tag for endpoint_id in selected for tag in endpoints[endpoint_id]["policies"]}
        require(set(strategy["policies"]) <= tags, "strategy does not match endpoint policy tags")
        assertions = check["assertions"]
        require(isinstance(assertions, list) and assertions, "check needs at least one assertion")
        evaluated_endpoints = set()
        for assertion in assertions:
            actor, fixture, endpoint = (assertion[key] for key in BINDING_FIELDS)
            require(actor in actors and fixture in fixtures and endpoint in selected,
                    "assertion references unknown actor, fixture, or endpoint")
            evaluated_endpoints.add(endpoint)
            for key in ("observation", "field"):
                require(isinstance(assertion[key], str) and assertion[key],
                        f"{key} must be a nonempty string")
            binding = (actor, fixture, endpoint)
            prior = observation_bindings.setdefault(assertion["observation"], binding)
            require(prior == binding, "observation is assigned conflicting bindings")
            validate_assertion(assertion, endpoints[endpoint])
        require(evaluated_endpoints == selected, "every check endpoint needs an assertion")
        seen.add(check["id"])
    return checks


def validate_assertion(assertion, endpoint):
    field, operation, expected = (assertion[key] for key in ("field", "op", "expected"))
    if field == "returned_fields":
        require(operation == "subset" and set(endpoint["response_fields"]) ==
                names(expected, "expected public fields"), "projection must use the endpoint allowlist")
    elif field == "decision":
        require(operation == "eq" and expected in ("allow", "deny"), "invalid decision expectation")
    else:
        require(operation == "eq" and type(expected) in (str, int, bool),
                "expected state facts must be strings, integers, or booleans")


def evaluate_assertion(assertion, observations):
    observation = observations.get(assertion["observation"])
    if not isinstance(observation, dict):
        return "inconclusive", "missing or invalid observation"
    if any(observation.get(key) != assertion[key] for key in BINDING_FIELDS):
        return "inconclusive", "evidence binding mismatch"
    facts, field = observation.get("facts"), assertion["field"]
    if not isinstance(facts, dict) or field not in facts:
        return "inconclusive", "missing fact"
    actual, expected = facts[field], assertion["expected"]
    if assertion["op"] == "subset":
        try:
            actual_fields = names(actual, "observed fields")
        except ValueError:
            return "inconclusive", "invalid field projection"
        matches = actual_fields <= set(expected)
    else:
        if type(actual) is not type(expected) or (field == "decision" and actual not in ("allow", "deny")):
            return "inconclusive", "invalid fact value"
        matches = actual == expected
    return ("pass", "matched policy") if matches else ("fail", "policy mismatch")


def evaluate(checks, evidence):
    observations = evidence["observations"]
    require(isinstance(observations, dict), "observations must be an object")
    results = {}
    for check in checks:
        check_id = check["id"]
        unmet = [dependency for dependency in check["depends_on"]
                 if results[dependency]["status"] != "pass"]
        result = {"id": check_id, "strategy": check["strategy"], "endpoints": check["endpoints"]}
        if unmet:
            result.update(status="blocked", unmet_dependencies=unmet)
        else:
            findings = []
            for assertion in check["assertions"]:
                status, reason = evaluate_assertion(assertion, observations)
                findings.append({
                    "observation": assertion["observation"], "field": assertion["field"],
                    "status": status, "reason": reason,
                })
            statuses = {finding["status"] for finding in findings}
            result.update(
                status=next(status for status in ("fail", "inconclusive", "pass") if status in statuses),
                assertions=findings,
            )
        results[check_id] = result
    counts = Counter(result["status"] for result in results.values())
    return {"summary": {status: counts[status] for status in OUTCOMES}, "checks": list(results.values())}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    for command in ("preflight", "validate", "evaluate"):
        subcommand = subcommands.add_parser(command)
        subcommand.add_argument("endpoints", type=Path)
        if command != "preflight":
            subcommand.add_argument("actions", type=Path)
            subcommand.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
        if command == "evaluate":
            subcommand.add_argument("evidence", type=Path)
    args = parser.parse_args(argv)
    try:
        inventory = load_inventory(args.endpoints)
        if args.command == "preflight":
            report = {
                "service": inventory["service"], "root_url": inventory["root_url"],
                "environment_hint": classify_root(inventory["root_url"]),
                "endpoint_count": len(inventory["endpoints"]),
                "actor_count": len(inventory["actors"]), "fixture_count": len(inventory["fixtures"]),
            }
            code = 0
        else:
            plan = read_document(args.actions)
            checks = validate_plan(inventory, plan, load_catalog(args.catalog))
            if args.command == "validate":
                report, code = {"validated_checks": len(checks)}, 0
            else:
                evidence = read_document(args.evidence)
                require(evidence["service"] == inventory["service"], "evidence names a different service")
                report = evaluate(checks, evidence)
                code = 1 if report["summary"]["fail"] else 3 if any(
                    report["summary"][status] for status in ("inconclusive", "blocked")
                ) else 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(2, f"Invalid input ({type(error).__name__}). "
                    f"{error if type(error) is ValueError else 'Check the input files and manifest format.'}\n")
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
