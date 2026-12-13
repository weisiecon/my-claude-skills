# Scopus search

Use a licensed, available route only with authorization. Search the interface or use an approved connector. Its access tier and provider rules determine fields and quotas. Do not access credentials, install software or assume off-campus access. The bundled search script does not call Scopus.

## Query examples

```text
TITLE-ABS-KEY("minimum wage" OR "wage floor") AND PUBYEAR > 2019 AND PUBYEAR < 2025
SUBJAREA(ECON) AND TITLE-ABS-KEY("paid leave" AND employment)
```

`TITLE-ABS-KEY` covers title, abstract and keywords. Use explicit Boolean operators. `PUBYEAR` inequalities are strict, so the first example includes 2020 through 2024. `AU-ID` can disambiguate an author when checked. `AUTH` and `AFFIL` start name searches. Consider economics (`ECON`), social sciences (`SOCI`) and adjacent fields before narrowing the query.

## Reading structured responses

For approved access to `https://api.elsevier.com/content/search/scopus`, confirm the current documentation.

- `query` holds the expression. `start` uses a zero-based offset and `count` specifies requested page size. Use the returned start index, items per page and total. Stop at the authorized bound, a repeated page or an unexplained empty result.
- `view` and `field` influence availability. Use fields the subscription permits. `STANDARD` can expose a first author only. `COMPLETE` may provide more authors, abstracts and keywords. Verify completeness for the actual result. Sort options can include `relevancy`, `-citedby-count` and `-coverDate`.
- Inspect `search-results.entry` and `opensearch:totalResults`. Map `eid`, `dc:title`, `author`, `prism:publicationName`, `prism:coverDate`, `prism:doi`, `dc:description`, `authkeywords` and `citedby-count` when supplied. `dc:creator` alone cannot establish all authors. Convert numeric strings carefully.
- For annual counts, hold the search constant and change only `PUBYEAR`. Check coverage by year. Use the returned total for the scoped query and report access limits.
- Distinguish a valid zero from an error entry. Stop for denied access or rate limits. Preserve the exact query, date, page bounds and retrieved count. Do not equate a provider error with absence.

See the [Scopus Search API](https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl) and [search tips](https://dev.elsevier.com/sc_search_tips.html). Return to [screening](records.md).
