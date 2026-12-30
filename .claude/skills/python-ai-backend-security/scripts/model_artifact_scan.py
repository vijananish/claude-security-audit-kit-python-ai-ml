#!/usr/bin/env python3
"""Static scan of ML model artifacts for load-time code execution (OWASP LLM03:2025 Supply Chain).

Walks pickle opcodes with pickletools WITHOUT unpickling, importing or loading anything, and
inspects PyTorch zip checkpoints entry by entry. No network. Prints paths, verdicts and the
imported module.callable names only - never file content.

  python3 .claude/skills/python-ai-backend-security/scripts/model_artifact_scan.py <path> [--json out.json]
  python3 .claude/skills/python-ai-backend-security/scripts/model_artifact_scan.py --self-test

Verdicts: DANGEROUS (imports a callable that can execute code or touch the OS),
REVIEW (pickle that builds arbitrary objects, or an import that could not be resolved statically),
PICKLE-OK (pickle importing only allowlisted numeric/tensor types), SAFE-FORMAT (safetensors, ONNX,
GGUF), SKIPPED. Exit code: 0 = no DANGEROUS, 1 = at least one DANGEROUS, 2 = usage error.
"""
import io
import json
import os
import pickletools
import sys
import zipfile

PICKLE_EXT = {".pkl", ".pickle", ".pt", ".pth", ".bin", ".ckpt", ".joblib", ".dill", ".npy", ".npz", ".model"}
SAFE_EXT = {".safetensors", ".onnx", ".gguf", ".ggml"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "security-reports"}
MAX_BYTES = 2_000_000_000
MAX_PICKLE_SCAN = 64_000_000  # opcode walk is bounded; larger pickles are reported as REVIEW

DANGEROUS_MODULES = {
    "os", "posix", "nt", "subprocess", "commands", "sys", "builtins", "__builtin__", "shutil", "socket", "pty",
    "importlib", "runpy", "code", "codeop", "ctypes", "multiprocessing", "asyncio", "webbrowser",
    "pip", "setuptools", "requests", "urllib", "urllib.request", "http.client", "httpx", "ftplib",
    "smtplib", "telnetlib", "pickle", "_pickle", "marshal", "shelve", "tempfile", "pathlib", "io",
    "platform", "signal", "threading", "operator", "functools", "codecs", "types", "inspect",
}
DANGEROUS_CALLABLES = {
    "system", "popen", "exec", "eval", "compile", "__import__", "getattr", "setattr", "open",
    "Popen", "run", "call", "check_call", "check_output", "spawn", "execv", "execve", "remove",
    "rmtree", "load", "loads", "attrgetter", "methodcaller", "partial", "apply",
}
# Types legitimately found in model checkpoints (allowlist; anything else is REVIEW).
SAFE_GLOBALS_PREFIX = (
    "torch._utils._rebuild_", "torch.storage._load_from_bytes", "torch.FloatStorage", "torch.HalfStorage",
    "torch.BFloat16Storage", "torch.DoubleStorage", "torch.LongStorage", "torch.IntStorage",
    "torch.ShortStorage", "torch.CharStorage", "torch.ByteStorage", "torch.BoolStorage",
    "torch.float", "torch.bfloat16", "torch.int", "torch.Size", "torch.device",
    "collections.OrderedDict", "numpy.core.multiarray._reconstruct", "numpy._core.multiarray._reconstruct",
    "numpy.ndarray", "numpy.dtype", "numpy.core.multiarray.scalar", "numpy._core.multiarray.scalar",
    "_codecs.encode",  # used by numpy for byte payloads; flagged only if paired with dangerous globals
)


def _globals_in_pickle(data: bytes):
    """Return (globals, has_reduce, unresolved) from a pickle byte stream, statically."""
    found, unresolved, has_reduce = [], 0, False
    strings = []  # recent string pushes, for STACK_GLOBAL resolution
    for op, arg, _pos in pickletools.genops(io.BytesIO(data)):
        name = op.name
        if name in ("SHORT_BINUNICODE", "BINUNICODE", "UNICODE", "BINUNICODE8", "SHORT_BINSTRING", "BINSTRING", "STRING"):
            strings.append(arg if isinstance(arg, str) else str(arg))
            strings = strings[-2:]
        elif name in ("GLOBAL", "INST"):
            mod, _, attr = str(arg).replace("\n", " ").partition(" ")
            found.append((mod, attr))
        elif name == "STACK_GLOBAL":
            if len(strings) == 2:
                found.append((strings[0], strings[1]))
            else:
                unresolved += 1
        elif name in ("REDUCE", "OBJ", "NEWOBJ", "NEWOBJ_EX", "BUILD"):
            has_reduce = has_reduce or name in ("REDUCE", "OBJ", "NEWOBJ", "NEWOBJ_EX")
        if name not in ("BINPUT", "LONG_BINPUT", "MEMOIZE", "PUT", "BINGET", "LONG_BINGET", "GET") and \
                name not in ("SHORT_BINUNICODE", "BINUNICODE", "UNICODE", "BINUNICODE8", "SHORT_BINSTRING", "BINSTRING", "STRING"):
            if name != "STACK_GLOBAL":
                strings = []
    return found, has_reduce, unresolved


def _verdict(globals_, has_reduce, unresolved):
    bad = [f"{m}.{a}" for m, a in globals_
           if m in DANGEROUS_MODULES or m.split(".")[0] in DANGEROUS_MODULES or a in DANGEROUS_CALLABLES]
    bad = [b for b in bad if not b.startswith(SAFE_GLOBALS_PREFIX)]
    other = [f"{m}.{a}" for m, a in globals_ if not f"{m}.{a}".startswith(SAFE_GLOBALS_PREFIX)]
    if bad:
        return "DANGEROUS", sorted(set(bad))
    if unresolved or (other and has_reduce):
        return "REVIEW", sorted(set(other)) + ([f"{unresolved} unresolved STACK_GLOBAL"] if unresolved else [])
    return "PICKLE-OK", []


def scan_bytes(data: bytes):
    if len(data) > MAX_PICKLE_SCAN:
        return "REVIEW", ["pickle larger than scan limit; scan with a dedicated tool (modelscan/picklescan)"]
    try:
        return _verdict(*_globals_in_pickle(data))
    except Exception as exc:  # malformed or not a pickle
        return "REVIEW", [f"could not parse as pickle ({type(exc).__name__})"]


def scan_file(path: str):
    ext = os.path.splitext(path)[1].lower()
    if ext in SAFE_EXT:
        return "SAFE-FORMAT", []
    if ext not in PICKLE_EXT:
        return "SKIPPED", []
    if os.path.getsize(path) > MAX_BYTES:
        return "REVIEW", ["file too large to scan"]
    if zipfile.is_zipfile(path):
        worst, details = "PICKLE-OK", []
        rank = {"PICKLE-OK": 0, "REVIEW": 1, "DANGEROUS": 2}
        with zipfile.ZipFile(path) as zf:
            members = [n for n in zf.namelist() if n.endswith((".pkl", "data.pkl", ".pickle")) or "/data.pkl" in n]
            if ext == ".npz":
                members = [n for n in zf.namelist() if n.endswith(".npy")]
            for n in members:
                raw = zf.read(n)
                if ext == ".npz" and raw[:6] == b"\x93NUMPY":
                    # .npy with object dtype embeds a pickle after the header
                    hlen = int.from_bytes(raw[8:10], "little") if raw[6] == 1 else int.from_bytes(raw[8:12], "little")
                    hstart = 10 if raw[6] == 1 else 12
                    header = raw[hstart:hstart + hlen].decode("latin-1", "replace")
                    if "'O'" not in header and '"O"' not in header and "|O" not in header:
                        continue
                    raw = raw[hstart + hlen:]
                v, d = scan_bytes(raw)
                details += [f"{n}: {x}" for x in d]
                if rank[v] > rank[worst]:
                    worst = v
        return worst, details
    with open(path, "rb") as fh:
        data = fh.read()
    if ext == ".npy" and data[:6] == b"\x93NUMPY":
        return "SAFE-FORMAT", ["plain .npy (load with allow_pickle=False)"]
    return scan_bytes(data)


def walk(root: str):
    if os.path.isfile(root):
        yield root
        return
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if os.path.splitext(f)[1].lower() in PICKLE_EXT | SAFE_EXT:
                yield os.path.join(dp, f)


def self_test() -> int:
    import pickle

    class Evil:
        def __reduce__(self):
            import os as _os
            return (_os.system, ("true",))
    ok = True
    for proto in (2, pickle.HIGHEST_PROTOCOL):
        v, d = scan_bytes(pickle.dumps(Evil(), protocol=proto))
        ok &= v == "DANGEROUS"
        print(f"  evil pickle (protocol {proto}): {v} {d}")
    v, _ = scan_bytes(pickle.dumps({"weights": [1.0, 2.0], "name": "m"}, protocol=4))
    ok &= v == "PICKLE-OK"
    print(f"  plain data pickle: {v}")
    print("self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main() -> int:
    args = sys.argv[1:]
    if args == ["--self-test"]:
        return self_test()
    if not args or args[0].startswith("-"):
        print(__doc__.strip().splitlines()[0])
        print("usage: <path> [--json out.json] | --self-test")
        return 2
    root, out = args[0], None
    if "--json" in args:
        out = args[args.index("--json") + 1]
    results = []
    for f in walk(root):
        try:
            v, d = scan_file(f)
        except Exception as exc:
            v, d = "REVIEW", [f"scan error ({type(exc).__name__})"]
        if v != "SKIPPED":
            results.append({"path": f, "verdict": v, "details": d[:20]})
            print(f"{v:12} {f}" + (f"  [{'; '.join(d[:5])}]" if d else ""))
    counts = {k: sum(r["verdict"] == k for r in results) for k in ("DANGEROUS", "REVIEW", "PICKLE-OK", "SAFE-FORMAT")}
    print("summary:", counts)
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump({"root": root, "counts": counts, "results": results}, fh, indent=2)
    return 1 if counts["DANGEROUS"] else 0


if __name__ == "__main__":
    sys.exit(main())
