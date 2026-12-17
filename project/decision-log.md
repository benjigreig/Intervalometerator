# Decision log: Intervalometerator (Benji's fork)

## How to read this file
Every significant product, design, architecture and process decision, with the context, the alternatives considered, why it was made, and what it means for the rest of the work. Bigger, hard-to-undo decisions also have a full write-up in [`adr/`](adr/).

- **Adding a decision:** check the last number in this file first (another session may have added one), copy an entry, give it the next number, and add it to its group. Link the Plane ticket if there is one.
- **Never rewrite an accepted entry.** If a decision changes, add a new entry that supersedes it, and set the old one's status to "Superseded by D-NNN".
- **Who proposed what:** if the decision went against a recommendation (from a person or from Claude), say so in the context. It's often the most useful part later.
- **Statuses:** Proposed · Accepted · Superseded by D-NNN · Rejected

| Group | Entries |
|---|---|
| [Product](#product) | D-001, D-002 |
| [Architecture and platform](#architecture-and-platform) | none yet |
| [Ways of working](#ways-of-working) | D-003 to D-011 |

---

## Product

### D-001 · Work in a fork first, offer it back to upstream later
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted · **Links:** fork https://github.com/benjigreig/Intervalometerator · upstream https://github.com/greiginsydney/Intervalometerator

**Decision:** Develop the improvements in Benji's own fork (`benjigreig/Intervalometerator`). Talk to the upstream maintainers (Greig and Rocky) once there is something working to show, and then offer the parts they want as pull requests.

**Context:** The project belongs to `greiginsydney`, and Benji is a builder and past issue reporter (upstream #162). Claude recommended contributing upstream from the start (small reviewed PRs, agreeing big changes first), or forking only if the maintainer wasn't open to it. Benji chose fork-first so he can show a working result rather than pitch an idea.

**Alternatives considered:**
- Contribute upstream from the start: changes would be smaller and constrained by upstream conventions before the ideas are proven.
- A permanent independent fork: full freedom, but it splits the community and Benji maintains it alone.

**Why:** A working demonstration is a stronger pitch than a proposal, and it leaves room to restructure (install, config, web app) without negotiating each step first.

**Consequences:**
- Risk of drift and merge conflicts as upstream keeps committing. We track upstream as the `upstream` git remote and should merge it regularly.
- Work worth offering back is labelled `upstream` in Plane. Module 5 (Handback to upstream) plans how and when.
- Project-management files live in `project/` so handback PRs can leave them out cleanly (D-007).

### D-002 · Scope of this round: install and upgrade, web app, documentation
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted · **Links:** Plane modules 1–5 and "Backlog: future capabilities"

**Decision:** This round improves the Raspberry Pi install and upgrade process, the web interface, and the documentation, on a foundation of tooling (pinned dependencies, lint, tests, CI). Hardware and feature requests are parked in a separate backlog module.

**Context:** The assessment (code, docs and upstream issues) found the install fragile across OS releases (upstream #102, #125, #129, #148, #158, #166, #168), credentials stored inside the Python source (#108), background-task fragility (#111, #128, #162, #66), and a web UI with stale state and weak error handling (#5, #16, #75, #122). Open feature requests are mostly hardware or firmware changes: #164, #103, #97, #138, #161, #61, #155.

**Alternatives considered:**
- Include feature requests now: they need hardware and Arduino changes and would dilute the goal of a reliable install.

**Why:** Software reliability is where builders hurt most, and it's what Benji set out to improve.

**Consequences:** The Arduino sketch and hardware are out of scope unless a change in scope is forced (record it here if so). Parked requests stay visible in "Backlog: future capabilities".

## Architecture and platform

_None yet. Hard-to-undo choices (for example the web framework, background tasks, config and credential storage, and how the installer is built) will get ADRs in [`adr/`](adr/) and a summary entry here._

## Ways of working

### D-003 · Track work in Plane as a backlog with milestone modules
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted · **Links:** Plane project Intervalometerator (`INTV`), id `820c1a33-7563-49a0-8bb1-0989e6315618`

**Decision:** Work is tracked in Benji's self-hosted Plane as a prioritised Kanban backlog. There are no cycles. Modules act as milestones: 1. Fork foundations, 2. Install and upgrade, 3. Web app, 4. Documentation, 5. Handback to upstream, plus Backlog: future capabilities. States add In Review (waiting on Benji). Labels follow the product-deputy set plus `upstream`.

**Context:** Claude recommended two-week cycles to keep a side project moving. Benji chose a backlog.

**Alternatives considered:**
- Two-week cycles: more rhythm, but more ceremony.
- Tracking in repo files: Benji already runs his projects in Plane.

**Why:** It's lighter for a side project, and the modules still give milestones.

**Consequences:** Plane holds tickets and live status only. Docs and decisions stay in the repo, and tickets link to them. Work items are never deleted: they are cancelled or archived, and the record stays.

### D-004 · Claude commits its own work, and big decisions are discussed first
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted

**Decision:** Claude (in chat or Claude Code) may commit its own work as it goes, using Conventional Commits with `Refs:`/`Closes: INTV-N`. Big or hard-to-undo decisions are a conversation with Benji before anything is built on them.

**Alternatives considered:**
- Claude drafts, Benji commits (with or without a guard): slower, and Benji didn't need it here.

**Why:** It's fast for a solo side project, and the real control point is decisions, not commits.

**Consequences:** "Big" is a judgement call. When in doubt, ask. Pushing to GitHub follows the same rule as commits unless Benji says otherwise.

### D-005 · Architecture decision records for hard-to-undo decisions
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted

**Decision:** Decisions that are expensive to reverse get a full ADR in `project/adr/NNNN-short-name.md`, mirrored into Plane as a `type: decision` ticket. Everyday decisions go in this log.

**Why:** Several structural changes are coming (framework, background tasks, config and credentials, installer). Written reasoning also makes the later pitch to upstream easier.

### D-006 · Research notes and experiments are kept in the repo
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted

**Decision:** Questions that need evidence get a note in `project/research/short-name.md` with sources and findings. Experiment scripts, timings and data sit alongside it in `project/research/`.

**Why:** The evidence stays next to the decision it led to, and anyone can check or rerun it, Greig included.

### D-007 · Project-management material lives in `project/`, and `docs/` stays builder-facing
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted

**Decision:** The problem statement, jobs to be done, user stories, this decision log, the work log, ADRs and research all live in a top-level `project/` folder. `docs/` remains the builder-facing guide (Steps 1–8, FAQ, troubleshooting).

**Context:** The product-deputy default is `docs/`. Benji questioned putting research under `docs/`. Claude pointed out that this repo's `docs/` already serves builders, and mixing the two audiences would clutter it and make handback PRs noisier.

**Alternatives considered:**
- `docs/project/`: one tree, but still inside the folder builders browse.
- The product-deputy default (`docs/`): consistent with Benji's other projects, but it mixes audiences here.

**Consequences:** This is a deliberate difference from the product-deputy layout and is noted in CLAUDE.md so later sessions don't move it. Handback PRs exclude `project/`.

### D-008 · Dependency assessments for anything substantial
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted

**Decision:** Before adopting, keeping or replacing a substantial dependency (for example gphoto2/python-gphoto2, Flask, Celery/Redis, gunicorn, nginx, rawpy, Pillow, the Dropbox SDK, Raspberry Pi OS releases), run a short assessment: maintainers, activity, behaviour on a Pi Zero, accessibility where relevant, and replaceability. Each assessment is kept with the ADR it informs.

**Context:** Most closed upstream bugs trace back to dependency or OS changes: the libgphoto2 2.5.32 format change (#168), Pillow removing `ANTIALIAS` (#158), bcrypt build failures (#129), and OS releases (#102, #148, #166).

**Why:** The intvlm8r runs unattended on remote hardware for years, so dependency surprises are expensive.

### D-009 · `master` mirrors upstream; our work lives on `next`
**Date:** 2026-12-17 · **Decided by:** Benji · **Status:** Accepted

**Decision:** The fork's `master` stays an exact copy of `upstream/master`. All of our work happens on a long-lived `next` branch (feature branches off `next` where useful). Remotes: `origin` is the fork, and `upstream` is greiginsydney/Intervalometerator.

**Alternatives considered:**
- Work directly on the fork's `master`: simpler day to day, but `master` stops being a clean copy of upstream, and upstream merges land in the middle of our work.

**Why:** Pulling upstream changes stays trivial (update `master`, then merge into `next`), the divergence is always visible (`git diff master..next`), and handback PRs can be cut from `next` against upstream `master`.

**Consequences:** Never commit our work to `master`. Merge `master` into `next` regularly to limit drift (D-001).

### D-010 · Lint starts green by baselining upstream's findings, then tightens
**Date:** 2026-12-17 · **Decided by:** Claude Code, under INTV-3's acceptance criteria (fix in small commits *or* baseline with a ticket); Benji to confirm on review · **Status:** Proposed · **Links:** INTV-3, INTV-38, INTV-39

**Decision:** Lint with ruff (rules E4, E7, E9 and F) and shellcheck (warnings and errors). Upstream v5.0.2 already breaks some of these rules, so those rules are switched off in `pyproject.toml` and `.shellcheckrc`, each with its count at 2026-12-17, and INTV-38 removes them one at a time. No upstream code was changed to get a green start. Real bugs found in the baseline are filed as tickets instead (INTV-39).

**Alternatives considered:**
- Fix every finding first (79 Python, 481 shell): a very large change to untested code, which also makes later upstream merges harder.
- Silence findings with inline `# noqa` and `# shellcheck disable` comments: puts fork-only noise in files we hope to hand back.
- A wider rule set from day one (ruff 0.17 reports 257 findings by default, mostly style): more to read than to act on.

**Why:** the checks have to be green before they can block a bad change (US-17), and a baseline kept in the config files, not in the code, keeps the diff against upstream clean. New findings in rules that are on still fail.

**Consequences:** the ignore lists are debt and are tracked by INTV-38. The Python rules that change behaviour (E711, E712, E722) wait for the INTV-4 tests.

### D-011 · Test the web app by faking the hardware at import, without changing the app
**Date:** 2026-12-17 · **Decided by:** Benji (on Claude's recommendation) · **Status:** Accepted · **Links:** INTV-4, INTV-11

**Decision:** The tests load `intvlm8r.py.new` as it is and put fake `smbus2` and `gphoto2` modules in `sys.modules` first, swap Redis for an in-memory cache, and point `HOME` and the settings file at a temporary folder. No application code changes for testability.

**Alternatives considered:**
- Refactor the hardware access behind a thin module first, then test through it: cleaner, but it pre-empts the web app structure decision (INTV-11) and changes untested code.

**Why:** the app opens the I2C bus, camera logging and Redis when it is imported, so faking at import is the least invasive way to get a safety net before anything is refactored. The fakes are not a replacement for testing on a Pi.

**Consequences:** when INTV-11 restructures the app, the import-time loading in `tests/conftest.py` is replaced by whatever seam it creates. The fake camera only fails to connect so far; richer camera behaviour (and whether python-gphoto2's own virtual camera can be used) is still to be checked.
