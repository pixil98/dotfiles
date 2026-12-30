#!/usr/bin/env python3
"""PreToolUse hook registered by the investigate-cluster skill.

For each Bash command it answers one of:
- ask:   a kubectl, helm, flux, or talosctl command that isn't a known read,
         or a read that can print secret values.
- allow: every part of the command is a cluster read that can't print secrets,
         optionally piped through simple filters (grep, head, jq, ...).
- nothing: the normal permission flow decides.

It reads command text, so it catches the forms Claude normally writes, not
every way of running these tools. It allows only what it fully recognizes and
leaves anything unusual to the normal flow. A read-only kubeconfig is the real
boundary. It assumes secrets live in Secrets and Talos's secret resources; the
skill reports any it finds stored elsewhere.
"""

import json
import os
import re
import shlex
import sys

ASK = "ask"
ALLOW = "allow"

# Subcommands that only read. None means any arguments are fine; a set lists
# the second-level subcommands that are reads.
READS = {
    "kubectl": {
        "get": None, "describe": None, "logs": None, "events": None,
        "top": None, "explain": None, "api-resources": None,
        "api-versions": None, "version": None, "cluster-info": None,
        "diff": None, "wait": None,
        "auth": {"can-i", "whoami"},
        "config": {"current-context", "get-contexts", "get-clusters",
                   "get-users", "view"},
        "rollout": {"status", "history"},
    },
    "helm": {
        "list": None, "ls": None, "status": None, "history": None,
        "hist": None, "show": None, "search": None, "version": None,
        "template": None, "lint": None,
        "get": {"notes", "metadata"},
        "repo": {"list", "ls"},
        "dependency": {"list", "ls"}, "dep": {"list", "ls"},
        "plugin": {"list", "ls"},
    },
    "flux": {
        "get": None, "events": None, "logs": None, "tree": None,
        "trace": None, "stats": None, "check": None, "diff": None,
        "version": None, "export": None, "build": None,
    },
    "talosctl": {
        "health": None, "logs": None, "dmesg": None, "version": None,
        "containers": None, "stats": None, "memory": None,
        "processes": None, "ps": None, "mounts": None, "netstat": None,
        "list": None, "ls": None, "time": None, "events": None,
        "usage": None, "du": None, "disks": None, "get": None,
        "service": None, "services": None,
        "etcd": {"status", "members"},
        "config": {"info", "contexts"},
    },
}

# Reads that still go through the normal flow: they render local files, run
# local programs, write files, or print whole objects including secrets.
NOT_APPROVED = {
    ("kubectl", "diff"), ("kubectl", "cluster-info"),
    ("helm", "template"), ("helm", "lint"),
    ("flux", "diff"), ("flux", "export"), ("flux", "build"),
    ("talosctl", "config"),
}

# Talos keeps secrets as resources, and not all of their names say so. Only
# these resource types are approved for `talosctl get`; others prompt.
TALOS_APPROVED_RESOURCES = {
    "member", "machinestatus", "service", "staticpod", "staticpodstatus",
    "address", "nodeaddress", "link", "route", "hostname", "resolver",
    "timeserver", "extension", "extensionstatus", "discoveredvolume",
    "volumestatus", "systeminformation", "nodename", "rd",
    "resourcedefinition",
}
# Flags that point a read at another server or other credentials. A read
# with one could send your token elsewhere, or load a kubeconfig whose exec
# plugin runs a program, so it isn't approved.
KUBE_CONNECTION_FLAGS = {"-s", "--server", "--kubeconfig", "--token",
                         "--username", "--password", "--certificate-authority",
                         "--client-certificate", "--client-key",
                         "--insecure-skip-tls-verify", "--tls-server-name",
                         "--as", "--as-group", "--as-uid"}
CONNECTION_FLAGS = {
    "kubectl": KUBE_CONNECTION_FLAGS,
    "flux": KUBE_CONNECTION_FLAGS,
    "helm": {"--kube-apiserver", "--kube-token", "--kubeconfig",
             "--kube-ca-file", "--kube-insecure-skip-tls-verify",
             "--kube-tls-server-name", "--kube-as-user", "--kube-as-group"},
    "talosctl": set(),
}

TALOS_MACHINE_CONFIG = {"mc", "mcs", "machineconfig", "machineconfigs"}
TALOS_SECRET_HINTS = ("secret", "cert", "key", "salt", "token", "identit")
SERVICE_ACTIONS = {"start", "stop", "restart"}

# Flags whose value is a separate word, so the value isn't read as a
# subcommand. Missing one fails safe: its value isn't a known read.
VALUE_FLAGS = {
    "kubectl": {"-n", "--namespace", "--context", "--kubeconfig", "--cluster",
                "--user", "-s", "--server", "--token", "--as", "--as-group",
                "--request-timeout", "--cache-dir", "-o", "--output", "-l",
                "--selector", "--field-selector", "-c", "--container",
                "--sort-by", "--since", "--tail", "--template", "-f",
                "--filename", "--for", "--timeout"},
    "helm": {"-n", "--namespace", "--kube-context", "--kubeconfig",
             "--registry-config", "--repository-config", "--repository-cache",
             "-o", "--output", "--max", "--revision", "--version", "-f",
             "--values", "--set"},
    "flux": {"-n", "--namespace", "--context", "--kubeconfig", "--timeout",
             "--kind", "--path"},
    "talosctl": {"-n", "--nodes", "-e", "--endpoints", "--talosconfig",
                 "--context", "--cluster", "-o", "--output", "--namespace",
                 "--tail"},
}

# Filters a cluster read can be piped through and still be approved:
# (flags that take values, flags that read or write files or run programs,
# most positional arguments before they would be read as file names).
GREP = ({"-e": 1, "--regexp": 1, "-m": 1, "--max-count": 1, "-A": 1,
         "-B": 1, "-C": 1, "--after-context": 1, "--before-context": 1,
         "--context": 1},
        {"-f", "--file", "-r", "-R", "--recursive",
         "--dereference-recursive", "-d", "--directories", "--include",
         "--exclude", "--exclude-dir", "--exclude-from"},
        1)
LINES = ({"-n": 1, "-c": 1, "--lines": 1, "--bytes": 1}, set(), 0)
FILTERS = {
    "grep": GREP, "egrep": GREP, "fgrep": GREP,
    "head": LINES, "tail": LINES,
    "wc": ({}, set(), 0),
    "sort": ({"-k": 1, "--key": 1, "-t": 1, "--field-separator": 1},
             {"-o", "--output", "-T", "--temporary-directory",
              "--compress-program", "--files0-from"},
             0),
    "uniq": ({"-f": 1, "-s": 1, "-w": 1, "--skip-fields": 1,
              "--skip-chars": 1, "--check-chars": 1}, set(), 0),
    "cut": ({"-d": 1, "-f": 1, "-c": 1, "-b": 1, "--delimiter": 1,
             "--fields": 1, "--characters": 1, "--bytes": 1}, set(), 0),
    "column": ({"-s": 1, "-c": 1, "-o": 1}, set(), 0),
    "tr": ({}, set(), 2),
    "jq": ({"--indent": 1, "--arg": 2, "--argjson": 2},
           {"-f", "--from-file", "--rawfile", "--slurpfile", "--args",
            "--jsonargs", "-L"},
           1),
}
GREP_PATTERN_FLAGS = {"-e", "--regexp"}
# jq builtins that read the environment or other files.
JQ_OUTSIDE_INPUT = re.compile(r"\b(env|import|include)\b")

SEPARATOR_CHARS = set(";&|()<>")
APPROVED_OPERATORS = {"|", "&&", "||", ";"}
SHELLS = {"sh", "bash", "zsh", "dash"}
# Runs its arguments as a shell command, like sh -c.
EVAL = "eval"
# Commands that run another command given later in their arguments.
WRAPPERS = {"sudo", "env", "timeout", "nice", "nohup", "time", "command",
            "exec", "xargs", "watch", "find"}
KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!", "{",
            "}"}

ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
SHELL_COMMAND_FLAG = re.compile(r"^-[a-z]*c[a-z]*$")
SECRET_RESOURCE = re.compile(r"(^|[,/])secrets?($|[,/.])", re.IGNORECASE)
# kubectl flags that name resources from files, which may include Secrets.
FILE_FLAGS = {"-f", "--filename", "-k", "--kustomize"}
MENTIONS_TOOL = re.compile(r"\b(kubectl|helm|flux|talosctl)\b")
# Redirects that discard output, which are safe to approve.
DISCARDED_OUTPUT = re.compile(
    r"(?<!\S)(?:[12]?>|&>)\s*/dev/null(?!\S)|(?<!\S)2>&1(?!\S)")
# Characters that make the shell do more than run the words as written.
SHELL_EXPANSION = set("$`\n\r")
MAX_DEPTH = 3

NOT_A_READ = "isn't on the investigate-cluster skill's list of read-only commands"
PRINTS_SECRETS = "can print secret values"
APPROVED = "cluster read that can't print secrets"


def decide(command):
    """Return (ASK or ALLOW, reason), or None to leave it to the normal flow."""
    if not MENTIONS_TOOL.search(command):
        return None
    reason = needs_asking(command)
    if reason:
        return ASK, reason
    if approvable(command):
        return ALLOW, APPROVED
    return None


# --- Asking -----------------------------------------------------------------

def needs_asking(command, depth=0):
    """Return why the command needs the user's OK, or None."""
    if depth > MAX_DEPTH or not MENTIONS_TOOL.search(command):
        return None
    try:
        # Treat command substitution and newlines as command boundaries.
        text = (command.replace("`", " ; ").replace("$(", " ; ")
                .replace("\n", " ; "))
        tokens = split_words(text)
    except ValueError:
        return "couldn't parse a command that mentions a cluster tool"
    segment = []
    for token in tokens + [";"]:
        if token and set(token) <= SEPARATOR_CHARS:
            reason = segment and check_segment(segment, depth)
            if reason:
                return reason
            segment = []
        else:
            segment.append(token)
    return None


def check_segment(segment, depth):
    i = 0
    while i < len(segment) and (ASSIGNMENT.match(segment[i])
                                or segment[i] in KEYWORDS):
        i += 1
    if i == len(segment):
        return None
    word = os.path.basename(segment[i])
    if word in READS:
        return check_tool(word, segment[i + 1:])
    if word == EVAL:
        return needs_asking(" ".join(segment[i + 1:]), depth + 1)
    if word in SHELLS:
        for j in range(i + 1, len(segment) - 1):
            if SHELL_COMMAND_FLAG.match(segment[j]):
                return needs_asking(segment[j + 1], depth + 1)
        return None
    if word in WRAPPERS:
        for j in range(i + 1, len(segment)):
            inner = os.path.basename(segment[j])
            if inner in READS or inner in SHELLS:
                return check_segment(segment[j:], depth)
    return None


def check_tool(tool, args):
    """Return why this cluster command needs the user's OK, or None."""
    positional = tool_positionals(tool, args)
    if not positional:
        return None  # bare tool or flags only: help or version output
    sub = positional[0]
    reads = READS[tool]
    if sub not in reads:
        return f"`{tool} {sub}` {NOT_A_READ}"
    second_level = reads[sub]
    if second_level is not None:
        if len(positional) < 2 or positional[1] not in second_level:
            shown = " ".join([tool] + positional[:2])
            return f"`{shown}` {NOT_A_READ}"

    if tool == "kubectl":
        mentions_secret = names_from_files(args) or any(
            SECRET_RESOURCE.search(a) for a in args)
        if sub == "get" and mentions_secret and prints_object(args):
            return f"`kubectl get` on secrets {PRINTS_SECRETS}"
        if mentions_secret and verbose(args):
            return f"verbose kubectl on secrets {PRINTS_SECRETS}"
        if sub == "config" and raw(args):
            return f"`kubectl config view --raw` {PRINTS_SECRETS}"
    if tool == "talosctl" and sub == "get" and (
            any(hint in a.lower() for a in args for hint in TALOS_SECRET_HINTS)
            or any(p.lower() in TALOS_MACHINE_CONFIG for p in positional[1:])):
        return f"`talosctl get` on machine config or secrets {PRINTS_SECRETS}"
    if tool == "talosctl" and sub in ("service", "services") and any(
            p in SERVICE_ACTIONS for p in positional[1:]):
        return f"`talosctl {sub}` with an action changes node state"
    if tool == "helm" and sub == "status" and (
            structured_output(args) or "--debug" in args):
        return f"`helm status` as JSON or YAML {PRINTS_SECRETS}"
    if tool == "talosctl" and sub == "health" and any(
            a.startswith("--run-e2e") for a in args):
        return "`talosctl health --run-e2e` runs tests against the cluster"
    return None


def tool_positionals(tool, args):
    positional = []
    skip_value = False
    for arg in args:
        if skip_value:
            skip_value = False
        elif arg.startswith("-"):
            skip_value = arg in VALUE_FLAGS[tool]
        else:
            positional.append(arg)
    return positional


def prints_object(args):
    return raw(args) or verbose(args) or any(
        a.startswith(("-o", "--output", "--template")) for a in args)


def output_values(args):
    """Yield the value of each -o or --output flag."""
    for i, arg in enumerate(args):
        if arg in ("-o", "--output"):
            yield args[i + 1] if i + 1 < len(args) else ""
        elif arg.startswith("--output="):
            yield arg.split("=", 1)[1]
        elif arg.startswith("-o") and len(arg) > 2:
            yield arg[2:].lstrip("=")


def structured_output(args):
    # helm status -o json|yaml prints the whole release: values and manifest.
    return any(v.lower() != "table" for v in output_values(args))


def raw(args):
    return any(a.startswith("--raw") for a in args)


def names_from_files(args):
    """True if kubectl args name resources from files, which may hold Secrets."""
    for arg in args:
        if arg.startswith("--"):
            flags = [arg.split("=", 1)[0]]
        elif arg.startswith("-"):
            flags, _ = short_flags(arg, VALUE_FLAGS["kubectl"])
        else:
            continue
        if FILE_FLAGS.intersection(flags):
            return True
    return False


def verbose(args):
    # kubectl -v=6 and up logs whole API responses.
    return any(a.startswith("-v") or a.startswith("--v=") or a == "--v"
               for a in args)


# --- Approving --------------------------------------------------------------

def approvable(command):
    """True if every part of the command is a recognized, secret-free read."""
    text = DISCARDED_OUTPUT.sub(" ", command)
    if SHELL_EXPANSION & set(text):
        return False
    try:
        tokens = split_words(text)
    except ValueError:
        return False
    saw_cluster_read = False
    segment = []
    for token in tokens + [";"]:
        if token and set(token) <= SEPARATOR_CHARS:
            if token not in APPROVED_OPERATORS or not segment:
                return False
            kind = approved_segment(segment)
            if kind is None:
                return False
            saw_cluster_read = saw_cluster_read or kind == "cluster"
            segment = []
        else:
            segment.append(token)
    return saw_cluster_read


def approved_segment(segment):
    """Return "cluster" or "filter" if the segment is approvable, else None."""
    # No leading VAR=value: KUBECONFIG=./x could load any kubeconfig. Bare
    # command names only: ./kubectl could be any program.
    word, args = segment[0], segment[1:]
    if word in READS:
        return "cluster" if approved_read(word, args) else None
    if word in FILTERS:
        return "filter" if approved_filter(word, args) else None
    return None


def approved_read(tool, args):
    if check_tool(tool, args) is not None:
        return False
    positional = tool_positionals(tool, args)
    if not positional or (tool, positional[0]) in NOT_APPROVED:
        return False
    if any(a.split("=", 1)[0] in CONNECTION_FLAGS[tool] for a in args):
        return False
    if any(v.split("=", 1)[0].endswith("file") for v in output_values(args)):
        return False  # -o go-template-file and the like render a local file
    sub = positional[0]
    if tool == "kubectl" and (verbose(args) or raw(args)):
        return False
    if tool == "talosctl" and sub == "get":
        resources = positional[1:2]
        return bool(resources) and all(
            singular(r) in TALOS_APPROVED_RESOURCES for r in resources)
    return True


def singular(name):
    name = name.lower()
    for suffix in ("ses", "es", "s"):
        if name.endswith(suffix) and name[:-len(suffix)] in TALOS_APPROVED_RESOURCES:
            return name[:-len(suffix)]
    return name


def approved_filter(word, args):
    value_flags, forbidden, max_positional = FILTERS[word]
    positional = []
    used = set()
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--":
            positional.extend(args[i + 1:])
            break
        if arg.startswith("--"):
            name = arg.split("=", 1)[0]
            # GNU tools take any unambiguous prefix of a long option, so
            # --o is --output. An exact match of a known option wins.
            if name in forbidden or (name not in value_flags and any(
                    f.startswith(name) for f in forbidden)):
                return False
            used.add(name)
            if name in value_flags and "=" not in arg:
                i += value_flags[name]
        elif arg.startswith("-") and len(arg) > 1 and not arg[1:].isdigit():
            flags, takes_next = short_flags(arg, value_flags)
            if forbidden.intersection(flags):
                return False
            used.update(flags)
            if takes_next:
                i += value_flags[flags[-1]]
        elif not (arg.startswith("-") and arg[1:].isdigit()):  # head -20
            positional.append(arg)
        i += 1
    if word in ("grep", "egrep", "fgrep") and used & GREP_PATTERN_FLAGS:
        max_positional = 0
    if word == "jq" and any(JQ_OUTSIDE_INPUT.search(p) for p in positional):
        return False
    return len(positional) <= max_positional


# --- Shared -----------------------------------------------------------------

def short_flags(arg, value_flags):
    """Split a short-flag cluster such as -Rf into its flags.

    A flag that takes a value ends the cluster, since the rest of it is the
    value. Also returns whether the value is the next word instead.
    """
    flags = []
    for k, ch in enumerate(arg[1:], 1):
        flags.append("-" + ch)
        if flags[-1] in value_flags:
            return flags, k == len(arg) - 1
    return flags, False


def split_words(text):
    lexer = shlex.shlex(text, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    return list(lexer)


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
        decision = decide(data.get("tool_input", {}).get("command", ""))
    except Exception:  # never break unrelated commands on a hook bug
        decision = ((ASK, "hook error on a command that mentions a cluster tool")
                    if MENTIONS_TOOL.search(raw) else None)
    if decision:
        verdict, reason = decision
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": verdict,
            "permissionDecisionReason": "investigate-cluster: " + reason,
        }}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
