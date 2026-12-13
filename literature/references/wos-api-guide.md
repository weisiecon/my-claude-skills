# Web of Science search

Confirm the authorized product and collection, search date and coverage years. Use only the interface or connector already available for this purpose. No automatic tier change, credential access or purchase. The bundled search script does not call Web of Science.

## Query examples

```text
TS=("minimum wage" OR "wage floor") AND PY=(2020-2024)
TI=("paid leave") AND AU=(Smith J*)
```

Topic `TS` can cover title, abstract, author keywords and Keywords Plus. `PY` specifies publication years. Use `TI` for title, `AU` for author, `SO` for journal, `OG` for organization and `DO` for DOI where supported. Confirm field tags for the selected collection. Keep title-only, topic and controlled-vocabulary searches distinct.

## Structured access

| Field | Starter | Expanded |
|---|---|---|
| Endpoint | `https://api.clarivate.com/apis/wos-starter/v1/documents` | `https://wos-api.clarivate.com/api/wos` |
| Expression | `q` and `db` | `usrQuery` and `databaseId` |
| Pagination | `page` starts at 1, `limit` controls size | `firstRecord` starts at 1, `count` controls size |
| Response | `metadata.total` and `hits` | `QueryResult.RecordsFound` and nested `Data.Records.records.REC` |
| Ordering | For example `TC.D` for citations | For example `TC+D` for citations |

Confirm current syntax, response nesting, entitlements and page limits. For annual trends vary only `PY` and retain the provider total by year. Record limits on sort depth or retrieval.

- **Starter** may expose `uid`, `title`, `names.authors`, `source.sourceTitle`, `source.publishYear`, `identifiers.doi`, `keywords.authorKeywords` and `citations`. Select the intended citation index. Do not infer abstracts from absent fields.
- **Expanded** may return a reusable `QueryID`. Continue with subsequent record offsets in the same authorized query where supported. A single record or name may be an object in place of an array.
- For each expanded record preserve `UID`. Inspect `static_data.summary` for item and source titles, ordered author roles and `pub_info.pubyear`. Inspect `static_data.fullrecord_metadata` for keywords and abstract paragraphs. Look under `dynamic_data.cluster_related.identifiers` for DOI and `dynamic_data.citation_related.tc_list` for per-index counts. Compare missing or conflicting fields manually.
- Stop when the approved limit or last page is reached, pagination repeats, access fails or a rate limit applies. State the number actually retrieved. An unavailable collection is unchecked.

See [Starter](https://developer.clarivate.com/apis/wos-starter) and [Expanded](https://developer.clarivate.com/apis/wos) documentation. Return to [screening](records.md).
