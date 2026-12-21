# Lessons learned (method level)

Generic do / do-not rules that held in real troubleshooting work, independent of any system. Project-specific lessons go to [../lessons-learned.md](../lessons-learned.md) in your copy.

## Investigation
| Do not | Do instead |
| --- | --- |
| Close a hypothesis because someone said so, or because the configuration "matches" | Keep it open until the compared data is seen; if the data is not logged, ask at once where it is |
| Record what a person or chat says as fact | Record "stated by `<role>`", `Unverified`; confirm with data or a document |
| Fill a gap with an assumption (where a host runs, what a group means) | Write `Unknown`; fill it in when a case shows it |
| Look only inside the slow service, or only at its averages | Split the time across hops (client view, each service, entry layer) and look at percentiles |
| Accept "it is just volume" | Compare with the same weekday and hours one week earlier, per segment; equal growth everywhere does not explain one slow segment |
| Explain the affected cases with a property almost everyone has | Look for what differs between affected and unaffected cases |
| Trust one hop | Prefer evidence from two hops (what went in vs what came out) |
| Date only the gap | Date the gap and the trigger separately; a latent fault can be harmless for weeks |
| Conclude from a load-balanced or blue/green pool without checking the live side | Check which side is serving first |
| Retry the same attempt after a failure | Change the hypothesis first; never repeat without new evidence |
| Reuse an old fix as is | Check its version, environment and scope first |

## Queries and results
| Do not | Do instead |
| --- | --- |
| Read a result without checking its time range | Compare the data span with the query header; a missing day is "no data", not zero |
| Mark a query verified because it looks right | Keep `untested` until a result has been seen |
| Use constructs that never ran here | Reuse constructs that already ran in this project; when trying a new one, read the error output |
| Assume a quoted path or message is a substring match | Use a shared token or wildcard; check that every expected variant appears |
| Read a value stuck at a type maximum (e.g. 32767) as real | Treat it as "at least", not "exactly" |
| Read a fixed, repeating gap between related log lines as slowness | Check the configured timeouts first; a constant gap usually is one |
| Base a data change on a dirty read | Re-check counts and IDs right before the change |
| Write queries only in chat | Write every query as a numbered file in the incident folder |

## Working with an agent
| Do not | Do instead |
| --- | --- |
| Let the agent follow links or crawl on its own | Give it the pages; let it list what is referenced and ask |
| Let a link that cannot be opened disappear silently | Say so at once; export it to the inbox or use a connector |
| Keep findings in chat | Record case findings in the incident README. Share only new, reusable knowledge in the wiki. |
| Let the agent send messages | The agent drafts into `outbox/`; a person sends |
| Put credential-shaped text in files, even as an example | Describe credentials by name only |
| Rely on the agent's memory between sessions | Rely on `handoff.md`, `pending-work.md` and the incident `README.md` |

## Related
- [Working method](working-method.md), [Error memory](error-memory.md)
