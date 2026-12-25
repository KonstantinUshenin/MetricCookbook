# Data Model: Obvious Run Instructions (feature 008)

**Feature**: [spec.md](./spec.md) | **Date**: 2026-12-25 | **Status**: complete

The feature stores no data. This model describes what the check reads and what it reports.

## RunInstructions

The run instructions: `README.md`.

| Field | Meaning | Rule |
|---|---|---|
| `path` | The file. | Always `README.md` at the repository root. |
| `job_labels` | The three fixed labels: `Build the site`, `Open the site locally`, `Write a page`. | Each appears within the first 30 lines (FR-002, SC-002). |
| `commands` | The documented commands, in the order they appear. | At least one per job except "Write a page" (FR-004). |
| `skill_table` | The table of `mc-` skills. | Exactly one row per skill (FR-005). |

## Command

One documented command.

| Field | Meaning | Rule |
|---|---|---|
| `order` | Position in README. | Starts at 1, no gaps. |
| `text` | The command as a reader copies it. | Non-empty; comment lines removed; a trailing `\` joins lines. |
| `run_from` | Directory the command is run from. | Repository root unless the block starts with `# run-from:`. |
| `mode` | `blocking` or `serve`. | `serve` when the block starts with `# serve:`. |
| `serve_url` | Address the server answers at. | Required when `mode` is `serve`; README must state the same address in prose (FR-006). |
| `timeout_s` | Seconds the check waits. | 1200 for the set-up command, 900 for other blocking commands, 60 for a server to answer. |

## Skill and SkillRow

| Entity | Field | Rule |
|---|---|---|
| Skill | `name`, `description`, `path` | Read from the front matter of each `SKILL.md` under `.zcode/skills/mc-*/`; names unique. |
| SkillRow | `skill`, `description`, `how_to_ask` | `skill` is a Skill name; `description` equals the Skill's description; `how_to_ask` starts with `/<skill-name>`. |

Relationships: RunInstructions has many Commands and many SkillRows; each SkillRow refers to exactly one Skill and each Skill has exactly one SkillRow.

## CheckResult

What one run of the check reports.

| Field | Meaning |
|---|---|
| `check` | Name of the test that produced it. |
| `subject` | The command, the row or the line the result is about. |
| `passed` | True or false. |
| `detail` | For a command: exit code and the last lines of its output. For a row or line: what differs and where. |

Rule: a failed result names its subject in the message (FR-008: "report each command that fails").

## Validation rules taken from the specification

- A command may be written in README and nowhere else in the scanned documents (FR-007, SC-004).
- Every documented command must succeed on a clean copy (FR-008, SC-003).
- The check must not change the working tree: all commands run in the temporary copy.
- The check must not run inside itself: the test is skipped when `MC_INSTRUCTION_CHECK=1` is set.
