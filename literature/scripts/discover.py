"""One bounded, anonymous scholarly query. JSONL records on stdout, scope on stderr."""
import argparse
from datetime import datetime, timezone
import http.client
import json
import re
import sys
from urllib.parse import quote, urlencode, urlsplit

HOSTS = {"crossref": "api.crossref.org", "openalex": "api.openalex.org"}
LIMIT = 4 * 1024 * 1024


def get(host, path):
    connection = http.client.HTTPSConnection(host, timeout=20)
    try:
        connection.request("GET", path, headers={
            "Accept": "application/json", "User-Agent": "LiteratureDiscovery/1.0"})
        with connection.getresponse() as reply:
            if reply.status != 200:
                raise ValueError(f"HTTP {reply.status}, source not checked")
            data = reply.read(LIMIT + 1)
            if len(data) > LIMIT or (reply.length or 0) > 0:
                raise ValueError("oversize or incomplete response")
            return json.loads(data.decode("utf-8"))
    finally:
        connection.close()


def text(s):
    return " ".join(s.split()) if isinstance(s, str) else ""


def first(values):
    return values[0] if isinstance(values, list) and values else None


def obj(value):
    return value if isinstance(value, dict) else {}


def year(value):
    return int(value) if re.fullmatch(r"[12][0-9]{3}", str(value)) else None


def registry_year(item, field):
    return year(first(first(obj(item.get(field)).get("date-parts"))))


def open_link(oa):
    url = text(oa.get("pdf_url"))
    if oa.get("is_oa") is not True or "?" in url or "#" in url or " " in url:
        return ""
    try:
        u = urlsplit(url)
        return url if u.scheme == "https" and u.hostname and "@" not in u.netloc else ""
    except ValueError:
        return ""


def crossref(item):
    authors = []
    for a in item.get("author") or []:
        if not isinstance(a, dict):
            raise ValueError("unexpected author format")
        authors.append({k: text(a.get(key)) for k, key in (
            ("family", "family"), ("given", "given"), ("literal", "name"), ("suffix", "suffix"))
                        if text(a.get(key))})
    return dict(title=text(first(item.get("title"))), author=authors,
                first_author=(first(authors) or {}).get("family", ""),
                year=registry_year(item, "issued"), doi=text(item.get("DOI")),
                print_year=registry_year(item, "published-print"),
                online_year=registry_year(item, "published-online"),
                venue=text(first(item.get("container-title"))),
                type=text(item.get("type")), volume=text(item.get("volume")),
                issue=text(item.get("issue")), pages=text(item.get("page")),
                article_number=text(item.get("article-number")))


def openalex(item):
    byline = item.get("authorships") or []
    if not isinstance(byline, list):
        raise ValueError("unexpected authorship format")
    authors = [{"literal": text(obj(obj(a).get("author")).get("display_name"))}
               for a in byline]
    source = obj(obj(item.get("primary_location")).get("source"))
    oa = obj(item.get("best_oa_location"))
    return dict(title=text(item.get("title") or item.get("display_name")), author=authors,
                first_author="", year=year(item.get("publication_year")),
                doi=re.sub(r"^https?://doi\.org/", "", text(item.get("doi")), flags=re.I),
                venue=text(source.get("display_name")), type=text(item.get("type")),
                source_id=text(item.get("id")), oa_version=text(oa.get("version")),
                oa_url=open_link(oa), publication_date=text(item.get("publication_date")),
                truncated_authors=item.get("is_authors_truncated") is True,
                retracted=item.get("is_retracted") is True)


def results(source, payload, single):
    if source == "crossref":
        data = payload["message"]
        if single:
            return [data], 1
        return data["items"], data.get("total-results")
    return payload["results"], obj(payload.get("meta")).get("count")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--online", action="store_true", required=True,
                   help="Only after approval to send this public query to this source")
    p.add_argument("--source", required=True, choices=HOSTS)
    arg = p.add_mutually_exclusive_group(required=True)
    arg.add_argument("--query", type=str.strip)
    arg.add_argument("--doi", type=str.strip, help="Single Crossref record")
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--years", nargs=2, type=int, metavar=("FROM", "TO"))
    a = p.parse_args(argv)
    if not 1 <= a.limit <= 20:
        p.error("use a result limit from 1 to 20")
    if a.years and not 1000 <= a.years[0] <= a.years[1] <= 2999:
        p.error("supply two four-digit years in ascending order")
    if a.doi is not None:
        if a.source != "crossref" or a.years or not re.fullmatch(r"10\.\d{4,9}/[^\s?#]+", a.doi):
            p.error("use --source crossref with a bare DOI, without date filters")
        path = "/works/" + quote(a.doi, safe="/")
    else:
        if not a.query or len(a.query) > 500 or not a.query.isprintable():
            p.error("provide a short, public, single-line search term")
        if a.source == "crossref":
            params = {"query.bibliographic": a.query, "rows": a.limit}
            if a.years:
                params["filter"] = "from-pub-date:%d-01-01,until-pub-date:%d-12-31" % tuple(a.years)
        else:
            params = {"search": a.query, "per_page": a.limit}
            if a.years:
                params["filter"] = "publication_year:%d-%d" % tuple(a.years)
        path = "/works?" + urlencode(params)
    try:
        items, total = results(a.source, get(HOSTS[a.source], path), bool(a.doi))
        if not isinstance(items, list) or len(items) > a.limit or (
                total is not None and (type(total) is not int or total < len(items))):
            raise ValueError("inconsistent result list")
        if not items and total != 0:
            raise ValueError("empty page without a confirmed zero count")
        when = datetime.now(timezone.utc).isoformat(timespec="seconds")
        rows = []
        parse = crossref if a.source == "crossref" else openalex
        for i, raw in enumerate(items, 1):
            if not isinstance(raw, dict):
                raise ValueError("unexpected record format")
            row = parse(raw)
            if not row["title"] and not row["doi"]:
                raise ValueError("missing record identifiers")
            if a.doi and row["doi"].casefold() != a.doi.casefold():
                raise ValueError("returned DOI differs from requested DOI")
            row.update(source=a.source, rank=i, retrieved_utc=when, query=a.query or a.doi,
                       years=a.years, status="CANDIDATE")
            rows.append(row)
    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError,
            AttributeError, RecursionError) as e:
        reason = str(e) if type(e) is ValueError and str(e).startswith("HTTP ") else type(e).__name__
        print(f"{a.source}: {reason}. Coverage unknown. No fallback attempted.", file=sys.stderr)
        return 1
    for row in rows:
        print(json.dumps(row, ensure_ascii=False))
    print(json.dumps(dict(source=a.source, retrieved_utc=when, returned=len(rows),
                          reported_total=total, scope="single DOI" if a.doi else "first page")),
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
