# Servers, queues and pools

Last updated: YYYY-MM-DD

Hub for infrastructure names. Prefer generated lists (from an inventory or configuration export, by a script) over hand-written ones; link them here.

## Host groups
| Group | Hosts (pattern) | Applications | Environment | Source | Last verified | Review after |
| --- | --- | --- | --- | --- | --- | --- |

## Queues and topics
| Queue / topic | Broker | Producer | Consumer | Source | Last verified | Review after |
| --- | --- | --- | --- | --- | --- | --- |

## Load balancer pools
| Pool / virtual server | Members | Active side (blue/green) | Source | Last verified | Review after |
| --- | --- | --- | --- | --- | --- |

## Scheduled jobs and single-host services
Jobs and services that must run on **one** host only (a scheduler, a singleton consumer). They break silently when they run on two hosts or on none, typically after a deployment, restart or failover.

| Job / service | Runs on (host) | Schedule (time zone) | Must run on one host only? | How to check after a deploy or restart | Source | Last verified | Review after |
| --- | --- | --- | --- | --- | --- | --- | --- |
| <job-x> | <host-1> | <daily 02:00 UTC> | yes | <check the service on all hosts; only one running> | | Unknown | Unknown |

## Certificates
Expiring certificates are a classic silent cause. Prefer a generated list from the certificate inventory; link it here. Set `Review after` to 30 days before `Expires` (never earlier than `Last verified`; inside the last 30 days use `Expires` itself), so `kit.py check` reminds you before the certificate expires. Move the dates on after the renewal is verified.

| Certificate (subject / purpose) | Used by | Expires | Renewal owner | Source | Last verified | Review after |
| --- | --- | --- | --- | --- | --- | --- |
