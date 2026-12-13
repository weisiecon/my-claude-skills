# Revision files and checks

## When files are requested

Use the project's existing private location and naming rules. The default layout for a complete new setup is below. For a single requested deliverable create only that item. Avoid public, manuscript sharing and frozen directories. Do not change permissions, move source files or publish correspondence.

```text
correspondence/referee-reviews/{venue}-round{n}/
  reviews-original.pdf
  rebuttal.md
  reviews/
    editor.md
    reviewer-1.md
  analysis/
    comment-tracker.md
    review-analysis.md
    reviewer-comments-verbatim.tex
```

Copy a supplied PDF only as part of an authorized setup, preserve the source in place and verify the copy by hash. Distinguish multiple originals with their actual roles and a source map. Do not manufacture a PDF for text inputs. A full setup can include an empty `rebuttal.md` for the author's use. Never replace an existing draft. Keep independent internal assessments in the project's internal review area, conventionally `docs/{venue}/internal-reviews/`.

Before writing, flag existing destinations. Keep them and choose the next free suffix such as `comment-tracker-v2.md`. For a related set use consistent versions and record which files belong together. Preserve existing assignments, responses and logs when extending a tracker. On a shared lock, concurrent edit or conflicted copy, protect the current versions and report the conflict. No silent overwrites.

## Selected outputs

- **Individual files.** For the editor and each available reviewer include the role, stated recommendation or decision, invitation, score and source locations. Preserve General Assessment and Comments separately. Use headings like `### R1-C2.1` with the original label, exact quotation and its source. Include the complete parent paragraph when split. Preserve each source language.
- **[Tracker](../templates/referee-comments/comment-tracker.md).** Put one row per answerable point in the Comment Matrix. Use a short literal excerpt, normally the first 100 characters, with a source pointer. Keep the full quote when it fits. Escape table pipes and keep rows on one line. Put full quotes in the protected record. Begin new rows at `Pending`. Leave Action, Owner, Revision, Evidence Log, Patch Plan, Response Blocks and Blockers empty at intake unless explicitly supplied or requested. List proposed remedies separately. Existing decisions take precedence.
- **[Analysis](../templates/referee-comments/review-analysis.md).** Summarize the editor and each report with evidence, requests, benefits, risks and feasible options. Avoid personality labels. Compare minimal versus substantial revision or alternative outlets only where relevant. Distinguish an invitation, a rejection with resubmission possible and an outright rejection. Preserve the timeline for the authors unless asked to plan it. If an outlet comparison is requested, respect any supplied ranking criteria. Use dated local CABS AJG, SJR or CORE records when relevant. Explain trade-offs and clearly distinguish a journal from a conference. Unavailable rankings and deadlines remain unknown. Researching venues externally needs an authorized public query without review text.
- **[Verbatim transcript](../templates/referee-comments/reviewer-comments-verbatim.tex).** Use a section per role, counts and stated recommendation, `genbox` for a separate overall assessment, one `refcomment` per ID, and an appendix for split or derived IDs. If the assessment consists entirely of numbered points, refer to the IDs instead of printing the same passage twice. Preserve full original wording. Escape TeX metacharacters as literal text, including commands in source material. Do not paste executable markup. Compare rendered output to source, including accents, punctuation, percentages, mathematical signs and non-English text. Retain uncertain spans as explicit gaps outside quoted text.

## Reconcile and hand off

Identify one round consistently. The optional machine-readable round tag in the templates is a neutral local label. Use the same value in all linked files. No project paths or identities in a shareable source. Compare the source point list with the individual files, matrix and transcript. Totals by reviewer, type, priority and status should each sum to the number of answerable items. Check every source page separately so a shared omission is detectable.

Compile requested TeX outputs with the project's approved engine in a private working copy, with shell escape disabled and without executing untrusted project setup. Use pdfLaTeX for the supplied English template or XeLaTeX with available fonts for multilingual text. Check logs, missing glyphs, overfull boxes, page breaks, rendered quotations and metadata. Preserve the source and report any incomplete build. Markdown-only work needs no compilation.

Hand the current IDs, quotes and source locations to `respond-to-referees`. If installed, its optional [local check](../../respond-to-referees/references/coverage.md) can compare the matrix, transcript and letter. If absent, compare directly. A successful count cannot prove the accuracy of extraction or the substance of a reply.
