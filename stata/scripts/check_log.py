#!/usr/bin/env python3
"""Flag completion evidence in one local Stata text log. No writes or execution."""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys

MARKER = re.compile(r"[A-Za-z][A-Za-z0-9_]{2,127}")
RETURN = re.compile(r"r\(([0-9]{1,9})\)\s*;?", re.I)
PROMPT = re.compile(r"^(?:\d*\.\s+|>\s+)")
CAPTURE = re.compile(r"\bcap(?:t(?:u(?:r(?:e)?)?)?)?\b", re.I)
ISSUE = re.compile(r"(?:^--more--|^break$|^no observations$|^assertion is false$|"
                   r"\bnot found\b|^convergence not achieved|^log (?:off|on)\b|^invalid syntax)", re.I)


def permitted(path):
    parts = [p.casefold() for p in path.parts]
    return not any(p in {".aws", ".ssh", "secrets", ".env"} or p.startswith(".env.")
                   or p.endswith((".pem", ".key")) for p in parts)


def fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def scan(lines, begin=None, end=None):
    if (begin, end) != (None, None):
        if not all(x and MARKER.fullmatch(x) for x in (begin, end)) or begin == end:
            raise ValueError("supply distinct markers")
    events = {k: [] for k in ("opened", "begin", "end", "closed", "inspect", "codes")}
    text_headers = []
    after_close = False
    closing = False
    count = 0
    for count, raw in enumerate(lines, 1):
        line = raw.strip()
        if "\0" in line or line.lower().startswith("{smcl}"):
            raise ValueError("unsupported input")
        if not line or not line.strip("-"):
            continue
        if events["closed"]:
            after_close = True
        rc = RETURN.fullmatch(line)
        if rc and int(rc[1]):
            events["codes"].append({"line": count, "code": int(rc[1])})
        elif line == begin:
            events["begin"].append(count)
        elif line == end:
            events["end"].append(count)
        elif re.match(r"^log type:\s+text$", line, re.I):
            text_headers.append(count)
        elif re.match(r"^opened on:\s+\S", line, re.I):
            events["opened"].append(count)
        elif re.match(r"^closed on:\s+\S", line, re.I):
            events["closed"].append(count)
        else:
            cmd = PROMPT.sub("", line)
            if events["end"] and re.fullmatch(r"\.\s+log\s+close(?:\s+\S+)?", line, re.I):
                closing = True
            elif events["end"] and closing and line.startswith("> "):
                continue  # continuation of a long file path in the closing header
            elif PROMPT.match(line):
                if (CAPTURE.search(cmd) or re.match(r"log\s+(?:on|off)\b", cmd, re.I)
                        or (events["end"] and not re.fullmatch(r"log\s+close(?:\s+\S+)?", cmd, re.I))):
                    events["inspect"].append(count)
            elif ISSUE.search(line):
                events["inspect"].append(count)
    reasons = []
    seq = [events[k] for k in ("opened", "begin", "end", "closed")]
    if not begin:
        reasons.append("markers_not_specified")
    if any(len(x) != 1 for x in seq) or len(text_headers) != 2:
        reasons.append("missing_or_repeated_evidence")
    else:
        start, first, last, stop = (x[0] for x in seq)
        if not text_headers[0] < start < first < last < text_headers[1] < stop:
            reasons.append("unexpected_order")
    if not closing:
        reasons.append("no_close_command_after_marker")
    if after_close:
        reasons.append("data_after_close")
    if events["inspect"]:
        reasons.append("inspect_operations")
    status = "REVIEW" if reasons else "SIGNALS_PRESENT"
    if events["codes"]:
        status = "RETURN_CODE"
    return dict(status=status, lines=count, reasons=reasons, **events)


def check(path, begin=None, end=None):
    path = Path(path)
    if (not permitted(path) or path.is_symlink() or not permitted(path.resolve(strict=True))
            or path.suffix.lower() not in (".log", ".txt")):
        raise ValueError("choose a regular log")
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("regular files only")

    def opener(name, flags):
        return os.open(name, flags | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    with open(path, "r", encoding="utf-8-sig", opener=opener) as stream:
        if fingerprint(os.fstat(stream.fileno())) != fingerprint(before):
            raise ValueError("changed input")
        result = scan(stream, begin, end)
        if fingerprint(os.fstat(stream.fileno())) != fingerprint(before):
            raise ValueError("changed input")
    if fingerprint(path.lstat()) != fingerprint(before):
        raise ValueError("changed input")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("log")
    p.add_argument("--begin", help="expected standalone start token")
    p.add_argument("--end", help="expected standalone end token")
    args = p.parse_args()
    try:
        result = check(args.log, args.begin, args.end)
    except (OSError, ValueError, RuntimeError):
        print(json.dumps({"status":"INPUT_ERROR", "check":"regular UTF-8 .log/.txt, stable file, distinct marker pair"}))
        return 2
    print(json.dumps(result))
    return 0 if result["status"] == "SIGNALS_PRESENT" else 1


if __name__ == "__main__":
    sys.exit(main())
