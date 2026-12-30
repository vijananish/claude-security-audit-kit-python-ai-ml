#!/usr/bin/env python3
"""Deterministic static code metrics for Python (SonarQube-style), stdlib only, no network.

Computes, without importing or running the code:
  - per file: ncloc (non-blank non-comment lines), comment lines, comment density
  - per function/method: cyclomatic complexity, cognitive complexity, parameter count,
    length in lines, max nesting depth
  - duplication density: % of lines inside blocks (>= WINDOW lines) that recur verbatim elsewhere
  - project rollup: files, ncloc, function count, counts over complexity thresholds, duplication %

Prints a summary and, with --json <path>, a full machine-readable report (no source content, only
locations and numbers). Use --self-test to verify the metric logic. Exit 0 always (metrics, not a gate).

  python3 .../scripts/code_metrics.py [path] [--json out.json] [--top 20]
  python3 .../scripts/code_metrics.py --self-test
"""
import ast
import hashlib
import json
import os
import sys
import tokenize

WINDOW = 6                 # duplication block size (lines)
CC_WARN, CC_HIGH = 10, 15  # cyclomatic thresholds
COG_WARN, COG_HIGH = 15, 25
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "build", "dist",
             "security-reports", ".mypy_cache", ".pytest_cache"}


class FuncVisitor(ast.NodeVisitor):
    """Cyclomatic + cognitive complexity for one function body."""

    def __init__(self):
        self.cc = 1
        self.cog = 0

    def run(self, node):
        for child in node.body:
            self._walk(child, nesting=0)
        return self.cc, self.cog

    def _walk(self, node, nesting):
        inc_nesting = 0
        if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While)):
            self.cc += 1
            self.cog += 1 + nesting
            inc_nesting = 1
        elif isinstance(node, ast.ExceptHandler):
            self.cc += 1
            self.cog += 1 + nesting
            inc_nesting = 1
        elif isinstance(node, ast.IfExp):          # ternary
            self.cc += 1
            self.cog += 1 + nesting
        elif isinstance(node, ast.BoolOp):          # a and b or c -> extra decision points
            self.cc += len(node.values) - 1
            self.cog += 1
        elif isinstance(node, ast.comprehension):
            self.cc += 1 + len(node.ifs)
            self.cog += 1 + nesting
        elif isinstance(node, (ast.Assert,)):
            self.cc += 1
        elif hasattr(ast, "Match") and isinstance(node, ast.Match):
            self.cc += max(0, len(node.cases) - 1)
            self.cog += 1 + nesting
            inc_nesting = 1
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return  # nested function: counted as its own unit elsewhere
        elif isinstance(node, (ast.Break, ast.Continue)):
            self.cog += 1
        for child in ast.iter_child_nodes(node):
            self._walk(child, nesting + inc_nesting)


def _max_nesting(node, level=0):
    best = level
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith,
                              ast.Try, ast.ExceptHandler)):
            best = max(best, _max_nesting(child, level + 1))
        elif not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            best = max(best, _max_nesting(child, level))
    return best


def analyze_file(path, rel):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
        src = raw.decode("utf-8", errors="replace")
        tree = ast.parse(src, filename=rel)
    except (SyntaxError, OSError):
        return None
    ncloc, comment = _line_counts(path)
    funcs = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            cc, cog = FuncVisitor().run(node)
            end = getattr(node, "end_lineno", node.lineno) or node.lineno
            args = node.args
            nparams = (len(args.posonlyargs) + len(args.args) + len(args.kwonlyargs)
                       + (1 if args.vararg else 0) + (1 if args.kwarg else 0))
            funcs.append({"name": node.name, "line": node.lineno, "cc": cc, "cognitive": cog,
                          "params": nparams, "length": end - node.lineno + 1,
                          "max_nesting": _max_nesting(node)})
    return {"file": rel, "ncloc": ncloc, "comment_lines": comment,
            "comment_density": round(comment / (ncloc + comment), 3) if (ncloc + comment) else 0.0,
            "functions": funcs}


def _line_counts(path):
    ncloc = comment = 0
    try:
        with tokenize.open(path) as fh:
            prev_end_row = 0
            code_rows, comment_rows = set(), set()
            for tok in tokenize.generate_tokens(fh.readline):
                if tok.type == tokenize.COMMENT:
                    comment_rows.add(tok.start[0])
                elif tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
                                      tokenize.DEDENT, tokenize.ENCODING, tokenize.ENDMARKER):
                    for r in range(tok.start[0], tok.end[0] + 1):
                        code_rows.add(r)
            ncloc = len(code_rows)
            comment = len(comment_rows - code_rows)
    except (tokenize.TokenError, OSError, IndentationError, SyntaxError):
        pass
    return ncloc, comment


def duplication_density(files_src):
    """Fraction of normalised code lines that belong to a >=WINDOW-line block occurring >1 time."""
    windows = {}
    per_file_lines = {}
    for rel, lines in files_src.items():
        norm = [(i + 1, l.strip()) for i, l in enumerate(lines)]
        norm = [(n, l) for n, l in norm if l and not l.startswith("#")]
        per_file_lines[rel] = norm
        for i in range(len(norm) - WINDOW + 1):
            block = tuple(l for _, l in norm[i:i + WINDOW])
            h = hashlib.sha1("\n".join(block).encode()).hexdigest()
            windows.setdefault(h, []).append((rel, i))
    dup_line_keys = set()
    total = 0
    for rel, norm in per_file_lines.items():
        total += len(norm)
    for h, occ in windows.items():
        if len(occ) > 1:
            for rel, i in occ:
                for j in range(i, i + WINDOW):
                    dup_line_keys.add((rel, j))
    dup = len(dup_line_keys)
    return (round(100 * dup / total, 2) if total else 0.0), dup, total


def walk(root):
    if os.path.isfile(root):
        yield root
        return
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith(".py"):
                yield os.path.join(dp, f)


def main():
    args = sys.argv[1:]
    if args[:1] == ["--self-test"]:
        return self_test()
    root = args[0] if args and not args[0].startswith("-") else "."
    out = args[args.index("--json") + 1] if "--json" in args else None
    top = int(args[args.index("--top") + 1]) if "--top" in args else 15
    files, files_src = [], {}
    for p in walk(root):
        rel = os.path.relpath(p, root if os.path.isdir(root) else os.path.dirname(root) or ".")
        r = analyze_file(p, rel)
        if r:
            files.append(r)
            try:
                files_src[rel] = open(p, encoding="utf-8", errors="replace").read().splitlines()
            except OSError:
                pass
    dup_pct, dup_lines, total_norm = duplication_density(files_src)
    allfuncs = [dict(f, file=fr["file"]) for fr in files for f in fr["functions"]]
    ncloc = sum(f["ncloc"] for f in files)
    comments = sum(f["comment_lines"] for f in files)
    rollup = {
        "files": len(files), "ncloc": ncloc,
        "comment_density": round(comments / (ncloc + comments), 3) if (ncloc + comments) else 0.0,
        "functions": len(allfuncs),
        "cc_warn": sum(1 for f in allfuncs if f["cc"] > CC_WARN),
        "cc_high": sum(1 for f in allfuncs if f["cc"] > CC_HIGH),
        "cognitive_high": sum(1 for f in allfuncs if f["cognitive"] > COG_HIGH),
        "long_functions": sum(1 for f in allfuncs if f["length"] > 60),
        "many_params": sum(1 for f in allfuncs if f["params"] > 5),
        "deep_nesting": sum(1 for f in allfuncs if f["max_nesting"] > 4),
        "duplication_pct": dup_pct, "duplicated_lines": dup_lines,
    }
    hotspots = sorted(allfuncs, key=lambda f: (f["cognitive"], f["cc"]), reverse=True)[:top]
    print(f"files={rollup['files']} ncloc={ncloc} functions={rollup['functions']} "
          f"duplication={dup_pct}% comment_density={rollup['comment_density']}")
    print(f"complexity: cc>{CC_WARN}={rollup['cc_warn']} cc>{CC_HIGH}={rollup['cc_high']} "
          f"cognitive>{COG_HIGH}={rollup['cognitive_high']} long_funcs={rollup['long_functions']} "
          f"many_params={rollup['many_params']} deep_nesting={rollup['deep_nesting']}")
    print("top complexity hotspots (cognitive / cyclomatic):")
    for f in hotspots:
        if f["cognitive"] >= COG_WARN or f["cc"] >= CC_WARN:
            print(f"  {f['file']}:{f['line']} {f['name']}  cog={f['cognitive']} cc={f['cc']} "
                  f"len={f['length']} params={f['params']} nest={f['max_nesting']}")
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        json.dump({"rollup": rollup, "hotspots": hotspots, "files": files}, open(out, "w"), indent=2)
        print("wrote", out)
    return 0


def self_test():
    import tempfile
    code = (
        "def simple(x):\n"
        "    return x + 1\n"
        "\n"
        "def complex_fn(items, flag):\n"
        "    total = 0\n"
        "    for it in items:            # +1 cc, cog +1\n"
        "        if it and flag:         # +1 cc (if) +1 cc (bool) , cog nested\n"
        "            for j in it:        # nested\n"
        "                if j > 0:\n"
        "                    total += j\n"
        "    return total\n"
    )
    d = tempfile.mkdtemp()
    open(os.path.join(d, "m.py"), "w").write(code)
    r = analyze_file(os.path.join(d, "m.py"), "m.py")
    fns = {f["name"]: f for f in r["functions"]}
    ok = (fns["simple"]["cc"] == 1 and fns["simple"]["cognitive"] == 0
          and fns["complex_fn"]["cc"] >= 5 and fns["complex_fn"]["cognitive"] >= 6
          and fns["complex_fn"]["max_nesting"] >= 3)
    # duplication: two identical blocks
    dup_src = {"a.py": (["def f():"] + [f"    x{i} = {i}" for i in range(8)]),
               "b.py": (["def g():"] + [f"    x{i} = {i}" for i in range(8)])}
    pct, dup, tot = duplication_density(dup_src)
    ok = ok and pct > 0 and dup > 0
    print(f"  simple cc={fns['simple']['cc']} cog={fns['simple']['cognitive']}")
    print(f"  complex cc={fns['complex_fn']['cc']} cog={fns['complex_fn']['cognitive']} "
          f"nest={fns['complex_fn']['max_nesting']}")
    print(f"  duplication pct={pct} dup_lines={dup}")
    print("self-test:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
