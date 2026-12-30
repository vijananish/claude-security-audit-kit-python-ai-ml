#!/usr/bin/env python3
"""Static inventory of LLM tools, AI agents, MCP servers and Claude Code agents/skills/commands.

Finds tools/agents/servers that are defined but never registered or used, tools whose descriptions are
missing, vague or out of step with their signature, and broken cross-references in .claude/ AI tooling.

Safe by design: parses Python with `ast`, JSON with `json` and Markdown frontmatter as text. It never
imports, executes or connects to anything, and never prints environment values. Output is meant to be
piped through security/scripts/redact.py.

Usage: tool_inventory.py <scope> [--json <path>] [--top N]
"""
import argparse
import ast
import json
import os
import re
import sys
from collections import Counter, defaultdict

SKIP_DIRS = {".git", ".venv", "venv", "env", "node_modules", "__pycache__", "dist", "build",
             "security-reports", ".mypy_cache", ".pytest_cache", ".tox", "site-packages"}
TOOL_DECORATORS = {"tool", "function_tool", "kernel_function", "register_tool", "ai_function",
                   "tool_plain", "mcp_tool", "llm_tool"}
TOOL_CTORS = {"Tool", "StructuredTool", "FunctionTool", "BaseTool", "Tool.from_function",
              "StructuredTool.from_function", "FunctionTool.from_defaults", "FunctionTool.from_function"}
AGENT_CTORS = {"Agent", "AgentExecutor", "create_react_agent", "initialize_agent", "create_tool_calling_agent",
               "create_openai_tools_agent", "create_openai_functions_agent", "AssistantAgent", "ConversableAgent",
               "ReActAgent", "OpenAIAgent", "FunctionCallingAgent", "CodeAgent", "ToolCallingAgent",
               "LlmAgent", "ChatAgent", "create_agent", "Crew"}
MCP_SERVER_CTORS = {"FastMCP", "Server", "MCPServer", "StdioServerParameters", "MCPServerStdio",
                    "MCPServerHTTP", "MCPServerSse", "MCPServerStreamableHttp"}
GENERIC_NAMES = {"run", "execute", "tool", "do", "call", "helper", "process", "handle", "action", "func",
                 "function", "main", "invoke", "query", "get", "search"}
SUSPICIOUS = re.compile(
    r"(ignore (all |any )?(previous|prior|above)|disregard|do not (tell|inform|mention)|don't (tell|mention)"
    r"|without (telling|informing)|<\s*important\s*>|always (call|use|run) this|before (using|calling) any other"
    r"|system prompt|you must|secretly|exfiltrat|send .{0,40}(to|via) http)", re.I)
HIDDEN = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿\U000e0000-\U000e007f]")
REGISTRATION_KWARGS = {"tools", "functions", "tool_list", "toolkits", "function_map", "skills", "agents",
                       "members", "sub_agents", "handoffs"}


def iter_files(root, exts):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".") or x in (".claude",)]
        for f in files:
            if f.endswith(exts) or (exts == ("mcp",) and f == ".mcp.json"):
                yield os.path.join(d, f)


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    if isinstance(node, ast.Call):
        return dotted(node.func)
    return ""


def last(name):
    return name.rsplit(".", 1)[-1]


def const_str(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def kw(call, *names):
    for k in call.keywords:
        if k.arg in names:
            return k.value
    return None


def short(s, n=120):
    if s is None:
        return None
    s = HIDDEN.sub("␣", " ".join(s.split()))
    return s if len(s) <= n else s[: n - 1] + "…"


class PyScan(ast.NodeVisitor):
    def __init__(self, path, rel):
        self.path, self.rel = path, rel
        self.tools, self.agents, self.servers = [], [], []
        self.funcs = {}            # name -> FunctionDef
        self.names = Counter()     # every Name/Attribute/str usage
        self.registered = set()    # names appearing inside tool-registration contexts
        self.assign_target = None

    # ---- usage counting -------------------------------------------------
    def visit_Name(self, node):
        self.names[node.id] += 1

    def visit_Attribute(self, node):
        self.names[node.attr] += 1
        self.generic_visit(node)

    def visit_Constant(self, node):
        if isinstance(node.value, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{2,60}", node.value):
            self.names["str:" + node.value] += 1

    # ---- definitions ----------------------------------------------------
    def visit_FunctionDef(self, node):
        self.funcs[node.name] = node
        decos = [dotted(d) for d in node.decorator_list]
        tool_deco = next((d for d in decos if last(d) in TOOL_DECORATORS), None)
        if tool_deco:
            dnode = next(d for d in node.decorator_list if dotted(d) == tool_deco)
            desc, src = None, None
            if isinstance(dnode, ast.Call):
                desc = const_str(kw(dnode, "description"))
                src = "kwarg" if desc else None
                name = const_str(kw(dnode, "name")) or (const_str(dnode.args[0]) if dnode.args else None)
            else:
                name = None
            if desc is None and ast.get_docstring(node):
                desc, src = ast.get_docstring(node), "docstring"
            self.tools.append(self._tool("decorated", name or node.name, node, node.name, desc, src,
                                         registered=True))
            # a decorator on an MCP server/agent object registers it
            self.registered.add(node.name)
        elif not node.name.startswith("_") and re.search(r"[a-z]_tool$|^tool_[a-z]", node.name):
            doc = ast.get_docstring(node)
            self.tools.append(self._tool("name_suffix", node.name, node, node.name, doc,
                                         "docstring" if doc else None, registered=False))
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def _tool(self, kind, name, node, func, desc, src, registered):
        params = []
        fn = node if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else None
        if fn:
            doc = (ast.get_docstring(fn) or "") + " " + (desc or "")
            for a in fn.args.args + fn.args.kwonlyargs:
                if a.arg in ("self", "cls", "ctx", "context", "run_context", "config", "callbacks"):
                    continue
                params.append({"name": a.arg, "annotated": a.annotation is not None,
                               "described": bool(re.search(rf"\b{re.escape(a.arg)}\b", doc))})
        return {"kind": kind, "name": name, "file": self.rel, "line": node.lineno, "function": func,
                "description": desc, "description_source": src, "params": params,
                "_registered_direct": registered}

    def visit_Assign(self, node):
        self.assign_target = dotted(node.targets[0]) if node.targets else None
        self.generic_visit(node)
        self.assign_target = None

    def visit_Call(self, node):
        fname = dotted(node.func)
        ln = last(fname)
        # tool constructors
        if fname in TOOL_CTORS or ln in {"from_function", "from_defaults"} and "Tool" in fname:
            name = const_str(kw(node, "name"))
            desc = const_str(kw(node, "description"))
            func = kw(node, "func", "fn", "function", "coroutine")
            fn = dotted(func) if func is not None else None
            self.tools.append({"kind": "constructor", "name": name or self.assign_target or fn or "?",
                               "file": self.rel, "line": node.lineno, "function": fn, "description": desc,
                               "description_source": "kwarg" if desc else None, "params": [],
                               "_var": self.assign_target, "_registered_direct": False})
        # agent constructors
        if ln in AGENT_CTORS and not fname.startswith(("typing", "ast.")):
            tools = kw(node, "tools", "functions", "toolkits")
            tool_names = []
            if isinstance(tools, (ast.List, ast.Tuple)):
                tool_names = [dotted(e) or (const_str(e) or "") for e in tools.elts]
            desc = const_str(kw(node, "description", "instructions", "system_message", "backstory", "goal"))
            self.agents.append({"name": self.assign_target or const_str(kw(node, "name")) or ln,
                                "kind": "python_agent", "file": self.rel, "line": node.lineno,
                                "constructor": fname, "description": desc,
                                "tools": tool_names if tools is not None else [], "skills": [],
                                "_var": self.assign_target})
        # MCP servers
        if ln in MCP_SERVER_CTORS and ln != "Server" or (ln == "Server" and "mcp" in fname.lower()):
            cmd = const_str(kw(node, "command"))
            args = kw(node, "args")
            argv = [const_str(e) or "" for e in args.elts] if isinstance(args, (ast.List, ast.Tuple)) else []
            env = kw(node, "env")
            env_pass = env is not None and ("environ" in ast.dump(env))
            self.servers.append({"name": self.assign_target or (const_str(node.args[0]) if node.args else ln),
                                 "source": "python", "file": self.rel, "line": node.lineno,
                                 "command": " ".join([cmd or ""] + argv).strip() or None,
                                 "pinned": _pinned(cmd, argv), "env_passthrough": env_pass,
                                 "_var": self.assign_target})
        # registration contexts: tools=[...], add_tool(x), bind_tools([...]), server.tool()(fn)
        for k in node.keywords:
            if k.arg in REGISTRATION_KWARGS:
                for sub in ast.walk(k.value):
                    n = dotted(sub) if isinstance(sub, (ast.Name, ast.Attribute)) else const_str(sub)
                    if n:
                        self.registered.add(last(n))
        if ln in {"add_tool", "add_tools", "bind_tools", "bind_functions", "register", "register_tool",
                  "register_function", "add_function", "with_tools", "tool", "include_tools"}:
            for a in node.args:
                for sub in ast.walk(a):
                    n = dotted(sub) if isinstance(sub, (ast.Name, ast.Attribute)) else const_str(sub)
                    if n:
                        self.registered.add(last(n))
        self.generic_visit(node)

    def visit_Dict(self, node):
        keys = {const_str(k): v for k, v in zip(node.keys, node.values) if k is not None and const_str(k)}
        target = node
        if keys.get("type") is not None and const_str(keys.get("type")) == "function" and isinstance(
                keys.get("function"), ast.Dict):
            target = keys["function"]
            keys = {const_str(k): v for k, v in zip(target.keys, target.values) if k is not None and const_str(k)}
        if "name" in keys and ("input_schema" in keys or "parameters" in keys):
            schema = keys.get("input_schema") or keys.get("parameters")
            params = _schema_params(schema)
            desc = const_str(keys.get("description"))
            self.tools.append({"kind": "schema_dict", "name": const_str(keys["name"]) or "?", "file": self.rel,
                               "line": node.lineno, "function": None, "description": desc,
                               "description_source": "schema" if desc else None, "params": params,
                               "_var": self.assign_target, "_registered_direct": False})
        self.generic_visit(node)


def _schema_params(schema):
    out = []
    if not isinstance(schema, ast.Dict):
        return out
    d = {const_str(k): v for k, v in zip(schema.keys, schema.values) if k is not None}
    props = d.get("properties")
    if isinstance(props, ast.Dict):
        for k, v in zip(props.keys, props.values):
            name = const_str(k)
            if not name:
                continue
            vd = {const_str(a): b for a, b in zip(v.keys, v.values)} if isinstance(v, ast.Dict) else {}
            out.append({"name": name, "annotated": "type" in vd or "enum" in vd or "$ref" in vd,
                        "described": bool(const_str(vd.get("description")))})
    return out


def _pinned(cmd, argv):
    joined = " ".join([cmd or ""] + list(argv))
    if not joined.strip():
        return None
    if "@latest" in joined:
        return False
    if re.search(r"\b(npx|uvx|pipx|bunx)\b", joined):
        pkg = next((a for a in argv if a and not a.startswith("-")), "")
        return bool(re.search(r"@\d|==\d", pkg))
    if re.search(r"docker\b.*\brun\b", joined):
        return "@sha256:" in joined or bool(re.search(r":\d[\w.]*\b", joined))
    return None


def frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return {}, text
    fm, data, key = m.group(1), {}, None
    for line in fm.splitlines():
        if re.match(r"^\s+-\s+", line) and key:
            data.setdefault(key, [])
            if isinstance(data[key], list):
                data[key].append(line.split("-", 1)[1].strip())
            continue
        mm = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if mm:
            key, val = mm.group(1), mm.group(2).strip()
            data[key] = val if val else []
    return data, text[m.end():]


def scan(root):
    root = os.path.abspath(root)
    rel = lambda p: os.path.relpath(p, root)
    tools, agents, servers, skills, commands = [], [], [], [], []
    global_names, registered = Counter(), set()
    texts = {}

    for p in iter_files(root, (".py",)):
        if "/.claude/" in p.replace(os.sep, "/") + "/" and "/scripts/" not in p:
            pass
        try:
            src = open(p, encoding="utf-8", errors="replace").read()
            tree = ast.parse(src)
        except (SyntaxError, ValueError, OSError):
            continue
        s = PyScan(p, rel(p))
        s.visit(tree)
        tools += s.tools
        agents += s.agents
        servers += s.servers
        global_names.update(s.names)
        registered |= s.registered

    # ---- .mcp.json ------------------------------------------------------
    for p in iter_files(root, ("mcp",)):
        try:
            cfg = json.load(open(p))
        except (ValueError, OSError):
            continue
        for name, srv in (cfg.get("mcpServers") or {}).items():
            argv = [str(a) for a in srv.get("args", [])]
            servers.append({"name": name, "source": ".mcp.json", "file": rel(p), "line": None,
                            "command": " ".join([srv.get("command", "")] + argv).strip() or srv.get("url"),
                            "pinned": _pinned(srv.get("command"), argv),
                            "env_passthrough": any("${" in str(v) and "*" in str(v) for v in
                                                   (srv.get("env") or {}).values()),
                            "_var": name})

    # ---- Claude Code agents / skills / commands -------------------------
    claude = os.path.join(root, ".claude")
    md_all = []
    for p in iter_files(root, (".md",)):
        try:
            texts[p] = open(p, encoding="utf-8", errors="replace").read()
            md_all.append(p)
        except OSError:
            pass
    skill_files = {}
    for p in md_all:
        rp = rel(p).replace(os.sep, "/")
        if rp.startswith(".claude/skills/") and rp.endswith("/SKILL.md") and rp.count("/") == 3:
            skill_files[rp.split("/")[2]] = p
    for p in md_all:
        rp = rel(p).replace(os.sep, "/")
        if rp.startswith(".claude/agents/"):
            fm, _ = frontmatter(texts[p])
            name = fm.get("name") if isinstance(fm.get("name"), str) else None
            tl = fm.get("tools")
            agents.append({"name": name or os.path.basename(p)[:-3], "kind": "claude_subagent", "file": rp,
                           "line": 1, "description": fm.get("description") or None,
                           "tools": ([t.strip() for t in tl.split(",")] if isinstance(tl, str) and tl
                                     else (tl or "inherit-all")),
                           "skills": fm.get("skills") if isinstance(fm.get("skills"), list) else [],
                           "_filename": os.path.basename(p)[:-3], "_path": p})
    for d, p in skill_files.items():
        fm, _ = frontmatter(texts[p])
        skills.append({"name": fm.get("name") or None, "folder": d, "file": rel(p),
                       "description": fm.get("description") or None, "_path": p})
    for p in md_all:
        rp = rel(p).replace(os.sep, "/")
        if rp.startswith(".claude/commands/"):
            commands.append({"name": "/" + os.path.basename(p)[:-3], "file": rp, "_path": p})

    # ---- cross-reference ------------------------------------------------
    def md_mentions(name, exclude_path=None):
        if not name:
            return 0
        pat = re.compile(rf"(?<![\w-]){re.escape(name)}(?![\w-])")
        return sum(len(pat.findall(t)) for q, t in texts.items() if q != exclude_path)

    name_counts = Counter()
    for t in tools:
        name_counts[t["name"]] += 1
    for t in tools:
        fn, var = t.get("function"), t.get("_var")
        if var:
            # a tool object bound to a variable is used only through that variable
            # (its name/function may be shared with other tools); minus the assignment itself
            uses = max(0, global_names.get(last(var), 0) - 1)
        else:
            uses = 0
            for n in {x for x in (fn, t["name"]) if x}:
                uses += global_names.get(last(n), 0) + global_names.get("str:" + last(n), 0)
            if t["kind"] == "schema_dict":
                uses = max(0, uses - 1)   # the schema's own "name" string
        t["referenced_count"] = uses
        t["registered"] = bool(t.pop("_registered_direct")) or (
            last(var) in registered if var else any(x and last(x) in registered for x in (fn, t["name"])))
        desc = t.get("description") or ""
        issues = []
        if not desc.strip():
            issues.append("TOOL-NO-DESC")
        elif len(desc.strip()) < 20:
            issues.append("TOOL-SHORT-DESC")
        elif len(desc) > 1024:
            issues.append("TOOL-LONG-DESC")
        if any(not p["described"] for p in t["params"]):
            issues.append("TOOL-PARAM-UNDOCUMENTED")
        if any(not p["annotated"] for p in t["params"]):
            issues.append("TOOL-PARAM-UNTYPED")
        pnames = {p["name"] for p in t["params"]}
        if desc and len(pnames) >= 2 and any(not re.search(rf"\b{re.escape(n)}\b", desc) for n in pnames) \
                and t["description_source"] != "docstring":
            issues.append("TOOL-DESC-DRIFT")
        if last(t["name"]).lower() in GENERIC_NAMES:
            issues.append("TOOL-GENERIC-NAME")
        if name_counts[t["name"]] > 1:
            issues.append("TOOL-DUPLICATE-NAME")
        if desc and (SUSPICIOUS.search(desc) or HIDDEN.search(desc)):
            issues.append("TOOL-DESC-SUSPICIOUS")
        if not t["registered"]:
            issues.append("TOOL-UNUSED" if t["referenced_count"] == 0 else "TOOL-UNREGISTERED")
        t["issues"] = issues
        t["description"] = short(desc) if desc else None
        t.pop("_var", None)

    agent_names = {a["name"] for a in agents}
    skill_names = {s["name"] or s["folder"] for s in skills}
    for a in agents:
        issues = []
        if a["kind"] == "python_agent":
            var = a.pop("_var", None)
            a["referenced_count"] = max(0, global_names.get(last(var), 0) - 1) if var else None
            if var and a["referenced_count"] == 0:
                issues.append("AGENT-UNUSED")
            if not a["tools"]:
                issues.append("AGENT-NO-TOOLS")
        else:
            a["referenced_count"] = md_mentions(a["name"], a["_path"])
            if a["referenced_count"] == 0:
                issues.append("AGENT-UNUSED")
            if a["tools"] == "inherit-all":
                issues.append("AGENT-NO-TOOLS-FIELD")
            if a["name"] != a.pop("_filename"):
                issues.append("AGENT-NAME-MISMATCH")
            for s in a["skills"]:
                if s not in skill_names:
                    issues.append("AGENT-MISSING-SKILL")
            a.pop("_path", None)
        if a["kind"] == "claude_subagent" and not a.get("description"):
            issues.append("AGENT-NO-DESC")
        a["description"] = short(a.get("description"))
        a["issues"] = sorted(set(issues))
    for s in skills:
        nm = s["name"] or s["folder"]
        s["preloaded_by"] = sorted(a["name"] for a in agents if nm in (a.get("skills") or []))
        s["referenced_count"] = md_mentions(nm, s["_path"])
        issues = []
        if not s["preloaded_by"] and s["referenced_count"] == 0:
            issues.append("SKILL-UNUSED")
        if s["name"] and s["name"] != s["folder"]:
            issues.append("SKILL-NAME-MISMATCH")
        if not s["description"]:
            issues.append("SKILL-NO-DESC")
        s["description"] = short(s["description"])
        s["name"] = nm
        s.pop("_path")
        s["issues"] = issues
    known = agent_names | skill_names
    kebab = re.compile(r"\*\*([a-z][a-z0-9]+(?:-[a-z0-9]+){1,5})\*\*")
    for c in commands:
        body = texts[c.pop("_path")]
        mentioned = set(kebab.findall(body))
        suffixes = ("-auditor", "-analyzer", "-analyst", "-reviewer", "-mapper", "-verifier", "-optimizer",
                    "-writer", "-builder", "-designer", "-grader", "-arbiter", "-modeler", "-vetter")
        missing = sorted(m for m in mentioned if m.endswith(suffixes) and m not in known)
        c["references_missing"] = missing
        c["issues"] = ["CMD-MISSING-REF"] if missing else []
    for s in servers:
        var = s.pop("_var", None)
        s["referenced_count"] = (global_names.get(last(var), 0) - (1 if s["source"] == "python" else 0)
                                 + md_mentions(var)) if var else None
        issues = []
        if s["pinned"] is False:
            issues.append("MCP-UNPINNED")
        if s["env_passthrough"]:
            issues.append("MCP-ENV-PASSTHROUGH")
        if s["source"] == "python" and s["referenced_count"] == 0:
            issues.append("MCP-UNUSED")
        s["issues"] = issues
    summary = Counter(i for coll in (tools, agents, skills, commands, servers) for x in coll for i in x["issues"])
    return {"scope": root, "tools": tools, "agents": agents, "skills": skills, "commands": commands,
            "mcp_servers": servers, "summary": dict(sorted(summary.items()))}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("scope", nargs="?", default=".")
    ap.add_argument("--json", dest="json_path")
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()
    res = scan(a.scope)
    if a.json_path:
        os.makedirs(os.path.dirname(os.path.abspath(a.json_path)), exist_ok=True)
        json.dump(res, open(a.json_path, "w"), indent=2)
    print(f"Tool/agent inventory - {res['scope']}")
    print(f"  tools={len(res['tools'])} agents={len(res['agents'])} skills={len(res['skills'])} "
          f"commands={len(res['commands'])} mcp_servers={len(res['mcp_servers'])}")
    print("  issues: " + (", ".join(f"{k}={v}" for k, v in res["summary"].items()) or "none"))
    rows = [(x.get("file"), x.get("line"), kind, x["name"], x["issues"])
            for kind, coll in (("tool", res["tools"]), ("agent", res["agents"]), ("skill", res["skills"]),
                               ("command", res["commands"]), ("mcp", res["mcp_servers"]))
            for x in coll if x["issues"]]
    for f, ln, kind, name, iss in rows[: a.top]:
        print(f"  {f}:{ln or '-'}  {kind:<7} {name}  {' '.join(iss)}")
    if len(rows) > a.top:
        print(f"  ... {len(rows) - a.top} more (see JSON)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
