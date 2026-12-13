# Running Stata from a project

## Resolve the environment

Use the project's current execution rules. If the user will run Stata, provide the correct working directory, entry point and expected artifacts. Continue the static review with available files. Respect project locks, frozen versions, preregistration and independent verification roles.

On WSL, locate the Windows executable using `command -v StataMP-64.exe` or the installation actually present. A shell alias can be absent in noninteractive sessions. A possible path is `/mnt/c/Program Files/Stata16/StataMP-64.exe`. Verify edition and version with the actual installation or an authorized session. A `version 16` statement sets compatibility behavior and does not identify the installed release.

For an allowed diagnostic session, inspect `sysdir`, `adopath`, `which command` and, when relevant, `which command, all`. Use the first resolved copy, its required dependencies and help for the installed version. A single PLUS directory or package label cannot establish availability. Record the command's return code immediately after a captured check. Report an unresolved command as such in that session. Get separate approval for any installation, updates or path changes.

For syntax, use relevant local help or the matching section of the installed manuals. Search the reference manual for built-ins and package help for extensions. For specific PDF pages, use an available reader or `pdftotext -f START -l END "manual.pdf" -`. Check PDF page numbering against printed labels.

## Editing and execution

For Windows do-files preserve Windows paths, CRLF, encoding and existing project/author metadata. Use UTF-8 for a new Stata 16 file unless the project specifies otherwise. Include project, author as appropriate, date, purpose, inputs, outputs and section comments. Preserve `///` continuations. Child scripts can share the master's log. A standalone run in a fresh process can use the following pattern with a new output name and run-specific markers.

```stata
version 16
set more off
capture log close
log using "trial_001.log", text
display "BEGIN_TRIAL_001"

* --- Run the authorized analysis and check its expected sample and outputs. ---

display "END_TRIAL_001"
log close
```

Before a run check the master, called scripts, startup files, working directory, absolute paths, macros, auto-generated batch log, overwrite options, external calls and output destinations. A copied master can still target the original data. Avoid closing another session's log or clearing its workspace. Use a new process and a new output area. If writes cannot be bounded, verify the safe portions only.

From WSL, use a Windows-accessible working directory and quote paths with spaces. For example, for an approved job in a fresh directory with a simple relative entry name, the following starts Stata in batch mode. The directory must already contain the approved script.

```bash
cd "/mnt/c/path with spaces/work copy" &&
  "/mnt/c/Program Files/Stata16/StataMP-64.exe" /e do "master.do"
```

Resolve the working directory explicitly if the launcher changes it. Use `wslpath -w` when an absolute Windows argument is needed. Keep the intended base for relative inputs. Use a distinct name for the script-managed text log and the launcher's batch log. Do not relaunch a slow run into the same outputs.

## Checking a run

Check the new log and outputs for the actual run. Verify dates or run identifiers against the start and source revision. Inspect errors, captured return codes, exclusions, sample counts, cluster count, rank or convergence notices, command options and requested artifacts. A successful Windows process exit, a file of the expected name or a printed marker alone cannot verify an analysis.

Optional local check, from this skill directory with an available Python 3.9+ interpreter in the approved environment:

```bash
python3 -I -B scripts/check_log.py "trial_001.log" --begin BEGIN_TRIAL_001 --end END_TRIAL_001
```

The tool reads only the named regular UTF-8 text log. Without the two markers it can still flag errors. It reports line numbers, never prints log content and never executes a command from the log.

| Status | Meaning |
|---|---|
| `SIGNALS_PRESENT` (0) | One recognized English text-log block with distinct, ordered marker outputs, a closing record and no flagged signals. Verify freshness, estimates and artifacts separately. |
| `REVIEW` (1) | Missing or ambiguous evidence, captured operations or a possible interruption. Inspect the lines in context. |
| `RETURN_CODE` (1) | A standalone nonzero `r(#)` line appeared. Check which operation returned it and whether it was expected. |
| `INPUT_ERROR` (2) | Unsupported, inaccessible or changed input. Inspect the original safely. |

Appended runs, translated log headers, SMCL, suppressed output or wrapped messages need separate inspection. A printed string can imitate a result. The parser cannot detect all swallowed errors, identify a stale run or prove that code generated an artifact.
