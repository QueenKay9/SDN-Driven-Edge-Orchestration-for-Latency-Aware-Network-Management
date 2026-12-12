# ADR-0004: Failover policy

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

Rerouting can affect flows already in progress differently from new flows.
The evaluation must measure the resulting convergence and packet loss.

## Decision

Not yet decided. Select a policy after the controller and flow model are
implemented. Document its effects on existing and new flows.

## Alternatives considered

- Drop and remap existing flows.
- Wait for existing flows to time out while directing new flows elsewhere.
- Explicitly remap existing flows.

## Consequences

The scaffold does not install failover rules. The policy must be selected and
tested before reporting failover results.
