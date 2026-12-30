#!/usr/bin/env python3
"""Run with: python3 -I claude/skills/investigate-cluster/scripts/cluster_guard_test.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cluster_guard  # noqa: E402
from cluster_guard import ALLOW, ASK  # noqa: E402

NORMAL = None  # the hook stays out of it

CASES = {
    # Cluster reads that can't print secrets are approved.
    "kubectl get pods": ("kubectl get pods -A", ALLOW),
    "kubectl flags before subcommand": ("kubectl -n web --context a describe pod x", ALLOW),
    "kubectl logs previous": ("kubectl logs x -n web --previous", ALLOW),
    "kubectl logs bounded": ("kubectl logs x -n web --tail=500 --since=1h", ALLOW),
    "kubectl logs since time": ("kubectl logs x -n web --since-time=2026-01-01T00:00:00Z --tail=500", ALLOW),
    "kubectl request timeout": ("kubectl get pods -A --request-timeout=30s", ALLOW),
    "kubectl top": ("kubectl top pods -n web", ALLOW),
    "kubectl events": ("kubectl events --for pod/x -n web", ALLOW),
    "kubectl get configmap yaml": ("kubectl get cm x -o yaml", ALLOW),
    "kubectl list secret names": ("kubectl get secrets -n web", ALLOW),
    "kubectl describe secret": ("kubectl describe secret x -n web", ALLOW),
    "kubectl jsonpath": ("kubectl get pods -o jsonpath='{.items[*].metadata.name}'", ALLOW),
    "kubectl rollout status": ("kubectl rollout status deploy/x -n web", ALLOW),
    "kubectl config current context": ("kubectl config current-context", ALLOW),
    "kubectl config view redacted": ("kubectl config view --minify", ALLOW),
    "kubectl context": ("kubectl get nodes --context b", ALLOW),
    "two reads": ("kubectl get pods -A && kubectl get svc -A", ALLOW),
    "flux get": ("flux get kustomizations -A", ALLOW),
    "flux events": ("flux events --for Kustomization/x", ALLOW),
    "helm history": ("helm history x -n web", ALLOW),
    "helm get notes": ("helm get notes x -n web", ALLOW),
    "talosctl logs": ("talosctl logs kubelet -n a", ALLOW),
    "talosctl logs bounded": ("talosctl logs kubelet -n a --tail 200", ALLOW),
    "talosctl flags first": ("talosctl -n a dmesg", ALLOW),
    "talosctl list services": ("talosctl services -n a", ALLOW),
    "talosctl service status": ("talosctl service kubelet status -n a", ALLOW),
    "talosctl get members": ("talosctl get members -n a", ALLOW),
    "talosctl get addresses": ("talosctl get addresses -n a -o yaml", ALLOW),
    "talosctl etcd members": ("talosctl etcd members -n a", ALLOW),

    # Filters keep the approval.
    "pipe to grep": ("kubectl get pods -A | grep -v Running", ALLOW),
    "grep with context": ("kubectl logs x | grep -A 3 -i error", ALLOW),
    "grep -e": ("kubectl get pods | grep -e a -e b", ALLOW),
    "pipe chain": ("kubectl get pods -A | grep -v Running | wc -l", ALLOW),
    "tail count": ("kubectl events -A | tail -20", ALLOW),
    "head -n": ("kubectl logs x --previous | head -n 50", ALLOW),
    "sort keys": ("kubectl get pods -A | sort -k 4 -rn", ALLOW),
    "jq filter": ("kubectl get pods -o json | jq -r '.items[] | select(.status.phase != \"Running\") | .metadata.name'", ALLOW),
    "stderr to stdout": ("kubectl logs x 2>&1 | tail -5", ALLOW),
    "stderr discarded": ("kubectl get pods 2>/dev/null", ALLOW),
    "sort full long option": ("kubectl get pods | sort --key=2", ALLOW),
    "grep flag cluster": ("kubectl logs x | grep -iA 3 error", ALLOW),

    # Reads the hook leaves to the normal flow.
    "bare tool": ("kubectl", NORMAL),
    "redirect to file": ("kubectl get pods -o yaml > pods.yaml", NORMAL),
    "append to file": ("kubectl get pods >> out.txt", NORMAL),
    "variable": ("kubectl get pods -n $NS", NORMAL),
    "multi-line": ("kubectl get pods\nkubectl get svc", NORMAL),
    "background": ("kubectl get pods &", NORMAL),
    "trailing operator": ("kubectl get pods &&", NORMAL),
    "other assignment": ("FOO=1 kubectl get pods", NORMAL),
    "kubeconfig assignment": ("KUBECONFIG=./b kubectl get nodes", NORMAL),
    "kubeconfig flag": ("kubectl get pods --kubeconfig ./b", NORMAL),
    "another server": ("kubectl get pods --server=https://a.test", NORMAL),
    "another token": ("kubectl get pods --token x", NORMAL),
    "impersonation": ("kubectl get pods --as system:admin", NORMAL),
    "flux another server": ("flux get all -s https://a.test", NORMAL),
    "helm another server": ("helm list --kube-apiserver https://a.test", NORMAL),
    "jq env": ("kubectl get pods -o json | jq -n env", NORMAL),
    "jq import": ("kubectl get pods -o json | jq 'import \"a\" as a; .'", NORMAL),
    "local binary": ("./kubectl get pods", NORMAL),
    "absolute path": ("/usr/local/bin/kubectl get pods", NORMAL),
    "read then other command": ("kubectl get pods && rm -rf build", NORMAL),
    "read then echo": ("kubectl get pods; echo done", NORMAL),
    "grep with a file": ("kubectl get pods | grep x /etc/hosts", NORMAL),
    "grep recursive": ("kubectl get pods | grep -rn x", NORMAL),
    "grep -e with a file": ("kubectl get pods | grep -e x notes.txt", NORMAL),
    "sort writes a file": ("kubectl get pods | sort -o out.txt", NORMAL),
    "sort writes a file in a flag cluster": ("kubectl get pods | sort -ro out.txt", NORMAL),
    "sort abbreviated output": ("kubectl get pods | sort --o=out.txt", NORMAL),
    "sort abbreviated compress program": ("kubectl get pods | sort -S1K --compress-prog=sh", NORMAL),
    "grep abbreviated recursive": ("kubectl get pods | grep --rec x", NORMAL),
    "jq from a file": ("kubectl get pods -o json | jq -f prog.jq", NORMAL),
    "head of a file": ("kubectl get pods | head notes.txt", NORMAL),
    "awk not a filter": ("kubectl get pods | awk '{print $1}'", NORMAL),
    "watch wrapper": ("watch -n 5 kubectl get pods", NORMAL),
    "timeout wrapper": ("timeout 30 kubectl get pods", NORMAL),
    "kubectl raw": ("kubectl get --raw /healthz", NORMAL),
    "kubectl verbose": ("kubectl get pods -v=9", NORMAL),
    "kubectl go template file": ("kubectl get pods -o go-template-file=a.tmpl", NORMAL),
    "kubectl jsonpath file": ("kubectl get pods -ojsonpath-file=a.txt", NORMAL),
    "kubectl diff": ("kubectl diff -f x.yaml", NORMAL),
    "kubectl cluster-info dump": ("kubectl cluster-info dump", NORMAL),
    "helm template": ("helm template x ./chart", NORMAL),
    "flux diff": ("flux diff kustomization x --path ./k8s", NORMAL),
    "flux export": ("flux export hr x", NORMAL),
    "talosctl get unknown resource": ("talosctl get kubeletspecs -n a", NORMAL),
    "talosctl get no resource": ("talosctl get -n a", NORMAL),
    "tool named as an argument": ("grep -rn kubectl docs/", NORMAL),
    "tool in a path": ("go test ./flux/...", NORMAL),
    "unrelated command": ("git log --oneline", NORMAL),

    # State changes ask.
    "kubectl delete": ("kubectl delete pod x -n web", ASK),
    "kubectl delete flags first": ("kubectl -n web delete pod x", ASK),
    "kubectl rollout restart": ("kubectl rollout restart deploy/x", ASK),
    "kubectl exec": ("kubectl exec -it x -- sh", ASK),
    "kubectl apply heredoc": ("kubectl apply -f - <<EOF\nkind: Pod\nEOF", ASK),
    "kubectl config use context": ("kubectl config use-context b", ASK),
    "kubectl auth reconcile": ("kubectl auth reconcile -f x.yaml", ASK),
    "unknown plugin": ("kubectl foo bar", ASK),
    "flux reconcile": ("flux reconcile kustomization x --with-source", ASK),
    "flux suspend": ("flux suspend hr x", ASK),
    "helm upgrade": ("helm upgrade x ./chart -n web", ASK),
    "helm rollback": ("helm rollback x 3", ASK),
    "talosctl reboot": ("talosctl reboot -n a", ASK),
    "talosctl service restart": ("talosctl service kubelet restart -n a", ASK),
    "talosctl etcd defrag": ("talosctl etcd defrag -n a", ASK),
    "talosctl etcd snapshot": ("talosctl etcd snapshot db.snapshot -n a", ASK),
    "talosctl read": ("talosctl read /etc/os-release -n a", ASK),
    "talosctl cat": ("talosctl cat /etc/os-release -n a", ASK),
    "talosctl health e2e": ("talosctl health --run-e2e", ASK),
    "talosctl health": ("talosctl health --wait-timeout 30s", ALLOW),

    # Reads that print secret values ask.
    "kubectl get secret yaml": ("kubectl get secret x -n web -o yaml", ASK),
    "kubectl get secret jsonpath": ("kubectl get secrets/x -ojsonpath='{.data}'", ASK),
    "kubectl get secret template": ("kubectl get secret x --template '{{.data}}'", ASK),
    "kubectl get secret in a list": ("kubectl get cm,secret -o yaml", ASK),
    "kubectl get secret piped": ("kubectl get secret x -o yaml | grep -v data", ASK),
    "kubectl get raw secret": ("kubectl get --raw /api/v1/namespaces/a/secrets/x", ASK),
    "kubectl get raw= secret": ("kubectl get --raw=/api/v1/namespaces/a/secrets/x", ASK),
    "kubectl get secret quoted": ("kubectl get 'sec''ret' x -o yaml", ASK),
    "kubectl get Secret": ("kubectl get Secret x -o json", ASK),
    "kubectl verbose on secret": ("kubectl describe secret x -v=9", ASK),
    "kubectl config raw": ("kubectl config view --raw", ASK),
    "kubectl config raw with a value": ("kubectl config view --raw=true", ASK),
    "kubectl get by file": ("kubectl get -f ./k8s/ -o yaml", ASK),
    "kubectl get by file jsonpath": ("kubectl get -f x.yaml -o jsonpath='{.data}'", ASK),
    "kubectl get by long file flag": ("kubectl get --filename=./k8s -o json", ASK),
    "kubectl get by file in a flag cluster": ("kubectl get -Rf ./k8s -o yaml", ASK),
    "kubectl get by kustomize": ("kubectl get -k ./overlay -o yaml", ASK),
    "kubectl get by file as a table": ("kubectl get -f ./k8s/", ALLOW),
    "kubectl namespace in a flag cluster": ("kubectl get pods -nkube-system -o yaml", ALLOW),
    "helm status yaml": ("helm status x -n web -o yaml", ASK),
    "helm status json equals": ("helm status x --output=json", ASK),
    "helm status json attached": ("helm status x -ojson", ASK),
    "helm status debug": ("helm status x --debug", ASK),
    "helm status table": ("helm status x -o table", ALLOW),
    "helm status": ("helm status x -n web", ALLOW),
    "helm get values": ("helm get values x -n web", ASK),
    "helm get manifest": ("helm get manifest x", ASK),
    "talosctl machine config": ("talosctl get mc -n a -o yaml", ASK),
    "talosctl secrets namespace": ("talosctl get --namespace secrets -n a", ASK),
    "talosctl secret resource": ("talosctl get osrootsecrets -n a", ASK),
    "talosctl certificate resource": ("talosctl get kubernetescerts -n a", ASK),

    # Ways of hiding a command still ask.
    "after a read": ("kubectl get pods && kubectl delete pod x", ASK),
    "after a semicolon": ("echo hi; helm uninstall x", ASK),
    "xargs": ("kubectl get pods -o name | xargs kubectl delete", ASK),
    "xargs with flags": ("kubectl get pods -o name | xargs -I{} kubectl delete {}", ASK),
    "sh -c": ("sh -c 'kubectl delete pod x'", ASK),
    "eval": ("eval \"kubectl delete pod x\"", ASK),
    "bash -lc": ("bash -lc \"flux reconcile ks x\"", ASK),
    "timeout": ("timeout 30 kubectl drain node-a", ASK),
    "env assignment": ("KUBECONFIG=b kubectl delete ns x", ASK),
    "absolute path delete": ("/usr/local/bin/kubectl delete pod x", ASK),
    "command substitution": ("echo $(kubectl delete pod x)", ASK),
    "backticks": ("echo `kubectl delete pod x`", ASK),
    "loop": ("for p in a b; do kubectl delete pod $p; done", ASK),
    "find exec": ("find . -name '*.yaml' -exec kubectl apply -f {} \\;", ASK),
    "unbalanced quote": ("kubectl get pods 'oops", ASK),
}


class DecideTest(unittest.TestCase):
    def test_decide(self):
        for name, (command, want) in CASES.items():
            with self.subTest(name):
                decision = cluster_guard.decide(command)
                got = decision[0] if decision else NORMAL
                self.assertEqual(want, got, f"{command!r} -> {decision!r}")


if __name__ == "__main__":
    unittest.main()
