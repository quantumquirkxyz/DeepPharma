# Domain Contract Tokens

Some domain words remain in the documentation because they identify a
technical contract or a safety boundary. They are not claims of external
authority.

## Retained tokens

- `SALMI` is the identifier for an external inventory source. It is a contract
  token behind `ExternalInventorySource`; the project must not connect to it
  without an authorized technical contract and replaceable adapter.
- `Health center` identifies the inventory scope used by the current domain
  model. It is provisional product vocabulary, not an official classification.
- `Institutional data` identifies organization-provided data subject to
  authorization, retention, and privacy controls. Only synthetic, public, or
  explicitly authorized data may be used.
- `academic` in the documentation validator and migration inventory identifies
  a legacy path or source class that must not re-enter the active documentation
  tree. It is a scope-control token, not an authority claim.

When a contract token appears in a requirement, schema, fixture, or validator,
preserve its spelling and explain its boundary rather than replacing it with a
near-synonym.
