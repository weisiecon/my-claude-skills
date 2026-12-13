"""Read-only structural checks for one revision round. No network, TeX engine or file writes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

IDENT = re.compile(r"(E|R[1-9][0-9]*)-C[1-9][0-9]*(?:\.[1-9][0-9]*)*")
ROUND = re.compile(r"^\s*(?:<!--|%)\s*round:\s*([A-Za-z0-9._-]+?)\s*(?:-->)?\s*$", re.I)
STATES = {"pending", "blocked", "drafted", "verified", "responded"}
DRAFT = re.compile(r"\\(?:draftfield|todo)\b|\b(?:TODO|TBD|FIXME)\b|\[Your response\b", re.I)
DYNAMIC = re.compile(
    r"\\(?:input|include|(?:re)?newcommand|if\w*|verb|endinput|write|directlua|"
    r"(?:begin|end)\{(?:comment|verbatim)\})(?![a-zA-Z])"
)
HEADING = re.compile(r"\\commentheading\{([^{}]*)\}")
SECTION = re.compile(r"\\reviewersection\{([1-9][0-9]*)\}")
LOCATION = re.compile(r"\\(?:manuscriptref\{([^{}]*)\}\{([^{}]*)\}|revisionlocation\{([^{}]*)\})")
BLOCK = re.compile(r"\\begin\{(refcomment|response)\}(.*?)\\end\{\1\}", re.S)


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular input")
    return path.read_text(encoding="utf-8-sig")


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip()[1:-1])]


def separator(line, width):
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        return False
    parts = cells(line)
    return len(parts) == width and all(re.fullmatch(r":?-{3,}:?", v) for v in parts)


def strip_comment(line):
    for m in re.finditer(r"(\\*)%", line):
        if len(m[1]) % 2 == 0:
            return line[:m.end() - 1]
    return line


def compact(text):
    return " ".join(text.split())


class Audit:
    def __init__(self):
        self.issues = []
        self.counts_requested = False
        self.rounds = {}
        self.matrix = {}
        self.points = {"transcript": {}, "letter": {}}
        self.answered = set()
        self.located = set()
        self.compared = set()
        self.unknown = []

    def flag(self, code, where, ident=None, line=None):
        issue = {"code": code, "input": where}
        if ident:
            issue["id"] = ident
        if line:
            issue["line"] = line
        self.issues.append(issue)

    def scope(self, where, text):
        values = [m[1] for line in text.splitlines() if (m := ROUND.fullmatch(line))]
        markers = sum(bool(re.match(r"^\s*(?:<!--|%)\s*round:", line, re.I)) for line in text.splitlines())
        if markers != len(values):
            self.flag("invalid_round_tag", where)
            return
        if not values:
            self.unknown.append(where)
        elif len(values) != 1 or values[0] == "REPLACE-ROUND":
            self.flag("invalid_round_tag", where)
        else:
            self.rounds[where] = values[0]

    def tracker(self, text, check_counts=False):
        self.scope("tracker", text)
        lines = text.splitlines()
        self.counts_requested = check_counts
        tables = 0
        categories = {}
        for i, line in enumerate(lines):
            if not line.strip().startswith("|"):
                continue
            header = [v.casefold() for v in cells(line)]
            if not {"id", "comment", "status"} <= set(header):
                continue
            tables += 1
            if not line.strip().endswith("|") or len(set(header)) != len(header):
                self.flag("bad_header", "tracker", line=i+1)
            if i + 1 == len(lines) or not separator(lines[i+1], len(header)):
                self.flag("bad_separator", "tracker", line=i+2)
            for j in range(i+2, len(lines)):
                raw = lines[j].strip()
                if not raw.startswith("|"):
                    for offset in range(j, len(lines)):
                        suspect = lines[offset].strip()
                        if suspect.startswith("#"):
                            break
                        if "|" in suspect and len(cells(suspect)) == len(header):
                            self.flag("interrupted_matrix", "tracker", line=offset+1)
                            break
                    break
                parts = cells(raw)
                if not raw.endswith("|") or len(parts) != len(header):
                    self.flag("bad_row", "tracker", line=j+1)
                    continue
                row = dict(zip(header, parts))
                key = row["id"].strip(chr(96))
                tag = IDENT.fullmatch(key)
                if not tag or key in self.matrix:
                    self.flag("duplicate_id" if tag else "bad_id", "tracker", key if tag else None, j+1)
                    continue
                role = tag[1]
                label = row.get("reviewer", role).lower().replace(" ", "")
                aliases = {"e", "editor"} if role == "E" else {role.lower(), role[1:], "reviewer"+role[1:]}
                if label not in aliases:
                    self.flag("wrong_role", "tracker", key, j+1)
                if (not row["comment"] or ("source" in row and
                                           (not row["source"] or DRAFT.search(row["source"])))):
                    self.flag("missing_excerpt_or_source", "tracker", key, j+1)
                status = row["status"].casefold()
                if status not in STATES:
                    self.flag("unknown_status", "tracker", key, j+1)
                    status = "unknown"
                revision = row.get("revision", "").casefold()
                if revision not in ("", "changed", "unchanged"):
                    self.flag("unknown_revision", "tracker", key, j+1)
                    revision = ""
                self.matrix[key] = (status, revision)
                categories[key] = (row.get("type", "").casefold(), row.get("priority", "").casefold())
        if tables != 1 or not self.matrix:
            self.flag("missing_or_multiple_matrices", "tracker")
        for key in self.matrix:
            if any(other.startswith(key+".") for other in self.matrix):
                self.flag("parent_and_child_counted", "tracker", key)
        if check_counts:
            self.summaries(lines, categories)

    def summaries(self, lines, categories):
        """Recompute the three optional summary tables in the supplied layout."""
        types = ["major", "minor", "editorial", "question", "praise"]
        priorities = ["critical", "high", "medium", "low"]
        states = ["pending", "drafted", "blocked", "verified", "responded"]
        headers = {
            "role": ["role", "source paragraphs", "answerable items", *types],
            "priority": [*priorities, "total items"],
            "status": [*states, "total items"],
        }
        roles = Counter(k.split("-")[0] for k in self.matrix)
        kinds = Counter(categories[k][0] for k in self.matrix)
        urgency = Counter(categories[k][1] for k in self.matrix)
        statuses = Counter(s for s, _ in self.matrix.values())
        for key, (kind, priority) in categories.items():
            if kind not in types or priority not in priorities:
                self.flag("unknown_category", "tracker", key)
        for name, header in headers.items():
            found = [i for i, line in enumerate(lines) if line.strip().startswith("|")
                     and [x.casefold() for x in cells(line)] == header]
            if len(found) != 1:
                self.flag("missing_or_multiple_" + name + "_tables", "tracker")
                continue
            start = found[0]
            if start + 1 == len(lines) or not separator(lines[start+1], len(header)):
                self.flag("bad_separator", "tracker", line=start+2)
            rows = []
            for raw in lines[start+2:]:
                if not raw.strip().startswith("|"):
                    break
                if not raw.strip().endswith("|"):
                    self.flag("bad_row", "tracker", line=start+3+len(rows))
                rows.append(cells(raw))
            total = str(len(self.matrix))
            if name == "role":
                expected = {}
                for role, count in roles.items():
                    counts = Counter(categories[k][0] for k in self.matrix if k.startswith(role+"-"))
                    label = "editor" if role == "E" else "reviewer " + role[1:]
                    expected[label] = [str(count), *(str(counts[t]) for t in types)]
                expected["total"] = [total, *(str(kinds[t]) for t in types)]
                given = {r[0].casefold(): r[2:] for r in rows if len(r) == len(header)}
                valid = len(rows) == len(expected) and given == expected
                if valid:
                    paragraphs = {r[0].casefold(): r[1] for r in rows}
                    valid = all(re.fullmatch(r"[0-9]{1,9}", v) for v in paragraphs.values())
                    if valid:
                        valid = int(paragraphs.pop("total")) == sum(map(int, paragraphs.values()))
            else:
                counter = urgency if name == "priority" else statuses
                valid = rows == [[*(str(counter[x]) for x in header[:-1]), total]]
            if not valid:
                self.flag(name + "_summary_mismatch", "tracker", line=start+1)

    def tex(self, text, kind, where):
        self.scope(where, text)
        lines = [strip_comment(line).strip() for line in text.splitlines()]
        begin, end = r"\begin{document}", r"\end{document}"
        if lines.count(begin) != 1 or lines.count(end) != 1 or lines.index(begin) >= lines.index(end):
            self.flag("unsupported_document", where)
            return
        start, stop = lines.index(begin)+1, lines.index(end)
        role, key, pos, body = None, None, None, []

        def finish():
            if key:
                self.inspect(key, "\n".join(body), kind, where, pos)

        for i in range(start, stop):
            line = lines[i]
            if not line:
                continue
            if DRAFT.search(line):
                self.flag("draft_marker", where, key, i+1)
            if DYNAMIC.search(line):
                self.flag("inspect_dynamic_tex", where, key, i+1)
            match, section = HEADING.fullmatch(line), SECTION.fullmatch(line)
            if line == r"\editorsection" or section:
                finish()
                key, body = None, []
                role = "R"+section[1] if section else "E"
            elif match:
                finish()
                key, body, pos = match[1], [], i+1
                tag = IDENT.fullmatch(key)
                if not tag:
                    self.flag("bad_id", where, line=pos)
                    key = None
                elif tag[1] != role:
                    self.flag("wrong_role", where, key, pos)
            elif re.search(r"\\(?:commentheading|reviewersection|editorsection)\b", line):
                self.flag("unsupported_heading", where, line=i+1)
            elif key:
                body.append(line)
            elif re.search(r"\\(?:begin|end)\{(?:response|refcomment)\}", line):
                self.flag("orphan_block", where, line=i+1)
        finish()
        if not any(HEADING.fullmatch(x) for x in lines[start:stop]):
            self.flag("no_headings", where)

    def inspect(self, key, body, kind, where, line):
        points = self.points[kind]
        if key in points:
            self.flag("duplicate_id", where, key, line)
            return
        matches = list(BLOCK.finditer(body))
        order = ["refcomment", "response"] if kind == "letter" else ["refcomment"]
        delimiters = re.findall(r"\\(?:begin|end)\{(?:refcomment|response)\}", body)
        valid = [m[1] for m in matches] == order and len(delimiters) == 2 * len(order)
        if not valid:
            self.flag("check_blocks", where, key, line)
        values = {m[1]: compact(m[2]) for m in matches}
        quote = values.get("refcomment", "")
        points[key] = quote
        if not quote or DRAFT.search(quote) or not re.search(r"[^\W_]", quote):
            self.flag("missing_quote", where, key, line)
        if kind == "letter":
            reply = values.get("response", "")
            if not reply or DRAFT.search(reply) or not re.search(r"[^\W_]", re.sub(r"\\[A-Za-z]+", "", reply)):
                self.flag("missing_reply", where, key, line)
            elif valid:
                self.answered.add(key)
            unquoted = BLOCK.sub(lambda m: m[2] if m[1] == "response" else "", body)
            for match in LOCATION.finditer(unquoted):
                if all(re.search(r"[^\W_]", value) and not DRAFT.search(value)
                       for value in match.groups() if value is not None):
                    self.located.add(key)

    def result(self, expected, transcript, letter):
        ids = set(self.matrix)
        if len(set(self.rounds.values())) > 1:
            self.flag("mixed_rounds", "inputs")
        if expected:
            if any(not IDENT.fullmatch(k) for k in expected) or len(set(expected)) != len(expected):
                self.flag("bad_expected_ids", "expected")
            else:
                self.compare(set(expected), ids, "tracker")
        if transcript:
            self.compare(ids, set(self.points["transcript"]), "transcript")
        if letter:
            self.compare(ids, set(self.points["letter"]), "letter")
            for k, (status, revision) in self.matrix.items():
                if k not in self.answered and status in {"verified", "responded", "drafted"}:
                    self.flag("status_without_reply", "tracker", k)
                if revision == "changed" and k not in self.located:
                    self.flag("missing_change_location", "letter", k)
        if letter and transcript:
            for k in sorted(ids & self.points["letter"].keys() & self.points["transcript"].keys()):
                if self.points["letter"][k] != self.points["transcript"][k]:
                    self.flag("quote_difference", "letter", k)
                elif self.points["transcript"][k] and not DRAFT.search(self.points["transcript"][k]):
                    self.compared.add(k)
        return {
            "items": len(ids), "roles": dict(Counter(k.split("-")[0] for k in self.matrix)),
            "statuses": dict(Counter(v[0] for v in self.matrix.values())),
            "open_ids": sorted(k for k,(s,_) in self.matrix.items() if s not in {"verified","responded"}),
            "round_tag_missing": self.unknown, "expected_count": len(expected) if expected else None,
            "transcribed": len(ids & self.points["transcript"].keys()) if transcript else None,
            "reply_text_found": len(ids & self.answered) if letter else None,
            "quotes_equal": len(self.compared) if transcript and letter else None,
            "location_present": sorted(ids & self.located) if letter else None,
            "revision_unspecified": sorted(k for k,(_,r) in self.matrix.items() if not r),
            "summary_check_requested": self.counts_requested, "issues": self.issues,
            "scope": "Literal structure only. Check original sources, evidence, audience and final pages separately."
        }

    def compare(self, expected, found, where):
        for key in sorted(expected-found):
            self.flag("missing_id", where, key)
        for key in sorted(found-expected):
            self.flag("unexpected_id", where, key)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--tracker", required=True, type=Path)
    parser.add_argument("--transcript", type=Path)
    parser.add_argument("--letter", action="append", type=Path, default=[])
    parser.add_argument("--expected", nargs="+", metavar="ID")
    parser.add_argument("--check-counts", action="store_true",
                        help="reconcile all three tracker summary tables")
    args = parser.parse_args(argv)
    audit = Audit()
    try:
        audit.tracker(read(args.tracker), args.check_counts)
        if args.transcript:
            audit.tex(read(args.transcript), "transcript", "transcript")
        for number, path in enumerate(args.letter, 1):
            audit.tex(read(path), "letter", f"letter{number}")
    except (OSError, ValueError):
        print("Cannot read a supplied UTF-8 file. Coverage unknown.", file=sys.stderr)
        return 2
    result = audit.result(args.expected, bool(args.transcript), bool(args.letter))
    print(json.dumps(result, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
