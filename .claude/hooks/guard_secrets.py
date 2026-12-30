#!/usr/bin/env python3
"""PreToolUse hook — keeps credentials out of Claude's context.

Blocks (exit 2; the reason is sent back to Claude so it can adjust):
  1. Read/Edit/Write of secret FILES (.env, *.pem, credentials.json, .git/config, ...)
  2. Read of ANY file whose content contains a secret-like VALUE -> redirect to a
     redacted read:  python3 security/scripts/redact.py <file>
  3. Grep/Glob targeting secret files; unrestricted Grep over non-ignored secret files;
     Grep in content mode whose matching lines contain secret-like values
  4. Bash that reads secret files, reads files containing secrets without the redactor,
     dumps the environment, prints cloud/secret-manager credentials, shows git remotes/
     config/patches/history unredacted, encodes secret-ish data, or uses the network

Settings deny-rules only cover built-in tools; this hook is the dependable layer.
It fails CLOSED. Every decision is appended to security-reports/.audit/trail.jsonl.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

PROJECT = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
sys.path.insert(0, os.path.join(PROJECT, "security", "scripts"))
try:
    from secret_patterns import command_mentions_secret_path, find_secrets, is_secret_path, redact
except Exception as exc:  # fail closed if the kit is broken
    print(f"guard_secrets: cannot load secret_patterns ({exc}); blocking for safety.", file=sys.stderr)
    sys.exit(2)

MAX_SCAN_BYTES = 2_000_000
KIT_FILES = ("security/scripts/secret_patterns.py", "security/scripts/redact.py")

REDACT_PIPE = re.compile(r"\|\s*python3?\s+(\./)?security/scripts/redact\.py\s*$")
# A trailing "| redact.py" only protects the LAST pipeline, and an allowlisted kit command followed by a
# newline would smuggle a second command past every check. Treat either as unredacted / not allowlisted.
CMD_SEPARATOR = re.compile(r"[;\n\r`]|&&|\|\||\$\(|(?<![|>&])&(?![>&])")
SAFE_KIT_CMDS = [
    re.compile(r"^\s*(bash|sh)\s+(\./)?security/scripts/(run_scanners|selftest)\.sh(\s+[\w./=-]+)*\s*$"),
    re.compile(r"^\s*python3?\s+(\./)?security/scripts/(redact|secret_to_env)\.py\s+[^;&|`$<>(){}]+$"),
    re.compile(r"^\s*python3?\s+(\./)?security/scripts/(findings_to_sarif|compare_findings|scan_unicode|make_lock)\.py(\s+[\w./=-]+)*\s*$"),
]
# commands run at command position (start, or after ; && || | ( $( `)
CMD_POS = r"(?:^|[;&|(`\n\r]\s*|\$\(\s*|\bsudo\s+)"
ENV_DUMP = re.compile(
    CMD_POS + r"""(
        env\s*($|[|;&>]) | printenv\b | export\s+-p\b | declare\s+-[a-z]*x | set\s*($|[|;&>]) |
        compgen\s+-e | history\b
    )""", re.X
)
CRED_CMDS = re.compile(
    r"""(?x)(
        /proc/[^\s]*/environ | docker\s+(inspect|exec[^|;]*\benv\b|compose\s+config) |
        kubectl\s+(get|describe)\s+secrets? | kubectl\s+get\s+[^|;]*-o\s*(json|yaml) |
        aws\s+configure\s+(get|export-credentials|list) | aws\s+sts\s+get-session-token |
        aws\s+secretsmanager\s+get-secret-value | aws\s+ssm\s+get-parameters? |
        gcloud\s+auth\s+(print-access-token|print-identity-token) | gcloud\s+secrets\s+versions\s+access |
        az\s+account\s+get-access-token | az\s+keyvault\s+secret\s+show | vault\s+(read|kv\s+get) |
        security\s+find-(generic|internet)-password | gh\s+auth\s+token | heroku\s+config
    )"""
)
PY_ENV = re.compile(r"python3?\s+-c\s+.*(os\.environ|getenv|dotenv|environ\[)", re.S)
NETWORK = re.compile(CMD_POS + r"(curl|wget|nc|ncat|netcat|scp|sftp|rsync|ssh|telnet|ftp|socat)\b")
NEEDS_REDACTION = re.compile(
    r"""(?x)
    git\s+(log\b[^|;]*(-p\b|--patch|-S|-G)|show\b|diff\b|blame\b|grep\b|stash\s+show|
           remote\b|config\b|reflog\b[^|;]*-p) |
    (^|[;&|\n\r]\s*)(grep|egrep|fgrep)\s+[^|;]*-[a-zA-Z]*[rR] |
    (^|[;&|\n\r]\s*)(rg|ag|ack)\s |
    find\s[^|;]*-exec\s+(cat|grep|head|tail|less|more) |
    pip\s+config\s+list | conda\s+config\s+--show
    """
)
METADATA_ONLY = re.compile(r"git\s+(diff|show|log)\b[^|;]*--(name-only|name-status|stat|shortstat|numstat)\b")
OBFUSCATION = re.compile(r"\b(base64|xxd|od\s+-|hexdump|openssl\s+(enc|base64)|gpg\s+-d|rev\b|tr\s+-d)\b")


# --- Mandatory policy: Claude never pushes to a git remote --------------------------------------
# Settings deny-rules match only the literal prefix "git push"; this parser also catches
# `git -C dir push`, `git -c k=v push`, `env/command/sudo git push`, `/usr/bin/git push`,
# `bash -c "git push"`, `eval`, `xargs git push`, and aliases that expand to push.
GIT_OPTS_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path",
                     "--config-env", "--super-prefix", "--list-cmds"}
WRAPPERS = {"env", "command", "sudo", "nohup", "time", "nice", "exec", "xargs", "timeout", "stdbuf"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish"}
PUSH_ALIAS = re.compile(r"alias\.[\w.-]+[=\s]+['\"]?!?[^'\"\n]*\bpush\b")
WRAPPED_PUSH = re.compile(r"(\b(eval|xargs)\b|\$\(|`|\b(ba|z|da|k)?sh\s+-\w*c)[^\n]*\bgit\b[^\n]*\bpush\b"
                          r"|\bgit\b[^\n]*\bpush\b[^\n]*\|\s*(ba|z|da|k)?sh\b")


def git_push_attempt(cmd: str, depth: int = 0) -> bool:
    if depth > 3:
        return True  # deeply nested shells: fail closed
    if PUSH_ALIAS.search(cmd) or WRAPPED_PUSH.search(cmd):
        return True
    for seg in re.split(r"[;\n\r]|&&|\|\||\||(?<![>&])&(?![>&])", cmd):
        try:
            toks = shlex.split(seg, posix=True)
        except ValueError:
            toks = seg.split()
        i = 0
        while i < len(toks) and (os.path.basename(toks[i]) in WRAPPERS or re.match(r"^\w+=", toks[i])
                                 or (toks[i].startswith("-") and i > 0)):
            i += 1
        if i >= len(toks):
            continue
        prog = os.path.basename(toks[i])
        if prog in SHELLS and "-c" in "".join(a for a in toks[i + 1:i + 3] if a.startswith("-")):
            rest = [a for a in toks[i + 1:] if not a.startswith("-")]
            if rest and git_push_attempt(rest[0], depth + 1):
                return True
            continue
        if prog != "git":
            continue
        j = i + 1
        while j < len(toks):
            a = toks[j]
            if a in GIT_OPTS_WITH_ARG:
                j += 2
            elif a.startswith("-"):
                j += 1
            else:
                break
        if j < len(toks) and toks[j] == "push":
            return True
    return False


def audit(decision: str, tool: str, detail: str) -> None:
    if os.environ.get("KIT_SELFTEST"):
        return
    try:
        d = os.path.join(PROJECT, "security-reports", ".audit")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "trail.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                 "hook": "guard", "decision": decision, "tool": tool,
                                 "detail": redact(detail)[:500]}) + "\n")
    except Exception:
        pass


def block(tool: str, msg: str) -> None:
    audit("block", tool, msg)
    print("SECURITY POLICY (credential containment): " + msg +
          "\nDo not try to work around this. Record a finding by PATH/LINE only if relevant.",
          file=sys.stderr)
    sys.exit(2)


def _abs(p: str) -> str:
    p = os.path.expanduser(p)
    return p if os.path.isabs(p) else os.path.join(PROJECT, p)


def file_secret_lines(path: str) -> list[str]:
    """Masked hits for a regular text file, or [] (kit files are exempt)."""
    try:
        ap = _abs(path)
        if not os.path.isfile(ap) or os.path.getsize(ap) > MAX_SCAN_BYTES:
            return []
        rel = os.path.relpath(ap, PROJECT)
        if rel in KIT_FILES:
            return []
        with open(ap, "rb") as fh:
            raw = fh.read()
        if b"\x00" in raw[:4096]:
            return []
        hits = find_secrets(raw.decode("utf-8", errors="replace"))
        return [f"line {h.line} ({h.rule})" for h in hits[:10]]
    except Exception:
        return []


def tree_has_unignored_secret_files(root: str) -> list[str]:
    skip = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "security-reports"}
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for f in filenames:
            full = os.path.join(dirpath, f)
            if is_secret_path(full):
                r = subprocess.run(["git", "check-ignore", "-q", full], cwd=PROJECT, capture_output=True)
                if r.returncode != 0:
                    found.append(os.path.relpath(full, PROJECT))
        if len(found) > 5:
            break
    return found


TYPE_EXT = {"py": (".py", ".pyi"), "python": (".py", ".pyi"), "js": (".js", ".mjs", ".cjs"),
            "ts": (".ts", ".tsx"), "yaml": (".yml", ".yaml"), "json": (".json",), "toml": (".toml",),
            "md": (".md",), "sh": (".sh",), "docker": ("Dockerfile",), "ini": (".ini", ".cfg")}


def _grep_python(ti: dict) -> list[str]:
    """Fallback when ripgrep is absent: walk files and regex-match lines."""
    import fnmatch
    root = ti.get("path") or PROJECT
    try:
        rx = re.compile(ti.get("pattern", ""), re.I if ti.get("-i") else 0)
    except re.error:
        return []
    exts = TYPE_EXT.get(ti.get("type", ""), None)
    glob = ti.get("glob")
    skip = {".git", "node_modules", ".venv", "venv", "__pycache__", "security-reports"}
    files = [root] if os.path.isfile(root) else []
    if not files:
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in skip and not d.startswith(".")]
            files += [os.path.join(dp, f) for f in fn]
    hits, scanned = [], 0
    for f in files:
        rel = os.path.relpath(f, PROJECT)
        if exts and not f.endswith(exts):
            continue
        if glob and not (fnmatch.fnmatch(rel, glob) or fnmatch.fnmatch(os.path.basename(f), glob)):
            continue
        if rel in KIT_FILES or scanned > 5000:
            continue
        scanned += 1
        try:
            if os.path.getsize(f) > MAX_SCAN_BYTES:
                continue
            for n, line in enumerate(open(f, encoding="utf-8", errors="ignore"), 1):
                if rx.search(line) and find_secrets(line):
                    hits.append(f"{rel}:{n}")
                    break
        except Exception:
            continue
        if len(hits) >= 10:
            break
    return hits


def grep_content_has_secrets(ti: dict) -> list[str]:
    """Re-run the Grep ourselves and scan matching lines (ripgrep, else Python fallback)."""
    rg = shutil.which("rg")
    if not rg:
        return _grep_python(ti)
    args = [rg, "-n", "--no-heading", "--max-count", "200", "--max-filesize", "2M"]
    if ti.get("-i"):
        args.append("-i")
    if ti.get("glob"):
        args += ["--glob", ti["glob"]]
    if ti.get("type"):
        args += ["--type", ti["type"]]
    if ti.get("multiline"):
        args += ["-U", "--multiline-dotall"]
    args += ["-e", ti.get("pattern", ""), ti.get("path") or PROJECT]
    try:
        out = subprocess.run(args, capture_output=True, text=True, timeout=20).stdout
    except Exception:
        return _grep_python(ti)
    hits = []
    for line in out.splitlines():
        if any(k in line for k in KIT_FILES):
            continue
        if find_secrets(line):
            parts = line.split(":", 2)
            hits.append(parts[0] + ":" + (parts[1] if len(parts) > 2 else "?"))
        if len(hits) >= 10:
            break
    return hits


def bash_file_tokens(cmd: str) -> list[str]:
    try:
        toks = shlex.split(cmd, posix=True)
    except ValueError:
        toks = cmd.split()
    return [t for t in toks if not t.startswith("-") and len(t) < 300 and os.path.isfile(_abs(t))]


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        block("?", "hook received malformed input; refusing tool call.")
    tool = data.get("tool_name", "")
    ti = data.get("tool_input", {}) or {}

    if tool in ("Read", "Edit", "Write", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        if is_secret_path(path):
            block(tool, f"access to secret file '{path}' is not allowed.")
        if tool == "Read":
            hits = file_secret_lines(path)
            if hits:
                block(tool, f"'{path}' contains secret-like values at {', '.join(hits)}. "
                      f"Read it REDACTED instead:  python3 security/scripts/redact.py -n {path}\n"
                      "Then report each location as a finding (INV-01) with the masked value only.")
        audit("allow", tool, path)
        return

    if tool in ("Grep", "Glob"):
        for key in ("path", "glob") + (("pattern",) if tool == "Glob" else ()):
            v = ti.get(key) or ""
            if v and is_secret_path(v):
                block(tool, f"{tool} targeting secret files ('{v}') is not allowed.")
        if tool == "Grep":
            if not ti.get("glob") and not ti.get("type"):
                root = ti.get("path") or PROJECT
                if os.path.isdir(root):
                    exposed = tree_has_unignored_secret_files(root)
                    if exposed:
                        block(tool, "unrestricted Grep would scan secret files that are NOT gitignored: "
                              + ", ".join(exposed[:5]) + ". Re-run with type='py' or a glob, and record "
                              "the un-ignored secret files as a finding (INV-01).")
            if ti.get("output_mode") == "content":
                hits = grep_content_has_secrets(ti)
                if hits:
                    block(tool, "matching lines contain secret-like values (" + ", ".join(hits) + "). "
                          "Use output_mode 'files_with_matches', or run the search in Bash piped through "
                          "'| python3 security/scripts/redact.py'.")
        audit("allow", tool, json.dumps(ti)[:300])
        return

    if tool == "Bash":
        cmd = ti.get("command", "")
        if git_push_attempt(cmd):
            block(tool, "pushing to a git remote from Claude is disabled by policy (mandatory for everyone). "
                  "Commit locally if asked; a human pushes from their own terminal after review.")
        single = not CMD_SEPARATOR.search(cmd)
        if single and any(p.match(cmd) for p in SAFE_KIT_CMDS):
            audit("allow", tool, cmd)
            return
        redacted = single and bool(REDACT_PIPE.search(cmd))
        if command_mentions_secret_path(cmd):
            block(tool, "this command references a secret file.")
        if ENV_DUMP.search(cmd) or PY_ENV.search(cmd):
            block(tool, "dumping environment variables is not allowed. Inventory env var NAMES with the "
                  "Grep tool (type='py', pattern 'getenv|environ').")
        if CRED_CMDS.search(cmd):
            block(tool, "commands that print cloud/secret-manager/container credentials are not allowed.")
        if OBFUSCATION.search(cmd) and re.search(r"\.env|key|secret|cred|token|passw", cmd, re.I):
            block(tool, "encoding/decoding commands near secret-like names are not allowed.")
        if NETWORK.search(cmd):
            block(tool, "outbound network commands are disabled during audits. Use "
                  "'bash security/scripts/run_scanners.sh' for tools that need the network.")
        if NEEDS_REDACTION.search(cmd) and not redacted and not (
                METADATA_ONLY.search(cmd) and not re.search(r"\s(-p|--patch)\b", cmd)):
            block(tool, "this output (git patches/history/remotes/config or recursive search) may contain "
                  "secrets. Append:  | python3 security/scripts/redact.py")
        if not redacted:
            for f in bash_file_tokens(cmd):
                hits = file_secret_lines(f)
                if hits:
                    block(tool, f"'{f}' contains secret-like values ({', '.join(hits)}). "
                          "Append:  | python3 security/scripts/redact.py")
        audit("allow", tool, cmd)
        return

    audit("allow", tool, "")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # any crash must fail CLOSED (exit 1 would be non-blocking)
        print(f"guard_secrets internal error ({type(exc).__name__}); blocking for safety.", file=sys.stderr)
        sys.exit(2)
