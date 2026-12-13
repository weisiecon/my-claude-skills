# Writing a manifest

Use the requested location and project format. A new manifest normally lives at `pipeline.md` in the project root. Keep a dated version, identify the scope and cite the relevant evidence. For existing files preserve manual annotations, PAPER mappings and historical notes. Reconcile stale entries explicitly and summarize additions, superseded steps and open links. Do not silently replace an existing file or correct a header during a scan.

## Compact layout

```markdown
# Pipeline Manifest

Scope and date

## Pipeline Table

| # | Script | Purpose | Inputs | Outputs | Depends | Paper |
|---|--------|---------|--------|---------|---------|-------|
| 1 | `code/clean.do` | Check keys | `raw/input.dta` | `work/clean.dta` | none | -- |
| 2 | `code/fit.do` | Estimate | `work/clean.dta` | `tables/main.tex` | `code/clean.do` | Table 1 |

## Figure & Table Manifest

| Paper Reference | Producing Script | Output File |
|---|---|---|
| Table 1 | `code/fit.do` | `tables/main.tex` |

## Dependency Graph

The master calls clean.do before fit.do. The raw file is externally supplied.

## Diagnostics

Record observed and inferred edges, relevant logs, unresolved inputs, unused outputs, multiple writers and execution order. Cite the manuscript path and version.
```

## Optional consistency check

Use this only for a table in the simple layout above. From this skill directory, with an available local Python 3.9+ interpreter:

```bash
python3 -I -B scripts/check_manifest.py /path/to/pipeline.md
```

The checker reads one UTF-8 Markdown file. It compares **declarations** only. It never opens the listed scripts or data and does not infer a run. Use the exact headings and columns above, one row per script, exact project-relative paths with forward slashes, and one backtick pair per path. Separate paths with commas. `none` or `--` means an empty list. The optional Figure & Table Manifest contains one output per row. Keep free-text labels and notes outside path fields. Put discussion below a separate heading. Paths are compared case-sensitively.

It reports row numbers for duplicate writers, unknown or missing declared prerequisites, cycles and inconsistent script/output pairs. External inputs are listed by row for manual review. A code of 0 indicates consistent declarations in this limited format, 1 flags conflicts and 2 means unable to check. No status verifies current artifacts, links to paper labels, actual order or sample validity. For other layouts, dynamic paths, staged overwrites or manually edited cells, inspect the evidence directly. Preserve the original layout.

## Script headers

Only add missing headers on explicit request, after showing and obtaining approval for each proposed header. Preserve existing headers, author, encoding, CRLF, shebang, encoding directive and any required language-specific first lines. Retain the project's naming. Use `*` for Stata, `#` for Python, R or Julia, and `%` for MATLAB.

```stata
* PURPOSE: Estimate and export the primary specification
* INPUTS: work/clean.dta
* OUTPUTS: tables/main.tex
* DEPENDS: code/clean.do
* PAPER: Table 1
```

Do not infer authorization to run or modify the analysis from approval to write a manifest. Record any verification that still requires a permitted run.
