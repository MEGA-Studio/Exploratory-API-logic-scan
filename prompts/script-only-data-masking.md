# Generate a script-only data masking pipeline

Using only the approved database schema, a field-level masking policy, and synthetic examples, write a Python pipeline for the specified SQL or NoSQL database. Use a read-only account, explicit table or collection and field allowlists, bounded queries, and parameter binding or structured filter values. Prefer a read-only replica or approved export.

Transform approved fields in memory before writing an output file. Replace identifiers with consistent keyed tokens where joins must survive, keep the key in the approved secret store, and drop free text and unnecessary sensitive fields. Check field allowlists, referential integrity, and output row limits in code. Validate the pipeline with synthetic fixtures.

Have the data owner run the pipeline and any data checks outside the agent session. Keep credentials, source rows, masked rows, previews, and query results outside the LLM context. Return only aggregate counts and sanitized status codes to Codex or Claude Code.
