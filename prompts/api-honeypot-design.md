# Design a synthetic API honeypot and alert

Given the endpoint manifest, draft a standalone decoy API that serves canned synthetic responses from JSON fixtures. Design it for an isolated environment and use clearly identifiable synthetic records. Keep production services, credentials, and data outside the decoy.

Define alerts for interactions with designated decoy routes or records. Use a fixed test event to demonstrate the alert locally. Include the timestamp, decoy route ID, event ID, related production control, and owning team. Keep credentials and request bodies out of alert payloads.

Deliver the decoy source, a sample alert, and a short security-team runbook for review. Route a decoy hit to the responsible team for prompt triage. Have the application owner verify the corresponding production policy through source review or application-owned regression tests before opening a remediation ticket for a confirmed flaw.
