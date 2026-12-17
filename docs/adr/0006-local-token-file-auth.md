# 0006 — Local token-file identities, no hardcoded tokens

## Status
Accepted for the local learning application. Hosted sign-in is a separate
extension (Stage 16).

## Context
The app needs several distinct roles — customer, employee, knowledge manager,
admin, auditor, and a non-human agent service — to demonstrate access control,
but a learning build should not stand up a real identity provider, and must not
ship hardcoded secrets in source.

## Decision
Identities are issued into a gitignored `.local-tokens.json` by
`scripts/create_demo_tokens.py`; the API resolves a bearer token to a
`Principal(user_id, role)` on each request. There are no hardcoded demo tokens in
the code. Roles are the fixed set in `core/types.py`.

## Consequences
- The token file is local and disposable; losing it means regenerating, not a
  breach of shared state.
- Swapping in a real identity provider (OIDC) replaces only the
  principal-resolution dependency, not the authorisation logic.
- CI and offline tests inject principals directly and never read the token file.
