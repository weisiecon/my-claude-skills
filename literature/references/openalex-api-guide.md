# OpenAlex fields and request limits

Use the [official reference](https://docs.openalex.org/) and actual access conditions for the available route. Access, pricing, page limits, filters and response fields can change. A successful uncredentialed request for one query cannot establish ongoing free access. Do not add personal contact information, retrieve keys, pay for queries or upgrade accounts.

## Query components

The public API host is `api.openalex.org`. Relevant collections include `/works`, `/authors`, `/institutions`, `/sources`, `/topics`, `/funders` and `/publishers`. Prefer exact identifiers where available. Resolve an entity and corroborate its identity before filtering works.

| Component | Use |
|---|---|
| `search` | Terms for discovery. Check relevance manually. An exact-looking phrase can return distant matches. |
| `filter` | Multiple conditions joined with commas. Where supported, `\|` joins alternatives within one field. Encode query values once. |
| `sort` | For example `cited_by_count:desc`. Rankings depend on indexing, fields and date. |
| `select` | Limit fields while retaining IDs, title, authorships, edition, DOI, date and venue needed for matching. |
| `page` and `per_page` | Set a bounded page size and retain the retrieved count. For approved larger jobs use documented cursor pagination, stop on missing or repeated cursors and deduplicate overlapping pages. |
| `sample` and `seed` | Use a documented sampling design. Random page numbers and pooled samples with overlap need separate justification. |
| `group_by` | Use the group key and count. Record truncation and check that the denominator matches the research question. |

## Reading a response

List responses commonly contain `meta.count` and `results`. A single entity is a record. Grouped results can appear in `group_by`. Preserve primary identifiers and the original provider fields. A missing or malformed result array is a retrieval problem. Treat an explicit zero count separately.

For works inspect `id`, `doi`, `title`, `authorships`, `publication_date`, `publication_year`, `type`, `primary_location.source`, `biblio`, `is_retracted`, `open_access`, `best_oa_location` and `referenced_works` when present. Truncated or display-only names require a checked author list. A location's version describes that copy. It need not equal the edition named in the main record.

Respect provider terms and current quotas. Inspect syntax for 400, access for 401 or 403, identifiers for 404 and retry guidance for 429 or temporary service failure. Stop an unavailable route without silently spending money or broadening access. The helper makes a single attempt. See [examples](openalex-common-queries.md).
