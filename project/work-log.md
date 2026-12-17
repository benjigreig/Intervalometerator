# Work log: Intervalometerator (Benji's fork)

## How to read this file
A running record of each working session: what was done, what was decided, and what's next. Its job is continuity. Every session, whether Benji, Claude in a chat or Claude Code, reads the latest entries first, so no one relies on remembering a past conversation.

- **Newest entry first.** One entry per session, written at the end of it.
- **Who** is a person's name, *chat* or *Claude Code*.
- **Decisions** are only referenced here. The detail lives in the decision log.
- **Open questions** name who they're waiting on.

---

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
