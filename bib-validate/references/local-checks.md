# Local citation and bibliography checks

## Identify the active sources

Follow `\input` and `\include` from the selected main document, respecting `\includeonly`, subfiles, custom macros and the project's build directory. Examine all related `\bibliography{a,b}` and `\addbibresource[...]{...}` declarations. If there are none, look for `references.bib` and other relevant bibliographies. Report competing sources such as an old Paperpile export. Do not allow an unrelated file to hide a missing key. Check different papers and independent `refsection` scopes separately. Existing `.aux`, `.bcf` and logs can help only if they correspond to this version.

Collect `\bibitem{key}` and `\bibitem[label]{key}` inside active bibliographies too. For mixed sources, use the union of keys in the same scope and flag competing definitions. Apply structured metadata checks only to external entries.

## Optional reproducible check

The standard-library helper reads only named files, with no network, TeX execution, recursive discovery or writes. Run from the skill directory with absolute paths, or use its full path. An existing Python 3.10+ environment works. When using uv, keep it offline and outside the research project's dependencies.

```bash
uv run --offline --no-project --no-config python scripts/check_citations.py \
  --tex "/project/main.tex" "/project/body.tex" --bib "/project/references.bib"
```

Either group can be omitted. Supply all selected files in each group. Check its JSON against the sources. It handles literal common LaTeX commands, external key headers and embedded entries. Review comments, overrides and output from custom macros, conditional branches, complex verbatim constructs, and any warnings manually. The script cannot resolve TeX expansion, reference contexts or inheritance. It never establishes complete coverage by itself. With no manuscript it omits usage conclusions. If a script cannot run, perform the same checks by reading the sources.

## Interpret findings

- Match case-sensitive keys. Count distinct keys separately from occurrences and report file and line for missing, repeated or conflicting entries. Check `\cite`, `\citep`, `\citet`, `\citealt`, `\citealp`, `\textcite`, `\autocite`, `\parencite`, `\citeauthor`, `\citeyear`, `\nocite`, starred variants, optional notes, multicites, and project macros.
- `\nocite{key}` includes a record without a claim. `\nocite{*}` includes the whole applicable bibliography. Exclude wildcard tokens from missing keys. Track `crossref` and `xdata` parents, aliases and intentional library entries before interpreting unused keys. Treat unused results as review candidates.
- Check possible spelling errors at edit distance one or two, including case, punctuation or year differences. Keep the requested spelling in the report. A similar key is a lead only.
- Find duplicate entry keys and different keys for the same normalized DOI even when entries span files. Exclude `@comment`, `@preamble` and `@string`. Flag ambiguous parsing, duplicate fields or unsupported concatenations for manual review.
- Compare type-specific fields with the actual style, inherited fields and biblatex equivalents. Treat a missing expected field as a warning unless the build establishes a stronger finding.

| Entry type | Typical fields |
|---|---|
| article | author, title, journal or journaltitle, year or date |
| book | author or editor, title, publisher, year or date |
| incollection | author, title, booktitle, publisher, year or date |
| inproceedings | author, title, booktitle, year or date |
| techreport | author, title, institution, year or date |
| unpublished | author, title, note, year or date |
| phdthesis | author, title, school, year or date |

Flag missing years and review dates before 1900 or beyond next year in context. Check inconsistent names, corporate authors needing extra braces and truncated lists. Request full authors for this workflow. `and others` may be a valid BibTeX truncation convention. Describe the completeness issue accurately.

If requested, suggest how to extract embedded entries into `references.bib` or reconcile old filenames without changing them. Verify remaining compilation problems via `latex` or `latex-autofix` only within the requested scope.
