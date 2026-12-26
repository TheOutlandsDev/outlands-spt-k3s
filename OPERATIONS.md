# Network, runtime and observability

## Network

The backend ClusterIP in the example is a cluster-internal service, not a player-facing route. Provide a separately reviewed ingress/Service/overlay route suited to your actual app, preserve any necessary client-facing origin and certificate trust, and test from an authorized client. When TLS is used, verify the hostname, chain and certificate expiry; do not bypass certificate checks to make migration easier.

Headless registration and gameplay traffic may take different paths. Verify the installed Fika version's actual advertised addresses, UDP ports, NAT/firewall behavior and network reachability in both directions. Kubernetes Ingress is not a generic UDP game relay. Choose an explicit UDP mechanism that fits your network and routes only intended ports to the correct headless instance. A backend HTTPS health check does not test gameplay UDP. A listener might only appear during an actual raid, so test both idle and active behavior. The examples intentionally publish no host ports, external IPs, NodePorts or public ingress. Do not expose administration, monitoring, kubelet, credentials or game internals publicly. Apply appropriate network policies and scoped access controls in the real deployment.

## Runtime compatibility

A game that runs in Docker may behave differently under containerd/K3s. Native runtimes or JIT-generated code can fail with a segmentation fault (often exit 139), even with the same image. A crash-dump permission error may be a consequence of the crash rather than its root cause. Compare the effective entrypoint/PID 1, architecture, runtime versions, mounts, permissions, UID/GID, environment, cgroup hierarchy/limits, shared memory, sandbox profiles and kernel behavior. Do not assume differences in CPU weight or seccomp alone explain the failure.

Use a bounded one-shot scratch workload, separate state, no production listeners and no player admission; keep the working original service available outside the trial where possible. Compare against a known working configuration with only one controlled change at a time. Inspect sanitized diagnostics and obtain maintainer guidance using reproducible information. Retire finished probes and verify their mounts are detached before another trial. Preserve isolation and recoverability. Do not weaken container security globally or deploy privileged Pods as a generic crash remedy.

## Guarded application and asset updates

Separate auxiliary dashboard releases from game-content updates. A healthy
dashboard does not prove game readiness. If a non-root image serves static
assets, verify the serving identity can read each expected file and traverse
its directories. Pin build inputs and set explicit read permissions for the
reviewed public/static assets only. For example, a Dockerfile can use
`COPY --chmod=0644` for an explicitly enumerated set of non-secret assets;
do not broadly change permissions or weaken the unprivileged runtime. Test
both the served pages and authenticated API routes from an authorized client.

For a game update, use a versioned manifest with exact prior/candidate file
sets and full SHA-256 digests. Validate canonical digest syntax (64 hexadecimal
characters, optionally prefixed by `sha256:` where the contract permits it)
and compare the full expected identity. If a dependency identity changes,
recheck it against the reviewed scope rather than suppressing the guard.

Keep player admission held and use a durable phase record:

```mermaid
flowchart LR
    B[Verified backup] --> D[Drain writers]
    D --> Q[Confirm quiescence]
    Q --> I[Install exact candidate]
    I --> S[Start in reviewed order]
    S --> V[Verify runtime and save]
    V --> A[Separate acceptance]
    S -->|Failure| H[Hold and inspect]
    H --> R[Guarded recovery]
    R -->|Verified prior identity| V
    R -->|Incomplete or uncertain| H
```

Do not equate a dry-run, successful checksum check, installed candidate file
or Ready Pod with completed release. An interrupted restore is an unresolved
state: retain the phase and evidence, confirm no unintended writers, verify
the exact restored file and process identities, and reopen admission only
after positive functional and persistence checks. A prior version running
successfully is rollback acceptance, not candidate acceptance. Capture startup confirmations against the exact current Pod identity and keep
that evidence separate from a moving log tail. A fixed last-N-lines check can
miss an early startup marker on an otherwise healthy workload. Recheck with a
bounded complete current-container log, reject incomplete evidence, and retain
only sanitized outcomes.

Keep release
artifacts and public checksums independent until the new release passes its
own acceptance gates. No generic example here automates these operations.

## Observability and scheduling

Monitor the backend and each worker individually:

- Per-node CPU utilization and memory working set, CPU/memory requested versus allocatable, pressure, disk latency/free space, temperatures and GPU usage where relevant.
- Pod scheduling, readiness, restarts, exits, app registration, player/raid activity, save timestamps and routes.
- Metrics timestamps and source status; treat missing or stale samples as unavailable, never as zero usage. Separate host readings from K3s workload metrics.

Use an authenticated metrics path with verified TLS, scoped permissions and no public kubelet exposure. Verify actual resource metrics exist before relying on dashboards or autoscaling. Set requests from real workloads and judge limits against worst-case raids and host capacity. A separate GPU resource on a worker is useful only if the actual software can use it and the worker advertises it correctly. Resource requests schedule workload capacity; they do not pool hardware into one machine. Local disks create explicit placement constraints: if a worker is unavailable, its workload should hold rather than start against empty or incorrect storage.

For multiple workers, treat each independent headless instance as a new identity and route, with independent locks and local state, and test actual raid hosting and persistence. Never increase backend replicas against one profile store unless the application architecture explicitly supports coordinated concurrent writers.
