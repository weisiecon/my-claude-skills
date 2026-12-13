# Finding and screening work

## Scope and local material

Identify the question, population, setting, intervention or exposure, outcomes, methods, years, publication types and requested depth where they affect selection. A known paper needs identity and version checks. A topic search needs a transparent inclusion rule. A systematic review also needs a reproducible search strategy, screening reasons and coverage of required databases. A few ranked results cannot establish exhaustiveness.

Check the active project's named `.bib`, readings, reference lists and approved exports. Likely locations include the manuscript directory, `references/`, `bib/` and `bibliography/`. Exclude unrelated projects, archives, backups and private libraries outside the request. Keep relevant papers already cited or owned in the synthesis and flag them to avoid duplicate additions. The [local screen](records.md) accepts title and author fragments.

Use verified aliases, native titles and translations. For applied economics, combine a concept with a population, outcome or design, then try synonyms without the design term. Keep foundational studies, recent papers and contrary findings. Work backward through references and forward through citing works where available. A related paper, replication, correction or dataset may merit a separate entry.

## Online search

Use only the authorized public terms, providers and access method. No private paper excerpts, anonymous review material, library exports, unpublished titles, citation-key inventories, user email or credentials go into a request. Do not infer permission from a connector or a command. Respect restrictions on network access and paid databases.

From the skill directory, the optional [discovery helper](../scripts/discover.py) uses the Python standard library and makes one anonymous HTTPS request. Choose only the relevant example. The `uv` flags prevent dependency downloads. The helper's own `--online` enables the named request.

```bash
uv run --offline --no-project --no-config python scripts/discover.py \
  --online --source crossref --query 'Difference-in-Differences with Multiple Time Periods' --limit 5
uv run --offline --no-project --no-config python scripts/discover.py \
  --online --source openalex --query 'minimum wage employment' --years 2018 2024 --limit 10
uv run --offline --no-project --no-config python scripts/discover.py \
  --online --source crossref --doi 10.1016/j.jeconom.2020.12.001
```

- Each output line is a candidate record. The summary on stderr gives provider count and retrieved count separately. Only the first page is queried, with 1 to 20 records. Save stdout only to a new approved private file when requested. Never mix error messages into JSONL. A nonzero exit or incomplete response leaves coverage unknown.
- `--years FROM TO` is inclusive but providers may use different publication dates. Keep Crossref `year`, `print_year` and `online_year` separate from OpenAlex `publication_date`. Missing values stay unknown. Search results may contain unrelated items. Rank by relevance and the question's evidence requirements. Report citation counts with source and date if used.
- Crossref supports title and bibliographic terms or a separate single DOI lookup. Compare title, author order, year, venue, pages, DOI and version. For a DOI absent from Crossref use another authorized registry or publisher only when in scope.
- OpenAlex can provide a repository link or a different version. A displayed author name is not a parsed surname. Check truncated authorship and retraction signals. Follow the [OpenAlex guide](openalex-api-guide.md) for more than a first page.
- If available, a permitted bibliography connector can offer `scholarly_source_status`, `scholarly_search`, `scholarly_similar_works` or `scholarly_verify_dois`. Verify which sources actually ran and which results were already deduplicated. Describe inaccessible providers as unchecked.
- When appropriate, consider RePEc, NBER, IZA, SSRN, journal sites, PubMed, Semantic Scholar, arXiv or a permitted scholarly web search. Use [Scopus](scopus-api-guide.md) and [Web of Science](wos-api-guide.md) for approved licensed searches. No access workaround or unapproved provider substitution.

Record query, filters, date, ordering, page depth and stopping point by source. Stop on denied access, a rate limit, timeout or provider error. Retain completed results. Resume within the approved scope and provider guidance. A failed request is distinct from a successful empty result.

## Selection and synthesis

[Screen records](records.md) before counting works. Track raw hits, possible duplicates, retained records, screened exclusions with reasons, verified works and distinct versions. Count a study only once when summarizing evidence from multiple versions. Identify reviews, corrections and withdrawn items. Explain remaining gaps without filling a quota with weak matches.

For a reading list give each citation, a stable identifier or locator, version, relevance and evidence level. For synthesis organize by mechanism, conflicting estimates or design. Compare populations, treatment, estimand, identification assumptions, uncertainty, units and external validity. Use pages, tables or sections for claims. Distinguish a plausible gap from one supported by the search. Follow the requested genre, including annotated bibliography, LaTeX narrative or slides. For requested artifacts keep project conventions such as `docs/literature-review/literature_summary.md`.
