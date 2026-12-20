# Apple-Tart

Apple-Tart is a macOS VM orchestrator for running Ephemeral GitHub Actions Runners on self-hosted MacOS runners.

## Problem and goals

- apple-tart runs each GitHub Actions macOS job on a fresh, single-use Tart VM on @rbarker-dev's own Apple Silicon Macs, never exceeding Apple’s limit of two macOS VMs per host

- GitHub is the only source of demand; nobody else requests VMs.

| Actor           | Role                                                                       | Interface                                                  |
| --------------- | -------------------------------------------------------------------------- | ---------------------------------------------------------- |
| GitHub Actions  | Sends workflow_job webhooks; issues JIT runner configs                     | Webhook into apple-tart; GitHub REST API out of apple-tart |
| Workflow author | Writes runs-on: [self-hosted, macOS, apple-tart, …]                        | Workflow YAML                                              |
| Operator        | Declares hosts, drains and undrains them, inspects state                   | Config file + atctl CLI                                    |
| Host agent      | Runs on each Mac; creates, lists and deletes VMs with Tart; reports health | Controller-to-agent REST API                               |

## Scope by Phases

Initially the work is practice drills plus the agent API against the fake backend; real Macs come later

### Phase 1 - Set up project and Initial Drills

- Project scaffold: uv, Python 3.15, ruff, mypy, pytest, import-linter, CI
- M1 lease manager as a 45-minute drill
- M2 scheduler as a 60-minute drill, with property tests
- Agent API: hand-written OpenAPI 3.1 first, then a FastAPI agent over the fake backend, then a diff of the two specs

### Phase 2 - Mocked back-end

- Webhook intake and runner provisioning against mocked GitHub
- Reconciler and host states with fault injection
- Config file and atctl; audit log

### Phase 3 - Real back-end

- Real Tart agent on the MacBook Pro; first real ephemeral runner
- Second host (MacBook Air): mixed OS versions, drain, cache affinity on real hardware
- Metrics and dashboard; docs/scale.md

### Later or out of scope

- Multiple tenants, quotas, fairness and priority tiers (single tenant for now)
- A public lease API or read-only status API; Orchard backend
- Image building, controller high availability, a web UI

## Assumptions, constraints and open questions

### Constraints

- At most 2 macOS VMs per host, enforced by Apple’s Virtualization framework
- A guest can’t run a newer macOS than its host
- Apple Silicon hosts only, running Tart
- Python 3.15

### Assumptions

- Cirrus Labs base images with the Actions runner preinstalled but unregistered
- The controller runs on the MacBook Pro; both Macs are on the same home network
- Images are pulled ahead of time; a job never waits for a full image download

### Issues and Milestones

Detailed `apple-tart` [Issues](https://github.com/rbarker-dev/apple-tart/issues)
are assigned to [milestones](https://github.com/rbarker-dev/apple-tart/milestones)
according to their implementation timeline.

## Making Changes

Changes to apple-tart can be proposed via PRs in [**ATD** Apple-Tart Decision)](docs/decisions/atds).
