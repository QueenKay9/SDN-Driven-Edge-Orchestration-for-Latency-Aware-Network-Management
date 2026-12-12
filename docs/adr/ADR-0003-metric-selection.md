# ADR-0003: Telemetry metric

- **Status:** Proposed
- **Date:** 2026-12-12

## Context

The controller needs a measured metric for path selection and evaluation.

## Decision

Not yet decided. Choose link utilization, measured latency, or both after
checking collection overhead and measurement granularity in the emulated
environment.

## Alternatives considered

- OVS port counters provide utilization but require sampling and rate
  calculation.
- Active probes provide latency but add traffic and can be affected by
  scheduling noise.

## Consequences

The current scaffold exports no telemetry. Record the sampling interval,
limitations, and data format when implementing the collector.
