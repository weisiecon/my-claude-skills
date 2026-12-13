# Verify bibliographic identity

Use existing PDFs, library exports and approved local metadata first. Record source, version and access date. A resolvable identifier, an identical title and a verified match are different findings.

1. Normalize the DOI prefix and surrounding space for comparison. Preserve the original field and meaningful suffix punctuation. Distinguish malformed, unresolved, missing and conflicting identifiers.
2. Compare DOI, full title, first author or organization, year, venue and version with the cited record. Check accents, Chinese script, subtitle, translation and surname order before calling a conflict. Compare online-first and print dates. A different year or venue can indicate a working paper.
3. Verify the source underlying each returned abstract or record. Keep conflicting or incomplete matches separate until resolved. An HTTP success, a similarity score or several providers sharing one upstream record cannot establish identity alone.
4. Report matched records, clear conflicts, leads needing review and unavailable evidence separately. Keep the original key even when the metadata needs correction.

## If external checks are authorized

Use the available authorized route for the requested check. Send only the minimum permitted bibliographic fields. Never send a confidential passage, review text, manuscript or private corpus. Do not inspect credentials, enable connectors, install tools, pay for access or write to a library.

- A bibliography connector may expose `scholarly_verify_dois`, `scholarly_search` or `openalex_lookup_doi`. Respect the connector's documented limits, with at most 50 DOIs per request where supported. Preserve its source statuses alongside your own field comparison. A single hit merits review. Missing results, blocked access, 429 and timeouts are inconclusive.
- An authorized Crossref, OpenAlex or publisher record can supply the same fields. If available, the adjacent `lit-review-verify` skill's [retrieval guide](../../lit-review-verify/references/retrieval.md) describes its optional helper and local metadata mode. If the companion skill is absent, continue with the material available.
- For a requested Zotero comparison, use an available read-only library lookup such as `search_library`. Verify the exact `citationKey`. Report present in both, local only, library only or absent from both. If access fails, report unknown. Keep any import, rename or sync as a separate action requiring authorization.

A negative search applies only to the sources actually checked. A local audit remains useful if all connectors are unavailable.
