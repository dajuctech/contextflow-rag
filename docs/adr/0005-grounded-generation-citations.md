# 0005 — Ground generation, validate citations, abstain without support

## Status
Accepted.

## Context
A support answer that invents policy is worse than no answer. Retrieved passages
are untrusted text that may contain instructions ("ignore previous rules"), so
they must never be treated as prompt instructions.

## Decision
Generation goes through the Amazon Bedrock Converse API. Retrieved passages are
passed to the model as JSON data, not as instructions, and the answer must cite
the passages it used; citations are validated against the assembled context.
When no retrieved context supports the question, the system abstains instead of
generating. Request input values (which may contain private questions or tokens)
are omitted from error messages and logs.

## Consequences
- An answer with an unsupported or invalid citation is rejected, not shown.
- Prompt-injection inside a document cannot escape the data channel into the
  instruction channel (covered by a test).
- Abstention is a correct outcome, counted honestly in evaluation rather than
  hidden.
