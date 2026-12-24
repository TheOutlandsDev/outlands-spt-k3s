# Network, runtime and observability

## Network

The backend ClusterIP in the example is a cluster-internal service, not a player-facing route. Provide a separately reviewed ingress/Service/overlay route suited to your actual app, preserve any necessary client-facing origin and certificate trust, and test from an authorized client. When TLS is used, verify the hostname, chain and certificate expiry; do not bypass certificate checks to make migration easier.

Headless registration and gameplay traffic may take different paths. Verify the installed Fika version's actual advertised addresses, UDP ports, NAT/firewall behavior and network reachability in both directions. Kubernetes Ingress is not a generic UDP game relay. Choose an explicit UDP mechanism that fits your network and routes only intended ports to the correct headless instance. A backend HTTPS health check does not test gameplay UDP. A listener might only appear during an actual raid, so test both idle and active behavior. The examples intentionally publish no host ports, external IPs, NodePorts or public ingress. Do not expose administration, monitoring, kubelet, credentials or game internals publicly. Apply appropriate network policies and scoped access controls in the real deployment.

## Runtime compatibility

A game that runs in Docker may behave differently under containerd/K3s. Native runtimes or JIT-generated code can fail with a segmentation fault (often exit 139), even with the same image. A crash-dump permission error may be a consequence of the crash rather than its root cause. Compare the effective entrypoint/PID 1, architecture, runtime versions, mounts, permissions, UID/GID, environment, cgroup hierarchy/limits, shared memory, sandbox profiles and kernel behavior. Do not assume differences in CPU weight or seccomp alone explain the failure.

Use a bounded one-shot scratch workload, separate state, no production listeners and no player admission; keep the working original service available outside the trial where possible. Compare against a known working configuration with only one controlled change at a time. Inspect sanitized diagnostics and obtain maintainer guidance using reproducible information. Retire finished probes and verify their mounts are detached before another trial. Preserve isolation and recoverability. Do not weaken container security globally or deploy privileged Pods as a generic crash remedy.

## Observability and scheduling

Monitor the backend and each worker individually:

- Per-node CPU utilization and memory working set, CPU/memory requested versus allocatable, pressure, disk latency/free space, temperatures and GPU usage where relevant.
- Pod scheduling, readiness, restarts, exits, app registration, player/raid activity, save timestamps and routes.
- Metrics timestamps and source status; treat missing or stale samples as unavailable, never as zero usage. Separate host readings from K3s workload metrics.

Use an authenticated metrics path with verified TLS, scoped permissions and no public kubelet exposure. Verify actual resource metrics exist before relying on dashboards or autoscaling. Set requests from real workloads and judge limits against worst-case raids and host capacity. A separate GPU resource on a worker is useful only if the actual software can use it and the worker advertises it correctly. Resource requests schedule workload capacity; they do not pool hardware into one machine. Local disks create explicit placement constraints: if a worker is unavailable, its workload should hold rather than start against empty or incorrect storage.

For multiple workers, treat each independent headless instance as a new identity and route, with independent locks and local state, and test actual raid hosting and persistence. Never increase backend replicas against one profile store unless the application architecture explicitly supports coordinated concurrent writers.
