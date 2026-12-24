# FMW-EDND Validation Plan

**Status:** Test specification; results not yet recorded.

## Structural tests

1. A complete evidence record is accepted by the evidence schema.
2. Missing required fields, invalid statuses, invalid hash shapes, and unexpected properties are rejected.
3. A complete finding record is accepted by the finding schema.
4. Invalid confidence and reviewer states are rejected.
5. With a format-aware validator, malformed UTC date-time values are rejected.

## Semantic and integration tests

1. Every finding's supporting/conflicting evidence ID resolves to a retained evidence record.
2. Every artifact reference resolves and its SHA-256 matches the retained artifact.
3. The requirement reference identifies the relevant authoritative guidance and its review date.
4. A failed WSS test supports a narrowly scoped failure finding but not an unsupported firewall root-cause assertion.
5. A successful test is not interpreted as proof of licensing, authorization, or full application health.
6. Two observations derived from the same report are not treated as independent corroboration.
7. Review disposition and change authorization are recorded separately.

## Acceptance gate

Mark the pilot validated only when structural tests, semantic tests, and controlled scenario review are executed and results are retained. No test execution is claimed by this document.
