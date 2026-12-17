# Problem statement: Intervalometerator (Benji's fork)

> Status: approved by Benji, 2026-12-17. Related: [jobs-to-be-done.md](jobs-to-be-done.md) · [decision-log.md](decision-log.md)

## How to read this file
This page sets out the problem the project exists to solve, before any solution. Everything else (the jobs, the stories, the decisions) should trace back to it. Claims are backed by evidence and linked to their source. A claim that's believed but not yet checked is marked *(unverified)*, and the marker is removed once there's a source. It's kept to about a page, and updated if the understanding of the problem changes, with a decision log entry saying why.

## Who has the problem
**Primary: people who build their own intvlm8r.** Technically confident makers and photographers, comfortable with a soldering iron and willing to follow a guide, but not necessarily Linux or Python developers. They often deploy to remote, off-grid sites (construction sites, landscapes) where a failure means a trip out. They manage the unit in two settings: **on site from a phone**, connected to the Pi's own Wi-Fi access point next to a sealed case, and **remotely from a desktop or laptop** to check shots and uploads.

**Secondary: the upstream maintainers,** who absorb the support load when installs break.

## The problem
Getting the Pi side working is slow, fragile and hard to recover from.

- **Install:** about 49 manual steps in [Step 1](../docs/step1-setup-the-Pi.md) alone (raspi-config, networking, a hand-made Python virtual environment, a version-specific `apt` command, then two `setup.sh` runs with reboots), before certificates, the access point and upload options.
- **Breaks with change:** OS and library releases repeatedly break the install: [#102](https://github.com/greiginsydney/Intervalometerator/issues/102), [#125](https://github.com/greiginsydney/Intervalometerator/issues/125), [#129](https://github.com/greiginsydney/Intervalometerator/issues/129), [#148](https://github.com/greiginsydney/Intervalometerator/issues/148), [#158](https://github.com/greiginsydney/Intervalometerator/issues/158), [#166](https://github.com/greiginsydney/Intervalometerator/issues/166), [#168](https://github.com/greiginsydney/Intervalometerator/issues/168). Dependencies aren't pinned, and libgphoto2 is built from the latest source.
- **Upgrades lose settings:** the web login is stored inside the Python source, which upgrades replace ([#108](https://github.com/greiginsydney/Intervalometerator/issues/108)).
- **The web interface misleads and frustrates:** it can show stale camera settings ([#75](https://github.com/greiginsydney/Intervalometerator/issues/75)) or task status ([#66](https://github.com/greiginsydney/Intervalometerator/issues/66)), doesn't flag a failed clock ([#122](https://github.com/greiginsydney/Intervalometerator/issues/122)), gives unhelpful camera errors ([#16](https://github.com/greiginsydney/Intervalometerator/issues/16)), and returns 502s when background tasks fail ([#111](https://github.com/greiginsydney/Intervalometerator/issues/111), [#128](https://github.com/greiginsydney/Intervalometerator/issues/128), [#162](https://github.com/greiginsydney/Intervalometerator/issues/162)). Its table-based layout and basic CSS ([#5](https://github.com/greiginsydney/Intervalometerator/issues/5)) make it workable rather than friendly, especially on a phone.

Each failure costs builders hours of troubleshooting, or a site visit.

## Why existing options don't solve it
- **Commercial time-lapse controllers** cost several times more and don't work with a builder's own DSLR in the same way *(unverified: needs a quick market check)*.
- **The current docs and troubleshooting pages** are thorough, but they compensate for the install's fragility rather than remove it.

## What we're doing about it
Making the intvlm8r's software install, upgrade and run reliably on current Raspberry Pi OS, with:
- far fewer manual steps, and versions pinned so a working install stays working
- settings and logins that survive upgrades
- a web interface that feels **friendly** and works equally well **on a phone on site and on a desktop at home**, tells the truth about what the unit is doing, and is accessible
- all in a form the upstream project can adopt.

## Constraints
- Raspberry Pi Zero W / Zero 2 W: limited CPU, memory and power budget
- The existing Arduino sketch, PCB and hardware stay as they are (D-002)
- Raspberry Pi OS Bookworm and Trixie
- Must work fully offline (access point mode, no internet on site)
- Web UI: responsive across phone and desktop; WCAG 2.1 AA as the baseline
- GPL-3.0 (inherited)
- Changes stay offerable to upstream (D-001)

## Out of scope
Hardware and firmware changes, and new capabilities such as manual exposure, night-only shooting, battery and temperature monitoring, and USB-only cameras. These are parked in the Plane module "Backlog: future capabilities" (D-002).

## What success looks like
| Measure | How we'll know | Target |
|---|---|---|
| Fresh install works on current Pi OS without editing commands | Test install from a clean card on a Zero 2 W | TBD: set once the installer approach is decided |
| Manual steps to a working unit | Count in the new install guide | TBD (baseline: about 49 in Step 1 alone) |
| Upgrade keeps settings and logins | Upgrade test from 5.0.2 | 100% |
| Web UI meets WCAG 2.1 AA | Accessibility audit | No AA failures |
| Core tasks work comfortably on phone and desktop | Task walkthrough at phone and desktop widths (check status, take a test shot, change schedule, start a transfer) | TBD: every core task completes without zooming or horizontal scrolling |
| Install and upgrade issues raised | Upstream issue tracker after handback | Fewer than baseline |

## Sources
- Upstream repo and issues: https://github.com/greiginsydney/Intervalometerator (code and docs at commit 246f3e7, v5.0.2; issues read 2026-12-17)
