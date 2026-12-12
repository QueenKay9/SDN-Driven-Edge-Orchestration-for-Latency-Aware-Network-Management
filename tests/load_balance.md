# Load-balancing test

**Status:** end-to-end test procedure to implement.

1. Generate repeatable traffic between sites and record per-path utilization.
2. Apply a documented load spike to a selected link.
3. Confirm that the controller distributes traffic over an available path.
4. Repeat at least three times and preserve the raw data under `results/`.
