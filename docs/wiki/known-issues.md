# Known issues and failure patterns

Last updated: YYYY-MM-DD

Documented failure modes, each with a stable pattern key `<component>/<failure>`. Status says where the entry comes from: `documented` (a document describes it), `seen in incident` (we hit it; link the Errors entry), `Unverified` (stated only). Use the same keys in [Errors](../errors.md) when a real incident matches, so recurrences can be searched. Entries come from documentation or repeated experience; an incident actually worked goes to errors.md and links back here.

| Pattern key | Component | Symptom | Impact | First action | Status | Source | Last verified | Review after |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `<component>/<failure>` | <component> | <what is seen> | <who is affected> | <first check or fix> | <documented / seen in incident / Unverified> | <SRC-NNN, ERR-..., incident> | Unknown | Unknown |
