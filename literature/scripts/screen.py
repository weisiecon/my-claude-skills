"""Compare local candidates, project bibliographies and Zotero exports. Never sync."""
import argparse
import difflib
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import unquote, urlsplit

JOURNALS = {"article-journal", "journal-article", "journalArticle"}
WORKING = {"posted-content", "preprint", "working-paper", "report", "techreport"}
PREFIX = re.compile(r"^doi:\s*", re.I)
DOI = re.compile(r"10\.[0-9]{4,9}/[^\s<>]+", re.I)


def plain(value):
    if isinstance(value, str) or type(value) is int:
        return " ".join(str(value).split())
    if value is None:
        return ""
    raise ValueError("unexpected field type")


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKC", s).casefold() if c.isalnum())


def titleform(s):
    # Preserve mathematical signs, decimals and word boundaries in strong matches.
    return unicodedata.normalize("NFKC", s).casefold().translate(
        str.maketrans({"’": "'", "‐": "-", "‑": "-"}))


def identifier(value, *, fold=True):
    value = PREFIX.sub("", plain(value))
    if value.lower().startswith(("http://", "https://")):
        u = urlsplit(value)
        if u.netloc.lower() not in ("doi.org", "dx.doi.org") or u.query or u.fragment:
            return ""
        value = unquote(u.path.removeprefix("/"))
    if not DOI.fullmatch(value) or not value.isprintable():
        return ""
    return value.casefold() if fold else value


def read(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError("expected a regular export file")
    data = path.read_text(encoding="utf-8-sig")
    fmt = path.suffix.lower()
    if fmt == ".bib":
        result = subprocess.run(["pandoc", "--sandbox", "-f", "biblatex", "-t", "csljson"],
                                input=data, text=True, capture_output=True, timeout=30)
        if result.returncode or result.stderr.strip():
            raise ValueError("inspect the .bib file or supply a CSL JSON export")
        rows = json.loads(result.stdout)
        entries = re.findall(r"(?im)^[ \t]*@([\w-]+)\s*[\({]", data)
        expected = sum(kind.lower() not in {"string", "comment", "preamble"} for kind in entries)
        if len(rows) != expected:
            raise ValueError("ambiguous .bib record count, inspect manually")
    elif fmt == ".jsonl":
        rows = [json.loads(line) for line in data.splitlines() if line.strip()]
    elif fmt == ".json":
        rows = json.loads(data)
    else:
        raise ValueError("supply JSONL, CSL JSON array or .bib")
    if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) for r in rows):
        raise ValueError("empty or malformed export, coverage unknown")
    return rows


def record(item, loc, path):
    authors = item.get("author") or []
    if not isinstance(authors, list) or not all(isinstance(a, dict) for a in authors):
        raise ValueError("expected CSL author objects")
    people = [{k: plain(a.get(k)) for k in ("given", "family", "literal", "suffix",
              "non-dropping-particle", "dropping-particle")} for a in authors]
    names = [a["literal"] or " ".join(filter(None, [
        a["given"], a["dropping-particle"], a["non-dropping-particle"], a["family"], a["suffix"]
    ])) for a in people]
    year = item.get("year")
    if not year and isinstance(item.get("issued"), dict):
        dates = item["issued"].get("date-parts")
        if isinstance(dates, list) and dates and isinstance(dates[0], list) and dates[0]:
            year = dates[0][0]
    year = plain(year)
    raw = plain(item.get("doi") or item.get("DOI"))
    doi = identifier(raw)
    title = plain(item.get("title"))
    kind = plain(item.get("type"))
    key = plain(item.get("citationKey") or item.get("citation-key"))
    if path.suffix.lower() == ".bib":
        key = plain(item.get("id"))
    issues = []
    if raw and not doi:
        issues.append("INVALID_DOI")
    if item.get("DOI") and identifier(item.get("DOI")) != doi:
        issues.append("DOI_FIELDS_DISAGREE")
    if not norm(title) or not names or not all(norm(n) for n in names) or not re.fullmatch(r"[12]\d{3}", year):
        issues.append("INCOMPLETE_METADATA")
    if item.get("truncated_authors") or any(
            norm(n) in {"etal", "others", "andothers"} or re.search(r"\bet\s+al\.?$", n, re.I)
            for n in names):
        issues.append("INCOMPLETE_AUTHORS")
    if (item.get("retracted") or item.get("error") or item.get("status") in {"REVIEW", "CONFLICT"}
            or item.get("identity_status") not in (None, "CANDIDATE")):
        issues.append("SOURCE_WARNING")
    return dict(ref=loc, key=key, title=title, year=year, doi=doi, kind=kind, authors=names,
                bib_input=path.suffix.lower() == ".bib", norm_title=norm(title),
                people=people, issues=issues, source=plain(item.get("source")),
                venue=plain(item.get("venue") or item.get("container-title")),
                volume=plain(item.get("volume")), issue=plain(item.get("issue")),
                pages=plain(item.get("pages") or item.get("page")),
                number=plain(item.get("article_number")), raw_doi=raw)


def related(a, b):
    title, other = a["norm_title"], b["norm_title"]
    same_title = bool(title and title == other)
    x, y = a["doi"], b["doi"]
    if a["key"] and a["key"] == b["key"] and (not same_title or (x and y and x != y)):
        return "KEY_CONFLICT"
    if x and x == y:
        if title and other and not same_title:
            return "DOI_TITLE_CONFLICT"
        if a["year"] and b["year"] and a["year"] != b["year"]:
            return "YEAR_REVIEW"
        if (not same_title or titleform(a["title"]) != titleform(b["title"]) or a["issues"] or b["issues"]
                or list(map(norm, a["authors"])) != list(map(norm, b["authors"]))):
            return "IDENTITY_REVIEW"
        if ((a["kind"] in WORKING) != (b["kind"] in WORKING)
                or ({a["kind"], b["kind"]} <= JOURNALS | {"article"} and
                    (not a["venue"] or not b["venue"]))
                or not a["kind"] or not b["kind"]
                or (a["kind"] != b["kind"] and not {a["kind"], b["kind"]} <= JOURNALS | {"article"})
                or any(a[k] and b[k] and titleform(a[k]) != titleform(b[k])
                       for k in ("venue", "volume", "issue", "pages", "number"))):
            return "VERSION_REVIEW"
        return "REPEAT"
    if same_title:
        return "DISTINCT_DOIS" if x and y else "TITLE_REVIEW"
    if 6 <= min(len(title), len(other)) and max(len(title), len(other)) <= 600:
        matcher = difflib.SequenceMatcher(None, title, other, autojunk=False)
        if matcher.real_quick_ratio() >= .9 and matcher.quick_ratio() >= .9 and matcher.ratio() >= .9:
            return "NEAR_TITLE"
    return None


def compare(candidates, project, library):
    groups = {"candidates": candidates, "project": project, "zotero": library}
    incomplete = {k: any(not x["norm_title"] and not x["doi"] for x in group)
                  for k, group in groups.items()}
    out = []
    for row in candidates:
        item = {k: row[k] for k in ("ref", "title", "authors", "year", "key", "doi",
                                    "venue", "kind", "issues", "source")}
        for k, group in groups.items():
            hits = []
            for x in group:
                if x is row:
                    continue
                relation = related(row, x)
                if relation:
                    hits.append(dict(ref=x["ref"], key=x["key"], relation=relation,
                                     title=x["title"], doi=x["doi"], year=x["year"],
                                     authors=x["authors"], venue=x["venue"], kind=x["kind"]))
            status = "NOT_CHECKED" if not group else "NO_MATCH_IN_INPUT"
            if hits:
                status = "REPEAT" if all(h["relation"] == "REPEAT" for h in hits) else "REVIEW"
                if k != "candidates" and len(hits) > 1:
                    status = "REVIEW"
            elif incomplete[k] or (group and row["issues"]):
                status = "INCOMPLETE_INPUT"
            item[k] = dict(status=status, matches=hits)
        out.append(item)
    return out


def representatives(report):
    # Collapse only all-pairs agreement within one DOI. Keep every raw record and locator.
    groups = {}
    for row in report:
        groups.setdefault(row["doi"] or row["ref"], []).append(row)
    refs = []
    for group in groups.values():
        unanimous = all(row["candidates"]["status"] == "REPEAT"
                        and len(row["candidates"]["matches"]) == len(group) - 1
                        for row in group)
        if len(group) > 1 and unanimous:
            for row in group[1:]:
                row["represented_by"] = group[0]["ref"]
    for row in report:
        if "represented_by" not in row:
            refs.append(row["ref"])
    return refs


def ris(row):
    if (row["bib_input"] or row["issues"] or not row["doi"] or row["kind"] not in JOURNALS or not row["venue"]
            or not row["people"] or not row["title"]):
        raise ValueError("review the journal metadata before preparing RIS")
    lines = [("TY", "JOUR"), ("TI", row["title"])]
    for a in row["people"]:
        if (not a["family"] or not a["given"] or a["literal"] or a["suffix"]
                or a["dropping-particle"] or a["non-dropping-particle"]):
            raise ValueError("check author encoding manually")
        lines.append(("AU", a["family"] + ", " + a["given"]))
    lines.extend([("PY", row["year"]), ("JO", row["venue"]), ("VL", row["volume"]),
                  ("IS", row["issue"]), ("DO", identifier(row["raw_doi"], fold=False))])
    if row["pages"]:
        pages = re.split(r"\s*[-–—]+\s*", row["pages"], maxsplit=1)
        lines.extend(zip(("SP", "EP"), pages))
    elif row["number"]:
        lines.append(("SP", row["number"]))
    if any(not v.isprintable() or "<" in v or ">" in v for _, v in lines):
        raise ValueError("inspect special characters in the record")
    return "".join(f"{k}  - {v}\n" for k, v in lines if v) + "ER  - \n"


def reviewed_ris(selection, candidates, report):
    blocks = []
    seen = set()
    for value in selection:
        doi = identifier(value)
        indices = [i for i, x in enumerate(candidates) if x["doi"] == doi]
        if not doi or len(indices) != 1 or doi in seen:
            raise ValueError("select each reviewed DOI once from an unambiguous shortlist")
        i = indices[0]
        record_status = report[i]
        if (record_status["zotero"]["status"] not in {"NOT_CHECKED", "NO_MATCH_IN_INPUT"}
                or any(record_status[k]["status"] in {"REVIEW", "INCOMPLETE_INPUT"}
                       for k in ("candidates", "project"))):
            raise ValueError("hold possible matches or incomplete comparisons for review")
        seen.add(doi)
        blocks.append(ris(candidates[i]))
    return "\n".join(blocks)


def load(paths, prefix):
    return [record(r, f"{prefix}{file_no}:{i}", path)
            for file_no, path in enumerate(paths, 1) for i, r in enumerate(read(path), 1)]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("files", type=Path, nargs="+")
    p.add_argument("--project", type=Path, action="append", default=[])
    p.add_argument("--zotero", type=Path, action="append", default=[])
    p.add_argument("--terms", nargs="+", help="Require all local title/author fragments")
    p.add_argument("--reviewed-ris", nargs="+", metavar="DOI",
                   help="Print an explicitly reviewed journal shortlist in RIS, without syncing")
    a = p.parse_args(argv)
    try:
        rows = load(a.files, "C")
        candidates = rows
        if a.terms:
            terms = [norm(t) for t in a.terms]
            if a.reviewed_ris or not all(terms):
                raise ValueError("use nonempty search terms, separately from RIS preparation")
            candidates = [r for r in rows if all(any(t in norm(value)
                          for value in [r["title"], *r["authors"]]) for t in terms)]
        project, library = load(a.project, "P"), load(a.zotero, "Z")
        report = compare(candidates, project, library)
        if a.reviewed_ris:
            output = reviewed_ris(a.reviewed_ris, candidates, report)
            if not library:
                print("Zotero not checked. Draft only.", file=sys.stderr)
            sys.stdout.write(output)
        else:
            refs = representatives(report)
            counts = dict(input=len(rows), candidates=len(candidates), retained=len(refs),
                          project=len(project) if project else None, zotero=len(library) if library else None)
            flags = {name: [r["ref"] for r in group if r["issues"]]
                     for name, group in (("project", project), ("zotero", library))}
            print(json.dumps(dict(counts=counts, input_warnings=flags, representatives=refs, records=report),
                             ensure_ascii=False, indent=2))
    except (OSError, ValueError, RecursionError, subprocess.TimeoutExpired) as e:
        reason = str(e) if type(e) is ValueError else type(e).__name__
        print(f"Could not complete comparison: {reason}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
