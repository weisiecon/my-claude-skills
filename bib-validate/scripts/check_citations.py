"""Read explicitly selected sources and report literal citation and entry keys as JSON.

Pure standard library. No TeX execution, external calls, implicit includes or writes.
This is a static cross-check, not a TeX or BibTeX interpreter.
"""
import argparse
from bisect import bisect_right
from collections import defaultdict
import json
from pathlib import Path
import re


CITE = re.compile(
    r"(?:[Cc]ite(?:t|p|alt|alp|author|yearpar|year|num|text|title|date|url|field)?"
    r"|(?:[Aa]uto|[Pp]aren|[Tt]ext|[Ss]mart|[Ss]uper|[Ff]oot|[Ff]ootfull|full|no|[Pp]age)cite)s?"
)
TOKEN = re.compile(
    r"(?P<comment>%[^\n]*)"
    r"|(?P<env>\\begin\s*\{(?P<envname>verbatim\*?|Verbatim|lstlisting|minted|comment)\})"
    r"|(?P<inline>\\verb\*?(?![a-zA-Z])(?P<delim>[^\sA-Za-z*]).*?(?P=delim))"
    r"|\\(?P<cmd>[a-zA-Z]+|.)"
)
BIB = re.compile(r"(?m)(?:^|(?<=[})]))[ \t]*@([a-zA-Z][\w-]*)\s*([({])")
KEY = re.compile(r"([^\s,{}()]+)\s*,")
DOI = re.compile(r"(?i)^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)")
IGNORED = {"comment", "preamble", "string"}


def skip(text, pos):
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
        elif text[pos] == "%":
            end = text.find("\n", pos)
            pos = len(text) if end < 0 else end + 1
        else:
            break
    return pos


def end_group(text, pos, bib=False):
    """Return position after the matched group or None for incomplete input."""
    closing = {"[": "]", "{": "}", "(": ")", '"': '"'}
    stack = [closing[text[pos]]]
    i = pos + 1
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "%" and not bib:
            i = skip(text, i)
            continue
        if ch == stack[-1]:
            stack.pop()
            if not stack:
                return i + 1
        elif ch == "{":
            stack.append("}")
        elif bib and ch == '"' and len(stack) == 1 and text[pos] != '"':
            stack.append('"')
        elif not bib and ch == "[" and stack[-1] == "]":
            stack.append("]")
        i += 1
    return None


def location_fn(path, text):
    newlines = [i for i, ch in enumerate(text) if ch == "\n"]
    return lambda pos: f"{path}:{1 + bisect_right(newlines, pos)}"


def collect_tex(text, at, cited, defined, warnings):
    pos, count, wildcard = 0, 0, False
    while match := TOKEN.search(text, pos):
        pos = match.end()
        if match["env"]:
            stop = re.compile(r"\\end\s*\{" + re.escape(match["envname"]) + r"\}").search(text, pos)
            if not stop:
                warnings.append(f"{at(match.start())} unterminated environment")
                break
            pos = stop.end()
            continue
        cmd = match["cmd"]
        if not cmd:
            continue
        if cmd != "bibitem" and not CITE.fullmatch(cmd):
            if "cite" in cmd.lower() or cmd in {"includeonly", "refsection", "newrefsection"}:
                warnings.append(f"{at(match.start())} review \\{cmd} manually")
            continue
        if cmd != "bibitem":
            count += 1
        pos = skip(text, pos)
        if text.startswith("*", pos):
            pos += 1
        many = cmd.lower().endswith("cites")
        start = match.start()
        while True:
            pos = skip(text, pos)
            while pos < len(text) and text[pos] in ("[(" if many else "["):
                stop = end_group(text, pos)
                if stop is None:
                    break
                pos = skip(text, stop)
            stop = end_group(text, pos) if text.startswith("{", pos) else None
            if stop is None:
                warnings.append(f"{at(start)} unresolved \\{cmd} argument")
                break
            arg = re.sub(r"(?<!\\)%[^\n]*\n?", "", text[pos + 1:stop - 1])
            for token in arg.split(","):
                key = token.strip()
                if key == "*" and cmd == "nocite":
                    wildcard = True
                elif not key or re.search(r"[\\{}\s#*]", key):
                    warnings.append(f"{at(start)} dynamic or empty key in \\{cmd}")
                else:
                    (defined if cmd == "bibitem" else cited)[key].append(at(start))
            pos = stop
            next_pos = skip(text, pos)
            if not (many and next_pos < len(text) and text[next_pos] in "[{"):
                break
            start = next_pos
    return count, wildcard

def collect_bib(text, at, defined, dois, warnings):
    pos = 0
    while match := BIB.search(text, pos):
        offset = match.start(2)
        stop = end_group(text, offset, bib=True)
        loc = at(offset)
        if stop is None:
            warnings.append(f"{loc} incomplete entry, inspect manually")
            pos = offset + 1
            continue
        pos = stop
        if match[1].lower() in IGNORED:
            continue
        key = KEY.match(text, skip(text, offset + 1), stop)
        if not key:
            warnings.append(f"{loc} unrecognized entry header")
            continue
        defined[key[1]].append(loc)
        i = skip(text, key.end())
        seen = set()
        while i < stop - 1:
            field = re.compile(r"([\w-]+)\s*=\s*").match(text, i, stop)
            if not field:
                warnings.append(f"{loc} inspect remaining fields manually")
                break
            name = field[1].lower()
            if name in seen:
                warnings.append(f"{loc} duplicate field {name}")
            seen.add(name)
            i = field.end()
            if i >= stop - 1:
                warnings.append(f"{loc} missing {name} value")
                break
            if text[i] in '{"':
                end = end_group(text, i, bib=True)
                if not end or end > stop - 1:
                    warnings.append(f"{loc} inspect {name} manually")
                    break
                value = text[i+1:end-1]
                i = end
            else:
                end = re.compile(r"[^,\s}()#]*").match(text, i, stop).end()
                value, i = text[i:end], end
            i = skip(text, i)
            if i < stop - 1 and text[i] != ",":
                warnings.append(f"{loc} complex {name} field, review manually")
                break
            if name == "doi":
                doi = DOI.sub("", value.strip()).casefold()
                if doi.startswith("10.") and "/" in doi:
                    dois[doi].append({"key": key[1], "location": loc})
                else:
                    warnings.append(f"{loc} check DOI format")
            if name in {"crossref", "xdata", "ids", "xref", "related"}:
                warnings.append(f"{loc} check {name} before judging missing or unused keys")
            i = skip(text, i + 1)


def scan(tex=(), bib=()):
    cited, defined, dois = defaultdict(list), defaultdict(list), defaultdict(list)
    warnings, count, wildcard = [], 0, False
    inputs = set()
    for kind, paths in (("tex", tex), ("bib", bib)):
        for path in paths:
            path = Path(path)
            resolved = path.resolve()
            if resolved in inputs:
                continue
            inputs.add(resolved)
            if resolved.suffix.lower() != "." + kind or not resolved.is_file():
                raise ValueError(f"expected a regular .{kind} file at {path}")
            data = path.read_text(encoding="utf-8-sig")
            at = location_fn(path, data)
            if kind == "bib":
                collect_bib(data, at, defined, dois, warnings)
            else:
                commands, all_keys = collect_tex(data, at, cited, defined, warnings)
                count += commands
                wildcard |= all_keys
    missing = sorted(cited.keys() - defined.keys())
    return {
        "commands": count, "distinct_cited": len(cited), "entry_rows": sum(map(len, defined.values())),
        "distinct_defined": len(defined), "nocite_all": wildcard,
        "missing": {k: cited[k] for k in missing} if tex else None,
        "unused_candidates": sorted(defined.keys() - cited.keys()) if tex and not wildcard else None,
        "duplicate_keys": {k: v for k, v in defined.items() if len(v) > 1},
        "duplicate_dois": {k: v for k, v in dois.items() if len(v) > 1},
        "warnings": warnings, "scope": "Literal keys in explicitly listed files only",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tex", type=Path, nargs="+", default=[])
    parser.add_argument("--bib", type=Path, nargs="+", default=[])
    args = parser.parse_args()
    if not (args.tex or args.bib):
        parser.error("supply --tex, --bib, or both")
    try:
        result = scan(args.tex, args.bib)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
