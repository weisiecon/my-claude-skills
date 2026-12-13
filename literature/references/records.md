# Local record screening

## Inputs

The optional [screening helper](../scripts/screen.py) reads only named local files. It has no network or library client. Use private, approved exports. For a local search put the bibliography or export first and use `--terms`. Each term must appear in the title or an author's name after normalization. For comparison put the candidate lists first.

```bash
uv run --offline --no-project --no-config python scripts/screen.py \
  "project.bib" --terms "health" "insurance"
uv run --offline --no-project --no-config python scripts/screen.py \
  "crossref.jsonl" "openalex.jsonl" --project "project.bib" --zotero "library.json"
```

Omit unavailable inputs. Use multiple `--project` or `--zotero` options only within the intended scope. For a duplicate check within an existing export, use it as the candidate file. Select a relevant subset for large libraries. Pairwise screening within the candidate set can be slow.

| Format | Treatment |
|---|---|
| UTF-8 `.jsonl` | One [discovery](discovery.md#online-search) row per line. Common fields include `title`, `author` as CSL name objects, `year`, `venue`, `doi`, `type`, `source` and optional `citationKey`. |
| `.json` | CSL JSON array. Read `author`, `issued.date-parts`, `container-title`, `DOI` and available `citation-key`. An opaque CSL `id` does not establish a Better BibTeX key. Use a matching key-bearing export if needed. |
| `.bib` | Uses an existing Pandoc with `--sandbox` and the BibLaTeX reader. It preserves entry IDs for comparison but may change title capitalization or field representation. Check against the original. No round trip to the source file. |

For unsupported entries, macros, parse warnings, duplicate keys or inconsistent counts, inspect originals with `bib-validate`. Missing Pandoc affects only the `.bib` route. An empty or invalid export cannot establish absence. The companion `lit-review-verify` helper can read discovery JSONL as local records for identity comparison. A missing surname stays unknown. No abstract or claim evidence is inferred.

## Results

`C1:2` means the second candidate record in the first file. `P` and `Z` label project and Zotero inputs. File and row indices start at one. The result retains every candidate, its locators and all matches. Consult `input_warnings` for source rows missing metadata. A row with neither a title nor a usable DOI makes negative comparisons inconclusive. `representatives` is a shortened list of record references. Only mutually consistent repeat groups share a representative. The raw inputs stay intact.

| Signal | Interpretation |
|---|---|
| `REPEAT` | Same normalized DOI, title, ordered authors and year, with compatible metadata. Review versions and preserve existing keys. |
| `DOI_TITLE_CONFLICT` or `KEY_CONFLICT` | A shared identifier or key points to conflicting records. Hold both and verify the intended work. |
| `YEAR_REVIEW`, `VERSION_REVIEW` or `IDENTITY_REVIEW` | Investigate online versus issue year, author variants, venue, incomplete data, title notation and versions. |
| `DISTINCT_DOIS` | Same normalized title with different DOIs. Check preprint, journal article, translation, correction and distinct-work possibilities. |
| `TITLE_REVIEW` or `NEAR_TITLE` | Weak evidence only. Preserve both records. The similarity filter can miss translated, abbreviated or short titles. |
| `NO_MATCH_IN_INPUT`, `INCOMPLETE_INPUT` or `NOT_CHECKED` | No detected match in the supplied scope, inadequate metadata or no comparison provided. None proves absence from an entire library. |

## Verify before use

Compare actual DOI metadata with the intended full title, all authors in order, venue, date, edition and page range. Keep the original DOI and suffix punctuation. Preserve the provider’s reported year, print year, online year and date as distinct fields where supplied. A missing online year remains unknown. Never derive an identifier by analogy. A DOI-free working paper can still have a verifiable series number, author, date and stable source. Distinguish a missing DOI from one that could not be checked.

Search for a journal version of a working paper when allowed. Prefer the verified publication if it supports the intended claim. Preserve the working paper if it is the cited version or contains a result absent from the final article. Never join dates, abstracts, findings, page numbers or downloads across editions. Verify retraction and correction notices where relevant. Use [the handoff guidance](zotero.md) before any export.
