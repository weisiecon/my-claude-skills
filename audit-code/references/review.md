# Evidence for a Stata audit

## Scope and execution order

Start at the user's file, master or named result. Follow the active calls, including `do`, `run`, `include`, conditional branches and macros supplied by launchers. Flag a missing caller as a limit on the conclusion. Distinguish an optional branch from the path taken in the supplied log. Skip unrelated archives and copies. File count and filename prefixes alone do not determine scope or order.

Inspect working-directory changes, expanded paths, Windows quoting, case sensitivity, line continuations and input/output collisions. Compare default paths against the actual machine. A missing path on this machine alone may be a portability issue. Keep any proposed command inside a code block.

- A child invoked by `do` or `run` normally has its own locals. Check arguments, `args`, positional macros, globals, returns and program scope. `include` shares the caller's local context. A loop in one scope does not itself end a tempfile's lifetime. Check where the tempfile was declared and whether that scope has ended.
- Check for macros used before assignment, misspellings, accidental empty expansion, backslashes escaping macro expansion, conflicting globals and overwritten `r()` or `e()` results. A caller, profile or external argument can legitimately define a value. Mark inaccessible definitions unresolved.
- For a command outside base Stata, use actual command resolution and installed help when available. A package name can differ from its commands. For example, `gsort` belongs to base Stata. Check both version-specific commands and old syntax retained through version control. Stata 16 lacks built-in `collect`, `etable` and `didregress`. Verify that similarly named user code is not the target.

## Risks to the reported estimate

| Question | Evidence to follow |
|---|---|
| Does a row represent the intended unit? | Keys before and after collapse, reshape, joins, duplicates, time gaps, merge cardinality and unmatched rows. Check both sides of a merge before recommending a key. |
| Who enters each column? | Restrictions, `if` versus `in`, denominators, missing controls or outcomes, zero weights, support, singleton exclusions and overlapping samples. Compare recorded estimation flags with the table. Numeric missing values, including extended missing, sort above finite numbers. `age >= 18` alone can retain missing ages. |
| Is the design implemented? | Exposure timing, event-time origin, omitted categories, fixed effects, variable units, weights, transformations and the actual clustering level. Check the command's supported options and estimator-specific small-sample correction. |
| Is the formal comparison valid? | Compare the intended coefficients, score support, common definitions, reference levels and covariance treatment. Follow the user's `suest` preference when supported. See [estimation checks](../../stata/references/estimation.md). |
| Does the artifact follow from this run? | Call path, relevant captured errors, stored model names and order, export options, rounded values, manuscript inputs and claims. Use file/line evidence. Separate changes in specification from changes in sample. |

For unused variables or macros, follow renaming, wildcards, varlists, loops, stored files, results read by later scripts and exported deliverables. Only label an object unused when its lifetime and consumers are in scope. A possible external consumer or dynamic name is an open question. Do not delete an object as part of review.

## Report

Within each file put **Critical** issues first, then **Suggestions**, ordered by line within category. Use stable identifiers such as `Critical 1`. State the affected line(s), short relevant code, consequence and minimal corrected code if supported. A wrong result can be critical even when the script finishes. Separate plausible but unconfirmed problems and give the smallest check that would settle each one. Do not manufacture a code change to fill a slot.

Avoid unsolicited speed or style advice, such as replacing `merge`, switching base commands to extensions or adding `compress`, `quietly`, headers and comments. Respect the user's naming and code style. If no actionable finding is supported, say so and identify untested steps briefly. A review does not authorize fixes or execution.
