# Full text and downloads

Check approved local copies first. Obtain a public copy only when requested and allowed. Inspect the host, version, terms of access and destination. Prefer an open publisher copy or an authorized repository. A DOI, search snippet or repository landing page is not a PDF. Avoid paywall workarounds, cookies, credentialed URLs and unapproved mirrors.

## Check one copy

The optional [PDF helper](../scripts/check_pdf.py) needs existing Poppler `pdfinfo` and `pdftotext`. From the skill directory choose a local file or one approved public URL. With no `--save` the online check uses memory. The preview displays a short excerpt locally.

```bash
uv run --offline --no-project --no-config python scripts/check_pdf.py \
  --file "readings/existing.pdf" --title "Full paper title" --author "Surname"
uv run --offline --no-project --no-config python scripts/check_pdf.py \
  --online --url "https://arxiv.org/pdf/1803.09015" --preview \
  --title "Difference-in-Differences with Multiple Time Periods" --author "Callaway"
```

- The online helper accepts direct public arXiv PDFs, NBER working paper paths and IZA discussion papers on `docs.iza.org`. The URL is the only paper-specific request data. No credential, redirect or retry is attempted. Other permitted publisher or repository copies can be checked with `--file` after safe acquisition.
- A valid response needs PDF content, markers, a readable page count and a first-page title and author match. The helper checks normalized words near the beginning and looks for an author outside the title. Semantic identity, later pages and the edition require further checking. Check authors, identifier, dates, version and relevant pages yourself. Inspect scans, cover sheets, OCR failures, errata and supplements separately. An HTML login page, access denial or truncated file is a failure.
- For approved storage add `--save "existing-directory/new-name.pdf"`. Use a real folder, a safe filename derived from the confirmed key and a version suffix when needed. Follow project conventions such as `docs/readings/`. The helper caps a copy at 32 MiB and publishes a complete new file with a hard link. It cannot replace an existing target. If the filesystem lacks hard links or the target is occupied, retain the original and report the limitation.
- Check for existing hashes, Dropbox conflicts and shared files first. Keep sensitive PDFs out of public repositories. Report source, actual version, path or in-memory check, page count, hash when available and failures. A successful check leaves `version` for review. A confirmed download does not authorize attaching it to Zotero.

For arXiv source or an equation use [source-reading guidance](cli-council-search.md#arxiv-source) if needed. The optional `split-pdf` skill can help with a long local PDF.
