# Public hosting documentation and OPSEC

**OUTLANDS DEV LAB · Community reference**

This guide describes reusable engineering methods, not a live topology or a complete deployment inventory. The diagrams use logical roles rather than physical server names or real addresses. A public reader should be able to reproduce the method on infrastructure they control without learning how to access ours.

## What is public versus private

| Publish | Keep in a restricted repository or approved local system |
| --- | --- |
| Architecture by logical role (controller, workload, storage, ingress, monitoring) | Actual hostname, IP, DNS name, overlay network identity, network topology, or management endpoint |
| Inert sample manifests with nonresolving image names and synthetic paths | Production manifests, exact runtime configuration, kubeconfig, registry credentials, keys and tokens |
| Generic resource and storage requirements, single-writer ownership and migration stages | Exact machine inventory, disk serials/UUIDs, mount layout, process listings, firewall and access-control rules |
| Sanitized evidence of testing, what was observed, and what remains unverified | Player identities and profiles, saves, raw output, internal logs, precise recovery locations, proprietary game content |
| Screenshots or illustrations built from synthetic fixtures | Live dashboard screenshots or exports containing real private endpoints, account identifiers, or internal system data |

A public example is not a production configuration. Learn from the examples, then supply your own legally acquired software, image digest, paths, compatibility choices, network rules and credentials privately.

## How the hosting method limits exposure

- Keep Kubernetes management interfaces and kubelet access restricted to authorized operators. A player's game route should not provide management access.
- Expose only the required game traffic through an owner-reviewed route. Default to internal Services; verify a route externally from an authorized client.
- Keep secret material out of source control. Use a restricted secret-management mechanism and narrowly scoped service identities. A Kubernetes Secret is not encryption by itself.
- Preserve a single writable owner for authoritative game state. Use retained, storage-affine volumes or separately reviewed storage; keep recovery copies access-controlled and test isolated restoration.
- Keep monitoring access authenticated and read-only for viewers. Collect only the data necessary for health and troubleshooting; do not expose unrestricted node or cluster credentials.
- Validate real gameplay, saving, and reopening on the new runtime before calling the migration complete.

## Pre-publication review

1. Start from synthetic examples, not a sanitized dump of live configuration. Use logical roles and fictional identifiers. Rebuild illustrations from those examples.
2. Review every changed file, including vector image source, link targets, filenames, embedded metadata, text, logs and generated fixtures.
3. Search for private addresses and domains, internal paths, identifiers, secret formats and proprietary assets. Review false negatives manually; a pattern scan is not a guarantee.
4. Check the proposed commit diff and existing public history. Publish only the reviewed files; do not push an entire operational checkout.
5. Verify the published branch and render the diagrams from the public repository. If sensitive material was ever committed, restrict access and rotate affected credentials; deleting a file from the latest commit alone does not erase history.

## Evidence boundaries

The hosting observations in the README are dated, limited to observed outcomes, and different from the generic examples. The public diagrams are conceptual references; they do not guarantee that a remote worker, failover, player admission, or persistence test has passed unless the accompanying validation status explicitly says so.

[Return to the hosting guide](README.md).
