#!/usr/bin/env python3
"""Check declarations in a simple pipeline.md. Never open the referenced paths."""
import argparse
from collections import defaultdict
from graphlib import TopologicalSorter, CycleError
import json
import os
from pathlib import Path
import re
import stat
import sys

MAIN = "## Pipeline Table"
FIG = "## Figure & Table Manifest"
FIELDS = {MAIN: ["#", "Script", "Purpose", "Inputs", "Outputs", "Depends", "Paper"],
          FIG: ["Paper Reference", "Producing Script", "Output File"]}


def require(condition):
    if not condition:
        raise ValueError("unrecognized manifest")


def paths(cell, one=False):
    if not one and cell in {"none", "--"}:
        return []
    items = re.split(r",\s*", cell)
    require(not one or len(items) == 1)
    result = []
    for item in items:
        require(re.fullmatch(r"`[^`\\:|,*?<>$\x00-\x1f]+`", item))
        path = item[1:-1]
        require(all(p == p.strip() and p not in {"", ".", "..", "~"} for p in path.split("/")))
        require(path not in result)
        result.append(path)
    return result


def rows(text):
    sections = {}
    focus = None
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                fence = None
            continue
        marker = re.match(r"^(`{3,}|~{3,})", line)
        if marker:
            require(not focus)
            fence = marker[1]
        elif line.startswith("#"):
            focus = line if line in FIELDS else None
            if focus:
                require(focus not in sections)
                sections[focus] = []
        elif focus:
            require(line.startswith("|") and line.endswith("|"))
            cells = [x.strip() for x in line[1:-1].split("|")]
            require(len(cells) == len(FIELDS[focus]) and all(cells))
            sections[focus].append((number, cells))
    require(MAIN in sections and fence is None)
    for key, table in sections.items():
        require(len(table) >= 3 and table[0][1] == FIELDS[key])
        require(all(re.fullmatch(r":?-{3,}:?", cell) for cell in table[1][1]))
        sections[key] = table[2:]
    return sections


def analyze(text):
    tables = rows(text)
    scripts = {}
    outputs = defaultdict(list)
    issues = []
    external = []
    graph = {}
    for n, (_, script, _, inputs, products, deps, _) in tables[MAIN]:
        name = paths(script, one=True)[0]
        require(name not in scripts)
        scripts[name] = (n, paths(inputs), paths(deps))
        for product in paths(products):
            outputs[product].append(name)
    for producers in outputs.values():
        if len(producers) > 1:
            issues.append(["multiple_writers", [scripts[x][0] for x in producers]])
    for name, (n, inputs, deps) in scripts.items():
        graph[name] = set(deps).intersection(scripts)
        if set(deps).difference(scripts):
            issues.append(["unknown_prerequisite", n])
        for item in inputs:
            writers = outputs.get(item, [])
            if not writers:
                external.append(n)
            elif len(writers) == 1:
                src = writers[0]
                graph[name].add(src)
                if src not in deps:
                    issues.append(["undeclared_edge", [scripts[src][0], n]])
    try:
        order = [scripts[name][0] for name in TopologicalSorter(graph).static_order()]
    except CycleError as e:
        issues.append(["cycle", [scripts[x][0] for x in e.args[1]]])
        order = []
    for n, (_, producer, product) in tables.get(FIG, []):
        key = paths(product, one=True)[0]
        if paths(producer, one=True)[0] not in outputs.get(key, ()):
            issues.append(["unmatched_output", n])
    return {"status": "REVIEW" if issues else "DECLARATIONS_CONSISTENT",
            "script_rows": len(scripts), "paper_rows": len(tables.get(FIG, ())),
            "possible_order_lines": order, "inputs_without_listed_writer": sorted(set(external)),
            "issues": issues}


def fingerprint(st):
    return (st.st_dev, st.st_ino, st.st_size, st.st_ctime_ns, st.st_mtime_ns)


def permitted(path):
    parts = [p.casefold() for p in path.parts]
    return not any(p in {".aws", ".ssh", "secrets", ".env"} or p.startswith(".env.")
                   or p.endswith((".pem", ".key")) for p in parts)


def check(path):
    path = Path(path)
    require(permitted(path) and path.suffix.lower() == ".md" and not path.is_symlink())
    require(permitted(path.resolve(strict=True)))
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode))

    def opener(name, flags):
        return os.open(name, flags | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    with open(path, encoding="utf-8-sig", opener=opener) as stream:
        require(fingerprint(os.fstat(stream.fileno())) == fingerprint(before))
        text = stream.read()
        require("\x00" not in text)
        result = analyze(text)
        require(fingerprint(os.fstat(stream.fileno())) == fingerprint(before))
    require(fingerprint(path.lstat()) == fingerprint(before))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest")
    args = p.parse_args()
    try:
        result = check(args.manifest)
    except (ValueError, OSError, RuntimeError):
        print(json.dumps({"status":"INPUT_ERROR", "check":"stable regular UTF-8 .md file and supported tables"}))
        return 2
    print(json.dumps(result))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
