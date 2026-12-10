> [!NOTE]
> Experimental & Authorized Sandbox Only

# Exploratory AI API Assessment

An evidence-based API security assessment, sandbox generation, strategy-planning, and honeypot simulation workflow for Codex and Claude Code[cite: 1, 2]. It supports four distinct operational modes while enforcing explicit scope confirmation, isolated non-production sandboxes, synthetic/masked fixtures, and auditable run records[cite: 1, 2].

## 5-Minute Quickstart

Open this repository in **Codex** or **Claude Code** and paste one of the prompts below to test the workflow in under two minutes without touching external or production systems.

### Option A: Run with an Existing API Manifest (Strategy-Only)
Use this prompt to run **Mode 3 (Manifest-to-Sandbox + Strategy-Only Planner)** against the included booking system example and generate attack strategies without executing live probes:

```text
Follow AGENTS.md (and CLAUDE.md if in Claude Code). Run Mode 3 (Manifest-to-Sandbox + Strategy-Only Planner) using the booking system example in examples/ as the input manifest. Build the isolated reference model and generate assessment-plan.md, strategies.json, and actions.json inside a new scan_history/ run directory. Stop before executing any attack scripts or live probes.
```

It will create a timestamped folder under `scan_history/` so you can inspect the generated contracts, mock fixtures, decoy logs, and calling sequences immediately.

### Option B: Start with a Mock Sandbox Environment
Use this prompt to run **Mode 2 (Business-Requirement Sandbox Builder)** and generate a standalone local backend API with synthetic fixtures from scratch:

```text
Follow AGENTS.md (and CLAUDE.md if in Claude Code). Run Mode 2 (Business-Requirement Sandbox Builder) to create an isolated local sports booking API sandbox with user and admin roles, ownership rules, synthetic mock datasets, and baseline health checks inside a new scan_history/ run directory. Keep everything strictly local and do not touch external systems.
```

If the AI is lazy and it builds less than 10 APIs and 20 data records, you can further instruct it to expand the scope. For example, "user comments to products and admin CRUD", "user booking, cancallation and admin CRUD".

### Option C: Deploy a Decoy Honeypot Environment
Use this prompt to run **Mode 4 (Manifest-Driven Honeypot Environment)** and build an isolated decoy API seeded with synthetic records to trap and log AI-assisted scraping or BOLA probing:

```text
Follow AGENTS.md (and CLAUDE.md if in Claude Code). Run Mode 4 (Manifest-Driven Honeypot Environment) using the booking system example in examples/ as the base contract. Build an isolated local decoy backend seeded with realistic synthetic/fictional records, interaction logging, and defender triage notes inside a new scan_history/ run directory. Ensure zero access to real or production data.
```




## Start in Codex

Open this repository as the local workspace in Codex. Ask Codex to use the prompt or mode for the workflow you want and follow [AGENTS.md](AGENTS.md)[cite: 1, 2]. To continue an existing run, include its `scan_history/…` path in the chat[cite: 2].

## Start in Claude Code

Open this repository as the local project in Claude Code Desktop, or run `claude` from the repository root if the CLI is installed[cite: 2]. Ask Claude Code to follow [CLAUDE.md](CLAUDE.md), which imports [AGENTS.md](AGENTS.md)[cite: 2]. Give it the requested mode/stage and the run path if one already exists[cite: 2]. Use a local project for checks that reach a local or isolated sandbox on loopback[cite: 2].

## Supported Repository Modes

| Mode | Input / Trigger | What the Repository Builds or Runs | Execution & Safety Behavior |
| --- | --- | --- | --- |
| **1. BOLA / IDOR Attack Simulation Scan** | User-provided API manifest (OpenAPI/Swagger, endpoint definitions, or approved sandbox contract) + confirmed sandbox/loopback target | Parses endpoint purposes, object IDs, and ownership/tenant rules; designs multi-step cross-principal API calling sequences; runs controlled tests and collects evidence | Requires explicit confirmation for exact origin, allowed API families/actions, and synthetic/masked data; runs only against approved localhost/sandbox targets (never production)[cite: 1] |
| **2. Business-Requirement Sandbox Builder** | Business requirements (e.g., sports booking system, online store, roles, workflows, and domain rules) | Codes backend APIs, routes, state/ownership rules, and realistic mock/synthetic datasets matching the business requirements, plus baseline checks | Builds isolated local/sandbox backend services and fixtures with synthetic data; does not touch external or production systems[cite: 1, 2] |
| **3. Manifest-to-Sandbox + Strategy-Only Planner** | User-provided API manifest when the user does not have runnable scripts ready and only wants attack strategies without executing them | Codes backend APIs and mock data from the manifest as a sandboxed reference/model and produces BOLA/IDOR & logic attack strategies and API calling sequences | Stops at sandbox creation and strategy/plan generation (`assessment-plan.md`, `strategies.json`, `actions.json`); **does not execute attack scripts or live probes** against external/target services[cite: 1, 2] |
| **4. Manifest-Driven Honeypot Environment** | User-provided API manifest + honeypot/decoy requirements | Creates an isolated environment with modified backend APIs and seeded mock/decoy data designed so AI-assisted attackers or automated probes interact with and extract/steal the synthetic mock data while containing them inside the decoy boundary | Must run strictly in an isolated sandbox/honeypot environment using synthetic/decoy data—never real customer/production data or live production infrastructure; logs decoy interactions safely[cite: 1, 2] |

## Choose a Workflow Stage or Entry Point

| Prompt / Entry Point | Use It For |
| --- | --- |
| [Create or clone an API sandbox](prompts/create-sandbox.md) | Code backend APIs and mock data from business requirements (e.g., sports booking system, online store) or a supplied API manifest, seed synthetic fixtures, normalize contracts, and establish baseline behavior[cite: 1, 2]. |
| [Plan and review an API assessment](prompts/plan-api-assessment.md) | Analyze endpoint purposes, design BOLA/IDOR attack calling sequences, produce strategy-only plans without execution, or run confirmed sandbox assessments and report expected vs. actual results[cite: 1, 2, 3]. |
| [API honeypot design](prompts/api-honeypot-design.md) | Build a modified-backend honeypot from a user-provided API manifest with realistic mock/decoy data to absorb and contain AI-assisted data-extraction attempts, plus alert/triage notes[cite: 2]. |
| [Script-only data masking](prompts/script-only-data-masking.md) | Generate a script-only data masking pipeline from schema metadata for the data owner to run in their own environment before any fixture or test use[cite: 1, 2]. |
| [Mock API and assessment planning](prompts/mock-api-test-planning.md) | Legacy entry point routing into sandbox creation and assessment planning workflows[cite: 2]. |

For a full **BOLA/IDOR scan**, follow sandbox/baseline setup (or connect to an existing sandbox) and then run the assessment prompt in the same run directory[cite: 1, 2]. For a **strategy-only request from an API manifest without scripts**, generate the sandboxed API/mock representation and the attack strategy artifacts, then stop before running any attack execution[cite: 1, 2]. For a **honeypot build from an API manifest**, construct the modified backend endpoints and mock data in an isolated decoy environment without exposing real production data[cite: 1, 2].

See [workflow formats](WORKFLOW_FORMATS.md) for required filenames, Markdown tables, JSON shapes, and evidence rules[cite: 2]. All run files are grouped by UTC timestamp and platform under ignored `scan_history/`[cite: 2]. The local strategy index links earlier results and versioned invariants[cite: 2]. The [starter catalog](strategies/catalog.json) holds platform-neutral patterns and stable revisions, drawing on the [OWASP API Security Top 10](https://devguide.owasp.org/en/07-training-education/07-api-top-ten/) and [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final)[cite: 2].

## Examples, Strategies, and Tools

| Folder | Contents |
| --- | --- |
| [Examples](examples/) | The [simple booking system](examples/simple-booking-system/) and [Frozen Cuts commerce](examples/frozen-cuts-commerce/) package runnable sandboxes and completed assessments[cite: 2]. |
| [Strategies](strategies/) | The starter catalog and separate, reviewed supplements[cite: 2]. The [maintenance guide](strategies/README.md) defines weekly and event-driven review[cite: 2]. |
| [Tools](tools/) | The loopback REST client and the offline inventory, manifest, and evidence evaluator[cite: 2]. |

## What Each Run Delivers

- **Business-Requirement or Manifest Sandbox:** Coded backend APIs, mock/synthetic data fixtures, normalized API contract, and baseline checks (for sports booking systems, online stores, manifest-based models, or honeypot decoys)[cite: 1, 2].
- **Attack Strategy & Calling Sequence Plan:** Endpoint purpose analysis, BOLA/IDOR and logic attack strategies, ordered multi-step API calling sequences, expected outcomes, and coverage boundaries (usable standalone when the user only wants strategies without executing scripts)[cite: 1, 2, 3].
- **Assessment Report & Evidence (When Executed):** Expected vs. actual results for every check, ordered sanitized API call sequences, state-change verification, mismatches, evidence gaps, and blocked checks evaluated via the offline evaluator[cite: 2, 3].
- **Honeypot / Decoy Artifacts (When in Honeypot Mode):** Modified backend endpoints, synthetic/decoy mock datasets designed to attract and contain AI-assisted scraping/exfiltration attempts, and interaction logs/triage notes[cite: 1, 2].

## Contact Us for Cybersecurity Services

Reach out to us directly at <info@megastud.io>.
