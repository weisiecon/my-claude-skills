# Deep verification and large bibliographies

Use batches for `--deep-verify`, requests for comprehensive checks or large sets (normally 40 or more entries). A large local scan stays local. An ordinary verification request does not authorize external review, additional spending or persistent output.

Group by manuscript and bibliography scope. Keep every input entry, including repeated and malformed keys, traceable to its file and line. Preserve duplicate records as distinct rows. Check [identity](openalex-verification.md) and [versions](preprint-check.md) to the authorized extent.

A single session can finish the check. If parallel work is explicitly authorized and available, assign disjoint batches and reconcile records centrally. Five entries per batch and at most five concurrent batches are the previous defaults. Adjust for tool limits and task size. Do not send private inputs to another model.

## Optional saved results

When the user requests files and the project permits them, preserve the existing `verification_results/batch_N.json`, `full_report.json` and `summary.md` layout. Use a fresh, private, versioned run location. Reassemble only the current run's expected batches. Never glob prior runs, overwrite earlier reports or clean up user files automatically.

The existing JSON array uses null for unknown comparisons. Add source locations and evidence to each row. For example, a skipped network check could produce

```json
[
  {
    "cite_key": "Example2021",
    "file": "references.bib",
    "line": 5,
    "doi_valid": null,
    "title_match": null,
    "author_match": null,
    "year_correct": null,
    "preprint_status": "unchecked",
    "published_doi": null,
    "issues": ["Online identity check outside scope"],
    "suggested_fixes": {},
    "evidence": []
  }
]
```

Treat DOI resolution and metadata agreement separately. Reconcile input row counts with checked, conflicting, ambiguous and unexamined rows. Report missing batches, retries and unavailable services. Missing output means partial coverage.
