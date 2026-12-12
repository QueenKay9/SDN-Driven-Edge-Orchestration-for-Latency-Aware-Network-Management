# Contributing

## Development workflow

1. Create a branch using `<type>/sdn/<slug>` (for example,
   `feat/sdn/latency-routing`).
2. Keep changes focused and update the relevant documentation and tests.
3. Run the checks in `.github/workflows/` before opening a pull request.
4. Open a pull request using the repository template and request a peer review.

Do not commit benchmark results unless they include the configuration and raw
data needed to reproduce them. See the root README for the project objectives
and release criteria.

## Local checks

The initial checks require Python 3 and Bash. Mininet and Open vSwitch are
needed to run the emulated topology and its scenarios.

```sh
python3 -m compileall -q topology src
find scripts scenarios infrastructure -type f -name '*.sh' -exec bash -n {} +
```

The controller, orchestration logic, and end-to-end scenarios are starter
scaffolds; their tests must be added as those components are implemented.
