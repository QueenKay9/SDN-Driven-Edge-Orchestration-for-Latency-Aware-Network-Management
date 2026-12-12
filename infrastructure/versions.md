# Supported toolchain

## Initial development image

The initial Docker image uses Ubuntu 22.04 and installs Mininet, Open vSwitch,
Python 3, and iperf3 from the Ubuntu package repositories. Package versions
have not yet been pinned, so this image is a development convenience and is
not a reproducible evaluation environment.

Before collecting release measurements, record and pin the exact versions of
Ubuntu, Mininet, OVS, the chosen controller, and traffic tools here and in the
container build. Include the output of the relevant version commands with each
benchmark run.
