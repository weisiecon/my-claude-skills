# Optional local artifact checks

Use the [artifact checker](../scripts/check_artifacts.py) when supplied logs or PDFs make a reproducible first pass useful. It does not compile, follow links, run manuscript code, query a service, edit files or issue a submission decision. Use one invocation for each distinct version and recipient. Check only permitted local files. Review untrusted documents in a suitably isolated environment.

## Inputs

Use Python 3.10+ with the existing environment. Follow project tooling. When using uv, keep it offline and outside project dependencies. Example from this skill directory with fictional paths:

```sh
uv run --offline --no-config --no-project --no-python-downloads python -I -B scripts/check_artifacts.py \
  --log "/private/build/main.log" --blg "/private/build/main.blg" \
  --pdf "/private/submission/main.pdf" --source "/private/paper/main.tex" \
  --blind --max-pages 20
```

- Supply at least one of `--pdf`, `--log` (final TeX log) and `--blg` (BibTeX or Biber log). Omit unavailable artifacts and explain what remains unchecked. Use regular files of the named types. Keep the early and final build logs separate.
- PDF checks require trusted local Poppler `pdfinfo` and `pdftotext` tools. No Python PDF package is needed. If a reader is missing or the PDF is inaccessible, continue supported checks and inspect manually where possible. Install nothing as part of an audit.
- Repeat `--source` for active inputs. Only modification times are compared. A newer source can signal a stale output. Synced clocks, copied files and generated inputs can mislead. Confirm version identity independently against the actual build and delivery file.
- Use `--max-pages` only for a confirmed limit on the entire physical PDF. Use `--blind` for a file expected to be anonymous. It flags a populated Author field, some XMP creator fields, email or ORCID patterns and link signals. An identifier may belong to a cited work. Check the context privately.

## Output and limits

The checker prints JSON with input fingerprints, diagnostic locations, signal counts and checks it could not complete. Source numbers follow the command order. Line numbers refer to the supplied log. Counts describe matches, including summary warnings. Use the bibliography audit to count distinct keys.

Exit `0` means no selected signals or recorded gaps, `1` means review the signals and `2` means a requested check could not finish or the invocation was invalid. Review `flags` even when `unchecked` is nonempty. Missing optional inputs are outside the check. An output marker alone cannot prove a clean build.

Visual review remains necessary. Extracted word boxes can miss cropped text, rotation, equations, graphics, hidden layers and image-only pages. The checks cannot reliably detect names in prose, affiliation clues, annotations, attachments, every link type or all metadata. Check the exact files and their names against the venue rules. Check sample definitions, estimates, causal language and claim support separately using [research checks](research.md).
