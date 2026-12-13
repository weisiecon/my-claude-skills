"""Check a local copy or one approved open PDF. Save only to a new explicit path."""
import argparse
from contextlib import closing
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata
from urllib.parse import urlsplit

CAP = 32 * 1024 * 1024
ARCHIVES = {
    "arxiv.org": r"/pdf/(?:\d{4}\.\d{4,5}|[A-Za-z.-]+/\d{7})(?:v\d+)?(?:\.pdf)?",
    "www.nber.org": r"/system/files/working_papers/(w\d{3,6})/\1\.pdf",
    "docs.iza.org": r"/dp\d{1,6}\.pdf",
}


def fetch(url):
    u = urlsplit(url)
    if (not url.isascii() or not url.isprintable() or u.scheme != "https"
            or u.netloc not in ARCHIVES or u.query or u.fragment
            or not re.fullmatch(ARCHIVES[u.netloc], u.path)):
        raise ValueError("Use a supported direct public PDF link or check an approved local file")
    with closing(http.client.HTTPSConnection(u.netloc, timeout=25)) as conn:
        conn.request("GET", u.path, headers={
            "User-Agent": "LiteratureDiscovery/1.0", "Accept": "application/pdf"})
        with conn.getresponse() as res:
            if res.status != 200:
                raise ValueError(f"HTTP {res.status}, redirects and access challenges are not followed")
            if res.headers.get_content_type() != "application/pdf":
                raise ValueError("Expected application/pdf")
            if res.length is not None and res.length > CAP:
                raise ValueError("PDF exceeds size limit")
            data = res.read(CAP + 1)
            if (res.length or 0) > 0:
                raise ValueError("Incomplete PDF response")
            return data


def normalized(s):
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", s).casefold())
    return " ".join(words)


def first_page_matches(page, title, author):
    # Require whole words for both fields, with the author outside the title.
    front = re.split(r"(?im)^\s*(?:abstract|摘\s*要)\s*[:：]?\s*$", page[:3500], maxsplit=1)[0]
    tokens = " " + normalized(front) + " "
    heading = " " + normalized(title) + " "
    name = " " + normalized(author) + " "
    return bool(heading.strip() and name.strip() and heading in tokens
                and name in tokens.replace(heading, " "))


def inspect(data, title, author):
    if len(data) > CAP or not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
        raise ValueError("Oversize, truncated or non-PDF data")
    def extract(cmd):
        r = subprocess.run(cmd, input=data, capture_output=True, timeout=15)
        if r.returncode or b"Syntax Error" in r.stderr:
            raise ValueError("PDF parser reported an error")
        return r.stdout.decode("utf-8", "replace")
    info = extract(["pdfinfo", "-"])
    pages = re.search(r"(?m)^Pages:\s+([1-9]\d*)\s*$", info)
    if not pages:
        raise ValueError("Page count unavailable")
    page = extract(["pdftotext", "-enc", "UTF-8", "-f", "1", "-l", "1", "-", "-"])
    matches = first_page_matches(page, title, author)
    return dict(pages=int(pages[1]), bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                first_page_match=matches, version="REVIEW"), page


def save_new(data, path):
    # Publish only a complete file. A race for the destination cannot replace it.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".literature-") as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, path)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", type=Path)
    src.add_argument("--url")
    p.add_argument("--online", action="store_true")
    p.add_argument("--title", required=True)
    p.add_argument("--author", required=True, help="One distinctive author name as printed")
    p.add_argument("--save", type=Path, help="A new .pdf path in an existing approved directory")
    p.add_argument("--preview", action="store_true", help="Show a short first-page excerpt locally")
    a = p.parse_args(argv)
    if a.online != (a.url is not None) or (a.save and not a.url):
        p.error("use --file alone or --online --url with optional --save")
    if not normalized(a.title) or not normalized(a.author):
        p.error("supply a title and author")
    if a.save and (a.save.suffix.lower() != ".pdf" or os.path.lexists(a.save)
                   or not a.save.parent.is_dir() or a.save.parent.resolve() != a.save.parent.absolute()):
        p.error("use a new .pdf name under a real, existing directory")
    try:
        if a.url:
            data = fetch(a.url)
        else:
            if not a.file.is_file() or a.file.is_symlink():
                raise ValueError("Expected a regular local file")
            with a.file.open("rb") as stream:
                data = stream.read(CAP + 1)
        report, page = inspect(data, a.title, a.author)
        report["saved"] = False
        if a.preview:
            report["preview"] = " ".join(page.split())[:280]
        if a.save and report["first_page_match"]:
            save_new(data, a.save)
            report["saved"] = True
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report["first_page_match"] else 1
    except (OSError, ValueError, http.client.HTTPException, subprocess.TimeoutExpired) as e:
        print(str(e) if type(e) is ValueError else type(e).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
