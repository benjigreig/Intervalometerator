# Research: how to test the installer in CI

## How to read this file
Evidence for INTV-5 (a spike), kept under D-006. It compares ways to run `setup.sh` in CI without a Pi, says what was checked and what wasn't, and ends with a provisional recommendation. **It is not a decision.** The decision belongs in the installer ADR (INTV-7), which this feeds, along with US-01, US-05 and US-17.

- **Checked** means read from a source or fetched during this spike (link given).
- **(unverified)** means from memory or inference, not seen running.
- **Status of the proof of concept:** on Trixie, `check` and `start` have both run and passed (run 4 is the real install, 41 minutes). `setup.sh web`, assertions on the result, and Bookworm have **not** run. Each result below names its run.

## The question
How can CI check that a fresh install and an upgrade work, without real Pi hardware? Timebox: half a day of research and one proof of concept.

## What the installer needs from its environment
Read from `Raspberry Pi/setup.sh` and `docs/step1-setup-the-Pi.md` (commit `246f3e7`):

| Need | Evidence | Matters because |
|---|---|---|
| **32-bit** Raspberry Pi OS Lite (Trixie or Bookworm) | docs step 1 asks for the 32-bit image; the Pi Zero W is ARMv6 and can't run 64-bit | CI that is only 64-bit would miss the main hardware |
| Run as root, with `SUDO_USER` set, from the user's home, inside a Python venv | `setup.sh:2429-2442` and the docs' `python3 -m venv venv` step | CI must create a user (`pi`) and the venv first |
| One interactive prompt in `start`, one at the end (`prompt_for_reboot`) | `setup.sh:196`, `2403-2417` | Can be fed with `printf '\nn\n'`; an unattended mode would be cleaner (US-01) |
| `chg_web_login` prompts for a login and password on a new install | `setup.sh:1219-1292` | The `web` step needs scripted answers |
| `apt` and `pip` network access | throughout | Needs the real network; slow but fine |
| **Builds libgphoto2 and python-gphoto2 from source** when the packaged version is behind | `setup.sh:326-390` | Under emulation this is the slowest part (see below) |
| systemd units installed and **enabled**, nginx site written, cron entries added | `setup.sh:793-980` | Enabling works without a running systemd; starting does not |
| Device-tree overlays written to `/boot/firmware/config.txt` | `setup.sh:1115-1145` | A file edit, so testable |
| I2C bus, GPIO, USB camera, hostapd and NetworkManager behaviour | `setup.sh` access-point code, the app | **Cannot** be tested without hardware or a booted kernel |

`setup.sh test` (`test_install`, line 1945) already prints PASS/FAIL for installed files, so a CI check can use it as an assertion.

## Options compared

| Option | Covers | Cost and speed | Main limits |
|---|---|---|---|
| **A. Pi OS image in a QEMU user-mode chroot** (the `arm-runner-action` approach) on a normal x86 runner | Real Raspberry Pi OS 32-bit userland, real `apt` and `pip`, can emulate an ARMv6 Pi Zero W CPU (`arm1176`) | Free for public repositories; emulated, so slow (see libgphoto2 below) | No kernel or systemd running: services can be installed and enabled, not started. No I2C, GPIO or USB. User-mode emulation is less polished than full-system emulation and can crash on unsupported features (Debian wiki, Arch bug reports) |
| **B. Boot a Pi OS Lite image under full-system QEMU** | Real boot, real systemd, so services could really start | Much slower; needs a kernel and device tree matched to the QEMU machine type *(unverified)* | QEMU's Raspberry Pi machines don't emulate the I2C devices, USB camera or Wi-Fi *(unverified)*. More moving parts to maintain than option A for little extra coverage of what we can test |
| **C. GitHub's arm64 hosted runners** (`ubuntu-24.04-arm`) running Debian/Pi OS arm64 natively | Fast, real arm64 Pi OS userland; the Zero 2 W and Pi 3/4/5 on a 64-bit OS | Free and unlimited for public repositories (GA August 2025, 4 vCPU), and available for private ones from January 2026 (GitHub changelog) | **Not 32-bit ARMv6/armhf.** I believe the CPUs used can't run 32-bit ARM code at all, so the Pi Zero W's OS can't be tested natively *(unverified)*. Still no systemd or I2C in a container |
| **D. Self-hosted runner on a real Pi** (with the Arduino and camera attached) | Everything, including I2C, GPIO and USB | Hardware and upkeep; Benji's time | Runs code on a device on Benji's network. On a public repository, pull requests from forks could run arbitrary code on it unless the setup is locked down. Fits an occasional manual run, not every push |

### What the evidence says about option A
- **The action:** [pguyot/arm-runner-action](https://github.com/pguyot/arm-runner-action) runs commands inside a Raspberry Pi OS image mounted as a chroot under QEMU user-mode. Checked: BSD-3-Clause licence, 182 stars, 14 open issues, not archived, and the default branch was updated on 2026-09-26. The last **tagged** release, v2.6.5, is from 2024-05-31, so the proof of concept pins a commit on `main` instead.
- **CPU:** the `cpu` input can be `arm1176`, and `cpu_info: cpuinfo/raspberrypi_zero_w` fakes `/proc/cpuinfo` for a Zero W. Checked in its README.
- **Images:** it accepts any `http(s)://` or `file://` image. Its named dated images are old (Buster and Bullseye), and `raspios_lite:latest` moves with each release, so the proof of concept downloads pinned images itself and checks their SHA-256 (the action does not check hashes).
- **Pinned images, checked with `HEAD` requests** (nothing downloaded): the Trixie 32-bit Lite image dated 2026-04-21 (about 582 MB) and the Bookworm 32-bit Lite (oldstable) image dated 2026-04-13 (about 521 MB), both on `downloads.raspberrypi.com` with `.sha256` files beside them. Both are the newest I found at the time (a mirror's list of images pointed to them); I didn't check the official page.
- **Not found:** a known report of a Pi installer script like this one running in the action. Treat compatibility as unproven until the proof of concept has run.

### Why the libgphoto2 build matters
`setup.sh` compares the installed libgphoto2 and python-gphoto2 with the latest releases and **builds from source** if it is behind (`setup.sh:326-390`). On a clean image it will always build. Compiling a large C library under user-mode emulation is slow: measured at about 14.5 minutes on Trixie (run 3), plus about 2 minutes for python-gphoto2. This is the strongest reason to treat INTV-8 (how gphoto2 is installed) as part of the CI story: a prebuilt or pinned package would make the install check fast.

## What an install check could and couldn't prove
- **Could:** a fresh install on Bookworm and Trixie finishes without error; files, units, the nginx site and cron entries end up in place (`setup.sh test`); an upgrade over a previous install keeps the secret key and users (US-05) by installing twice with a change between.
- **Couldn't:** that services actually start, that I2C and GPIO work, the shutdown handshake, camera transfers, and access-point mode. Those remain manual checks on a Pi (`[install]` scenarios that need hardware stay `[review]` in the stories).

## Proof of concept
`.github/workflows/install-check.yml`. It can be started by hand (`workflow_dispatch`, inputs `os` (trixie or bookworm) and `stage` (`check` or `start`)), but GitHub only lets you run or trigger a workflow by hand once it is on the default branch, and the default branch here is `master`, which mirrors upstream (D-009). So while it lives on `next` it also runs by itself, with the defaults (trixie, `check`), when a push to `next` changes the workflow file. It never runs on other pushes, so it can't fail normal work. Found when `gh workflow run` returned 404 on 2026-12-17.
- `check`: boots the image's userland, creates the `pi` user, checks `setup.sh` parses, runs it with no argument (expects the usage line) and runs `setup.sh test` (expects FAILs, since nothing is installed). This answers whether the approach works at all.
- `start`: follows the documented sequence (venv, repo files into `~`, `sudo ./setup.sh start`), feeding the two prompts. Expected to be slow, and may fail on the gphoto2 build or on things the chroot lacks.

### Results
**Run 1** ([50058645625](https://github.com/benjigreig/Intervalometerator/actions/runs/50058645625), Trixie, `check`, commit `23b7f01`): green in 2 min 26 s, but **not a valid result**. `setup.sh` failed with `Permission denied` (git stores it without the executable bit) and my `|| true` hid it. It did show the emulation works: `Raspbian GNU/Linux 13 (trixie)`, `armv6l`, Python 3.13.5, the pinned image passing its hash check, and the repository copied in. I called it a pass before reading the log; the log showed otherwise.

**Run 2** ([50059626714](https://github.com/benjigreig/Intervalometerator/actions/runs/50059626714), Trixie, `check`, commit `a2ca98b`): green in 2 min 35 s, with assertions this time.
- `setup.sh` ran under emulated ARMv6 inside the venv, detected `'trixie' (13)`, and printed "Virtual environment active".
- With no argument it printed the usage line and exited 1, as asserted.
- `setup.sh test` on a bare system printed PASS for "desktop OS not installed" and FAIL for each missing file (nginx site, the units, `i2c_arm_baudrate`, `i2c-dev`), as asserted.
- **A false PASS to know about:** it also printed `PASS: nginx service is running` (and intvlm8r, celery, redis) on a system with none of them installed. In a chroot, `systemctl is-active` is ignored and reports success (`Running in chroot, ignoring command 'is-active'`). So **`setup.sh test` can't be trusted for "is the service running" in this setup**. A CI check must assert on files and enabled units instead, or on its own checks.

**Run 3** ([50060649216](https://github.com/benjigreig/Intervalometerator/actions/runs/50060649216), Trixie, `start`, commit `759c1e1`): **failed after 23 minutes, but got a long way.** Timings from the log:
- Pi OS packages, pip installs (Flask, Celery, Redis and the rest from piwheels) and the repo move: about 6 minutes.
- **libgphoto2 built from source: about 14.5 minutes** (13:17:21 to 13:31:49). python-gphoto2 build: about 2 minutes. This is far less than my guess of "an hour or more".
- Then `Enabling i2c`, which failed: `./setup.sh: line 510: /boot/firmware/config.txt: No such file or directory` (exit 1). The image's boot partition isn't mounted in the chroot, and `setup.sh` appends to that file without checking it exists. On a real Pi it exists, so this is a CI artefact and not a bug in the installer.
- Not reached: everything after the i2c step (nginx site, systemd units, cron entries, `setup.sh test`).

**Run 4** ([50283059583](https://github.com/benjigreig/Intervalometerator/actions/runs/50283059583), Trixie, `start`, commit `9336509`): **green, 40 min 44 s. `setup.sh start` ran to the end under emulated ARMv6.**
- Timings: packages and pip about 7 minutes; libgphoto2 from source **about 25 minutes** (11:20:50 to 11:45:35; run 3 took 14.5, so expect a spread on shared runners); python-gphoto2 about 5 minutes.
- The i2c step now works: it wrote `dtparam=i2c1=on`, `dtparam=i2c_arm=on` and the `/etc/modules` entries.
- `start` doesn't install the web app. That is the separate `setup.sh web` step in the docs, so the final `setup.sh test` correctly shows FAIL for the nginx site, `intvlm8r`, `cameraTransfer`, `piTransfer`, `setTime` and `celery` units. It also fails the i2c checks (no `/dev/i2c-1`, and the docs say a reboot is needed first) and the network check (no NetworkManager running). All expected in a chroot.
- **The workflow does not assert on that final `test` output**, so this green means "`setup.sh start` exited 0", nothing more. A real check needs assertions on the files that should exist.
- **Worth a look (unverified whether real or a CI artefact):** `Creating gphoto2 shortcuts` warned `Package(s) not found: gphoto2` and `Unable to find installed gphoto2 to create shortcuts`, even though python-gphoto2 had just installed. `setup.sh:535` runs `python -m pip show gphoto2` when a venv is active; under `sudo -E` the `python` found may not be the venv's. If so, the shortcuts are also missing on real installs run the documented way. Needs a check on a Pi or a CI step that prints `which python`.

**What this proves:** the emulated Pi Zero W environment starts quickly (about 2.5 minutes including the 580 MB download, with the image cached on later runs), and `setup.sh` runs in it. **What it doesn't prove yet:** that `setup.sh start` completes whether `setup.sh web` completes (it needs a login and password prompt answered), whether the units are enabled correctly, or anything on Bookworm.

## Provisional recommendation (supported by runs 2 and 4; still to confirm for `web` and Bookworm)
1. **Use option A as the install check in CI**, on both Bookworm and Trixie 32-bit, scoped to "installs cleanly and files are in place", run on pull requests that touch `setup.sh` or the service files, and nightly (not on every push, if it takes long).
2. **Add option C only if** a 64-bit install path is supported (INTV-7 decides).
3. **Keep option D** as an optional manual run for releases, and keep hardware behaviour as a manual checklist.
4. **Skip option B** unless the proof of concept shows something option A can't cover that matters.

## Dependency assessment: `pguyot/arm-runner-action` (D-008)
- **Maintainers:** the repository owner (`pguyot`), with recent commits from a DietPi maintainer *(checked in the commit history)*.
- **Activity:** default branch updated 2026-09-26; 14 open issues; last tagged release 2024-05-31.
- **Behaviour on a Pi Zero:** not applicable, because it runs only in CI, never on the Pi.
- **Replaceability:** high. The same effect is available with a few lines of `qemu-user-static`, `binfmt` and `chroot` in a workflow; the action just packages mounting, resizing and CPU selection.
- **Risk:** it runs with `sudo` on the runner and executes whatever commands we give it. Pinned to a commit SHA, as for any third-party action; review the diff before moving the pin.

## Open questions
- Does the Zero W emulation (`arm1176`) cope with building and running everything `setup.sh start` needs? Only a `start` run will say.
- How should the install check assert success, given that `setup.sh test` reports services as running inside a chroot?
- Can the libgphoto2 build (about 14.5 minutes under emulation) be cached between runs? It is the largest single cost.
- Should an unattended install mode (no prompts) be part of US-01? The CI workaround is two piped answers.
- Is Bookworm (oldstable) still worth testing once Trixie is current? The docs say both are supported.

## Sources
- [pguyot/arm-runner-action](https://github.com/pguyot/arm-runner-action): README, `action.yml`, `download_image.sh` (read through the GitHub API during this spike).
- [GitHub changelog: arm64 hosted runners for public repositories are generally available](https://github.blog/changelog/2025-08-07-arm64-hosted-runners-for-public-repositories-are-now-generally-available/) and [arm64 standard runners in private repositories](https://github.blog/changelog/2026-01-29-arm64-standard-runners-are-now-available-in-private-repositories).
- [Debian wiki: RaspberryPi/qemu-user-static](https://wiki.debian.org/RaspberryPi/qemu-user-static).
- Raspberry Pi OS image URLs and `.sha256` files on `downloads.raspberrypi.com` (headers fetched, images not downloaded).
