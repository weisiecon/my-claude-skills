"""Inspect selected TeX logs and PDF artifacts locally. Never build, edit or approve a submission."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET


LOG_RULES = [
    ("tex_error", r"^\s*!|:\d+:\s*(?:LaTeX|Package \S+|Class \S+|pdfTeX) Error:|"
                  r"Emergency stop|Fatal error occurred|No pages of output"),
    ("undefined_citation", r"Citation .*undefined|undefined citations"),
    ("undefined_reference", r"Reference .*undefined|undefined references"),
    ("duplicate_label", r"multiply[- ]defined|multiply defined labels"),
    ("missing_glyph", r"Missing character:"),
    ("overfull_box", r"Overfull \\[hv]box"),
    ("underfull_box", r"Underfull \\[hv]box"),
    ("rerun_requested", r"Rerun to get|Please \(re\)run|Rerun LaTeX|Label\(s\) may have changed"),
    ("log_warning", r"(?:LaTeX|Package \S+|Class \S+|pdfTeX|LuaTeX).*?warning[: (]"),
]
BIB_RULES = [
    ("bibliography_error", r"\b(?:ERROR|FATAL)\s*[-:]|^I couldn't open|^Repeated entry|"
                           r"There (?:was|were) [1-9][0-9]* error message"),
    ("bibliography_warning", r"Warning--|\bWARN\s*[-:]|\bWarnings:\s*[1-9]"),
]
LOCAL = re.compile(r"(?i)(?:file:/|/(?:home|users|mnt/[a-z]|private|tmp)/|[a-z]:\\(?:users|documents)\\)")
CONTACT = re.compile(r"(?i)(?:mailto:|[\w.+-]+@[\w.-]+\.[a-z]{2,})")
ORCID = re.compile(r"(?i)(?:orcid\.org/|\b\d{4}-\d{4}-\d{4}-\d{3}[\dx]\b)")


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("regular file required")
    return path.stat()


def tool(name, args, data):
    """Pass PDF bytes on stdin. Keep tool output and diagnostics private."""
    exe = shutil.which(name)
    if not exe or not Path(exe).is_absolute() or Path(exe).resolve().parent == Path.cwd():
        raise OSError("reader unavailable")
    run = subprocess.run([exe, *args], input=data, capture_output=True, timeout=45,
                         env=dict(os.environ, LC_ALL="C"), check=False)
    if run.returncode:
        raise OSError("reader failed")
    return run.stdout, bool(run.stderr.strip())


class SingleInput(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"use {option_string} once per run")
        setattr(namespace, self.dest, values)


class Audit:
    def __init__(self, args):
        self.args = args
        self.inputs = {}
        self.flags = []
        self.gaps = []
        self.pages = None
        self.text_pages = None
        self.log_output_marker = None

    def flag(self, kind, where, **location):
        self.flags.append({"kind": kind, "input": where, **location})

    def gap(self, where, why):
        self.gaps.append({"input": where, "reason": why})

    def read(self, role):
        path = getattr(self.args, role)
        if path is None:
            return None
        try:
            if path.suffix.lower() != "." + role:
                raise ValueError("unexpected format")
            info = regular(path)
            data = path.read_bytes()
            end = regular(path)
            if not data or any(getattr(info, key) != getattr(end, key)
                               for key in ("st_size", "st_mtime_ns", "st_ino", "st_dev")):
                raise ValueError("empty or changed")
        except (OSError, ValueError):
            self.gap(role, "unavailable_empty_or_changed")
            return None
        self.inputs[role] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        return data, info.st_mtime_ns

    def log(self, role, data):
        text = data.decode("utf-8-sig", errors="replace")
        if "\ufffd" in text or "\x00" in text:
            self.gap(role, "check_encoding")
        if role == "log":
            self.log_output_marker = bool(re.search(r"^Output written on ", text, re.M))
            if not self.log_output_marker:
                self.flag("no_output_marker", role)
        elif not re.search(r"This is BibTeX|This is Biber|\b(?:INFO|WARN|ERROR)\s+-", text):
            self.gap(role, "unknown_bibliography_log")
        rules = LOG_RULES if role == "log" else BIB_RULES
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in rules:
                if re.search(pattern, line, re.I):
                    self.flag(label, role, line=number)
                    break

    def signals(self, text, where, **location):
        if LOCAL.search(text):
            self.flag("local_path_signal", where, **location)
        if self.args.blind:
            for kind, pattern in (("contact_signal", CONTACT), ("orcid_signal", ORCID)):
                if pattern.search(text):
                    self.flag(kind, where, **location)

    def info(self, raw):
        text = raw.decode("utf-8", errors="replace")
        pages = re.search(r"(?m)^Pages:[ \t]+([0-9]+)[ \t]*$", text)
        if not pages or int(pages[1]) < 1:
            raise ValueError("page count unavailable")
        self.pages = int(pages[1])
        if self.args.max_pages and self.pages > self.args.max_pages:
            self.flag("physical_page_limit_exceeded", "pdf")
        if self.args.blind and re.search(r"(?m)^Author:[ \t]*[^\s]", text):
            self.flag("author_field_present", "properties")
        self.signals(text, "properties")

    def xmp(self, raw):
        if not raw.strip():
            return
        xmp = ET.fromstring(raw)
        if self.args.blind:
            def is_person_field(name):
                return name.rsplit("}", 1)[-1].lower() in {"creator", "author"}

            for tag in xmp.iter():
                named = is_person_field(tag.tag) and "".join(tag.itertext()).strip()
                if named or any(is_person_field(k) and v.strip() for k, v in tag.attrib.items()):
                    self.flag("xmp_author_signal", "xmp")
                    break
        self.signals(raw.decode("utf-8", errors="replace"), "xmp")

    def links(self, raw):
        self.signals(raw.decode("utf-8", errors="replace"), "links")

    def boxes(self, raw):
        pages = ET.fromstring(raw).findall(".//{*}page")
        if not pages or (self.pages is not None and len(pages) != self.pages):
            raise ValueError("page mismatch")
        self.text_pages = 0
        for i, page in enumerate(pages, 1):
            width, height = (float(page.attrib[k]) for k in ("width", "height"))
            if not all(math.isfinite(x) and x > 0 for x in (width, height)):
                raise ValueError("invalid page size")
            words = page.findall(".//{*}word")
            if not words:
                self.gap("page_" + str(i), "no_extracted_words")
                continue
            self.text_pages += 1
            outside = 0
            for word in words:
                x, y, u, v = (float(word.attrib[k]) for k in ("xMin", "yMin", "xMax", "yMax"))
                if not all(math.isfinite(z) for z in (x, y, u, v)):
                    raise ValueError("invalid bounding box")
                if min(x, y) < -0.5 or u > width + 0.5 or v > height + 0.5:
                    outside += 1
            if outside:
                self.flag("word_outside_page", "pdf", page=i, words=outside)
            self.signals(" ".join(w.text or "" for w in words), "text", page=i)

    def pdf(self, data):
        jobs = [
            ("properties", "pdfinfo", ["-enc", "UTF-8", "-"], self.info),
            ("xmp", "pdfinfo", ["-meta", "-"], self.xmp),
            ("links", "pdfinfo", ["-url", "-"], self.links),
            ("text", "pdftotext", ["-bbox", "-cropbox", "-enc", "UTF-8", "-", "-"], self.boxes),
        ]
        for part, name, args, check in jobs:
            try:
                raw, diagnostics = tool(name, args, data)
                if diagnostics:
                    self.gap(part, "reader_diagnostics")
                check(raw)
            except (OSError, subprocess.TimeoutExpired, ET.ParseError, ValueError, KeyError):
                self.gap(part, "reader_unavailable_or_unreadable")

    def run(self):
        source_times = []
        for n, source in enumerate(self.args.source, 1):
            try:
                source_times.append((n, regular(source).st_mtime_ns))
            except (OSError, ValueError):
                self.gap("source_" + str(n), "source_unavailable")
        for role in ("log", "blg", "pdf"):
            supplied = self.read(role)
            if supplied is None:
                continue
            data, modified = supplied
            for n, stamp in source_times:
                if modified < stamp:
                    self.flag("older_than_source", role, source_number=n)
            if role == "pdf":
                self.pdf(data)
            else:
                self.log(role, data)
        return {
            "inputs": self.inputs, "blind_signals_requested": self.args.blind,
            "sources_compared": len(source_times), "max_physical_pages": self.args.max_pages,
            "physical_pages": self.pages, "pages_with_words": self.text_pages,
            "log_output_marker": self.log_output_marker,
            "flag_counts": dict(Counter(f["kind"] for f in self.flags)),
            "flags": self.flags, "unchecked": self.gaps,
            "scope": "Selected signals only. Verify version, pages, anonymity and evidence separately."
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for role in ("pdf", "log", "blg"):
        parser.add_argument("--" + role, type=Path, action=SingleInput)
    parser.add_argument("--blind", action="store_true", help="flag potential PDF identity signals")
    parser.add_argument("--max-pages", type=int, action=SingleInput, help="limit for all physical PDF pages")
    parser.add_argument("--source", action="append", type=Path, default=[], help="compare mtime only")
    args = parser.parse_args(argv)
    if not any((args.pdf, args.log, args.blg)):
        parser.error("supply at least one PDF, TeX log or bibliography log")
    if (args.blind or args.max_pages is not None) and not args.pdf:
        parser.error("PDF options require --pdf")
    if args.max_pages is not None and args.max_pages < 1:
        parser.error("use a positive physical page limit")
    result = Audit(args).run()
    print(json.dumps(result, indent=2))
    return 2 if result["unchecked"] else int(bool(result["flags"]))


if __name__ == "__main__":
    sys.exit(main())
