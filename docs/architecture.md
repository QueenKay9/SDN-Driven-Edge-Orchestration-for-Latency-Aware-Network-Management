# Architecture

## Current scaffold

The topology package defines three host-and-switch sites connected by a
triangular switch fabric. The intended runtime components are:

1. **Data plane:** Mininet's Open vSwitch instances forward traffic.
2. **Control plane:** the controller in `src/controller/` installs and updates
   OpenFlow rules.
3. **Policy/orchestration:** `src/orchestrator/` consumes telemetry and asks
   the controller to act.
4. **Evaluation:** scenarios generate traffic and failures; scripts collect
   measurements under `results/`.

The controller framework, telemetry metric, and control-loop policy remain
open decisions. See the ADRs in `docs/adr/` before treating this as a complete
implementation.
