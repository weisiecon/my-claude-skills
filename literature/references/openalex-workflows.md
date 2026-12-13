# OpenAlex workflows

Start with [discovery](discovery.md#online-search) for a small topic search. Use an approved connector, API or existing export for structured queries. The bundled helper supports first-page work searches only. No separate Python package or local OpenAlex client is assumed.

| Goal | Approach and checks |
|---|---|
| Recent or influential studies | Search with a publication range. Compare relevance ranking with `cited_by_count` sorting. Retain recent papers and report count date, missing records and field differences. |
| Author output | Resolve the author by verified ORCID or a name plus affiliations and known papers. Inspect alternative profiles before filtering by author ID. Distinguish homonyms and split profiles. |
| Institution or journal output | Resolve institution or source IDs. State inclusion criteria for affiliates, coauthors, joint work and changing affiliations. Count distinct works. |
| Trends | Use grouped counts and check a sample against the underlying works. State the denominator, date convention, document types, partial years and missing values. A top-groups response can omit years. |
| Open access | Inspect `open_access`, `best_oa_location` and `locations`. Match the actual file and edition using [download checks](downloads.md). A journal record can link to a submitted manuscript. |
| Citations | Resolve the seed work. Backward references use `referenced_works`. Forward citations use `cites:W…`. Record date and coverage. Similar works and citing works answer different questions. |
| DOI batch | Request bounded batches of approved public identifiers and index responses by normalized DOI. Compare the metadata. Do not match by response order. Preserve one-to-many, missing and conflicting cases. |
| Multiple sources | An available connector may combine OpenAlex with other indexes. Retain source flags and within-source counts when exposed. Cross-provider duplicates need [screening](records.md). |

For parameter examples see [common queries](openalex-common-queries.md) and [field conventions](openalex-api-guide.md). If the requested route is unavailable, provide the exact query plan or use authorized local data. Summarize unresolved coverage.
