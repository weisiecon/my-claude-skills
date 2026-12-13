# Check the files intended for delivery

## Version and scope

Start with the requested manuscript, revision, venue and audience. If unspecified, check the project's active entry, then `paper/main.tex` and plausible main files with `\begin{document}` under `paper/`. Check the title, date, included files and project instructions before relying on a default. Keep older versions, supplements and translations distinct. If a choice affects the answer, identify the competing versions and continue checks that do not depend on the choice. Do not guess which copy will be submitted.

List the actual files intended for each recipient. Compare against the supplied instructions, noting their source and date. Project notes can describe a target, but are insufficient to establish the venue's current rules. If the venue is unspecified, assess general readiness and explicitly leave venue compliance open. Check length using the requested unit and exclusions. A total PDF page count alone does not establish a main-text or word limit.

## LaTeX and the submitted PDF

- Identify the engine, bibliography backend, included sources, figures and table inputs. Check the approved build method, including whether it uses generated inputs, custom macros, `\includeonly` or conditional versions. Compare the named output with these inputs and any matching log, bibliography log or recorder file. A filename, timestamp or existing PDF cannot by itself establish a successful current build.
- For a permitted verification build, use a clean, disposable, private copy of only the needed project files, preserving relative layout. Keep outputs in that copy. Inspect the build recipe first. Use trusted tools without network access, shell escape, project hooks or unreviewed configuration. Keep unrelated files and credentials inaccessible. Do not run untrusted inputs without suitable isolation. If these restrictions change the build, explain the limitation. In a strictly read-only review, use existing evidence only.
- For an ordinary pdfLaTeX project a possible command **in the isolated copy** is `latexmk -norc -pdf -no-shell-escape -outdir=out -interaction=nonstopmode -halt-on-error main.tex`. Match the actual engine and project requirements. Do not invoke auto-repair, install packages, add `.latexmkrc`, clear existing output, regenerate data or copy files back during an audit.
- Check the exit status, final logs, page count and fresh output together. Distinguish a failed build from an unattempted one. Record missing figures or fonts, unresolved citations and cross-references, duplicate labels, missing characters and visible overflow. Repeated diagnostics are not distinct citation keys. Keep earlier errors separate from final-pass warnings.
- Inspect the exact PDF intended for delivery, including title, abstract, all result exhibits and notes, references, appendix transitions and any affected pages. Check clipping, unreadable legends, numbering, bookmarks and links. Compare any separate upload copy with the verified output. A different binary hash can reflect metadata. Compare rendered pages and text before drawing a conclusion. A successful rebuild does not update the named submission copy.

## Other deliverables

For a supplied PDF alone, review visible content and available document properties. Mark source build and key matching as unverified if relevant. For Word check the intended view, page rendering, fields, tracked changes, comments and properties without accepting edits or changing authorship. A text extraction cannot establish pagination or anonymity. For a source package inspect only authorized contents and confirm that necessary classes, bibliography files, figures and appendices are included. Keep data restrictions and the requested replication scope in view.

## Audience boundary

- **Double-blind submission.** Check the anonymous manuscript, supplementary files, response letters, visible text, footers, acknowledgments, self-identifying prose, institution references, links, filenames, author properties, XMP, annotations, embedded files and internal paths. Inspect source comments, change history and archive contents when shared. Review each signal against the actual policy. Some PDF annotations are internal reference links. Inspect the target or text before treating an annotation as an author comment or a disclosure. A separate title page explicitly reserved for the editor can legitimately name the authors.
- **Coauthor or supervisor.** Preserve intended authorship and collaboration markup. Identify stale edits, unintended recipients, restricted data and private editorial notes. Do not impose a journal's blind-review rules on an identified draft.
- **Revision.** Reconcile editor-only material, referee-facing replies and the revised manuscript separately. Check the required clean and marked copies and the intended visibility of each file.

Treat identifying findings as private. Report the affected file role, page or metadata field without reproducing personal identifiers, confidential excerpts or full machine paths. Keep the internal audit outside all submission bundles.
