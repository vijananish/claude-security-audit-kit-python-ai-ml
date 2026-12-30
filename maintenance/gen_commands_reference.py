#!/usr/bin/env python3
"""Regenerate the command and agent reference sections of COMMANDS.md from the kit's own files.

    python3 maintenance/gen_commands_reference.py          # rewrite COMMANDS.md in place
    python3 maintenance/gen_commands_reference.py --check  # exit 1 if COMMANDS.md is out of date

Everything is derived from .claude/commands/*.md, .claude/agents/**/*.md, .claude/skills/*/SKILL.md,
maintenance/agents_plain.yaml (plain-language reviewer names) and the Part 1 cards of COMMANDS.md,
so the reference cannot drift from what the commands actually do. Standard library + PyYAML only.
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "COMMANDS.md")
BEGIN, END = "<!-- BEGIN GENERATED: command-details -->", "<!-- END GENERATED: command-details -->"
SHARED_SKILLS = {"python-ai-backend-security", "report-completeness"}
ID_RX = re.compile(r"\b((?:SEC|CQ|OPT|DOC|QA|API|AIBOM|AIGOV|AISAFE|CTRL|CHAIN|PANEL|RT|EVAL)-[A-Z]*)"
                   r"(?:<|[A-Z]{2,}|-?\d|-<)")
OUT_RX = re.compile(r"`((?:security-reports/)?[\w.<>{}*-]+(?:/[\w.<>{}*-]+)*\.(?:md|json|sarif|jsonl)"
                    r"|security-reports/[\w.<>{}*/-]+/?)`")
GROUPS = [
    ("Security audits", ["security-audit", "secrets-scan", "llm-audit", "api-analysis",
                         "threat-model", "security-review-diff"]),
    ("After an audit: track, hunt, fix", ["security-regression", "variant-hunt", "fix"]),
    ("Governance and compliance", ["compliance-map", "skill-vet"]),
    ("Code quality, design and optimization", ["quality-gate", "review-panel", "code-optimize"]),
    ("Documentation", ["docs-review", "docs-fix"]),
    ("Running agents and evaluating the kit", ["run-agents", "kit-eval"]),
]


def split(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    return yaml.safe_load(m.group(1)), m.group(2)


def anchor(title):
    a = re.sub(r"[^\w\- ]", "", title.lower()).strip().replace(" ", "-")
    return a


def one_line(s):
    return " ".join(str(s).split())


def load():
    agents = {}
    for p in sorted(glob.glob(os.path.join(ROOT, ".claude/agents/*/*.md"))):
        fm, body = split(p)
        agents[fm["name"]] = {"fm": fm, "body": body, "category": os.path.basename(os.path.dirname(p)),
                              "path": os.path.relpath(p, ROOT)}
    skills = {}
    for p in sorted(glob.glob(os.path.join(ROOT, ".claude/skills/*/SKILL.md"))):
        fm, body = split(p)
        work = re.split(r"^## (?:Output contract|Self-check|Completeness)", body, flags=re.M)[0]
        steps = []
        for m in re.finditer(r"^(\s*)(?:\d+\.\s+\*\*(.+?)\*\*|\*\*([A-Z])\.\s+(.+?)\*\*)", work, re.M):
            steps.append(m.group(2) if m.group(2) else f"SUB: {m.group(3)}. {m.group(4)}")
        if not steps:  # skills that use headings instead of numbered bold steps
            steps = [h for h in re.findall(r"^#{2,3}\s+(.+)$", work, re.M)
                     if not re.match(r"(Inputs?|Output contract|Self-check|Completeness|Common false positives|"
                                     r"Pitfalls|IDs|Ownership.*|References?)\b", h)]
        skills[fm["name"]] = {"fm": fm, "steps": [one_line(s).rstrip(" -:") for s in steps],
                              "path": os.path.relpath(p, ROOT)}
    _, ra_body = split(os.path.join(ROOT, ".claude/commands/run-agents.md"))
    aliases = {al: ag for al, ag in re.findall(r"^\| `([a-z-]+)` \| ([a-z-]+) \|", ra_body, re.M) if ag in agents}
    commands = {}
    for p in sorted(glob.glob(os.path.join(ROOT, ".claude/commands/*.md"))):
        fm, body = split(p)
        name = os.path.basename(p)[:-3]
        found = []
        for a in agents:  # order of first appearance in the command text
            m = re.search(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", body)
            if m:
                found.append((m.start(), a))
        if name != "run-agents" and re.search(r"\balias", body):  # lenses picked by /run-agents alias
            for m in re.finditer(r"`([a-z-]+)`", body):
                ag = aliases.get(m.group(1))
                if ag and ag not in [x for _, x in found]:
                    found.append((m.start(), ag))
        commands[name] = {"fm": fm, "body": body, "agents": [a for _, a in sorted(found)],
                          "path": os.path.relpath(p, ROOT)}
    return agents, skills, commands


CATEGORY_TITLES = {
    "security": "Security reviewers",
    "ai-ml-security": "AI and machine-learning reviewers",
    "governance": "Governance and compliance reviewers",
    "verification": "Double-checkers (verification)",
    "review": "Code quality, optimization and documentation reviewers",
}


def bullet(body, label):
    """Text of a top-level '- **Label:** ...' bullet in a command file (continuation lines joined)."""
    m = re.search(r"^- \*\*" + re.escape(label) + r":\*\* (.*?)(?=\n- \*\*|\n\n|\Z)", body, re.M | re.S)
    return one_line(m.group(1)) if m else ""


def part1_cards(doc):
    """Plain-language title and bullets of each command card in Part 1 of COMMANDS.md."""
    part1 = doc.split("# Part 1: The simple guide", 1)[-1].split("# Part 2: Technical reference", 1)[0]
    cards = {}
    for m in re.finditer(r"^#### `/([a-z-]+)`: (.+?)\n(.*?)(?=^#### |^### |^## |^---|\Z)", part1, re.M | re.S):
        fields = {}
        for f in re.finditer(r"^- \*\*([^*]+?):\*\* (.*?)(?=^- \*\*|\Z)", m.group(3), re.M | re.S):
            fields[f.group(1)] = re.sub(r"\n  ", "\n", f.group(2).rstrip())
        cards[m.group(1)] = {"title": m.group(2).strip(), "fields": fields}
    return cards


def command_card(name, c, agents, plain, card):
    fm, body = c["fm"], c["body"]
    title = card["title"] if card else one_line(fm.get("description", ""))
    f = card["fields"] if card else {}
    edits = name in ("fix", "docs-fix")
    gated = bullet(body, "Asks first").lower().startswith("yes")
    diff = bullet(body, "Diff mode")
    writes = bullet(body, "Writes")
    lines = [f'<a id="detail-{name}"></a>', f"#### `/{name}` in detail: {title}", ""]
    if f.get("What it does"):
        lines += [f["What it does"], ""]
    if f.get("Use it when"):
        lines.append(f"- **When to use it:** {f['Use it when']}")
    lines.append(f"- **How to run it:** {f['Type']}" if f.get("Type") else f"- **How to run it:** `/{name}`")
    lines.append("- **Changes your code?** " + ("Yes, but only after you approve a plan." if edits
                                                else "No. It only reads the code and writes a report."))
    lines.append("- **Asks before starting?** " + ("Yes. It shows a plan and waits for your OK." if gated else "No."))
    lines.append("- **Can check only your branch (`base=`)?** " + (
        "Yes, add `base=<branch>`, e.g. `base=origin/dev`." if diff.lower().startswith("yes")
        else "No. " + (lambda s: s[:1].upper() + s[1:])(diff.split(":", 1)[-1].strip())))
    if writes:
        where = " (inside `security-reports/`)" if writes.startswith("`") else ""
        lines.append(f"- **{'What you get' if edits else 'Report'}:** {writes}{where}")
    if name not in ("fix", "docs-fix", "kit-eval"):
        lines.append("- **Fixing what it finds:** use the **How to fix** table at the end of the report: "
                     "`/fix <ID>` for code, `/docs-fix <ID>` for documentation.")
    lines.append("")
    ag = c["agents"]
    if name == "run-agents":
        lines += ["**What it checks:** whatever you pick. Any of the 51 reviewers in "
                  "[Every reviewer in detail](#every-reviewer-in-detail-51), alone or in groups.", ""]
    elif ag:
        head = ("**Who does the work:** Claude itself makes code fixes in your session; documentation items use:"
                if name == "fix" else "**Who does the work:**" if edits else
                f"**What it checks** ({len(ag)} {'reviewer' if len(ag) == 1 else 'reviewers'}, each a separate specialist):")
        lines += [head, "",
                  "| Reviewer | " + ("What it does" if edits else "What it checks") + ", in plain words | Problems labelled |", "|---|---|---|"]
        for a in ag:
            p = plain.get(a, {})
            ids = p.get("ids") or "–"
            lines.append(f"| [{p.get('name', a)}](#agent-{a}) | {p.get('plain', one_line(agents[a]['fm']['description']))} | {ids} |")
        lines.append("")
    else:
        lines += ["**Who does the work:** Claude itself, in your session (no separate reviewers).", ""]
    lines += ["<details><summary>Technical detail (for engineers)</summary>", "",
              f"- **Command file:** [{c['path']}]({c['path']})",
              f"- **Exact arguments:** `/{name} {fm.get('argument-hint', '')}`".rstrip(),
              f"- **Description:** {one_line(fm.get('description', ''))}"]
    if ag:
        lines.append("- **Agent names:** " + ", ".join(f"`{a}`" for a in ag))
    outs = list(dict.fromkeys(OUT_RX.findall(body)))
    if outs:
        lines.append("- **All files it may write:** " + ", ".join(f"`{o}`" for o in outs))
    lines += ["", "</details>", ""]
    return lines


def agent_entry(name, a, skills, used_by, plain, alias_of):
    fm = a["fm"]
    p = plain.get(name, {})
    own = [s for s in fm.get("skills", []) if s not in SHARED_SKILLS]
    run = f"`/run-agents {alias_of[name]}`" if name in alias_of else f"`/run-agents {name}`"
    lines = [f'<a id="agent-{name}"></a>', f"#### {p.get('name', name)} (`{name}`)", "",
             p.get("plain", one_line(fm.get("description", ""))), "",
             "- **Part of:** " + (", ".join(f"[`/{c}`](#detail-{c})" for c in used_by if c != "run-agents") or "no command; run it alone"),
             f"- **Run it alone:** {run}",
             f"- **Problems labelled:** {p.get('ids') or 'none of its own (it supports the others)'}",
             "- **Changes code?** " + ("Yes, only approved documentation." if re.search(r"\b(Edit|Write)\b", str(fm.get("tools", ""))) else "No."),
             "", "<details><summary>Technical detail (for engineers)</summary>", "",
             one_line(fm.get("description", "")), "",
             f"- **Tools:** {fm.get('tools', '')}",
             "- **Skills it loads:** " + ", ".join(f"`{s}`" for s in fm.get("skills", [])),
             f"- **Source:** [{a['path']}]({a['path']})"]
    for s in own:
        steps = skills.get(s, {}).get("steps", [])
        if steps:
            lines += ["", f"Checklist from `{s}` ({sum(1 for x in steps if not x.startswith('SUB: '))} steps):", ""]
            n = 0
            for st in steps:
                if st.startswith("SUB: "):
                    lines.append("   - " + st[5:])
                else:
                    n += 1
                    lines.append(f"{n}. {st}")
    return lines + ["", "</details>", ""]


def build():
    agents, skills, commands = load()
    plain = yaml.safe_load(open(os.path.join(ROOT, "maintenance", "agents_plain.yaml"), encoding="utf-8")) or {}
    missing = sorted(set(agents) - set(plain))
    if missing:
        print("maintenance/agents_plain.yaml has no plain-language entry for: " + ", ".join(missing))
        sys.exit(1)
    _, ra_body = split(os.path.join(ROOT, ".claude/commands/run-agents.md"))
    alias_of = {}
    for al, ag in re.findall(r"^\| `([a-z-]+)` \| ([a-z-]+) \|", ra_body, re.M):
        alias_of.setdefault(ag, al)
    cards = part1_cards(open(DOC, encoding="utf-8").read())
    out = [BEGIN, "",
           "<!-- Generated by maintenance/gen_commands_reference.py from the command and agent files, "
           "maintenance/agents_plain.yaml and the Part 1 cards. Do not edit by hand. -->", "",
           f"## Every command in detail ({len(commands)})", "",
           "For each command: what it does, how to run it, whether it changes anything, and **every reviewer it "
           "uses, in plain words**. Engineers can open *Technical detail* under each card.", ""]
    listed = []
    for title, names in GROUPS:
        out.append(f"**{title}:** " + " · ".join(f"[`/{n}`](#detail-{n})" for n in names if n in commands))
        out.append("")
        listed += names
    extra = sorted(set(commands) - set(listed))
    if extra:
        out += ["**Other:** " + " · ".join(f"[`/{n}`](#detail-{n})" for n in extra), ""]
    for title, names in GROUPS + ([("Other", extra)] if extra else []):
        out += [f"### {title}: in detail", ""]
        for n in names:
            if n in commands:
                out += command_card(n, commands[n], agents, plain, cards.get(n))
    used_by = {a: [c for c, v in commands.items() if a in v["agents"]] for a in agents}
    out += [f"## Every reviewer in detail ({len(agents)})", "",
            "Each reviewer (agent) is one specialist. Below: what it checks in plain words, which commands use it, "
            "and how to run it alone. Engineers can open *Technical detail* for its full scope and checklist.", ""]
    order = ["security", "ai-ml-security", "governance", "verification", "review"]
    for cat in order + sorted({a["category"] for a in agents.values()} - set(order)):
        members = [n for n, a in agents.items() if a["category"] == cat]
        if not members:
            continue
        out += [f"### {CATEGORY_TITLES.get(cat, cat)} ({len(members)})", ""]
        for n in members:
            out += agent_entry(n, agents[n], skills, used_by[n], plain, alias_of)
    out.append(END)
    return "\n".join(out) + "\n", commands


def refresh_argument_columns(doc, commands):
    """Set the 'Arguments' cell of each summary-table row to the command's argument-hint.

    Rows are | command | what it does | arguments | agents | output |. Older rows may have been split by
    unescaped pipes inside the hint, so keep the first two and last two cells and rebuild the middle one.
    """
    def fix(m):
        parts = re.split(r"(?<!\\)\|", m.group(0))[1:-1]
        name = parts[0].strip(" `/")
        if name not in commands or len(parts) < 5:
            return m.group(0)
        hint = commands[name]["fm"].get("argument-hint", "").replace("|", "\\|")
        cells = [parts[0].strip(), parts[1].strip(), f"`{hint}`" if hint else "—", parts[-2].strip(), parts[-1].strip()]
        return "| " + " | ".join(cells) + " |"
    return re.sub(r"^\| `/[a-z-]+` \|.*\|$", fix, doc, flags=re.M)


SKELETON = ["## Inputs and rules", "## Diff mode", "## Report standard", "## Steps"]


def format_problems(commands):
    """Every command must follow maintenance/COMMAND_TEMPLATE.md: same title, summary bullets and sections, in order."""
    problems = []
    for name, c in commands.items():
        body = c["body"].lstrip()
        if not body.startswith(f"# /{name}\n"):
            problems.append(f"/{name}: must start with '# /{name}'")
        for row in ("Purpose", "Arguments", "Agents", "Writes", "Changes code", "Asks first", "Diff mode"):
            if not re.search(r"^- \*\*" + re.escape(row) + r":\*\* ", body, re.M):
                problems.append(f"/{name}: summary list is missing the '- **{row}:**' bullet")
        heads = [h for h in re.findall(r"^## .+$", body, re.M)]
        if heads != SKELETON:
            problems.append(f"/{name}: sections must be exactly {SKELETON}, found {heads}")
        if "$ARGUMENTS" not in body.split("## Diff mode")[0]:
            problems.append(f"/{name}: '$ARGUMENTS' must appear under 'Inputs and rules'")
        if "**Report completeness:**" not in body:
            problems.append(f"/{name}: missing the shared Report completeness paragraph")
    full = open(DOC, encoding="utf-8").read()
    if "# Part 1: The simple guide" in full:
        gt = full.split("# Part 1: The simple guide", 1)[1].split("# Part 2: Technical reference", 1)[0]
        for name in commands:
            if f"#### `/{name}`" not in gt:
                problems.append(f"COMMANDS.md Part 1 has no section for /{name}")
        retired_dir = os.path.join(ROOT, "maintenance", "retired-commands")
        for f in glob.glob(os.path.join(retired_dir, "*.md")):
            old = os.path.basename(f)[:-3]
            if old != "README" and re.search(r"(?<![\w/.-])/" + re.escape(old) + r"\b(?![\w.-])", gt):
                problems.append(f"COMMANDS.md Part 1 still mentions the retired /{old}")
    return problems


def main():
    section, commands = build()
    problems = format_problems(commands)
    if problems:
        print("Command format problems (see maintenance/COMMAND_TEMPLATE.md):")
        print("\n".join("  - " + p for p in problems))
        sys.exit(1)
    doc = open(DOC, encoding="utf-8").read()
    if BEGIN in doc:
        new = doc[:doc.index(BEGIN)] + section + doc[doc.index(END) + len(END) + 1:]
    elif "## Every command in detail" in doc or END in doc:
        print("COMMANDS.md has generated sections but a missing BEGIN/END marker; restore the markers "
              "(or delete the old sections) before regenerating, to avoid a duplicate copy.")
        sys.exit(1)
    else:
        marker = "## Terminal commands"
        new = doc.replace(marker, section + "\n" + marker, 1)
    new = refresh_argument_columns(new, commands)
    if "--check" in sys.argv:
        if new != doc:
            print("COMMANDS.md is out of date: run python3 maintenance/gen_commands_reference.py")
            sys.exit(1)
        print("COMMANDS.md is up to date")
        return
    open(DOC, "w", encoding="utf-8").write(new)
    print(f"COMMANDS.md updated: {len(commands)} commands, {section.count('<a id=\"agent-')} agents")


if __name__ == "__main__":
    main()
