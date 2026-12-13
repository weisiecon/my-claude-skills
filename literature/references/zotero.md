# BibTeX and Zotero handoff

## Bibliography

Create a bibliography only when requested. Use the project's type, naming, key and field conventions. An optional standalone deliverable can use `docs/literature-review/literature_summary.bib`. Merging into the canonical `.bib` is a distinct edit requiring an identified target and authorization. Preserve the original, other contributors' changes and existing citation keys. Recheck the current file before merging.

- Use only confirmed works. Verify each DOI programmatically against matching metadata before inclusion. If the work is verified but has no DOI, document the evidence and keep the `% NO DOI` note where applicable. An unverified DOI is an unresolved field. Do not assert that none exists.
- Match the existing key exactly. For new records use the actual Better BibTeX key from an approved export or the project's specified convention. A key such as `Author2016-xx` illustrates a format. Never invent the suffix, silently rename a key, or treat the Zotero item ID as a citation key. Keep unresolved keys on a separate proposal list.
- Preserve all authors in order, corporate names, accents, capitalization, correct entry type, date, journal or series, volume, issue and pages or article number. Include an abstract only if requested or required by the project and permitted for the verified version. Escape BibTeX syntax. Check for duplicate keys and cross-references. Run `bib-validate` or equivalent checks after assembly. Explain the validation coverage.

## Library comparison and draft

Read an expressly supplied export or use an authorized read-only library lookup. Prefer a minimal CSL JSON export or a key-bearing Better BibTeX `.bib`. Match the correct personal or group library. A collection export covers only that collection. Record the scope and export date. Do not inspect Zotero databases, account files or credentials.

If a permitted connector exposes `search_library`, check DOI, title, ordered authors, version and actual `citationKey`. An inaccessible library remains unchecked. Use [offline screening](records.md) when an export is supplied. Keep existing entries, ambiguous matches, new candidates and unresolved metadata distinct.

For an **explicitly requested draft**, after manually reviewing the shortlist, [screen.py](../scripts/screen.py) can print RIS for specified journal article DOIs. This example uses synthetic data. Use exact approved inputs. Redirect only to a new, authorized private destination.

```bash
uv run --offline --no-project --no-config python scripts/screen.py \
  "shortlist.jsonl" --zotero "library.json" --reviewed-ris 10.0000/work
```

Use the original full candidate set for comparison before selecting the reviewed rows. Resolve possible matches, duplicates and version conflicts first. An existing library hit blocks that draft entry. Without a library export the command warns that Zotero is unchecked. A draft does not establish that importing is safe. Verify author order, spelling, year, venue, DOI, pages and the preview. RIS may lose citation keys or other fields. Recheck actual keys after an approved import. The helper excludes `.bib` conversions, ambiguous authors, non-journal records and missing DOIs from RIS. Prepare those manually if needed.

## Library writes

A search, a local draft or a requested bibliography confers no write permission. Before any live write, confirm the user has approved the specific library, items and actions. Collection membership, creation, attachments and edits are distinct. The existing `_Needs Review` collection is an option when requested. Never create it by assumption.

Use a supported authorized connector only. Recheck for concurrent updates and duplicates immediately before each addition. Save the returned item ID and read it back. If collection membership was requested, check that separately. A timeout after submission is an unknown outcome. Look up the item before retrying. Do not blindly repeat a create, merge or delete. Reconcile requested, existing, created, membership confirmed, failed and unknown counts. Without a working connector, deliver the approved local handoff and mark live sync unperformed.
