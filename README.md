# Capstone Track B — SDN-Driven Edge Orchestration for Latency-Aware Network Management

**Course:** Operating Systems Concepts and Networking Management
**Track:** B (SDN)
**Repository:** `sdn-capstone` (one repository per student; separate from Track A)
**Release target:** `v1.0.0` public GitHub repository by end of Week 16
**Format:** Individual work, with peer review via pull requests
**Prior knowledge assumed:** none. Every technical term used in this document is defined in Section 2, and every definition points to the session where the course teaches it properly.

---

## 1. Purpose of This Document

This document is the **contract** for Track B of the capstone. It states what you will build, why each component matters to the course, how it will be evaluated, and how to release it on GitHub. Read it in full before Week 1's first exercise, and re-read it at every milestone.

Track A (eBPF telemetry and fast-path load balancing) is a **separate document and a separate repository**. You choose **exactly one track in Week 1** and stay on it for the whole term. Do not fork both repositories.

---

## 2. What the Title Means — Vocabulary First

The title of this capstone is five technical terms stacked together: *SDN-driven*, *edge*, *orchestration*, *latency-aware*, and *network management*. Before reading anything else, you need to know what each one means. This section defines them in plain language, explains why each one matters to the project, and tells you which session will teach you to use it hands-on.

If you read only one section of this document in Week 1, read this one.

### 2.1 The project in one paragraph, without jargon

Imagine a small company with three offices in three cities. Each office has a router that decides where to send the traffic it receives. The routers only know what their manufacturer programmed into them — standard rules that were correct when the network was installed but may not reflect conditions today. If one link between offices goes down, the routers may take minutes to notice and re-route; meanwhile, users see slow or broken connections.

**Software-Defined Networking** changes this by taking the decision *out* of each router and putting it into a separate program — a **controller** — that can see the whole network at once. The controller programs the routers with rules that say "send traffic for this destination this way." When conditions change, the controller updates the rules, and the routers obey. Because the controller sees everything, it can make decisions the routers cannot make alone: route around a failing link, distribute load across paths, or choose a path based on measured **latency** (how long a packet takes to reach its destination).

This project asks you to build such a controller. You will create a small, emulated network of switches and hosts on a single machine, write a controller that observes the network and reacts to its changes, and then measure how quickly your controller reacts when a link fails, how much traffic it loses in the meantime, and how evenly it distributes load across the available paths. That is the entire project: **observe, decide, act, and measure**.

### 2.2 The five core terms

#### SDN — Software-Defined Networking

**What it is.** A way of building a network in which the **decision logic** (which path should this traffic take?) is separated from the **forwarding hardware** (the switches that actually send the packets). In a traditional network, each switch has both halves glued together: it runs a protocol like OSPF to decide paths, and it also forwards packets. In an SDN network, the switches are "dumb" (they just obey rules) and the decision logic lives in a **centralised controller** that programs those rules.

The controller communicates with the switches over a standard protocol — most commonly **OpenFlow** — and installs **flow rules** that tell each switch what to do with each kind of packet. Because the controller sees the entire network at once, it can make network-wide decisions that no individual switch could make alone.

**Why it matters.** SDN turns the network into a **programmable** resource. You can change the network's behaviour by changing the controller code, without touching the switches. This is the foundation of the entire project: everything else is built on top of this separation.

**Where it appears in this project.** The `src/controller/` directory holds your SDN controller application. `src/orchestrator/` holds a small program that watches metrics and asks the controller to change rules.

**Taught in.** Session 4 (SDN and OpenFlow).

#### Control plane and data plane

**What they are.** Every packet-switching system has two responsibilities:

- The **data plane** (also called the **forwarding plane**) is the part that handles each packet: it looks up the destination, decides which output port to send the packet on, and sends it. It is on the hot path and must be fast.
- The **control plane** is the part that decides what the data plane should do: which paths exist, which destinations are reachable, which traffic should be prioritised. It is not on the hot path and can afford to be slower and smarter.

In a traditional switch, both live inside the same box, tightly coupled. In SDN, the control plane is **lifted out** into a controller, and the data plane is left behind in the switch, reduced to a rule-execution engine.

**Why it matters.** The separation is what makes SDN possible. The controller is where you write the intelligence; the switches are where the packets actually flow. Every rule your controller installs is a transfer of decision from the control plane to the data plane.

**Where it appears in this project.** Your controller runs in the control plane. Mininet's OVS switches run in the data plane. Flow rules are the interface between the two.

**Taught in.** Session 4 (SDN and OpenFlow).

#### Flow rule and OpenFlow

**What a flow rule is.** A rule installed in a switch that says: "for packets that **match** these fields, **do** this action." For example: "for any packet whose destination IP is `10.0.0.5`, send it out port 2" or "for any packet whose destination MAC is `aa:bb:cc:dd:ee:ff`, drop it."

A flow rule has three parts:
- A **match** — the criteria (destination IP, source port, protocol, etc.).
- An **action** — what to do (forward out port N, drop, send to controller, modify a header).
- A **priority** — when multiple rules match, the one with the highest priority wins.

A switch holds a **flow table** — a list of flow rules — and for every incoming packet it finds the matching rule and executes its action. If no rule matches, the switch's **table-miss** rule decides what to do (usually: send the packet to the controller so it can install a rule).

**What OpenFlow is.** The standard protocol a controller uses to install flow rules in switches. Originally a Stanford research project, it is now the most widely supported SDN protocol. Your controller will use OpenFlow (via Ryu, Faucet, or ONOS) to talk to OVS.

**Why it matters.** Flow rules are how your controller translates its decisions into action. The entire behaviour of the network — routing, load balancing, failure rerouting — is expressed as flow rules. If you cannot write and install flow rules, you cannot control the network.

**Where it appears in this project.** Objective B3. Your controller installs rules programmatically; you do not write them by hand.

**Taught in.** Session 4 (SDN and OpenFlow).

#### Edge and edge orchestration

**What "edge" means.** In cloud computing, "the cloud" is a large data centre far from the user. The **edge** is everything that is closer to the user: a small data centre in the same city, a server on the user's premises, a base station on a cell tower. Edge computing exists because the speed of light is finite: a request that travels 1,000 km to a data centre and back has a hard latency floor of roughly 10 ms, no matter how fast the server is. If the computation must be fast, it has to be close.

**What "orchestration" means.** Coordinating many moving parts so that a goal is achieved. In an edge system, orchestration means deciding:
- Which workload runs on which edge node.
- Which clients reach which workload.
- How traffic is routed between edge nodes.
- What happens when an edge node or link fails.

Orchestration is the operational discipline of keeping a distributed system working as conditions change. It is the "management" half of the project's title.

**Why it matters.** An edge system has more moving parts than a single data centre, and its network is more fragile (links are longer, hardware is smaller, failures are more common). Orchestration is what keeps the system usable despite this fragility. In this project, **edge orchestration** means: given a small emulated edge topology, decide where traffic goes and how it gets there — and change those decisions as conditions change.

**Where it appears in this project.** Objective B2. Your orchestration agent observes telemetry and decides when to reroute traffic or move which workload to which node.

**Taught in.** Session 3 (isolation and namespaces — the mechanism Mininet uses to build edge nodes) and Session 4 (SDN).

#### Latency-aware network management

**What "latency" means.** How long it takes a packet to travel from source to destination. Measured in milliseconds (ms) or microseconds (µs). For interactive applications, latency matters more than bandwidth: a video call needs low latency, while a file download needs high bandwidth. Latency is affected by distance, queueing at switches, and congestion on the path.

**What "latency-aware" means.** Making decisions based on the measured latency, not just on abstract topology. A latency-aware controller does not merely know that two paths exist; it knows which path is currently faster and chooses accordingly. A latency-aware orchestrator does not merely know that two edge nodes can serve a workload; it knows which is closer to the user right now.

**What "network management" means.** The operational discipline of keeping a network working. The classic FCAPS framework describes its five areas: **F**ault management (detecting and responding to failures), **C**onfiguration management (installing and updating settings), **A**ccounting (tracking usage), **P**erformance management (monitoring throughput, latency, utilisation), and **S**ecurity management (enforcing policy). Every SDN controller is, at heart, a network-management system.

**Why it matters.** A network that only knows its static topology can be correct but slow. A latency-aware network can route around congestion, prefer closer nodes, and adapt to changing conditions — which is the entire point of putting intelligence in the controller.

**Where it appears in this project.** Objective B3. Your evaluation measures latency and convergence, and your controller's decisions must be driven by measured latency (not just fixed topology).

**Taught in.** Session 7 (telemetry) and Session 8 (feedback loops).

#### Feedback loop and convergence

**What a feedback loop is.** A control pattern with three steps that repeat: **observe** the system state, **decide** whether to act, **act** on that decision, then **observe** again to see whether the action worked. A thermostat is a feedback loop. A chef tasting a sauce and adding salt is a feedback loop. An SDN controller that measures link utilisation and reroutes traffic when a link is congested is a feedback loop.

A feedback loop needs a **metric** (what you measure), a **threshold** (when to act), and an **action** (what to do). Without all three, you have observation without control, or control without justification.

**What "convergence" means.** How long it takes the network to return to a working state after a change. If a link fails, the network is temporarily broken. Convergence is the time between the failure and the moment traffic is flowing correctly on a new path. During that time, packets are lost or delayed. Good convergence is fast; bad convergence is slow.

**Why it matters.** Every decision the controller makes has a convergence time. If it takes 30 seconds to reroute after a failure, users experience 30 seconds of broken service. A key part of the evaluation (Objective B3) is measuring how long your controller takes to converge — and reducing that time as much as possible.

**Where it appears in this project.** Objective B2 (the feedback loop) and Objective B3 (measuring convergence).

**Taught in.** Session 8 (feedback loops and orchestration).

### 2.3 Supporting terms

These terms appear throughout the document. They are defined here so that you never have to guess.

| Term                        | Plain definition                                                                                               | Taught in |
| --------------------------- | -------------------------------------------------------------------------------------------------------------- | --------- |
| **Packet**                  | A small chunk of data sent over a network; carries a header saying where it is going and a payload of data     | Session 1 |
| **Switch**                  | A network device that forwards packets between its ports, based on rules                                       | Session 1 |
| **Router**                  | A network device that forwards packets between subnets, based on IP addresses                                  | Session 1 |
| **Host**                    | An end device that sends and receives traffic: a server, a client, a laptop                                    | Session 1 |
| **Link**                    | A connection between two nodes; a cable or a wireless channel                                                  | Session 1 |
| **Topology**                | The shape of the network: which nodes connect to which via which links                                         | Session 1 |
| **Path**                    | The sequence of switches a packet traverses from source to destination                                         | Session 1 |
| **Interface**               | A named connection point between the kernel and a network; e.g. `eth0`, `lo`, or a `veth` pair                 | Session 1 |
| **Kernel**                  | The core of the operating system; enforces isolation and manages hardware                                      | Session 1 |
| **User space**              | The part of the system where ordinary programs run, with restricted privilege                                  | Session 1 |
| **Network namespace**       | An isolated copy of the kernel's network state — interfaces, routes, iptables — used to build virtual networks | Session 3 |
| **veth pair**               | A virtual cable connecting two network namespaces                                                              | Session 3 |
| **Container**               | A lightweight isolated process environment, built on namespaces and cgroups                                    | Session 3 |
| **cgroup**                  | A kernel feature that limits and accounts for the resources a group of processes can use                       | Session 3 |
| **Mininet**                 | A tool that builds small emulated networks on one machine using namespaces, veth pairs, and OVS                | Session 3 |
| **OVS** (Open vSwitch)      | A software switch that speaks OpenFlow; runs in user space                                                     | Session 4 |
| **Controller**              | The SDN program that decides where traffic should go and installs flow rules                                   | Session 4 |
| **Ryu / Faucet / ONOS**     | Three popular open-source SDN controllers; you will choose one                                                 | Session 4 |
| **Match–action**            | The structure of a flow rule: "for packets matching X, do Y"                                                   | Session 4 |
| **Table-miss**              | What a switch does when no flow rule matches; usually sends the packet to the controller                       | Session 4 |
| **Port counter**            | A running count, kept by every switch, of bytes and packets that have passed through each port                 | Session 7 |
| **sFlow**                   | A standard protocol for sampling traffic statistics from switches                                              | Session 7 |
| **Prometheus**              | A metrics system; services expose numbers at `/metrics` and Prometheus scrapes them                            | Session 7 |
| **Hysteresis**              | Requiring a condition to persist for a while before acting, to prevent flapping                                | Session 8 |
| **Flapping**                | Rapidly switching back and forth between two states, usually a sign of a badly tuned threshold                 | Session 8 |
| **Policy**                  | A rule that governs what the system may do, independent of the current metric                                  | Session 8 |
| **Failover**                | When a component fails, the system automatically moves traffic to a backup                                     | Session 8 |
| **Rerouting**               | Choosing a new path when the old one is unavailable or suboptimal                                              | Session 8 |
| **Convergence time**        | The time between a failure and full recovery of service                                                        | Session 8 |
| **Packet loss**             | The fraction of packets that never reach their destination                                                     | Session 8 |
| **Baseline**                | The existing, standard solution you compare your prototype against                                             | Session 9 |
| **Throughput**              | How much data the system moves per second                                                                      | Session 9 |
| **Latency p50 / p95 / p99** | Latency percentiles; p99 means "99% of requests finish faster than this number"                                | Session 9 |
| **Utilisation**             | The fraction of a link's capacity that is currently in use                                                     | Session 9 |

### 2.4 How the terms fit together

A student who understands the vocabulary above should be able to read the following sentence and know exactly what it means:

> An **SDN controller** observes **port counters** and **latency** from each **link** in a **Mininet**-emulated **edge topology**, runs a **feedback loop** that selects a **path** for each **flow**, and installs **flow rules** through **OpenFlow** to **reroute** traffic when a link fails — while an **orchestration agent** measures **convergence time** and **packet loss** to evaluate how fast the network recovers.

If any word in that sentence is still opaque, go back to §2.2 or §2.3 before continuing.

### 2.5 Reading guide

- Every time you meet a **bold** term in Sections 3–10, it is defined in §2.2 or §2.3.
- The **Taught in** column tells you which lecture session will make the term concrete. Section 2 gives you enough to read the contract; the session gives you enough to write the code.
- At the **defence** (Week 16), you will be asked to explain the five core terms in your own words, with a concrete example from your own repository. Preparing that explanation from Week 1 is easier than preparing it in Week 15.

### 2.6 Self-check: can you explain the project?

Answer these six questions in your notebook before Week 2. If you cannot answer one, re-read the relevant subsection.

1. In one sentence, what is SDN, and what problem does separating the control plane from the data plane solve?
2. What is a flow rule? Give an example of a match field and an action.
3. What is the difference between a switch and a controller in an SDN network?
4. What does "edge" mean, and why does edge computing exist?
5. What is a feedback loop? Name the three steps and give one example from everyday life.
6. Put the five core terms together: describe, in two or three sentences and without using the word "SDN", what this capstone asks you to build and measure.

If your answer to question 6 makes sense to a friend who has not taken the course, you are ready to start.

---

## 3. What You Are Building

You will build a working **SDN-driven edge orchestration prototype** on Linux, then evaluate it rigorously against a baseline. The prototype has three parts that share a common control loop.

### 3.1 The topology half

A **Mininet**-emulated edge network on a single machine, consisting of:

- At least **three edge sites**, each represented by a host node (a network namespace) and an OVS switch.
- At least **two redundant paths** between any two sites, so that rerouting is possible.
- A documented topology specification in `topology/` that another student can reproduce exactly.
- Pinned OVS and Mininet versions, documented in `infrastructure/`.

The topology must faithfully reproduce the properties Mininet *can* reproduce (interfaces, MAC and IP addresses, OVS behaviour) and honestly document what it *cannot* (real hardware failure, real propagation delays, real switch silicon behaviour).

### 3.2 The controller and feedback-loop half

An **SDN controller application** that:

- Connects to every OVS switch in the topology via OpenFlow.
- Installs initial flow rules that make the topology work (every site can reach every other site).
- **Observes** a documented metric — link utilisation from port counters, or measured latency via probing, or both.
- **Decides** when to install new rules: at minimum, on **link failure** (reroute) and on **link overload** (distribute load across paths).
- **Acts** by installing, modifying, and deleting flow rules through OpenFlow.
- **Re-observes** after acting, to confirm the new state has settled (this is the feedback loop closing).

The controller must implement at least **hysteresis** — a documented threshold and dwell time — so that a transient blip does not trigger a reroute, and a flapping link does not cause the rules to change every second.

### 3.3 The evaluation half

A reproducible benchmark that compares the prototype against at least one baseline:

- **Baseline** (choose one): OVS switches in standalone mode (no controller) with fixed static routes, or OVS with a simple learning-switch controller that does not react to failures.
- **Scenarios** (all three are required):
  - Steady-state: no failures, no unusual load, for a documented duration.
  - Link failure: a link is disabled during steady traffic, and the system must converge.
  - Load spike: a link becomes overloaded (via `iperf3` or a traffic generator), and the system must redistribute traffic.
- **Metrics** (all are required):
  - **Convergence time**: from the moment the failure is injected to the moment full service is restored.
  - **Packet loss** during convergence (in packets and as a fraction).
  - **Path-utilisation balance**: how evenly traffic is distributed across the available paths (in the steady state and after rerouting).
  - **Controller overhead**: CPU time spent in the controller during normal operation and during a convergence event.
  - **Rule-installation rate**: how many flow-rule modifications the controller issues per second during each scenario.

Every number reported in the evaluation must be reproducible from a script committed to the repository, on a documented host configuration, with at least three runs per measurement and the raw data preserved under `results/`.

---

## 4. Why This Is a Capstone for This Course

The capstone exercises the whole course:

- **Operating systems**: you work with network namespaces and veth pairs (Session 3); you run OVS, a user-space switch that sits on top of the kernel's networking (Session 2 and 4); you understand why containers and namespaces make edge orchestration possible (Session 3).
- **Networking management**: you build a full FCAPS-style management loop — monitoring, configuration, performance, and fault management — in a single controller (Sessions 4, 7, 8).
- **Distributed systems**: your prototype is itself a distributed system — a control plane (the controller), a data plane (the switches), a collection plane (the metrics exporter), and a set of edge sites.
- **Professional practice**: you release a public, documented, CI-green repository with ADRs for every non-trivial decision (Session 9).

Each lecture session maps to a concrete need of this capstone:

| Session                     | What it gives you for this capstone                                       |
| --------------------------- | ------------------------------------------------------------------------- |
| 1. Foundations              | OS roles, packets, layers, headers, routing, ports                        |
| 2. Linux network stack      | Where OVS sits, how namespaces and veth pairs work                        |
| 3. Isolation and namespaces | Namespaces, veth pairs, containers — the primitives Mininet is built from |
| 4. SDN and OpenFlow         | Control/data plane separation, flow rules, controllers, OVS               |
| 5. eBPF fundamentals        | (Background) the alternative to SDN for programmable data planes          |
| 6. XDP and TC               | (Background) the fast path SDN does not touch — contrast for your report  |
| 7. Telemetry                | Port counters, sFlow, Prometheus, metrics design                          |
| 8. Feedback loops           | Hysteresis, threshold selection, convergence, policy enforcement          |
| 9. Reproducibility          | Environment pinning, benchmark methodology, fork/PR workflow              |
| 10. Capstone integration    | Scoping, risk register, evaluation plan, peer critique                    |

You cannot pass the Week 8 milestone without Sessions 3, 4, and 8; you cannot pass the evaluation milestone without Sessions 7 and 9.

---

## 5. Objectives (What Must Be True at Release)

The repository is **not complete** until all three objectives are satisfied. Every term used here is defined in Section 2.

### Objective B1 — Observe

> Build a Mininet edge topology with redundant paths and expose live telemetry from every link.

**Acceptance criteria**

- A Mininet topology is defined in `topology/` with at least **three edge sites** and at least **two redundant paths** between any two sites.
- A controller application connects to every OVS switch via OpenFlow, confirmed by `ovs-vsctl show` listing the controller for every switch.
- **Port counters** are exported from OVS (via `ovs-ofctl dump-ports` or the controller's switch-statistics API) at a documented interval (at most 5 seconds).
- Optionally, per-link **latency** is measured via periodic probes (e.g. `ping` or `tcpdump`-based one-way delay), with the methodology documented.
- A short README section explains how to start the topology and where to see the telemetry.

### Objective B2 — Decide

> Implement a feedback loop that selects paths or backends from a measured metric, with hysteresis and at least two behaviours.

**Acceptance criteria**

- A feedback loop is implemented and documented: the metric, the threshold, the dwell time, and the action, each written in `docs/adr/ADR-0002-feedback-loop.md`.
- **Hysteresis** is implemented: the controller does not react to a transient blip, and does not flap when a condition oscillates around the threshold. The threshold and dwell time are justified in the ADR.
- At least **two distinct behaviours** are implemented and demonstrated:
  - **(a) Link-failure rerouting**: when a link fails, traffic is rerouted within a documented time.
  - **(b) Load-aware path selection**: when a link is overloaded, traffic is distributed across available paths.
- A test in `tests/` demonstrates each behaviour end to end.

### Objective B3 — Reconfigure and Evaluate

> Measure convergence and packet loss during failover, and compare rigorously against a baseline.

**Acceptance criteria**

- A baseline is fully configured and measured: either OVS standalone (no controller) with static routes, or a simple learning-switch controller that does not react to failures.
- Three scenarios are measured (steady-state, link failure, load spike) with at least three runs each.
- Reported metrics: convergence time, packet loss, path-utilisation balance, controller overhead, rule-installation rate.
- **Convergence time** is measured from the exact moment of failure injection to the exact moment of full recovery, with the measurement methodology documented.
- Raw data is committed under `results/` in a documented format (CSV or JSON), alongside the scripts that produced it.
- An evaluation report (`docs/evaluation.md`) explains the methodology, presents the results, and states where the prototype is slower than the baseline and why.

All three objectives are **mandatory**. A repository that satisfies two of three is not a valid release.

---

## 6. Repository Structure

You will create the repository by cloning the **`sdn-capstone` template**. The template already contains the structure below; do not rename or relocate directories.

```text
sdn-capstone/
├── README.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── LICENSE
├── .github/
│ ├── PULL_REQUEST_TEMPLATE.md
│ ├── ISSUE_TEMPLATE/
│ └── workflows/
│ ├── lint.yml
│ ├── build.yml
│ └── test.yml
├── src/
│ ├── controller/ # SDN controller application
│ └── orchestrator/ # metrics reader + policy enforcement
├── topology/
│ ├── three_site.py # Mininet topology definition
│ └── README.md # topology diagram + addressing plan
├── scenarios/
│ ├── steady_state.sh # no-failure scenario
│ ├── link_failure.sh # inject link failure
│ └── load_spike.sh # generate overload
├── tests/
│ ├── topology_up.md # all sites reachable
│ ├── failover.md # traffic survives link failure
│ └── load_balance.md # traffic spreads under overload
├── infrastructure/
│ ├── Dockerfile # pinned OVS + Mininet + controller
│ ├── versions.md # supported OVS / Mininet / controller
│ └── run.sh # one-shot environment setup
├── scripts/
│ ├── bench_steady.sh
│ ├── bench_link_failure.sh
│ ├── bench_load_spike.sh
│ └── collect_results.sh
├── results/
│ ├── README.md # format and provenance
│ └── <run-id>/
│ ├── config.json
│ ├── raw.csv
│ └── summary.json
└── docs/
├── architecture.md
├── evaluation.md
├── scaling-limits.md
└── adr/
├── ADR-0001-topology-design.md
├── ADR-0002-feedback-loop.md
├── ADR-0003-metric-selection.md
└── ADR-0004-failover-policy.md
```


The four ADRs listed are the **minimum**. Every non-trivial decision — including ones you later reversed — is recorded as a new ADR. An **ADR** (architecture decision record) is a short document that states a decision, the alternatives considered, and why the chosen option was chosen; Session 9 explains the format.

---

## 7. Definition of Done for a Pull Request

A pull request can be merged only when **all** of the following are true:

- [ ] The PR description states the **objective** it advances (B1, B2, or B3) and the **issue** it closes.
- [ ] The branch name follows the convention `<type>/sdn/<slug>` — e.g. `feat/sdn/latency-routing`, `fix/sdn/flow-timeout`, `docs/sdn/adr-0002`.
- [ ] CI is green: lint, build, and tests all pass.
- [ ] Every new file or function has a short comment explaining **why**, not what.
- [ ] Every non-trivial design decision has a corresponding ADR, or the PR explains why no ADR is needed.
- [ ] If the PR changes behaviour, at least one test verifies the new behaviour.
- [ ] The PR has at least **one approving review** from a peer, and all comments are resolved.
- [ ] The author (not the reviewer) performs the squash-merge.

A PR that writes excellent code but skips the Definition of Done is not a completed contribution. This is enforced by branch protection on `main`.

---

## 8. Release Criteria — What "Released on GitHub" Means

Your repository is released when it has a `v1.0.0` tag, and **all six** of the following are true at the tagged commit:

1. **Tag with release notes.** `v1.0.0` exists, and the release notes list what the prototype does, what it does not do, and the environment it was verified on.
2. **README a stranger can follow.** From clone to running demo, no steps missing and no undocumented prerequisites. A peer who has never seen the repository can follow it.
3. **CONTRIBUTING and CODE_OF_CONDUCT.** Both present, and branch protection on `main` requires a PR and one approving review.
4. **CI green on `main`.** Lint, build, and tests run on every PR and pass on the tagged commit.
5. **ADR folder.** At least four ADRs (topology design, feedback loop, metric selection, failover policy), plus one ADR for every other major decision made during the term.
6. **Scaling limits.** `docs/scaling-limits.md` honestly states where the prototype breaks: the number of switches and links at which Mininet becomes too slow, the topology size at which the controller becomes the bottleneck, the rule-installation rate limit of OVS, and single-host limitations.

A repository that is functional but fails any of the six is **not** a released repository for grading purposes.

---

## 9. Milestone Schedule

| Week   | Milestone                    | What Must Be in the Repository                                                                                                                         | Objectives |
| ------ | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------- |
| **1**  | Track selection and first PR | Fork, branch `docs/sdn/adr-0001-topology-design`, first version of `docs/adr/ADR-0001-topology-design.md`, README skeleton                             | —          |
| **4**  | Foundation                   | Mininet topology with three sites and redundant paths, controller connecting to all switches, basic forwarding rules installed, port counters exported | B1         |
| **8**  | Core mechanism               | Feedback loop installed with hysteresis, link-failure rerouting working, load-aware path selection working, one integration test per behaviour         | B2         |
| **12** | Evaluation                   | Baseline configured, three scenarios measured, `results/` populated with raw data, first draft of `docs/evaluation.md`                                 | B3         |
| **15** | Scale and polish             | Larger topology or hierarchical controller, ADRs complete, `docs/scaling-limits.md` written, CI fully green                                            | B1, B2, B3 |
| **16** | Release                      | `v1.0.0` tagged, release notes written, demo recorded, defence prepared                                                                                | B1, B2, B3 |

A milestone that is delivered **late** but honest is worth more than a milestone delivered on time by removing the test. The schedule rewards scope discipline, not shortcuts.

---

## 10. Technical Guidance

### 10.1 Environment pinning (Week 4, not Week 15)

Pin the toolchain from day one. You need:

- A documented **Mininet** version (typically 2.3.x).
- A documented **OVS** version (typically 2.17.x or newer).
- A documented **controller** (Ryu, Faucet, or ONOS) version.
- A `Dockerfile` or VM image in `infrastructure/` that reproduces all three exactly.

The most common cause of "it worked yesterday" in SDN projects is a controller/OVS version mismatch. Pinning is not optional.

### 10.2 Topology design

Document your topology in **ADR-0001-topology-design**. The ADR should state:

- How many sites, and why that number (three is the minimum for redundancy; five is a good stretch).
- The addressing plan: which subnets exist and which IP prefixes are assigned to which sites.
- The link topology: which nodes connect to which via which OVS switches.
- What Mininet *can* and *cannot* emulate, and how you will document the gap in the evaluation report.

### 10.3 Controller choice

Three good options:

- **Ryu** — Python; simplest to get started; excellent for teaching; small community.
- **Faucet** — Python; higher-level API on top of OVS; good for production-like patterns; steeper learning curve.
- **ONOS** — Java; enterprise-grade; heavy; overkill for a capstone unless you already know Java.

For most students, **Ryu is the right choice** in Week 4. Document the choice in the first ADR (ADR-0001 or a separate ADR-0005) with the alternatives considered.

### 10.4 Metric selection

Document your metric in **ADR-0003-metric-selection**. Options:

- **Link utilisation**: from `ovs-ofctl dump-ports`, the bytes-per-second on each port, divided by the link capacity. Simple, cheap, but late (5-second granularity).
- **Measured latency**: from periodic `ping` probes or one-way delay measurements. More accurate, more expensive.
- **Both**: use latency for path selection and utilisation for load balancing.

State clearly which metric you chose and why, and what you gave up by not choosing the other.

### 10.5 Feedback-loop design

Document the feedback loop in **ADR-0002-feedback-loop**. State:

- The metric.
- The threshold: what value triggers an action.
- The dwell time: how long the metric must exceed the threshold before acting.
- The action: what the controller does.
- The hysteresis on the way back: when does the controller undo the action?

A good example: *"If measured latency on link A exceeds 20 ms for 5 seconds, reroute traffic to link B. Once latency on link A falls below 15 ms for 10 seconds, restore the original path."* The 5 s dwell and 15 ms lower threshold are the hysteresis.

### 10.6 Failover policy

Document what happens to **in-flight flows** when you reroute, in **ADR-0004-failover-policy**. Options:

- **Drop and remap**: existing flows are dropped; new flows use the new path. Simple, but the failure is visible to users.
- **Wait for timeout**: existing flows continue on the old path until they time out naturally; new flows use the new path. User-visible but slower to fully recover.
- **Explicit remap**: install rules that redirect existing flows mid-stream. Requires connection tracking; complex but fastest.

State which policy you chose and why. Document the observable effect on the evaluation metrics.

### 10.7 Benchmark methodology

The evaluation must be reproducible. Every measurement must be:

- **Pinned**: use `taskset` or `cpuset` to fix benchmark processes to known cores.
- **Warmed up**: discard the first run of every measurement.
- **Repeated**: at least three runs per data point.
- **Recorded**: raw data committed under `results/<run-id>/`, with a `config.json` that records OVS version, Mininet version, controller version, and hardware.

Session 9 covers this in detail. The rule from that session applies here: a number you cannot reproduce is a number you do not have.

### 10.8 Safety

Mininet is generally safe — it runs in network namespaces and does not affect your host's networking unless you misconfigure it. Two things to watch:

- **Never run Mininet with the root namespace as a host.** Always use explicit namespaces for the topology.
- **Clean up after each run.** Mininet leaves stale OVS switches and namespaces behind if a scenario crashes. `mn -c` cleans them up. If you do not clean up, the next run will fail with confusing errors.

---

## 11. Branch Naming Convention

All branches follow the three-segment format:

```text
<type>/sdn/<slug>
```


| Type    | Meaning                     | Example                           |
| ------- | --------------------------- | --------------------------------- |
| `feat`  | New functionality           | `feat/sdn/latency-aware-routing`  |
| `fix`   | Bug fix                     | `fix/sdn/flow-timeout`            |
| `docs`  | Documentation only          | `docs/sdn/adr-0002-feedback-loop` |
| `test`  | Tests only                  | `test/sdn/link-failure-scenario`  |
| `chore` | Tooling, CI, infrastructure | `chore/sdn/pin-ovs-version`       |
| `adr`   | An ADR on its own branch    | `adr/sdn/topology-design`         |

`main` is protected: no direct pushes, PR required, CI required, one approving review required.

---

## 12. Assessment

### 12.1 Weighting

| Component                                                     | Weight | Evidence                                                      |
| ------------------------------------------------------------- | ------ | ------------------------------------------------------------- |
| Lab contributions (merged PRs meeting the Definition of Done) | 25%    | PR history on GitHub                                          |
| Milestones B1, B2, B3                                         | 30%    | Demo at each milestone plus integration tests                 |
| Release quality                                               | 15%    | `v1.0.0` on GitHub with all six release criteria met          |
| Final defence                                                 | 30%    | Architecture walkthrough plus Q&A on the code, ADRs, and data |

### 12.2 Rubric (summarised)

| Criterion                                                                                | Weight | What distinguishes a high mark                                                                                                            |
| ---------------------------------------------------------------------------------------- | ------ | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Controller correctness and SDN design (flow-rule design, control-loop logic, hysteresis) | 25%    | Rules are correct, minimal, and documented; hysteresis is real (not just a threshold); behaviours are testable                            |
| Evaluation rigour                                                                        | 25%    | Baseline is fair, scenarios are documented, three runs per point, raw data present, methodology stated, honest about slowdowns            |
| System design and documentation                                                          | 20%    | ADRs are specific (not prose restating the code), architecture doc explains every topology and rule choice, scaling-limits section honest |
| Reproducibility                                                                          | 15%    | A stranger can build and run from the README and pinned Dockerfile without intervention                                                   |
| Engineering polish and stretch                                                           | 15%    | Bonus features, clean commit history, tests that actually test the behaviour they claim                                                   |

### 12.3 Stretch goals (optional, worth mentioning at the defence)

- Hierarchical controller (multiple controllers with a parent for cross-site decisions).
- Intent-based policy layer (declare "traffic from site A to site B must have latency < 10 ms" and let the controller translate it to rules).
- Containerised edge workloads (Docker/Podman) with workload migration triggered by latency thresholds.
- Comparison of Ryu vs Faucet implementation effort.
- sFlow-based traffic analysis to classify flows before routing them.

Stretch goals **do not replace** any of the three objectives. They add marks; they do not substitute.

---

## 13. Toolchain Reference

| Tool                                | Purpose                                 | Typical install                  |
| ----------------------------------- | --------------------------------------- | -------------------------------- |
| **Mininet**                         | Emulate the network topology            | `apt install mininet`            |
| **Open vSwitch**                    | Software switch speaking OpenFlow       | `apt install openvswitch-switch` |
| **Ryu**                             | Python SDN controller (recommended)     | `pip install ryu`                |
| **Faucet**                          | Python SDN controller (alternative)     | `pip install faucet`             |
| **ONOS**                            | Java SDN controller (advanced)          | Docker image                     |
| **`ovs-ofctl`**                     | Inspect and manually install flow rules | bundled with OVS                 |
| **`ovs-vsctl`**                     | Configure OVS bridges and controllers   | bundled with OVS                 |
| **`iperf3`**                        | Generate traffic                        | `apt install iperf3`             |
| **`ping`** / `mtr`                  | Measure latency                         | built in                         |
| **`tcpdump`**                       | Inspect packets on virtual interfaces   | `apt install tcpdump`            |
| **Prometheus + Grafana** (optional) | Metrics visualisation                   | Docker or distro package         |

Pin versions in `infrastructure/Dockerfile` or `infrastructure/versions.md`. A version not pinned there is not a supported version.

---

## 14. Risks and Mitigations

| Risk                                                   | Mitigation                                                                                    |
| ------------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| Controller/OVS version mismatch                        | Pin everything in `infrastructure/Dockerfile` from Week 1                                     |
| Mininet leaves stale state and next run fails          | Always clean up with `mn -c` after each run                                                   |
| Topology becomes too complex to debug                  | Start with three sites and two paths; do not add redundancy until B2 is working               |
| Hysteresis causes the controller to miss real failures | Test both transient (should be ignored) and sustained (should trigger) scenarios              |
| Benchmark noise on shared hardware                     | Pin CPU affinity, discard the first run, run at least three times, document the hardware      |
| Convergence measurement is noisy                       | Measure from a specific failure-injection moment to a specific recovery moment; document both |
| Complexity creep past three objectives                 | Stop adding features at Week 12; the release needs the evaluation, not more code              |

---

## 15. Support and Peer Review

- **Weekly lab sessions**: bring your branch and one blocked question. Bring a notebook.
- **Peer review**: every PR requires one approving review. Reviewers check the Definition of Done, not just the code.
- **Office hours**: by appointment. Ask specific questions ("my Ryu controller installs the flow rule but the switch never matches it — `ovs-ofctl dump-flows` shows it with priority 0") rather than general ones ("SDN doesn't work").
- **Issues**: use the repository issue tracker with labels `B1`, `B2`, `B3`, `blocked`, `documentation`, `experiment`. An issue is a record, not a chat.

---

## 16. Submission

The submission is the repository's `v1.0.0` tag. There is no separate upload. The instructor will:

1. Clone the tagged commit.
2. Follow the README from a clean environment, using your `infrastructure/Dockerfile`.
3. Run the tests in CI, or reproduce them locally.
4. Run at least one scenario from `scripts/` against the committed configuration.
5. Review the ADRs and the evaluation report.
6. Conduct the defence.

If any of steps 2–4 fails, the release is **not** accepted and you will be asked to re-tag after fixing. Plan Week 15 to include a full dry run of this procedure.

---

## 17. Indicative References

Beginner-friendly first, technical second.

- **OpenFlow specification** (Open Networking Foundation) — read the introductory sections and the match–action pipeline description.
- **Ryu documentation** — `ryu.readthedocs.io`. Start with the "Ryu SDN Framework" tutorial and the "REST" appendix.
- **Faucet documentation** — `docs.faucet.nz`. Higher-level than Ryu; useful even if you use Ryu, for understanding what "programming a switch" looks like at a higher abstraction.
- **ONOS documentation** — for reference if you choose the Java route.
- **Mininet walkthrough** — `mininet.org/walkthrough/`. Do this once end to end before starting the capstone.
- **Open vSwitch documentation** — `docs.openvswitch.org`. Especially `ovs-ofctl(8)` and `ovs-vsctl(8)`.
- **"Software Defined Networks: A Comprehensive Approach"** — Goransson, Black, and Culver. Chapters 1–3 cover SDN concepts well.
- **FCAPS framework** — ITU-T M.3400. The five management areas. Useful when writing the evaluation report's introduction.
- Selected papers from the lecture bibliography for Sessions 4, 7, and 8.

The list is **indicative**, not exhaustive. If you find a source that resolves a design question, cite it in the relevant ADR.

---

## 18. Final Checklist Before Tagging `v1.0.0`

Copy this into your final PR description and tick every item.

- [ ] `README.md` walks a stranger from clone to running demo, with no undocumented prerequisites.
- [ ] `CONTRIBUTING.md` states the branch convention, the Definition of Done, and the peer-review rule.
- [ ] `CODE_OF_CONDUCT.md` is present and mentions AI disclosure.
- [ ] `main` is protected; the last commit on `main` is the tagged commit.
- [ ] CI is green on `main`: lint, build, tests.
- [ ] `v1.0.0` tag exists with release notes.
- [ ] At least four ADRs in `docs/adr/`, covering topology design, feedback loop, metric selection, and failover policy.
- [ ] `docs/architecture.md` explains the overall design and links to the ADRs.
- [ ] `docs/evaluation.md` reports the three scenarios against the baseline, with methodology.
- [ ] `docs/scaling-limits.md` honestly states where the system breaks.
- [ ] `results/` contains raw data from at least the final benchmark run, with `config.json` recording the environment.
- [ ] `infrastructure/` pins the environment; building from it reproduces the tests.
- [ ] Every merged PR satisfies the Definition of Done in the PR template.
- [ ] The repository is **public** and the `v1.0.0` release is visible on GitHub.
- [ ] You can explain the five core terms (SDN, control/data plane, flow rule, edge orchestration, latency-aware network management) in your own words, using examples from your own repository.

An item that is missing is an item that will lose marks. The checklist is not aspirational.

---

## 19. A Note on Honesty

The evaluation report is the most important document in this repository. It is where you state **what your prototype does not do**, **where it is slower than the baseline**, and **what you would change if you had another term**. A report that claims everything works and nothing is slow will lose marks. A report that honestly explains why your controller converges faster than the baseline on link failure but slower than the baseline on steady-state throughput, with data, will earn them.

The same applies to `docs/scaling-limits.md`. A prototype that admits "above 20 switches the controller's polling loop dominates the CPU; here is the measurement" is worth more than a prototype that says "it scales".

This is the difference between a course deliverable and an engineer's artefact. The rubric rewards the latter.

---
