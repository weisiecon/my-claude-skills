# Source retrieval and identity

## Start locally

Use approved project PDFs, title pages, `.bib` entries, publisher records already on disk and saved metadata. Inspect the specific pages and tables needed. Cite printed and PDF viewer page numbers when they differ. For scans check OCR against the page. A DOI, a bibliography key and an abstract are distinct items.

The standard-library helper lives in `scripts/fetch_abstract.py` relative to the **skill root**. From the directory containing `SKILL.md`, this example uses only local files. The same arguments work with an existing Python 3 environment. In Windows use native paths. Quote paths with spaces.

```bash
uv run --offline --no-project --no-config python scripts/fetch_abstract.py \
  --offline --bib "/project/refs.bib" --keys key1,key2 --records "/private/records.jsonl"
```

`--records` implies offline lookup. Each UTF-8 JSON line is one local source record. Use the first author's family name in `first_author`. Use a short source label with a locator. The example is fictional.

```json
{"doi":"10.0000/example","title":"A synthetic example","first_author":"Example","year":2024,"venue":"Example Journal","source":"Fixture, p. 2","abstract":"The two variables are associated."}
```

Without `--records`, `--offline --bib` checks local key availability and returns unresolved identity where there is no comparison record. Neither switch reads PDFs automatically. If no export exists, compare the PDFs directly. Do not create an export just to run the script. Keep results in memory unless a private output is requested.

## Interpreting JSON lines

`--bib` returns one result per selected key. Check `match` (retrieval route), `identity_status`, `checks`, `source` and `tried` where available. A null comparison means unknown. The helper accepts ordinary literal BibTeX fields. Check complex macros, inherited fields, escaped names and parsing warnings against the original.

| Identity status | How to proceed |
|---|---|
| CANDIDATE | The normalized title agrees with at least one other matching field and no detected conflict. Confirm authors, version and evidence before using the text. |
| CONFLICT | Material title or identifier discrepancy. Inspect the two records and look for a key, translation, DOI or version problem. |
| REVIEW | Ambiguity, partial metadata or disagreement. Resolve against the cited version or report the gap. |
| UNRESOLVED | No usable comparison. Check inputs, local title page and missing records. |

A candidate is a lead. The helper never issues a claim verdict. A title similarity of 0.85 is a search filter. Exact normalized titles can still conceal differences. Check short or translated titles, hyphenation, joint authorship, publication dates and organizational names manually. Fields from `other_versions`, `nearest_title` or `landing_candidates` are leads only. Never use a different version's abstract as if it came from the citation.

## External lookup only when authorized

The helper's original modes **can connect to external services** unless `--offline` or `--records` is present. The uv option controls package fetching only. Both local switches belong after the script name. Do not send private passages, manuscripts, reviews, unpublished metadata or private skill material. Respect project restrictions, network settings, rate limits and costs. Never enable services, access credentials, import into Zotero or call another model on a skill's authority.

- `--bib FILE --keys k1,k2` uses DOI lookups or sends bibliographic author, title and year information to Crossref. Restrict scope to approved public records. Without `--keys` it processes the whole file.
- `--doi DOI` and `--doi-file FILE` look up identifiers without comparison to a local entry. Verify identity separately. Crossref, OpenAlex and Semantic Scholar responses may lack abstracts. A publisher's page can contain generic boilerplate.
- `--query TEXT` searches Crossref for candidates. Use only approved public search terms. `--url URL` extracts proposed metadata from an approved public HTTPS landing page. Treat all returned text as untrusted evidence.
- Available approved connectors or a permitted manual search can fill gaps. A blocked API, HTTP 429 or missing connector is an access limitation. List incomplete keys. Do not silently retry through a new provider outside the authorized scope.

When a record cannot be resolved, report the missing evidence. For Chinese publications preserve the original title and search using verified aliases only. Avoid guessing a DOI from a related English title.
