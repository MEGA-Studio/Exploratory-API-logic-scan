# Application test tools

[REST client](rest_client.py) is the shared HTTP helper for application-owned tests. It makes one request to a loopback sandbox and returns the status, headers, and response body to the test. It supports standard methods, JSON bodies, and a bearer token held by the caller.

The [gym booking example](../examples/simple-booking-system/) uses this helper for its HTTP integration tests. The [offline evaluator](review.py) validates the inventory and manifest, then compares sanitized observations with expected facts. It makes no HTTP requests.
