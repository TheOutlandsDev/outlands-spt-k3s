# SPT + Fika on K3s: a community hosting guide

A reproducible migration pattern for a legally acquired SPT installation and Fika headless client, using a small K3s cluster. It is a reference architecture, not an official SPT/Fika distribution. Supply your own authorized game installation, mods, compatible versions, locally built images, and credentials. This repository includes none of those items.

**Validation status (2026-12-24):** In one lab, the SPT backend and Fika headless workload became Ready in K3s; one Reserve raid completed and backend/profile updates were verified. Reopening the game to verify persisted progress remained pending. The remote-worker client asset transfer was still in progress; cross-node Fika placement and failover were not demonstrated. The generic example manifests here are illustrative and checked offline, not the actual lab deployment.

## Architecture

![Outlands Dev Lab logical hosting architecture](docs/architecture.svg)

The visual is a public-safe logical reference, not a diagram of the live network. The text diagram below is an accessible description of the same architecture.

```mermaid
flowchart LR
    P[Authorized players] -->|Verified TLS/TCP route| B
    P <-->|Verified Fika UDP route| F
    subgraph A[Storage-affine backend node]
        B[Single SPT backend]
        S[(Authoritative profile state)]
        B <--> S
    end
    subgraph W[Storage-affine worker]
        F[Single Fika headless client]
        C[(Authorized client assets)]
        D[(Independent prefix and worker state)]
        F --> C
        F <--> D
    end
    F -->|Backend service and authentication| B
    S -->|Quiesced backup| R[(Independent recovery storage)]
    O[Per-node monitoring] -.-> A
    O -.-> W
```

The SPT backend owns player profiles and saves. Fika headless performs raid simulation and has its own client assets, identity, working state, and writable prefix. Never let two processes own the same backend profile or headless identity simultaneously. The backend and worker can run on different nodes **only** when their respective files, network paths, identity and resource requirements are verified.

Kubernetes schedules separate workloads across machines; it does not transparently combine their CPUs or RAM into one process. Move independent headless instances or other game workloads to workers to free resources on the backend node. One raid simulation still has the compute and storage latency of the node hosting it. Additional headless instances require separate identities, prefixes and locks and support from the installed Fika version: do not blindly scale this example.

## Prerequisites

- Healthy K3s nodes with working DNS, time sync, storage, and container runtime. Confirm exact supported game, SPT, Fika, graphical/graphics-library, compatibility-layer and runtime versions. Pin tested images by immutable digest before use.
- Existing working server and client on the same versions. Obtain all software through authorized channels and build or import your own images to a registry reachable by the intended nodes.
- Separate writable backend state and Fika state, with correct service UID/GID and filesystem permissions. Know the actual game/runtime paths your image needs; preserve canonical profile paths across migration.
- Enough disk for assets, writable prefixes, logs, recovery copy and isolated restore, and enough memory/CPU for worst-case raids. Test disk health and a sustained read/write workload before using an older drive. HDDs are appropriate for assets and backups if latency is acceptable; consider SSD for hot mutable data.
- An independent verified recovery copy, operator access during downtime, and a plan to keep players and other launchers out while moving the single writer.
- No secrets embedded in YAML, Git history, screenshots, logs, or images. Set up secrets using the cluster's authorized secret-management mechanism and restrict access.

## Example manifests

![Outlands Dev Lab staged K3s migration workflow](docs/migration-workflow.svg)

See the [public hosting and OPSEC guide](OPSEC.md) for what belongs in public documentation versus a private deployment.

The files under [examples/](examples/) are deliberately inert: both deployments start at zero replicas, use Recreate, select separate operator-labeled storage nodes, and expose only an internal backend ClusterIP service. They use non-resolving example image references and sample paths. **Do not apply unchanged.** They describe a locally owned image contract, not upstream environment variables or a ready-made container. Adapt mount paths, identity, commands, user/group, readiness checks, resource requests and exact ports to your actual image. Do not disable security settings simply to get a Pod to start.

Read [installation and cutover](CUTOVER.md) for the order of operations and acceptance tests, and [network and runtime notes](OPERATIONS.md) for platform caveats.

```bash
python3 -I -B examples/verify-examples.py
```

The checker looks for safe example invariants and validates JSON decoding. It does not validate your custom manifests, image, application, node storage, or actual API admission.

## Further reading

- [Blueprint fleet and K3s starting points](https://github.com/TheOutlandsDev/outlands-private-workspace-blueprint/blob/main/docs/START-HERE.md#learn-the-k3s-setup)
- [DayZ on K3s](https://github.com/TheOutlandsDev/outlands-dayz-k3s/blob/main/README.md) for a single-writer workload with persistent local storage and a rollback playbook
- [Kubernetes Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Kubernetes storage volumes and hostPath](https://kubernetes.io/docs/concepts/storage/volumes/#hostpath)
- [Kubernetes Services](https://kubernetes.io/docs/concepts/services-networking/service/)
- [K3s documentation](https://docs.k3s.io/)
- [Project Fika documentation](https://project-fika.gitbook.io/wiki)

## Reuse

The original guide, illustrative manifests and original checker may be reused under the MIT license in this repository. The license does not extend to third-party game files, trademarks, mods, upstream images or proprietary code. This is an independent community guide; no affiliation, endorsement or redistribution permission is implied.
