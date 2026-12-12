# Topology

`three_site.py` defines three site hosts (`h1`–`h3`), each attached to an OVS
switch (`s1`–`s3`). The switches form a triangle, so every pair of sites has a
direct path and an alternate path through the third switch.

| Site | Host | Address |
| --- | --- | --- |
| 1 | `h1` | `10.0.1.10/24` |
| 2 | `h2` | `10.0.2.10/24` |
| 3 | `h3` | `10.0.3.10/24` |

The inter-switch links are configured with a nominal 100 Mbit/s bandwidth and
2 ms delay in Mininet. These settings are emulator parameters, not claims about
physical link performance. The controller must install forwarding rules before
hosts on different subnets can communicate.

Run the topology from the repository root with:

```sh
sudo mn --custom topology/three_site.py --topo three_site
```
