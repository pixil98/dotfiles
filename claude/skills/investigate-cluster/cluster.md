# Investigating a running cluster

## First, which cluster

Check what you're pointed at before drawing any conclusion: `kubectl config current-context`, and the context in the talosconfig. `KUBECONFIG` and `TALOSCONFIG` may be relative paths such as `./kubeconfig`, so the cluster depends on the current directory. A `cd` can switch clusters or leave you with none.

## Start narrow

Begin with three to five reads aimed at the reported object: describe, events, and recent and previous logs. Widen to its namespace, its node, or the whole cluster only when those don't explain it.

## Read only

Reads that can't print secrets run without a prompt, including when piped through grep, head, tail, wc, sort, uniq, cut, column, tr, or jq. To keep it that way, write them plainly: no `$` variables, no redirects except to `/dev/null`, no wrappers such as `timeout` or `xargs`, and no `--kubeconfig`, `--server`, or `--as`. Don't use `-f` or `--watch`, because the command never returns.

Bound every command with its own flags: `--tail=500` with `--since=1h` or `--since-time` on `kubectl logs`, `--tail 200` on `talosctl logs`, and `--wait-timeout 1m` on `talosctl health`, which otherwise waits up to 20 minutes.

Ask before anything that changes state, even when it looks harmless:

- kubectl: apply, edit, patch, delete, scale, rollout restart, cordon, drain, label, annotate, exec, debug, cp
- flux: reconcile, suspend, resume
- helm: install, upgrade, rollback, uninstall
- talosctl: apply-config, edit, patch, upgrade, reboot, reset, `service <id> restart`

## Secrets

Don't read secret values. `kubectl describe secret` shows keys and sizes, which is usually enough. Don't dump `kubectl get secret -o yaml`, `helm get values`, `helm get manifest`, or `talosctl get machineconfig`, which can all contain credentials. If the value matters, say which key and let the user check it.

## Evidence expires, so collect it first

- Events last an hour by default. Get them early: `kubectl events --for pod/NAME -n NS`, or `kubectl events -A`.
- `kubectl logs --previous` only has the last terminated container. Once a pod is replaced, its logs are gone.
- `kubectl top` shows usage right now, so it only tells you something while the problem is happening.
- Restart counts, pod ages, and `lastState` in describe output tell you when it started. Line that up with Flux revisions and `helm history`.
- Node level: `talosctl dmesg -n NODE`, `talosctl logs kubelet -n NODE`, `talosctl health`.

## What's declared versus what's running

With GitOps, three things can disagree: git, what Flux last applied, and the live objects.

- `flux get all -A` shows suspended or failing objects and the revision each one applied. While a Kustomization is suspended or failing, git changes don't reach the cluster.
- Check that the applied revision is the commit you're reading.
- `helm history -n NS RELEASE` shows failed upgrades and releases stuck in a pending state, which block the next upgrade.
- Live objects can differ from both because of manual edits, other controllers, or mutating webhooks. Compare the live object with the manifest rather than assuming they match.

## Traps

- Running isn't serving. Check readiness, the Service's EndpointSlices, and the actual request path.
- CrashLoopBackOff, OOMKilled, Pending, and ImagePullBackOff are symptoms, not causes. The cause is in describe output, events, previous logs, or the node.
- When a problem moves between pods or nodes, suspect what they share: the node, DNS, the CNI, storage, an upstream dependency, or a change applied to all of them.
- For reach, look at other workloads, namespaces, and nodes with the same config, image, chart, or template, not just the one reported.
