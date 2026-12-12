# ADR-0002: Feedback-loop policy

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

The controller must observe a metric, act on sustained conditions, and avoid
flapping. The project requires both link-failure rerouting and load-aware path
selection.

## Decision

Not yet decided. Select the metric, thresholds, dwell times, actions, and
recovery hysteresis after measuring the topology. Document the selected values
and their rationale here before claiming the feedback loop is implemented.

## Alternatives considered

- Link utilization from OVS port counters.
- Measured latency from periodic probes.
- Both utilization and latency.

## Consequences

No automatic rerouting or load-balancing behavior is implemented by this
scaffold.
