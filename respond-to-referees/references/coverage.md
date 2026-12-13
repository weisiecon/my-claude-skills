# Point-by-point reconciliation

## Start from the decision and reports

Read each source once for coverage, including general assessments, editor conditions and numbered subparts. Record the expected IDs independently of the tracker. Keep the source paragraph and original label when splitting a point. Use that source list to compare the tracker, quoted text, actual replies and verified changes. A point omitted from all derived files can otherwise pass every comparison.

Check each audience separately. Only compare material authorized for the current audience. A confidential editor-only item may have a separate private reply. Never insert it into a shared letter to make a count match. Explain exclusions privately. If IDs, languages or formats differ, reconcile them manually with a crosswalk and keep project conventions.

## Optional local check

Use the [read-only Python checker](../scripts/check_responses.py) for the supplied templates. It uses the Python 3.10+ standard library, reads only the named inputs, prints structural results and does not execute TeX. Invoke it from this skill directory or resolve the script relative to this skill. Replace the example paths and IDs with the appropriate local inputs.

```sh
python3 -I -B scripts/check_responses.py \
  --tracker /private/round/comment-tracker.md \
  --transcript /private/round/reviewer-comments-verbatim.tex \
  --letter /private/round/response-letter.tex \
  --check-counts --expected E-C1 R1-C1 R1-C2.1 R1-C2.2
```

- Only `--tracker` is required. Omit unavailable inputs and disclose which comparisons remain open. Repeat `--letter` for separate files covering distinct IDs in the same private audit. An ID appearing twice is flagged. Use separate checks for intentionally overlapping versions.
- Pass `--expected` only with an independent list of source IDs. Review every source page or paragraph. A list copied from the matrix cannot reveal a shared omission.
- Use `--check-counts` for the supplied tracker with its summary tables filled in. Use `Editor`, `Reviewer 1`, `Reviewer 2` and so on for role totals, and `Total` for the overall row. Enter digits including zeros. The checker recomputes counts by role, type, priority and status. Source paragraph totals are checked for arithmetic only. Check the actual number against the source.
- Use regular local UTF-8 files. No symlink inputs. For each round replace `REPLACE-ROUND` with the same neutral identifier, for example `<!-- round: study-x-r2 -->` in Markdown and `% round: study-x-r2` in TeX. Missing tags are reported as unchecked. A shared label does not establish manuscript identity.

## Supported structure

Keep one pipe-delimited Comment Matrix, with one item per line and at least `ID`, `Comment` and `Status`. Retain the other columns for the supplied template. Escape literal pipes with `\|`. Preserve `E-C1` and `R1-C1` style IDs. If `R1-C2` has been split into `R1-C2.1` and `R1-C2.2`, count only the children. References in the Evidence Log do not count as additional items.

Use `Pending` for intake, `Blocked` for a missing decision or input, `Drafted` for an unverified reply and `Verified` after checking the answer and supporting evidence. Use `Responded` only after an explicit author record of that action. A status never establishes journal receipt. Update the tracker only when authorized. Leave `Revision` blank until checked. Record `Changed` for a confirmed edit and `Unchanged` for a justified response without one. A checked change and a checked reply are separate judgments.

Use a complete literal TeX document for each input. Put `\begin{document}`, `\end{document}`, `\editorsection` or `\reviewersection{1}` and `\commentheading{R1-C1}` on their own lines as appropriate. Each ID needs a `refcomment` block and the letter also needs a `response` block, in that order. For `Changed` items include `\manuscriptref{section}{page}` or `\revisionlocation{location}` with plain nonempty arguments outside the quotation. Escape literal percent signs. Compare matching TeX quotations after stripping comments and normalizing whitespace. Inspect dynamic macros, summaries, translations, protected omissions, custom formats and the rendered pages manually.

## Interpret the output

Exit `0` means the requested structural comparisons found no flagged mismatch. Exit `1` means inspect `issues` by ID and input. Exit `2` indicates invalid arguments or unreadable input. A null result means that comparison was skipped. Review `open_ids`, `round_tag_missing` and `revision_unspecified` even after a zero exit. A draft may pass with every item still open.

A matching quotation can be wrong in both files. A nonempty response can address the wrong question. A location can be fictional. Verify the source wording, substance, current results, audience, approvals and final pages using [the reply audit](quality-rubric.md). No checker result authorizes changing a status, sending a file or claiming submission.
