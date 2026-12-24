#!/usr/bin/env python3
"""Offline invariants for the original illustrative JSON, not a deployment validator."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent
namespace = json.loads((here / "namespace.json").read_text())
doc = json.loads((here / "workloads.json").read_text())
assert namespace["kind"] == "Namespace"
ns = namespace["metadata"]["name"]
assert ns == "spt-example"
assert doc["apiVersion"] == "v1" and doc["kind"] == "List"
items = doc["items"]
assert len(items) == 3
assert all(i["metadata"]["namespace"] == ns for i in items)
ds = {i["metadata"]["name"]: i for i in items if i["kind"] == "Deployment"}
assert set(ds) == {"spt-backend", "fika-headless"}
sources = set()
selectors = set()
for d in ds.values():
    spec = d["spec"]
    assert spec["replicas"] == 0 and spec["strategy"]["type"] == "Recreate"
    pod = spec["template"]["spec"]
    assert pod["automountServiceAccountToken"] is False
    assert not any(pod.get(k) for k in ("hostNetwork","hostPID","hostIPC"))
    assert len(pod["nodeSelector"]) == 1
    selectors.update(pod["nodeSelector"])
    assert pod["securityContext"]["runAsNonRoot"] is True
    assert pod["securityContext"]["seccompProfile"]["type"] == "RuntimeDefault"
    assert len(pod["containers"]) == 1
    c = pod["containers"][0]
    assert c["image"].startswith("registry.example.invalid/")
    assert c["securityContext"]["allowPrivilegeEscalation"] is False
    assert c["securityContext"].get("privileged", False) is False
    assert c["securityContext"]["capabilities"]["drop"] == ["ALL"]
    assert not any("hostPort" in p for p in c.get("ports", []))
    assert all(e["name"].startswith("EXAMPLE_") for e in c["env"])
    for v in pod["volumes"]:
        h = v["hostPath"]
        assert h["type"] == "Directory" and h["path"].startswith("/srv/example-spt/")
        assert h["path"] not in sources
        sources.add(h["path"])
    assert set(v["name"] for v in pod["volumes"]) == set(m["name"] for m in c["volumeMounts"])
    assert any(v["name"] == "lock" for v in pod["volumes"])
assert len(selectors) == 2
service, = [i for i in items if i["kind"] == "Service"]
sp = service["spec"]
assert sp["type"] == "ClusterIP"
assert not any(k in sp for k in ("externalIPs","loadBalancerIP","externalName"))
assert all("nodePort" not in p for p in sp["ports"])
assert sp["selector"] == ds["spt-backend"]["spec"]["selector"]["matchLabels"]
print("PASS: illustrative JSON parsed; two zero-replica Recreate deployments, separate local storage and locks, scoped security and internal service only.")
