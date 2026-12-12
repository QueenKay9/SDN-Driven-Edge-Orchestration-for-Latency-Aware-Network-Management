# Orchestrator

The orchestration agent belongs in this directory. It will consume documented
telemetry, apply the policy and hysteresis recorded in an ADR, and request
controller actions. Keep policy decisions separate from metric collection and
OpenFlow implementation.
