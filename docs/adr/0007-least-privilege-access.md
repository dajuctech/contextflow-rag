# 0007 — Per-knowledge-base permissions and a restricted agent identity

## Status
Accepted.

## Context
Documents belong to knowledge bases with different audiences. A customer must not
read internal material, and an automated agent integration must not be able to
widen its own reach.

## Decision
Read and write are granted per knowledge base and role in
`document_permissions`, enforced in SQL on every retrieval and management call.
The `agent_service` identity may search only `techmart-public`; any other
knowledge base is forced back to `techmart-public` or refused, and it cannot
manage documents or change permissions. Both boundaries are covered by tests.

## Consequences
- A customer calling the API directly still cannot manage a document;
  authorisation is server-side, not UI-side.
- The agent integration is safe to expose because its scope is fixed in code, not
  configured per caller.
- Internal content is excluded from every search path, not filtered out only at
  display time.
