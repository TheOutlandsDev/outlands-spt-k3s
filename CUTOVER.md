# Cutover walk-through

## 1. Inventory and fence

Record image digests, version compatibility, runtime environment variables, mount table, effective UID/GID, permissions, local paths and routes. Maintain any sensitive inventory privately. Identify every writer, including system services, scheduled jobs, launch wrappers, existing containers and update scripts. Check for active players/raids, then arrange a maintenance window. Keep the live service untouched during initial planning and dry-runs.

Ensure only the intended backend owns authoritative profiles. A new node must not accidentally initialize an empty profile directory or copy back stale worker state. Headless assets can be copied independently, but preserve the legitimate installation, mods and versions. Copy only the reviewed roster, including required file metadata. Verify the destination manifest/hash and size against the source before invoking any executable. A partial transfer or a dry-run is not a completed transfer.

## 2. Verify recovery and storage

Quiesce game writers before the final backup; verify that old launchers cannot restart them. Keep a backup on independent storage with restricted permissions and encryption where appropriate for the data. Include profiles, configuration, mods as permitted, runtime/prefix state, service definitions and any relevant links or special metadata. Preserve secrets separately and securely. Record the selected file roster and SHA-256 receipts, and actually restore into an isolated scratch directory. Compare the result to the quiesced source, including important metadata, and test that the recovered application can reopen its state. Do not treat an archive checksum alone as proof of recoverability. If a restore check fails, investigate without overwriting the original data.

Verify each destination's actual device and path with `findmnt -T /path/to/storage` and `df -h /path/to/storage`; substitute your own real path. Check capacity, inodes, filesystem features, permissions, and ownership. Use dedicated paths and fail if a disk is absent. HostPath `Directory` checks existence, not that a particular physical disk is mounted; enforce mount identity separately. This is particularly important after reboot.

Label only the intended nodes for each workload; inspect existing labels and ensure there is exactly one eligible storage node as appropriate. For example, after replacing placeholders:

```bash
kubectl get nodes --show-labels
kubectl label node BACKEND_NODE hosting.example.net/spt-backend=true
kubectl label node WORKER_NODE hosting.example.net/fika-worker=true
```

These are example labels. Change them to your domain and review existing label usage. Do not move them to a different node without moving/validating the corresponding local storage. For portable storage, use an appropriate persistent volume and access model, and enforce a single-writer policy independently.

## 3. Stage the zero-replica resources

Adapt namespace, mount and image contracts, actual game endpoint and security settings. Make sure the chosen registry is reachable and that image pull permissions exist. The illustrative backend Service is internal and uses port 6969; confirm your actual configuration and transport. The Fika worker uses its own separate writable directory and lock; the image/start wrapper must acquire and hold the lock for its lifetime. Recreate prevents Deployment rollout overlap, but is not fencing against another service or a stuck process.

After offline checks and local review, server-side dry-run the namespace first if it does not exist, then create the reviewed namespace; Kubernetes requires an existing namespace for a namespaced server dry-run. Preview workloads using the server. Substitute locally reviewed manifest filenames (rather than using the illustrative files unchanged).

```bash
kubectl get nodes
kubectl get namespace spt-example
kubectl apply --dry-run=server -f reviewed-workloads.json
kubectl diff -f reviewed-workloads.json
# Only after reviewing any differences:
kubectl apply -f reviewed-workloads.json
kubectl -n spt-example get deployments,pods,services
```

If the namespace does not exist, create the reviewed namespace first. A successful server dry-run checks admission, not application runtime or disk safety. Ensure both deployments remain at zero and no unexpected writer is active.

## 4. Start one owner at a time

After final backup verification, stop all original writers and fence their launchers. Verify processes, locks and listener ownership; do not run simultaneous old and new backend instances on the same data. Deploy reviewed route changes only after the relevant service is healthy and keep players held.

```bash
kubectl -n spt-example scale deployment/spt-backend --replicas=1
kubectl -n spt-example get pods -o wide
kubectl -n spt-example logs deployment/spt-backend --tail=50
```

Check actual health, image identity, profile loading and storage ownership. Tail logs locally, avoiding publication of usernames, secrets or route configuration. If it fails, stop and investigate; no headless or player admission yet.

Once backend health and profile identity are verified, start the one independently configured headless worker using the same app versions:

```bash
kubectl -n spt-example scale deployment/fika-headless --replicas=1
kubectl -n spt-example get pods -o wide
kubectl -n spt-example logs deployment/fika-headless --tail=50
```

Verify backend registration, identity, locks and the configured headless route before admitting players. A Ready Pod does not establish correct Fika registration. Watch actual metrics and logs. Do not force a raid if headless registration or network ownership is unclear.

## 5. Acceptance gates

Use authorized test players and record results (pass/fail, UTC timestamps and redacted evidence). Require all of the following before calling the migration fully accepted:

1. Backend and headless are healthy, exactly one of each desired writer is active, and scheduler placement matches the intended storage nodes. Old writers remain stopped.
2. Test player signs in from the expected client and sees the pre-cutover profile, inventory and known progress.
3. Start a real raid (Reserve is one useful example), confirm it is hosted by the intended Fika headless instance rather than a local fallback, play, complete or extract, and return normally to the menu.
4. Confirm the backend logged and persisted the expected raid result and profile update. Check no unintended writer or second headless identity modified the save.
5. Close and reopen the player client; reconnect to the backend and verify the exact expected inventory, experience/raid count, quest or other save changes persisted correctly. Repeat a relevant second session if changing placement across nodes.
6. Check CPU, memory, disk, latency, restarts and network routes for unacceptable pressure or faults; verify other workloads were not degraded. Re-enable background launchers only if redesigned to respect single ownership.

A completed raid and a profile-write event without step 5 are partial acceptance, not end-to-end proof. A same-node success is not proof of a cross-node headless route, failover, or shared-runtime operation.

## 6. Rollback

If there are failures, block new players and wait for any raid to finish; stop headless before stopping the backend. Scale only the exact reviewed game deployments to zero. Verify Kubernetes Pods/processes are terminated, listeners released, locks no longer held, and old launchers still fenced. Retain diagnostics and state securely: writes made in K3s may be newer than the initial backup. Do not replace new valid saves with older backups automatically. Review and recover verified data only as needed. Restore prior route definitions and start the original compatible backend against the correct canonical state, then the original headless worker. Verify health, registration, routing and a full raid/save/reopen test. Keep a migration record and any reviewed backups.
