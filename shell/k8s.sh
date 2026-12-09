# Kubernetes / Talos helpers, sourced by both bashrc and zshrc.

alias k=kubectl
alias kctx=kubectx
alias kns=kubens
alias t=talosctl

alias kgp='kubectl get pods'
alias kgpa='kubectl get pods -A'
alias kgs='kubectl get svc'
alias kgn='kubectl get nodes -o wide'
alias kd='kubectl describe'
alias kl='kubectl logs -f'
alias kex='kubectl exec -it'
alias kaf='kubectl apply -f'
alias fgk='flux get kustomizations -A'
alias fgh='flux get helmreleases -A'

# Each lab environment is a directory with its own kubeconfig and talosconfig:
#   $LAB_DIR/<env>/{kubeconfig,talosconfig}
# By default kubectl, flux, helm, k9s and talosctl use the config in the current
# directory, so a command talks to the cluster whose directory you're in.
# Anywhere else they fail rather than reach a cluster you didn't mean.
export KUBECONFIG=./kubeconfig
export TALOSCONFIG=./talosconfig

# `lab <env>` pins this shell to one environment, wherever you cd, until
# `lab off` goes back to the current directory's config.
# `lab` with no args shows what's active.
export LAB_DIR="${LAB_DIR:-$HOME/homelab-deployments}"

lab() {
  case "${1:-}" in
    "")
      echo "KUBECONFIG=${KUBECONFIG:-<unset>}"
      echo "TALOSCONFIG=${TALOSCONFIG:-<unset>}"
      echo "available: $(cd "$LAB_DIR" 2>/dev/null && ls -d */ 2>/dev/null | tr -d / | tr '\n' ' ')"
      return
      ;;
    off)
      export KUBECONFIG=./kubeconfig TALOSCONFIG=./talosconfig
      return
      ;;
  esac

  local dir="$LAB_DIR/$1"
  if [ ! -d "$dir" ]; then
    echo "lab: no such environment: $dir" >&2
    return 1
  fi
  if [ -f "$dir/kubeconfig" ]; then
    export KUBECONFIG="$dir/kubeconfig"
  else
    unset KUBECONFIG
    echo "lab: $1 has no kubeconfig" >&2
  fi
  if [ -f "$dir/talosconfig" ]; then
    export TALOSCONFIG="$dir/talosconfig"
  else
    unset TALOSCONFIG
  fi
}
