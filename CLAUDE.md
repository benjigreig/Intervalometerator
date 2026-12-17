# Intervalometerator (Benji's fork)

A low-cost DSLR time-lapse controller: an Arduino Pro Mini runs the schedule and fires the shutter; a Raspberry Pi Zero W / Zero 2 W provides the web interface, camera management (gphoto2) and photo transfers. This fork (`benjigreig/Intervalometerator`) improves the Pi install and upgrade process, the web interface and the documentation, to offer back to upstream (`greiginsydney/Intervalometerator`) once there's something to show.

This project follows the `product-deputy` skill. **Tracking:** plane. **Commits:** the deputy commits (D-004); big or hard-to-undo decisions are a conversation with Benji first.

**Deliberate:**
- Project-management docs live in **`project/`**, not `docs/` (D-007). `docs/` is the builder-facing guide (Steps 1–8, FAQ, troubleshooting) and stays that way. Don't move one into the other.
- **`master` mirrors upstream exactly; our work lives on `next`** (D-009). Never commit our work to `master`.
- `Raspberry Pi/www/intvlm8r.py.new` really is the web app's source file (upstream's upgrade mechanism copies it to `intvlm8r.py`). Leave it until INTV-19 / INTV-10 replace that mechanism.
- The Arduino sketch reports version 5.0.1 while the repo is 5.0.2; that's upstream's state, not ours to "fix" (hardware/firmware is out of scope, D-002).

## Read before changing anything
- `project/work-log.md`: where things stand. Read the latest entries first.
- `project/user-stories.md`: what's being built. Every change traces to a story (`US-NN`).
- `project/decision-log.md`: why things are the way they are. Check it before reversing a choice.
- `project/architecture.md`: how the system works today (upstream v5.0.2), and the open questions for upstream. Update it when a change alters the architecture.
- `project/adr/`: full records of hard-to-undo decisions (created with the first ADR).
- `project/research/`: evidence and experiments behind decisions (created with the first note).
- `project/problem-statement.md` and `project/jobs-to-be-done.md`: who it's for.
- Plane project `INTV` (see below): the live work.

## Commands
One-off setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`
- Lint (ruff and shellcheck): `scripts/lint.sh`. Settings are in `pyproject.toml` and `.shellcheckrc`; the ignored rules are a baseline paid down by INTV-38.
- Tests: `.venv/bin/pytest`. They load `intvlm8r.py.new` with smbus2 and gphoto2 faked (`tests/fakes.py`, `tests/conftest.py`) and need no Pi. Every test carries `@pytest.mark.story('US-NN', 'title')`, and the suite refuses a test without a real story. CI: `.github/workflows/checks.yml` runs `scripts/lint.sh` and the tests on pushes to `next` and on pull requests (browser tests: INTV-40; install check: INTV-5). It leaves out of upstream PRs with the rest of the fork-specific files. The app itself needs a Pi, camera and Arduino to run.

## How work happens here
- **Check the repo first.** Other sessions (Benji, Claude in chat) change the repo too. Before writing, run `git status` and `git log`, make sure you're on `next`, re-read any file you're about to change, and edit only the part you mean to change. Take the next decision or ADR number from the repo as it stands just before you write.
- **Ask before acting** on anything ambiguous. Propose a plan before writing code.
- **Use only decided values.** Where something is undecided, use a marked placeholder (`TBD: <question>`) and say so.
- **Record decisions in the same change** as the work they explain: the decision log for decisions, the story for clarifications.
- **Hard-to-undo decisions** also get an ADR in `project/adr/NNNN-short-name.md`, mirrored to Plane as a `type: decision` ticket (D-005).
- **Evidence** for decisions goes in `project/research/` with any experiment scripts and data (D-006).
- **Dependencies:** anything substantial gets a short assessment (maintainers, activity, behaviour on a Pi Zero, replaceability) kept with its ADR before it's adopted, kept or replaced (D-008).
- **Tests prove behaviour, not feel.** Layout, copy and feel go to Benji to try before they're called done.
- **Upstream sync:** merge `upstream/master` into `master` (fast-forward), then `master` into `next`, regularly (INTV-32).
- **End every session** with a work log entry.

## Plane
Tracking: plane. Project: Intervalometerator (`INTV`), id `820c1a33-7563-49a0-8bb1-0989e6315618` · https://projectlore.tail7e1c87.ts.net/internal-projects/ (Tailscale only; `plane` MCP server, see the `plane` skill)
Docs live in `project/` (master copy); Plane holds tickets and live status. ADRs are mirrored to Plane as `type: decision` tickets.

1. Every change has a ticket. Find or create it, and move it to In Progress.
2. Comment at meaningful points; decisions use the decision format and link the log entry.
3. Bugs you find become new `type: bug` tickets, not silent fixes.
4. Finish by moving the ticket to In Review or Done, and listing every Plane change made this session.
5. Never delete anything in Plane. Cancel or archive.
6. Without Plane access, list the Plane changes in the work log entry instead.

Modules: 1. Fork foundations · 2. Install and upgrade · 3. Web app · 4. Documentation · 5. Handback to upstream · Backlog: future capabilities. Label work worth offering back as `upstream`.

## Commits
**The deputy commits.** Commit each logical change as it's done, with tests passing. No need to ask first. Don't push or open PRs unless Benji asks.

**Format:** [Conventional Commits](https://www.conventionalcommits.org/).
```
<type>(<optional scope>)<optional !>: <description>

<optional body: why, and how it differs from before>

Refs: INTV-N      (partial work)
Closes: INTV-N    (the commit that finishes it)
```
- **Types:** `feat` · `fix` · `refactor` · `perf` · `style` · `test` · `docs` · `build` · `ops` · `chore`
- **Scopes:** `installer`, `web`, `transfer`, `arduino`, `docs`, `project`, `ci`. Never a ticket ID.
- **Description:** imperative, lower-case first letter, no full stop; header of 72 characters or fewer.
- **One logical change per commit.** Docs, decision log and work log updates go in the same commit as the work.
- **Branches:** `next` is the integration branch. Feature branches, if used: `<type>/INTV-N-<short-slug>` off `next`.

## Conventions
- **Spelling:** Australian English in docs and interface text.
- **Code documentation:** docstrings on every module, class and function (purpose, parameters, return value, exceptions); comments explain why, not just what; meaningful names. Baseline: the Codacy code documentation guide.
- **Layers:** visual design (templates, CSS), logic (Python services) and configuration (settings files) stay separate and never entangled. Exact structure: TBD by the web app ADR (INTV-11).
- **Tests:** named after their story and scenario, for example `US-05: Settings survive an upgrade — schedule`.
- **Project docs** (`project/`) keep their "How to read this file" sections.

## Accessibility
WCAG 2.1 AA baseline for the web UI, which must also work well at phone (375 px) and desktop (1280 px) widths and fully offline. Checked by automated tests plus a manual keyboard and VoiceOver pass (US-15).

## Guardrails
- **Provenance:** examples and test data are invented. Upstream's code and docs are Greig and Rocky's: credit them, don't rewrite their rationale.
- **Decisions:** accepted entries are never rewritten. A changed decision gets a new entry that supersedes the old one.
- **Secrets:** no passwords, tokens or keys in the repo, logs or diagnostics.
- **Licence:** GPL-3.0 (inherited from upstream).
- **Handback:** PRs to upstream leave out `project/` and anything fork-specific (D-001, D-007).

## Traps
- Plane Community Edition returns 404 for ticket relations, so "blocked by" links are written in ticket descriptions instead.
- `setup.sh` branches by OS: virtual-environment handling, and NetworkManager (`make_ap_nmcli`) versus legacy hostapd/dnsmasq (`make_ap`) for access-point mode. Upstream's own comment says it's unsure which condition is right. Test on both Bookworm and Trixie.
