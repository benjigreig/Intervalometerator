# Work log: Intervalometerator (Benji's fork)

## How to read this file
A running record of each working session: what was done, what was decided, and what's next. Its job is continuity. Every session, whether Benji, Claude in a chat or Claude Code, reads the latest entries first, so no one relies on remembering a past conversation.

- **Newest entry first.** One entry per session, written at the end of it.
- **Who** is a person's name, *chat* or *Claude Code*.
- **Decisions** are only referenced here. The detail lives in the decision log.
- **Open questions** name who they're waiting on.

---

## 2026-12-18 · Claude Code (INTV-5: the real install completes in CI)
**Done:**
- After the boot-config fix, `setup.sh start` ran to the end on Trixie under emulated ARMv6 (run 50283059583, 40 min 44 s, green). libgphoto2 from source took about 25 minutes this time (14.5 on the previous run).
- Recorded it in [research/installer-testing-in-ci.md](research/installer-testing-in-ci.md), with what the green does and doesn't mean: the workflow doesn't assert on the final `setup.sh test`, and `start` doesn't install the web app (that's `setup.sh web`).
- Found, unverified: the gphoto2 shortcuts step reported gphoto2 "not found" right after installing it, possibly because `python` isn't the venv's under `sudo -E` (`setup.sh:535`). Not yet a ticket.

**Not done:** `setup.sh web`, assertions, Bookworm, and the upgrade path.

**Decided:** nothing.

**Plane changes this session:** INTV-5 findings written into its description, moved to In Review, with a results comment and a link comment. New ticket **INTV-41** "CI: check that a fresh install works on Bookworm and Trixie" (type: chore, medium, Backlog, module 1), which also carries the gphoto2 shortcuts check.

**Open questions:**
- Benji: review the research note, then move INTV-5 to Done. The recommendation is provisional; the installer ADR (INTV-7) decides.

---

## 2026-12-18 · Claude Code (INTV-5: first real install run)
**Done:**
- Ran `setup.sh start` on Trixie under emulation (run 50060649216, commit `759c1e1`). It failed after 23 minutes, at the "Enabling i2c" step: `/boot/firmware/config.txt` doesn't exist because the image's boot partition isn't mounted in the chroot. A CI artefact, not an installer bug.
- Measured what was slow: libgphoto2 from source about 14.5 minutes, python-gphoto2 about 2, everything else before it about 6. Far better than my guess of an hour or more.
- Fixed the workflow to create an empty `/boot/firmware/config.txt` before the install. Recorded run 3 in the research note.

**Not done:** the install hasn't completed, so the nginx site, units, cron entries and `setup.sh test` after it are unchecked. Bookworm hasn't run.

**Decided:** nothing.

**Plane changes this session:** a results comment on INTV-5 (stays In Progress).

**Open questions:**
- Benji: push to rerun `start` with the fix.

---

## 2026-12-18 · Claude Code (INTV-5: first install-check results)
**Done:**
- Ran the proof of concept twice on Trixie (`check` stage). Run 1 went green but was invalid: `setup.sh` hit `Permission denied` (no executable bit in git) and my `|| true` hid it; I called it a pass before reading the log. Fixed in `a2ca98b` (run through bash, create the venv first, assert on output). Run 2 is a real pass: `setup.sh` ran under emulated ARMv6, printed its usage line with exit 1, and `setup.sh test` gave the expected PASS and FAIL lines. About 2.5 minutes each.
- Recorded both runs in [research/installer-testing-in-ci.md](research/installer-testing-in-ci.md).
- **Finding:** `setup.sh test` prints "PASS: nginx service is running" (and three more) on a system with nothing installed, because a chroot ignores `systemctl is-active`. A CI check can't use those lines; it must assert on files and enabled units.

**Not done:** the `start` stage (the real install), the libgphoto2 build time, and Bookworm have not run. The recommendation stays provisional.

**Decided:** nothing.

**Plane changes this session:** none beyond the earlier INTV-5 comment and In Progress move; a result comment added.

**Open questions:**
- Benji: run `start` next (slow, unknown length)? I'd run Bookworm `check` in the same push.

---

## 2026-12-17 · Claude Code (INTV-5: installer testing in CI, spike in progress)
**Done:**
- Researched four ways to test `setup.sh` without a Pi and wrote [research/installer-testing-in-ci.md](research/installer-testing-in-ci.md): the options compared, what the installer needs, what an install check could and couldn't prove, a dependency assessment (D-008) for `pguyot/arm-runner-action`, and a provisional recommendation (Pi OS 32-bit image in a QEMU chroot, on Bookworm and Trixie).
- Wrote `.github/workflows/install-check.yml`, a manual-only proof of concept. Its action inputs were read from the action's own `action.yml`, the image URLs and hashes were fetched (headers only), and actionlint passes.
- Key findings: the docs require 32-bit Pi OS (Zero W is ARMv6), so GitHub's arm64 runners can't test the main hardware; the installer needs only two piped answers to run unattended; and `setup.sh` always builds libgphoto2 from source on a clean image, which will be slow under emulation (ties into INTV-8).

**Not done:** the proof of concept has **not run**. The note's results section says so.

**Decided:** nothing. The recommendation is provisional and feeds the installer ADR (INTV-7).

**Plane changes this session:** INTV-5 to In Progress (stays there until the runs).

**Open questions:**
- Benji: push `next`, then say whether I may trigger the workflow with `gh workflow run` (it starts a CI job in your repository; free on public repositories).

## 2026-12-17 · Claude Code (INTV-38: lint baseline, first two rules)
**Done:**
- Removed two rules from the ruff baseline, one per commit, each behaviour-preserving with lint and all 14 tests passing: E703 (7 useless semicolons, `2d77b66`) and F541 (2 f-strings with nothing to substitute). Python findings in the baseline: 79 down to 70.

**Left in INTV-38:** E711 (19), E722 (18), E712 (12), F401 (10), F841 (6), E701 (5), and the shellcheck codes. E711, E712 and E722 change behaviour in edge cases, so they wait for tests of the code they touch; F401 and F841 need a check that nothing relies on an import or variable for its side effects.

**Plane changes this session:** INTV-38 to In Progress (stays there).

## 2026-12-17 · Claude Code (INTV-6: CI)
**Done:**
- Added `.github/workflows/checks.yml`: on pushes to `next` and on pull requests, one job runs `scripts/lint.sh` (Python 3.13) and another runs pytest on Python 3.11 and 3.13 (Raspberry Pi OS Bookworm and Trixie). Permissions are read-only. A failing job marks the push or PR as failing.
- Checked locally: the YAML parses; a fresh virtual environment built from `requirements-dev.txt` passes lint and all 14 tests.

**Not verified:**
- The workflow has not run on GitHub, because nothing is pushed. Only Python 3.15 is installed here, so 3.11 and 3.13 are untested.
- Still missing from INTV-6's goal: the install check (needs the INTV-5 spike) and browser tests (INTV-40).

**Plane changes this session:** INTV-6 to In Progress, then In Review.

**Open questions:**
- Benji: push `next` (or open a PR) to see the first run. Handback PRs to upstream should leave `.github/` out unless Greig wants it (D-001, D-007).

## 2026-12-17 · Claude Code (INTV-4: test harness)
**Done:**
- Added `tests/` with pytest: a fake Arduino on the I2C bus (healthy replies by default; a faulty-RTC `20000000`, an I2C read failure and failed writes can be switched on), a fake `gphoto2` whose camera isn't connected, and a conftest that loads `intvlm8r.py.new` unchanged (D-011). 14 tests pass in under a second.
- Every test carries `@pytest.mark.story('US-NN', 'title')`; the suite fails collection if a test has none or names a story that isn't in `user-stories.md`, and shows each test as `US-NN: title`.
- Found while profiling: every page load runs a Celery `inspect()` broadcast (`getCeleryTasks`, `intvlm8r.py.new:2749`), which made each request take about six seconds without Redis. The tests fake it. Recorded in architecture.md (section 4, question 11).
- Python also warns about an invalid escape sequence, `"DCIM/\S*"` at `intvlm8r.py.new:2135`; it works today but will stop working in a future Python. Not fixed (INTV-38).

**Decided:** D-011 (accepted).

**Plane changes this session:** INTV-4 to In Progress, then In Review; created INTV-40 (browser tests, module 1) and removed that criterion from INTV-4's description.

**Open questions:**
- Browser (e2e) tests at phone and desktop widths moved out of INTV-4 into INTV-40 (Benji's call, 2026-12-17).
- Not checked: whether python-gphoto2's own virtual camera works here. The fake camera only fails to connect, so the camera, transfer and copy paths have no tests yet.

**Next:**
- INTV-6 (run lint and tests in CI), INTV-38 (pay down the lint baseline, now that tests exist), then tests for the copy and transfer logic.

## 2026-12-17 · Claude Code (INTV-3: lint)
**Done:**
- Added ruff (E4, E7, E9, F) and shellcheck (warnings and errors) with one command, `scripts/lint.sh`, plus `pyproject.toml`, `.shellcheckrc`, `requirements-dev.txt` and a `.gitignore`. It lints `intvlm8r.py.new` too. A seeded undefined name and unsafe shell were both caught.
- Baselined upstream's existing findings in the config files rather than the code (79 Python, 481 shell warnings). No application code was changed.

**Decided:** D-010 (proposed: baseline then tighten).

**Plane changes this session:** INTV-3 to In Progress. Created INTV-38 (chore, tech-debt: pay down the baseline) and INTV-39 (bug, upstream, low: three real shellcheck errors in `setup.sh`).

**Open questions:**
- Benji: confirm D-010. CI wiring is INTV-6.

## 2026-12-17 · Claude Code (INTV-2: architecture as found)
**Done:**
- Surveyed the Flask app, Celery tasks, helper scripts, systemd units, nginx site, `setup.sh` and the Arduino I2C handlers, and wrote [architecture.md](architecture.md): overview diagram, Pi and Arduino contract, web tier and routes, background work, scripts and timers, install and upgrade, where state lives, dependencies, and 11 open questions for upstream. No code was changed.
- Checked what could be checked from the code: the 3:30am `setTime` run **is** scheduled (cron, `setup.sh:973`) but without `sudo`; the hourly cron entries and the boot services for `cameraTransfer` and `piTransfer` can both fire, and nothing locks them.
- Recorded from the code as facts, each with a line reference and "no rationale known" where it applies: why the app ships as `.py.new` (section 7), the single-file structure (section 10) and the Arduino I2C protocol (section 2.1).

**Decided:** nothing. No decision-log entries.

**Plane changes this session:**
- INTV-2: moved to In Progress, then to In Review; progress comments.
- Created INTV-35 (bug, security, upstream, high): plain-text web passwords. Linked from INTV-15 and INTV-10 by comment, and named in INTV-35's description (Plane CE has no relations).
- Created INTV-36 (bug, medium): copy and transfer triggers can overlap, with no lock.
- Created INTV-37 (bug, medium): 3:30am `setTime` cron run lacks root.

**Open questions:**
- Benji: review architecture.md. The questions in section 11 wait on upstream (Greig) and are not answered by the repo.
- INTV-36 and INTV-37 are from reading the code. Both need a Pi to confirm.
- INTV-3 and INTV-4 plan: waiting on Benji's answers (stub the hardware at import versus refactor first; whether Playwright browser tests are a separate ticket).

**Next:**
- Claude Code: INTV-3 (ruff and shellcheck), then INTV-4 (pytest harness), once the plan is agreed.
- Benji: review architecture.md, then move INTV-2 to Done.

## 2026-12-17 · Benji + chat (kickoff)
**Done:**
- Assessed upstream v5.0.2 (commit 246f3e7): code, docs, `setup.sh`, the Flask app and all open and recent closed GitHub issues. Findings are summarised in [problem-statement.md](problem-statement.md).
- Benji forked to `benjigreig/Intervalometerator`; local clone remotes are now `origin` (fork) and `upstream` (greiginsydney). Created the `next` branch.
- Wrote and committed the problem statement, jobs to be done (J1–J7, M1), user stories (US-01 to US-17) and decision log.
- Set up Plane project `INTV`: In Review state, product-deputy labels plus `upstream`, six modules, and tickets INTV-1 to INTV-34.
- INTV-1: added `CLAUDE.md`, `project/README.md` and this work log.

**Decided:** D-001 to D-009.

**Open questions:**
- The five big decisions (INTV-7 installer, INTV-8 gphoto2, INTV-9 background tasks, INTV-10 settings and credentials, INTV-11 web app structure): waiting on spikes, then Benji. Leading directions are recorded in each ticket.
- Success-measure targets in the problem statement: set once the installer approach is decided.
- Nothing pushed to GitHub yet: waiting on Benji.

**Next:**
- Claude Code: INTV-2 (document the current architecture as found), then INTV-3 and INTV-4 (lint and test harness) so later changes are safe.
- Then the spikes behind INTV-8 (gphoto2 timing on a Zero 2 W; needs Benji's hardware) and INTV-5 (installer testing in CI).
- Benji: INTV-20 (UX review and redesign concepts) whenever suits; it feeds INTV-11.
