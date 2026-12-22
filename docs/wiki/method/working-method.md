# Working method: from symptom to solution

How a new problem is worked, by a person and an agent together. The rule behind it: **use what the project already knows before asking anyone for anything**, then ask for few, targeted queries.

## Impact first
When users are affected **now** (an outage, a hard degradation, data piling up), restoring service comes before understanding it. Do these steps first, then continue with [the four steps](#the-four-steps):
1. **Check the severity** with the table in the [troubleshooting playbook](../troubleshooting-playbook.md) and escalate as it says.
2. **Look for a known mitigation** in `known-issues.md`, `errors.md` and the playbook: rollback of the last change, failover, restart, switching the load balancer to the other side, disabling a feature, scaling out.
3. **Propose it with its risk**, and let a person decide and carry it out. Record it in the incident timeline at once (UTC time, change, who, approved by whom, result).
4. **Keep the evidence** before it is lost: note the time window, save or export logs, take the query results that show the state before the change. A restart that destroys the only evidence makes the root cause unknowable.
5. **Set the status to `mitigated`** once the impact has stopped, then use the four steps to find and fix the cause.

If nothing is burning, skip this section.

## The four steps
1. **Project first.** [Search before reading](retrieval.md). Look up the symptom, component and error text in `known-issues.md`, `docs/errors.md`, earlier incidents (`incidents/*/*/README.md`, `Solution.md`), `docs/reference/`, the topic pages, and the query library in `queries/monitoring/` and `queries/sql/`. Read matching sections and record relevant evidence, including environment, instance and location. Mark gaps Unknown.
2. **Understand from knowledge.** Within [source permissions](../sources.md), search the team's documentation sources (wiki, knowledge base) for the component and the error text. Do not ask people to rebuild connections the project already documents (hosts, flows, tables, log sources, owners). Ask only for what is really missing: one short question or one specific piece of data.
3. **Targeted queries.** Ask for queries that answer what knowledge cannot: when it started, how large it is, what changed, why it happens. One query per open question. Fill the templates in yourself; hand them over as files in the incident folder.
4. **Solution.** Combine project knowledge, documentation and query results. Give options with a recommendation; ask before any change; record the outcome.

## First questions for any problem
| Question | Typical evidence |
| --- | --- |
| What exactly fails, and what does the user see? | Error text, screenshot, one affected case with a time |
| Where: which environment, instance, region, host group? | Reference pages; host names in logs |
| Since when? | Error count per hour or day over a long window |
| How big? Who is affected, who is not? | Counts split by the dimension that differs (country, client, endpoint, host) |
| What changed around the start? | Deployments, configuration changes, certificate expiry, data volume, a dependency ([where changes come from](../architecture.md#where-changes-come-from)) |
| Is it known? | Pattern key in `known-issues.md` and `docs/errors.md` |

## Hypotheses
Add the following table under `## Hypotheses and checks` in the case README for Major cases or when a comparison needs tracking. Otherwise a short finding is sufficient.

| # | Hypothesis | Check (query NN) | Result | Status |
| --- | --- | --- | --- | --- |
| H1 | `<statement>` | `03_...` | `<what the data shows>` | open / supported / rejected |

Rules:
- A hypothesis is closed only by compared data, never by a statement or by a configuration that "looks right". If the data is not logged, ask at once where it is.
- After a rejected hypothesis, write the next one before running anything else; never repeat an attempt without new evidence.
- Look for what **differs** between affected and unaffected cases; a property shared by almost everyone explains nothing.

## Triage patterns that often work
- **Split the time across hops.** Duration seen by the client vs time inside each service vs time at the entry layer. The hop where the time grows is the one to look at.
- **Compare with a baseline.** The same hours of the same weekday one week earlier; growth that is equal everywhere does not explain one slow segment.
- **Follow one case end to end.** Pick one affected request and trace its ID through every component; then do the same for a working case and compare.
- **Date the gap and the trigger separately.** A missing field or a bad setting can be harmless for weeks until another change makes it matter.
- **Check which side is live** before concluding from a load-balanced or blue/green pool.

## Related
- [Incidents](incidents.md), [Error memory](error-memory.md), [Source reliability](source-reliability.md), [Lessons learned (method)](lessons-learned.md), [Prompts](../../../PROMPTS.md)
