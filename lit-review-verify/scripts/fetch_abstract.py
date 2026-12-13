#!/usr/bin/env python3
"""Fetch title, year, venue, and abstract for papers from scholarly APIs or local records.

Usage:
  python3 fetch_abstract.py --offline --bib refs.bib [--records local.jsonl]
  python3 fetch_abstract.py --doi 10.1093/qje/qjt031
  python3 fetch_abstract.py --doi-file dois.txt          (one DOI per line)
  python3 fetch_abstract.py --query "Chodorow-Reich employment credit market disruptions 2014"
  python3 fetch_abstract.py --bib refs.bib [--keys key1,key2,...]
  python3 fetch_abstract.py --url https://www.iza.org/publications/dp/16000

DOI mode tries Crossref, then OpenAlex, then Semantic Scholar, then the
publisher's landing page (meta tags), and stops at the first source that
returns an abstract. Query mode returns up to three Crossref
candidates (DOI, title, year, venue) so that the caller can pick the right one.
Bib mode reads the .bib file; for entries without a DOI it searches Crossref by
authors, title, and year, accepts the best candidate only if its title is close
to the .bib title, and then fetches the abstract.
Only --bib checks identity against a local entry. A candidate still needs human
or model review before its text is used. --offline and --records prohibit network
requests. Other modes can send public bibliographic fields to external services.
Output is one JSON object per line. Only the Python standard library is used.
"""
import argparse
import difflib
import html
import json
import re
import sys
import time
import unicodedata
from html.parser import HTMLParser
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "lit-review-verify/1.1"
TIMEOUT_SECONDS = 20
PAUSE_SECONDS = 0.3  # polite delay between papers in batch mode


def get_json(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def clean_text(text):
    """Strip JATS/HTML tags and collapse whitespace."""
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"^Abstract\s*[:.]?\s*", "", text, flags=re.IGNORECASE)


def first(values):
    return values[0] if values else ""


def from_crossref(doi):
    message = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi))["message"]
    date_parts = (message.get("issued") or {}).get("date-parts") or [[None]]
    return {
        "record_doi": message.get("DOI"),
        "first_author": first_author(message.get("author")),
        "title": clean_text(first(message.get("title"))),
        "year": date_parts[0][0] if date_parts[0] else None,
        "venue": first(message.get("container-title")),
        "abstract": clean_text(message.get("abstract", "")),
    }


def from_openalex(doi):
    work = get_json("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi))
    positions = {}
    for word, indexes in (work.get("abstract_inverted_index") or {}).items():
        for index in indexes:
            positions[index] = word
    source = ((work.get("primary_location") or {}).get("source") or {})
    return {
        "record_doi": work.get("doi"),
        "first_author": first_author(work.get("authorships")),
        "title": work.get("title") or "",
        "year": work.get("publication_year"),
        "venue": source.get("display_name") or "",
        "abstract": clean_text(" ".join(positions[i] for i in sorted(positions))),
        "cited_by_count": work.get("cited_by_count"),
    }


def from_semantic_scholar(doi):
    fields = "title,year,venue,abstract,citationCount,authors,externalIds"
    paper = get_json(
        "https://api.semanticscholar.org/graph/v1/paper/DOI:"
        + urllib.parse.quote(doi)
        + "?fields="
        + fields
    )
    return {
        "record_doi": (paper.get("externalIds") or {}).get("DOI"),
        "first_author": first_author(paper.get("authors")),
        "title": paper.get("title") or "",
        "year": paper.get("year"),
        "venue": paper.get("venue") or "",
        "abstract": clean_text(paper.get("abstract") or ""),
        "cited_by_count": paper.get("citationCount"),
    }


SOURCES = [("crossref", from_crossref), ("openalex", from_openalex), ("semanticscholar", from_semantic_scholar)]


def first_author(items):
    person = first(items)
    if not isinstance(person, dict):
        return ""
    author = person.get("author") or person
    if not isinstance(author, dict):
        return ""
    if author.get("family"):
        return author["family"]
    return first_surname(author.get("display_name") or author.get("name") or "")


def doi_key(doi):
    value = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", (doi or "").strip(), flags=re.I)
    return value.replace(r"\_", "_").casefold()


def valid_doi(doi):
    return bool(re.fullmatch(r"10\.\d{4,9}/[^\s]+", doi_key(doi)))


def empty_record(doi):
    return {"doi": doi, "record_doi": None, "source": None, "title": "", "year": None, "venue": "",
            "abstract": "", "cited_by_count": None, "tried": []}


def lookup_doi(doi):
    """Keep the title and the abstract from the same response."""
    doi = doi_key(doi)
    result = empty_record(doi)
    if not valid_doi(doi):
        return {**result, "error": "invalid DOI format"}
    previous_titles = set()
    for name, fetch in SOURCES:
        try:
            record = fetch(doi)
        except urllib.error.HTTPError as error:
            error.close()
            result["tried"].append(f"{name}: HTTP {error.code}")
            continue
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as error:
            result["tried"].append(f"{name}: {type(error).__name__}")
            continue
        result["tried"].append(f"{name}: ok" + ("" if record.get("abstract") else " (no abstract)"))
        if record.get("record_doi") and doi_key(record["record_doi"]) != doi:
            return {**result, "record_doi": record["record_doi"], "error": "provider DOI conflict"}
        name_key = normalized(record.get("title"))
        if name_key:
            previous_titles.add(name_key)
        if record.get("abstract") or (name_key and not result.get("title")):
            result = {**empty_record(doi), **record, "source": name, "tried": result["tried"]}
        if len(previous_titles) > 1:
            return {**result, "abstract": "", "error": "provider title conflict"}
        if record.get("abstract"):
            break
    if not result["abstract"]:
        page = from_url("https://doi.org/" + urllib.parse.quote(doi))
        # A page description can be boilerplate. Keep it separate from evidence.
        if page.get("candidates"):
            result["landing_candidates"] = page["candidates"]
        result["tried"].append("landing page: " + (page.get("error") or
                                ("candidates" if page.get("candidates") else "no abstract tag")))
    return result


def search_crossref(query, rows=3):
    params = urllib.parse.urlencode(
        {"query.bibliographic": query, "rows": rows, "select": "DOI,title,issued,container-title,author,score"}
    )
    try:
        items = get_json("https://api.crossref.org/works?" + params)["message"]["items"] or []
    except urllib.error.HTTPError as error:
        error.close()
        return {"query": query, "error": f"HTTP {error.code}", "candidates": []}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        return {"query": query, "error": type(error).__name__, "candidates": []}
    candidates = []
    if not isinstance(items, list):
        return {"query": query, "error": "malformed search response", "candidates": []}
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("title"), list):
            continue
        issued = item.get("issued")
        date_parts = (issued.get("date-parts") if isinstance(issued, dict) else None) or [[None]]
        if not isinstance(date_parts, list) or not isinstance(date_parts[0], list):
            date_parts = [[None]]
        candidates.append(
            {
                "doi": item.get("DOI"),
                "title": clean_text(first(item.get("title"))),
                "year": date_parts[0][0] if date_parts[0] else None,
                "venue": first(item.get("container-title")),
                "score": item.get("score"),
                "first_author": first_author(item.get("author")),
            }
        )
    return {"query": query, "candidates": candidates}


META_NAMES = ("citation_abstract", "dc.description", "og:description", "description")


class MetaCollector(HTMLParser):
    """Collect <meta name=... content=...> values that may hold an abstract."""

    def __init__(self):
        super().__init__()
        self.found = {}

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return
        attributes = {k.lower(): (v or "") for k, v in attrs}
        name = (attributes.get("name") or attributes.get("property") or "").lower()
        if name in META_NAMES and attributes.get("content") and name not in self.found:
            self.found[name] = clean_text(attributes["content"])


def from_url(url):
    """Read abstract candidates from a landing page's meta tags (works for IZA, Springer, and others)."""
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        return {"url": url, "error": "invalid URL", "candidates": {}}
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        return {"url": url, "error": "expected a public HTTPS URL", "candidates": {}}
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; " + USER_AGENT + ")"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            page = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        error.close()
        return {"url": url, "error": f"HTTP {error.code}", "candidates": {}}
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        return {"url": url, "error": type(error).__name__, "candidates": {}}
    collector = MetaCollector()
    collector.feed(page)
    # Some sites (for example NBER) put a generic site description here; the caller must check.
    return {"url": url, "candidates": {name: collector.found[name] for name in META_NAMES if name in collector.found}}


TITLE_MATCH_THRESHOLD = 0.85  # minimum similarity between .bib title and Crossref title


def balanced_end(text, start):
    """Find the matching brace, parenthesis or quote, respecting protected text."""
    opener = text[start]
    closer = {"{": "}", "(": ")", '"': '"'}[opener]
    depth = 0
    quote = False
    escaped = False
    for i in range(start + 1, len(text)):
        ch = text[i]
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == "{":
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
        elif not depth and ch == closer and not quote:
            return i
        elif not depth and ch == '"':
            quote = not quote
    raise ValueError(f"incomplete BibTeX group near character {start}")


def parse_bib(path):
    """Read literal BibTeX values. Preserve duplicate or complex keys as issues."""
    with open(path, encoding="utf-8-sig") as handle:
        text = handle.read()
    entries = {}
    header = re.compile(r"(?m)(?:^[ \t]*|(?<=[})]))[ \t]*@([\w-]+)\s*([({])")
    field = re.compile(r"([\w-]+)\s*=\s*")
    pos = 0
    while match := header.search(text, pos):
        end = balanced_end(text, match.start(2))
        pos = end + 1
        if match[1].lower() in ("comment", "preamble", "string"):
            continue
        key, comma, body = text[match.end():end].partition(",")
        key = key.strip()
        if not comma or not key or re.search(r"\s", key):
            raise ValueError(f"invalid BibTeX entry near character {match.start()}")
        if key in entries:
            entries[key] = {"_issue": "duplicate citation key"}
            continue
        fields = entries[key] = {}
        i = 0
        while i < len(body):
            if body[i].isspace():
                i += 1
                continue
            if body[i] == "%":
                eol = body.find("\n", i)
                i = len(body) if eol < 0 else eol + 1
                continue
            f = field.match(body, i)
            if not f or f.end() == len(body):
                fields["_issue"] = "check BibTeX syntax"
                break
            name, i = f[1].lower(), f.end()
            if name in fields:
                fields["_issue"] = "duplicate BibTeX field"
                break
            if body[i] in '{"':
                close = balanced_end(body, i)
                value, i = body[i+1:close], close + 1
            else:
                v = re.compile(r"[^,\s#]+").match(body, i)
                if not v or (name in {"title", "author", "journal", "year", "doi"}
                             and not (v[0].isdigit() or (name == "doi" and valid_doi(v[0])))):
                    fields["_issue"] = "unresolved BibTeX expression"
                    break
                value, i = v[0], v.end()
            fields[name] = value
            while i < len(body) and body[i].isspace():
                i += 1
            if i < len(body) and body[i] != ",":
                fields["_issue"] = "concatenated or invalid field"
                break
            i += 1
    if not entries and text.strip():
        raise ValueError("no supported BibTeX records found")
    return entries


def strip_latex(text):
    text = re.sub(r"\\['\x60^\"~=.]\s*\{?([A-Za-z])\}?", r"\1", text or "")
    text = re.sub(r"\\[a-zA-Z]+\s*", " ", text)
    return re.sub(r"\s+", " ", text.replace("{", "").replace("}", "").replace("~", " ")).strip()


def normalized(title):
    # Keep Unicode letters and numbers. Removing all non-ASCII text can give
    # unrelated Chinese titles an empty-string similarity of 1.0.
    text = unicodedata.normalize("NFKD", strip_latex(title).casefold())
    return "".join(ch for ch in text if ch.isalnum())


def first_surname(author):
    name = re.split(r"\s+and\s+", author or "", maxsplit=1, flags=re.I)[0].strip()
    if name.startswith("{") and name.endswith("}"):
        return strip_latex(name)
    name = strip_latex(name)
    return name.split(",")[0].strip() if "," in name else (name.split() or [""])[-1]


def surnames(authors):
    return " ".join(first_surname(person) for person in re.split(
        r"\s+and\s+", authors or "", flags=re.I)[:3]).strip()


def similarity(left, right):
    a, b = normalized(left), normalized(right)
    if not a or not b:
        return None
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def same(left, right):
    a, b = normalized(str(left or "")), normalized(str(right or ""))
    return a == b if a and b else None


def compare_entry(base, fields, record):
    """Screen for identity problems. This is never a claim verdict."""
    result = {**base, **record}
    score = similarity(base["bib_title"], record.get("title"))
    doi = fields.get("doi")
    # The DOI used in a request is not independent evidence. Remote
    # lookups mark the provider's own identifier separately, even if absent.
    actual = record.get("record_doi", record.get("doi"))
    checks = {
        "title": same(base["bib_title"], record.get("title")),
        "first_author": same(first_surname(fields.get("author")), record.get("first_author")),
        "year": same(base["bib_year"], record.get("year")),
        "venue": same(fields.get("journal") or fields.get("journaltitle") or
                      fields.get("booktitle"), record.get("venue")),
        "doi": doi_key(doi) == doi_key(actual) if doi and actual else None,
    }
    result.update(checks=checks, title_similarity=round(score, 4) if score is not None else None)
    if checks["doi"] is False or (score is not None and score < TITLE_MATCH_THRESHOLD):
        state = "CONFLICT"
    elif record.get("error") or score is None:
        state = "REVIEW" if record.get("title") or record.get("abstract") else "UNRESOLVED"
    elif False in checks.values() or not any(checks[k] for k in ("first_author", "year", "venue")):
        state = "REVIEW"
    else:
        state = "CANDIDATE"
    if state != "CANDIDATE":
        result["abstract"] = ""
    result["identity_status"] = state
    return result


def read_records(path):
    """Allowlisted fields from a local UTF-8 JSONL export, never executable input."""
    records = []
    allowed = ("doi", "title", "year", "venue", "first_author", "abstract", "source")
    with open(path, encoding="utf-8-sig") as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict) or any(
                row.get(k) is not None and not isinstance(row[k], str)
                and not (k == "year" and type(row[k]) is int) for k in allowed
            ):
                raise ValueError(f"invalid record on line {number}")
            record = {k: row.get(k) or "" for k in allowed}
            if record["doi"] and not valid_doi(record["doi"]):
                raise ValueError(f"invalid DOI on line {number}")
            record["source"] = f"local line {number} " + record["source"]
            # A saved export may have borrowed its text from a different
            # version. Do not reclassify that text as primary evidence.
            if row.get("record_doi"):
                if not isinstance(row["record_doi"], str):
                    raise ValueError(f"invalid record DOI on line {number}")
                record["record_doi"] = row["record_doi"]
            if row.get("abstract_from") or row.get("error") or row.get("identity_status") not in (None, "CANDIDATE"):
                record.update(abstract="", error="local source requires review")
            records.append(record)
    return records


def lookup_bib_entry(key, fields, records=None):
    """Use only supplied records when records is a list (including an empty one)."""
    title = strip_latex(fields.get("title"))
    year = re.search(r"\b\d{4}", fields.get("year") or fields.get("date", ""))
    year = year[0] if year else None
    doi = doi_key(fields.get("doi"))
    base = {"key": key, "bib_title": title, "bib_year": year,
            "identity_status": "UNRESOLVED", "abstract": ""}

    if fields.get("_issue"):
        return {**base, "match": fields["_issue"]}
    if doi and not valid_doi(doi):
        return {**base, "match": "invalid DOI format", "doi": doi}
    if not normalized(title):
        return {**base, "match": "unresolved (no usable .bib title)", "doi": doi}
    if doi and records is None:
        return compare_entry({**base, "match": "doi in .bib"}, fields, lookup_doi(doi))

    origin = "local" if records is not None else "crossref"
    if records is not None:
        rows = records
    else:
        query = " ".join(filter(None, [surnames(fields.get("author")), title, year]))
        found = search_crossref(query, rows=5)
        if found.get("error"):
            return {**base, "match": "lookup failed", "error": found["error"]}
        rows = [r for r in found["candidates"] if valid_doi(r.get("doi"))]

    if doi:
        ranked = [r for r in rows if doi_key(r.get("doi")) == doi]
    else:
        scored = [(similarity(title, r.get("title")) or 0, r) for r in rows]
        best = max(scored, default=(0, None), key=lambda pair: pair[0])
        ranked = [r for s, r in scored if s >= TITLE_MATCH_THRESHOLD]
        if not ranked and best[1]:
            base.update(nearest_title=best[1].get("title"), title_similarity=round(best[0], 4))
        # Select a unique exact title only if independent fields disambiguate
        # the version. A tie remains a lead for inspection.
        if len(ranked) > 1:
            exact = [r for r in ranked if compare_entry(base, fields, r)["identity_status"] == "CANDIDATE"]
            if len(exact) == 1:
                ranked = exact + [r for r in ranked if r is not exact[0]]
            else:
                base["ambiguous"] = True
    if not ranked:
        return {**base, "doi": doi, "match": f"unresolved ({origin} lookup)"}
    if len(ranked) > 1:
        ambiguous = bool(doi) or base.pop("ambiguous", False)
        base["other_versions"] = [
            {k: r.get(k) for k in ("doi", "title", "year", "venue", "first_author")}
            for r in (ranked if ambiguous else ranked[1:])
        ]
        if ambiguous:
            return {**base, "match": f"ambiguous {origin} records", "identity_status": "REVIEW"}
    chosen = ranked[0]
    if records is None:
        # Recheck the returned DOI record even if the search title looked right.
        record = lookup_doi(chosen["doi"])
        if not record.get("record_doi") and chosen.get("doi"):
            record["search_doi"] = chosen["doi"]
    else:
        record = chosen
    method = "DOI" if doi else "title"
    return compare_entry({**base, "match": f"{origin} {method} lookup"}, fields, record)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--doi", help="a single DOI")
    group.add_argument("--doi-file", help="text file with one DOI per line")
    group.add_argument("--query", help="free-text bibliographic query (authors, title, year)")
    group.add_argument("--bib", help="a .bib file; resolves every entry, or only --keys")
    group.add_argument("--url", help="a paper's landing page; returns abstract candidates from its meta tags")
    parser.add_argument("--keys", help="comma-separated citation keys to resolve (bib mode only)")
    parser.add_argument("--offline", action="store_true", help="local .bib mode only, no network")
    parser.add_argument("--records", help="local JSONL metadata for --bib, implies --offline")
    args = parser.parse_args()
    if (args.offline or args.records is not None or args.keys is not None) and not args.bib:
        parser.error("--offline, --records and --keys require --bib")
    if args.keys is not None and not args.keys.replace(",", "").strip():
        parser.error("--keys requires at least one nonempty key")

    if args.url:
        print(json.dumps(from_url(args.url), ensure_ascii=False))
        return
    if args.query:
        print(json.dumps(search_crossref(args.query), ensure_ascii=False))
        return
    if args.bib:
        try:
            records = read_records(args.records) if args.records is not None else ([] if args.offline else None)
            entries = parse_bib(args.bib)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        keys = [k.strip() for k in args.keys.split(",") if k.strip()] if args.keys else list(entries)
        for position, key in enumerate(keys):
            if position and records is None:
                time.sleep(PAUSE_SECONDS)
            if key not in entries:
                print(json.dumps({"key": key, "match": "key not found in .bib", "identity_status": "UNRESOLVED", "abstract": ""}), flush=True)
                continue
            print(json.dumps(lookup_bib_entry(key, entries[key], records), ensure_ascii=False), flush=True)
        return
    if args.doi:
        dois = [args.doi]
    else:
        with open(args.doi_file, encoding="utf-8") as handle:
            dois = [line.strip() for line in handle if line.strip() and not line.startswith("#")]
    for position, doi in enumerate(dois):
        if position:
            time.sleep(PAUSE_SECONDS)
        print(json.dumps(lookup_doi(doi), ensure_ascii=False), flush=True)


if __name__ == "__main__":
    sys.exit(main())
