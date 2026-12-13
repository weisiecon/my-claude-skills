# OpenAlex query examples

These parameter fragments are for a permitted API or connector. Replace entity placeholders with verified IDs. They illustrate research designs and are not flags for the bundled helper. Check support and limits against the active [API](openalex-api-guide.md).

| Question | Request or filter |
|---|---|
| Which author, institution or journal? | Search `/authors`, `/institutions` or `/sources` by name. Cross-check ORCID, ROR, ISSN, affiliations or known publications. A top result alone is insufficient. |
| Output by one author | `/works` with `filter=authorships.author.id:A…` |
| Institution output in a period | `filter=authorships.institutions.id:I…,publication_year:2019-2024` |
| Either of two institutions | `filter=authorships.institutions.id:I…\|I…`. For collaboration require both affiliations on each work. Separate affiliation overlap from distinct authors. |
| Specific source | `filter=primary_location.source.id:S…,publication_year:2024` |
| Cited papers on a topic | `search=minimum wage` and `sort=cited_by_count:desc`. Retain the date and field context. |
| Recent open studies | `search=parental leave` and `filter=publication_year:2020-2024,is_oa:true` |
| Year or topic counts | Apply the population filter first, then `group_by=publication_year` or `group_by=topics.id`. Topics can overlap. |
| DOI lookup or batch | `filter=doi:https://doi.org/…\|https://doi.org/…`. Compare returned identifiers individually. |
| Who cites the seed? | `filter=cites:W…` after checking the seed. For its bibliography inspect `referenced_works`. |
| Sample of eligible works | Apply the eligibility filter before `sample=20&seed=42` where supported. Record date and overlap. |
| Extract a bounded series | Keep the same search and filters across pages, store coverage and stop at the approved limit. Never claim full coverage from a partial page. |

When combining filters, test the narrowest uncertain component first within the approved request budget. Compare a few returned records with the intended population. For selection and synthesis return to [workflows](openalex-workflows.md).
