# Optional quirk Skill packs

Packs are distribution metadata, not duplicate skill sources. Canonical skill
content remains under `.agents/skills/`; pack manifests reference those
canonical IDs and are consumed by installation profiles.

The default `core-delivery` profile does not install these domain packs.
Use `--profile=quant-finance` or `--profile=research-science` when adopting
one of the optional packs.
