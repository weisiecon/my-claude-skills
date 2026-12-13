# From an output to its source

## Work backward for one result

Identify the active manuscript and the exact table, panel, column or figure. Record the manuscript inclusion and actual artifact path. In LaTeX, resolve nested `\input`, `\include`, `\includegraphics`, extensions, relative roots and `\graphicspath`. A table's printed number can change between drafts. A matching basename in another directory is insufficient.

Find the exporting statement, stored model order and script that ran it. Link to the upstream input and transformations. In Stata, `esttab base adjusted` exports stored models even when the most recent estimator was different. Identify the source of each column. Check log lines, key counts, values, scaling, rounding and table notes only where supported. If a manuscript file was edited by hand or two scripts write the same path, surface the competing evidence.

Distinguish three kinds of evidence.

- **Observed**: a relevant run is evidenced by its log and artifacts. Identify the version and any remaining uncertainty about lineage.
- **Inferred**: code and references support a link without a verified run. A header, filename or modification time alone is a lead.
- **Unresolved**: a missing file, dynamic path, competing producer or incompatible version prevents identification. Name the missing link and the next discriminating check.

## Map a larger project

Start with the relevant entry points, including scripts outside conventional code directories. Follow execution and actual file references across Stata, Python, R, Julia, MATLAB, shell scripts and build files as needed. Avoid unrelated tests, environment folders and archives. A setup script is relevant when the pipeline calls it. Treat existing structured headers as claims to check.

- Track reads, writes, append/replace operations and transient state, including frames, locals, stored estimates, temporary files and in-memory handoffs. Resolve paths against the working directory at that step. Record the original expression and uncertainty for dynamic paths. Reading sensitive data is rarely needed for a map.
- Distinguish control flow from data dependencies. If a master calls A and B, and B reads A's output, the data dependency is A before B. Do not create a false cycle by also making the master a downstream producer of its children's outputs. A shared log is evidence for several steps.
- Record sources supplied externally, raw inputs, manual steps and inaccessible upstream artifacts separately from missing generated inputs. Do not reconstruct a protected input from unrelated material. Compare the code, inclusion target and artifact version. A graph with no cycles does not establish reproducibility.
- Identify real cycles, shared writers, ambiguous versions and outputs without known consumers. A final deliverable can legitimately have no downstream script. Preserve iteration or repeated calls as stages when a flat script graph would collapse distinct executions.

For a narrow question, answer with the most defensible chain and any gaps. For an authorized manifest, show script paths, inputs, outputs, prerequisites, paper destinations, diagnostic findings and run evidence. Preserve the project's language and relative paths.
