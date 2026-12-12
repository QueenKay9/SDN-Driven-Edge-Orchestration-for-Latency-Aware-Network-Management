# Link-failure test

**Status:** end-to-end test procedure to implement.

1. Run continuous traffic between two sites over a known path.
2. Record the failure-injection time, packet loss, and service-restoration time.
3. Disable one link and confirm traffic uses the alternate path.
4. Repeat at least three times and preserve the raw data under `results/`.
