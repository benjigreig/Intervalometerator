# Intervalometerator (Benji's fork): project docs

This folder is the master copy of the fork's project-management documentation: why we're changing things, what we're building, and what's been decided. The builder-facing guide lives in [`../docs/`](../docs/README.md), and setup and usage are in the [project README](../README.md). This folder is kept separate on purpose (D-007) and is left out of pull requests to upstream.

## Start here
If you're picking up the work, whether you're a person or an AI session, read these first:
1. [work-log.md](work-log.md): where things stand and what's next
2. [decision-log.md](decision-log.md): what's been decided, and why
3. [`../CLAUDE.md`](../CLAUDE.md): the working agreement

## What's here
| Page | What's in it |
|---|---|
| [problem-statement.md](problem-statement.md) | The problem, who has it, and what success looks like |
| [jobs-to-be-done.md](jobs-to-be-done.md) | What builders and maintainers are trying to get done |
| [user-stories.md](user-stories.md) | What's being built, with acceptance criteria |
| [decision-log.md](decision-log.md) | Every significant decision |
| [research/](research/) | Evidence behind decisions: [installer-testing-in-ci.md](research/installer-testing-in-ci.md) (INTV-5) |
| [architecture.md](architecture.md) | How the system works today (upstream v5.0.2), with open questions for upstream |
| [work-log.md](work-log.md) | Session by session progress |

Created when first needed: `adr/` (hard-to-undo decisions, with dependency assessments).

Live work is tracked in Plane, project **Intervalometerator (`INTV`)**.
