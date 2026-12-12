# ADR-0001: Three-site topology

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

The project requires at least three edge sites and two paths between every
pair. The topology must be reproducible in Mininet and small enough to debug.

## Decision

Start with three hosts, each attached to its own OVS switch. Connect the three
switches as a triangle. Assign site hosts addresses from `10.0.1.0/24`,
`10.0.2.0/24`, and `10.0.3.0/24`.

## Alternatives considered

- A linear topology is simpler but has no redundant path.
- A larger mesh adds complexity before the controller is working.

## Consequences

Each site pair has a direct route and an alternate route through the third
switch. Mininet link delay and bandwidth are emulation parameters and do not
reproduce physical propagation or switch hardware. Revisit this decision if
the evaluation requires a larger topology.
