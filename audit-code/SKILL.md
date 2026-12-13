---
name: audit-code
description: "Audit Stata do-files for run-order, macro, sample, estimation and output errors. 审查 do 文件、检查 Stata 代码、排查样本变化、复核实证代码。Use stata for implementing a requested change and pipeline-manifest for mapping script dependencies."
allowed-tools: Read, Glob, Grep
argument-hint: "[path-to-dofiles-directory or do-file]"
---

# Audit Stata code

Follow the current request over skill defaults within project and confidentiality rules. A review is read-only. Keep code, data and logs local. Do not execute code, rewrite a file or start a separate reviewer on the strength of an audit request.

Audit the **whole specified scope in one pass** by default. Pause between files or modules only when the user requests staged review. In that mode, keep the agreed stopping points and wait for the requested signal, such as “下一个”. Carry corrections forward across the remaining scope.

- Identify the working version and entry points. When a directory is broad, start from the named master or output and follow relevant dependencies. Resolve consequential ambiguities with the user without blocking independent checks.
- Use the relevant parts of the [audit guide](references/review.md) for paths, scope, samples, inference, outputs and unused objects. Use [Stata estimation guidance](../stata/references/estimation.md) for formal comparisons. Verify version and command support before calling an option invalid.
- Lead with supported failures and wrong-result risks. Separate suggestions from unresolved questions. Give file and line, evidence, effect and the smallest justified correction. Report coverage and missing evidence concisely in the user's language. No issue found is a valid result.

Only implement explicitly authorized fixes. Preserve unrelated edits, headers and line endings. Follow [execution guidance](../stata/references/execution.md) when verification is allowed. Resolve links relative to the skill.

Adapted from Adrien Matray's [audit-code](https://github.com/amatray/claude-skills-public) under the [MIT License](LICENSE.txt). This adaptation adds scope controls, compatibility and empirical checks.
