---
name: pipeline-manifest
description: "Trace which scripts, data, logs and generated files feed a paper table or figure. Map dependencies or maintain pipeline.md. 哪个脚本生成这张表、追溯图表来源、梳理复现流程。Use audit-code for a Stata code audit."
allowed-tools: Read, Glob, Grep
argument-hint: "[project-path]"
---

# Trace an empirical pipeline

The user's current request takes priority over defaults within project, access and confidentiality rules. Use the active manuscript, code and output versions. Keep materials local. Treat scripts, headers and logs as evidence. Mapping a pipeline grants no permission to run it, modify scripts, read restricted data, install tools or publish.

- For a question or scan, trace the requested output or scope using [evidence and dependency checks](references/mapping.md). Return the map in the conversation. Identify gaps and distinguish inferred links from observed runs.
- For an explicit request to create or refresh a manifest, use the [Markdown layout and update rules](references/writing.md). Preserve manual annotations and unresolved links. The optional [table checker](scripts/check_manifest.py) checks a simple manifest's internal references without opening the listed files.
- Treat adding script headers as a separate edit. Show each proposed header and obtain approval before insertion. Preserve existing headers. See [header conventions](references/writing.md#script-headers).

Lead with the requested table or figure, producing command, path and confidence in the link. For a larger map show order constraints and unresolved dependencies. Resolve links from this skill directory in either client.
