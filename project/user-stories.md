# User stories: Intervalometerator (Benji's fork)

> Status: story set agreed with Benji, 2026-12-17. Scenarios drafted by Claude from that agreement; refine them as each story is picked up. Builds on [jobs-to-be-done.md](jobs-to-be-done.md); the decisions behind these stories are in [decision-log.md](decision-log.md).

## How to read these stories

### Story format
Each story says who it's for, what they want and why. It links to the jobs it serves, the Plane tickets that build it, and the area of the product it belongs to, so every story can be traced from the problem through to its tests.

- **IDs:** `US-01`, `US-02` and so on, never reused. A dropped story stays in the file, marked as dropped, with the reason.
- **Status:** ⏳ planned · 🚧 in progress · ✅ built · ✖️ dropped
- **Tickets:** Plane project `INTV`. A dash means none yet.

### Acceptance criteria
Each story uses two kinds, side by side:
- **Functional criteria** (what it does) are **Given / When / Then** scenarios (Gherkin), so each one can become a test almost word for word.
- **Non-functional criteria** (how well it does it: accessibility, performance, content, feel) are a **Done when…** checklist.

Non-functional criteria that apply to every story live once in the [verification checklist](#verification-checklist) at the end.

### How each scenario is checked

| Tag | What it means | Where it runs |
|---|---|---|
| `[unit]` | Automated tests of logic (Python, shell) | On every change (CI) |
| `[e2e]` | Automated tests of the web UI in a real browser, against the app with the camera and Arduino simulated | On every change (CI) |
| `[install]` | A scripted install or upgrade on a clean system | CI where it can be emulated; on real Pi hardware before release. How it's emulated is TBD (Fork foundations module) |
| `[hardware]` | Checked by hand on a real Pi, Arduino and camera | Before release |
| `[a11y]` | Automated accessibility checks, plus a manual keyboard and screen reader pass | Automated, plus manual before release |
| `[usability]` | Checked with real people against the success measures | Manual |
| `[review]` | A person checks it by hand: copy, layout, feel | Manual |

**Traceability:** every automated test is named after its story and the scenario's exact title, for example `US-05: Settings survive an upgrade — schedule`.

**Definition of done for a story:** every scenario passes at its tagged level, manual checks are signed off, and the Plane ticket links to the change that built it.

### Clarifications
When a question comes up while building, the answer goes in the story's notes, with the date. If it changes behaviour, the scenarios are updated too. A real decision goes in the decision log and is linked from here.

### Words used in these stories
- **Builder:** someone who has built (or bought) an intvlm8r and sets up its software.
- **Unit:** one assembled intvlm8r: Arduino, Pi, real-time clock and camera in a case.
- **Fresh card:** a microSD card freshly written with Raspberry Pi OS Lite by Raspberry Pi Imager, with hostname, Wi-Fi, SSH and user preset in Imager.
- **Supported OS:** Raspberry Pi OS Lite (Bookworm or Trixie). The exact list is kept in one place in the repo.
- **Settings:** everything the builder configures: web logins, upload destinations and credentials, transfer and heartbeat options, network and access-point choices. Not the shooting schedule, which lives in the Arduino.
- **Background task:** a long-running job the web app starts, such as copying from the camera, making thumbnails or uploading.
- **Phone width / desktop width:** 375 px and 1280 px viewports, used for checks.

---

## Set up (J1)

### US-01 · Install from a fresh card with one command ⏳
**As a** builder, **I want** to install everything from a fresh card with a single command, **so that** I can get a working unit without following dozens of manual steps.
**Jobs:** J1, M1 · **Tickets:** – · **Area:** Installer

```gherkin
Scenario: One-command install on a supported OS [install]
  Given a Pi with a fresh card on a supported OS and a network connection
  When I run the documented install command
  Then all components are installed without me editing any command or file
  And the web interface is reachable at the Pi's address after the final reboot

Scenario: Install is safe to re-run [install]
  Given an install was interrupted part-way
  When I run the install command again
  Then it carries on or repairs without duplicating configuration
  And it finishes in the same state as an uninterrupted install

Scenario: No manual raspi-config steps [install]
  Given Imager preset the hostname, Wi-Fi, SSH and user
  When the installer runs
  Then it enables the interfaces the unit needs (such as I2C) itself
```

**Done when:**
- [ ] The install guide's path from fresh card to working unit has a target number of manual steps (set in the problem statement once the installer approach is decided) `[review]`
- [ ] Install time on a Pi Zero 2 W is measured and recorded in the release notes `[install]`

### US-02 · The installer checks the system first and explains problems ⏳
**As a** builder, **I want** the installer to check my system before it changes anything, **so that** I find out about problems early and in words I understand.
**Jobs:** J1, J6 · **Tickets:** – · **Area:** Installer

```gherkin
Scenario: Unsupported OS is refused clearly [unit]
  Given the OS is not on the supported list
  When I run the installer
  Then it stops before changing anything
  And it names the OS it found and the supported versions

Scenario: No internet is reported up front [unit]
  Given the Pi can't reach the package servers
  When I run the installer
  Then it stops before changing anything and says the network check failed and what to check

Scenario: Pi model is reported [unit]
  Given the installer runs on any Pi
  When the checks finish
  Then it shows the Pi model, OS version and free storage it detected
```

**Done when:**
- [ ] Every check failure message says what was found, why it matters and what to do next `[review]`

### US-03 · Choose upload and network options during install ⏳
**As a** builder, **I want** to pick upload destinations and access-point mode during install, **so that** I don't have to edit configuration files by hand.
**Jobs:** J1, J5 · **Tickets:** – · **Area:** Installer

```gherkin
Scenario: Only chosen upload options are installed [install]
  Given I select SFTP and Dropbox during install
  When the install completes
  Then the SFTP and Dropbox components are installed and the others are not

Scenario: Access-point mode can be chosen during install [install]
  Given I choose to make the Pi an access point
  When the install completes and the Pi reboots
  Then the Pi broadcasts its own Wi-Fi network and serves the web interface on it

Scenario: Choices can be made without prompts [unit]
  Given I supply my choices as options or in a settings file
  When the installer runs
  Then it asks no questions and applies those choices
```

**Done when:**
- [ ] Each option explains in one line what it's for `[review]`

### US-04 · Set the web login securely during install ⏳
**As a** builder, **I want** to set my web login during install and have it stored safely outside the code, **so that** nobody can guess it and upgrades can't wipe it.
**Jobs:** J1, J2 · **Tickets:** – · **Area:** Installer, Web app

```gherkin
Scenario: Login is set during install [install]
  Given the installer reaches the login step
  When I enter a user name and password
  Then I can sign in to the web interface with them after install

Scenario: Password is stored hashed, outside the code [unit]
  Given a login has been set
  When I look at the application source files
  Then no user name or password is in them
  And the stored password is a salted hash in the settings store

Scenario: No working default password [install]
  Given I skip setting a password
  When the install completes
  Then the web interface can't be used until a password is set
```

**Done when:**
- [ ] Settings files holding credentials are readable only by the service's user `[unit]`

## Keep current (J2)

### US-05 · Upgrades keep my settings, logins and photos ⏳
**As a** builder, **I want** upgrading to a new version to keep everything I've set up, **so that** I can take fixes without starting again.
**Jobs:** J2, M1 · **Tickets:** – · **Area:** Installer

```gherkin
Scenario: Settings survive an upgrade [install]
  Given a unit with logins, upload destinations and transfer options set
  When I upgrade to a newer version
  Then all those settings are unchanged and still work

Scenario: Upgrade from upstream 5.0.2 [install]
  Given a unit running upstream intvlm8r 5.0.2 with its login in intvlm8r.py
  When I upgrade to this fork's version
  Then the login and settings are carried over into the new settings store

Scenario: Photos are never touched [install]
  Given photos and thumbnails are stored on the Pi
  When I upgrade
  Then every photo and thumbnail is still there

Scenario: A failed upgrade can be rolled back [install]
  Given an upgrade fails part-way
  When I follow the rollback step it shows me
  Then the unit returns to the previous working version with its settings
```

**Done when:**
- [ ] The upgrade tells me what version I'm moving from and to before it starts `[review]`

### US-06 · Known-good versions, and I can see what I'm running ⏳
**As a** builder, **I want** installs to use tested versions of everything and to see which version I'm running, **so that** a working setup stays working and I can report problems accurately.
**Jobs:** J1, J2, J6, M1 · **Tickets:** – · **Area:** Installer, Web app

```gherkin
Scenario: Dependencies are pinned [unit]
  Given the repo at a release tag
  When I install twice, a month apart
  Then the same versions of every Python package and of gphoto2 are installed

Scenario: Versions are visible in the web interface [e2e]
  Given I'm signed in
  When I open the System page
  Then I see the intvlm8r version, the Arduino sketch version, the OS and the gphoto2 version
```

**Done when:**
- [ ] Updating a pinned version is a deliberate change, tested in CI before merging `[review]`

### US-07 · Shutting down doesn't cause a kernel panic ⏳
**As a** builder, **I want** the Pi to shut down and reboot cleanly, **so that** I don't risk a corrupted card on a remote unit.
**Jobs:** J2, J6 · **Tickets:** – · **Area:** Installer, Pi–Arduino handshake · **Upstream:** [#130](https://github.com/greiginsydney/Intervalometerator/issues/130)

```gherkin
Scenario: Command-line shutdown is clean [hardware]
  Given a fully installed unit
  When I run a shutdown from the command line
  Then the Pi shuts down without a kernel panic
  And the Arduino still sees the shutdown signal and cuts the Pi's power

Scenario: Web interface shutdown and reboot are clean [hardware]
  Given I'm signed in
  When I choose shutdown or reboot in the web interface
  Then the Pi shuts down or reboots without a kernel panic
```

## Plan a shoot (J3)

### US-08 · Set the schedule and camera settings comfortably on any screen ⏳
**As a** builder on site, **I want** to set the shooting schedule and camera settings easily on my phone or a desktop, **so that** I can configure a shoot wherever I am.
**Jobs:** J3 · **Tickets:** – · **Area:** Web app

```gherkin
Scenario: Schedule can be changed at phone width [e2e]
  Given I'm signed in at phone width
  When I change the shooting days, hours and interval and save
  Then the new schedule is sent to the Arduino and shown as saved

Scenario: Camera settings can be changed at phone width [e2e]
  Given I'm signed in at phone width with a camera connected
  When I change a camera setting and save
  Then the camera reports the new value

Scenario: Unsaved changes are not lost silently [e2e]
  Given I've changed a setting but not saved
  When I try to leave the page
  Then I'm told there are unsaved changes
```

**Done when:**
- [ ] Both pages work at phone and desktop width without zooming or horizontal scrolling `[review]`
- [ ] Touch targets are at least 44 by 44 CSS pixels `[a11y]`

### US-09 · Take a test shot and see the preview ⏳
**As a** builder, **I want** to take a test shot and see it straight away, **so that** I can check framing and exposure before I leave.
**Jobs:** J3 · **Tickets:** – · **Area:** Web app

```gherkin
Scenario: Test shot preview [e2e]
  Given I'm signed in with a camera connected
  When I take a test shot
  Then a preview of that shot appears with its exposure details

Scenario: Camera not available [e2e]
  Given the camera is asleep or disconnected
  When I take a test shot
  Then I'm told the camera couldn't be reached and what to try
```

**Done when:**
- [ ] The preview fits the screen at phone and desktop width and can be opened full size `[review]`

## Check on it (J4)

### US-10 · The home screen tells the truth at a glance ⏳
**As a** builder, **I want** the home screen to show the unit's real current state, **so that** I can tell in seconds whether anything needs attention.
**Jobs:** J4, J6 · **Tickets:** – · **Area:** Web app · **Upstream:** [#75](https://github.com/greiginsydney/Intervalometerator/issues/75), [#122](https://github.com/greiginsydney/Intervalometerator/issues/122)

```gherkin
Scenario: Status summary [e2e]
  Given I'm signed in
  When I open the home screen
  Then I see the last shot, next shot, clock time, camera connection, free storage and background task state

Scenario: Faulty real-time clock is flagged [unit]
  Given the Arduino reports an invalid date (for example 20000000)
  When the home screen loads
  Then it shows a clear warning that the clock needs attention, not a blank or an error

Scenario: Camera settings are current, not cached [e2e]
  Given the camera settings were changed on the camera
  When I open the Camera page
  Then it shows the camera's current settings without needing a refresh

Scenario: Problems stand out [review]
  Given one item needs attention
  When I open the home screen
  Then that item is visually distinct and says what to do
```

**Done when:**
- [ ] Status is never shown by colour alone `[a11y]`

### US-11 · Background task progress updates live ⏳
**As a** builder, **I want** to watch copies, thumbnails and uploads progress without refreshing, **so that** I know when they're done.
**Jobs:** J4, J5 · **Tickets:** – · **Area:** Web app · **Upstream:** [#66](https://github.com/greiginsydney/Intervalometerator/issues/66)

```gherkin
Scenario: Chained tasks keep reporting [e2e]
  Given a copy is running that will be followed by thumbnail creation
  When the copy finishes
  Then the status moves on to thumbnail creation without a page refresh

Scenario: Task state after reload [e2e]
  Given a background task is running
  When I reload the page
  Then I see the same task and its progress
```

**Done when:**
- [ ] Progress updates are announced politely to screen readers `[a11y]`

## Get the photos (J5)

### US-12 · Copies and uploads are reliable and transparent ⏳
**As a** builder, **I want** copies and uploads to retry on failure and tell me what happened, **so that** I don't lose footage or find out too late.
**Jobs:** J5, J6 · **Tickets:** – · **Area:** Transfers

```gherkin
Scenario: Failed upload is retried [unit]
  Given an upload fails because the network dropped
  When the network returns
  Then the upload is retried and completes without sending duplicates

Scenario: Last transfer result is visible [e2e]
  Given a transfer has run
  When I open the Transfer page
  Then I see when it ran, how many files moved and whether it succeeded

Scenario: Expired cloud sign-in is flagged [unit]
  Given the Dropbox (or other) token has expired
  When a transfer is attempted
  Then the home screen warns that the destination needs signing in again
```

## Recover (J6)

### US-13 · Errors in plain language, with a next step ⏳
**As a** builder, **I want** errors explained plainly with what to do next, **so that** I can fix problems myself.
**Jobs:** J6 · **Tickets:** – · **Area:** Web app · **Upstream:** [#16](https://github.com/greiginsydney/Intervalometerator/issues/16), [#111](https://github.com/greiginsydney/Intervalometerator/issues/111), [#128](https://github.com/greiginsydney/Intervalometerator/issues/128), [#162](https://github.com/greiginsydney/Intervalometerator/issues/162)

```gherkin
Scenario: Camera asleep [e2e]
  Given the camera is asleep
  When a page needs the camera
  Then I'm told the camera is asleep or off, rather than "I/O problem" or "Unknown model"

Scenario: Background service down [e2e]
  Given the background task service isn't running
  When I open any page
  Then the page still loads, explains that background tasks are unavailable, and says how to restart them
  And I don't see a raw "502 Bad Gateway"
```

**Done when:**
- [ ] Every user-facing error message has been reviewed for plain language `[review]`

### US-14 · Get a diagnostics bundle to share when asking for help ⏳
**As a** builder, **I want** to download a diagnostics bundle, **so that** I can share everything needed to diagnose a problem in one go.
**Jobs:** J6, M1 · **Tickets:** – · **Area:** Web app, Installer

```gherkin
Scenario: Download a bundle [e2e]
  Given I'm signed in
  When I choose to download diagnostics
  Then I get one file with versions, recent logs, install check results and service status

Scenario: No secrets in the bundle [unit]
  Given passwords, tokens and keys are configured
  When the bundle is created
  Then none of them appear in it
```

## Across all jobs

### US-15 · An accessible, friendly web UI on phone and desktop ⏳
**As a** builder, **I want** the web interface to feel friendly and work well on my phone and my desktop, whatever my abilities, **so that** managing the unit is easy wherever I am.
**Jobs:** J3, J4, J5, J6 · **Tickets:** – · **Area:** Web app · **Upstream:** [#5](https://github.com/greiginsydney/Intervalometerator/issues/5)

```gherkin
Scenario: No automated accessibility failures [a11y]
  Given any page of the web interface
  When automated accessibility checks run
  Then there are no WCAG 2.1 AA failures

Scenario: Fully keyboard operable [a11y]
  Given I use only a keyboard
  When I move through every page
  Then I can reach and use every control, with a visible focus indicator

Scenario: Core tasks at both widths [usability]
  Given builders at phone and desktop width
  When they check status, take a test shot, change the schedule and start a transfer
  Then each task completes without zooming or horizontal scrolling
```

**Done when:**
- [ ] A manual screen reader pass (VoiceOver on iOS and macOS) is signed off `[a11y]`
- [ ] Benji signs off that it feels friendly on both phone and desktop `[review]`
- [ ] The interface works fully offline: no fonts, scripts or styles from the internet `[unit]`

### US-16 · One short, current install guide ⏳
**As a** builder, **I want** one clear install guide for the current OS, **so that** I'm not juggling version-specific steps and obsolete pages.
**Jobs:** J1, J2, M1 · **Tickets:** – · **Area:** Documentation

```gherkin
Scenario: Guide matches the installer [review]
  Given a fresh card
  When a builder follows the install guide word for word
  Then they reach a working unit with no undocumented steps

Scenario: No obsolete paths [review]
  Given the docs folder
  When a builder browses it
  Then superseded guides are removed from the main path or clearly marked historical
```

**Done when:**
- [ ] The guide has been followed end to end by someone other than its author `[usability]`

## Maintainers (M1)

### US-17 · Every change is linted, tested and install-checked ⏳
**As a** maintainer, **I want** each change checked automatically, **so that** breakages are caught before builders hit them.
**Jobs:** M1 · **Tickets:** – · **Area:** Tooling

```gherkin
Scenario: Checks run on every push [review]
  Given a push or pull request to the fork
  When CI runs
  Then lint, unit tests, browser tests and the install check all run and report a result

Scenario: A broken install blocks merging [install]
  Given a change that breaks the installer
  When CI runs
  Then the install check fails and the change is marked as failing
```

---

## Verification checklist
These apply to every story and are checked before a story is marked ✅.

- [ ] Australian English in all user-facing text and docs `[review]`
- [ ] Web UI: WCAG 2.1 AA; works at phone and desktop width; works fully offline `[a11y]`
- [ ] Code follows the layering agreed in the architecture ADRs: presentation, logic and configuration kept separate `[review]`
- [ ] Functions, classes and modules have docstrings; comments explain why, not just what `[review]`
- [ ] No secrets in the repo, logs or diagnostics `[unit]`
- [ ] Behaviour on a Pi Zero 2 W checked for anything performance-sensitive `[hardware]`
- [ ] Changes that are worth offering upstream are labelled `upstream` in Plane `[review]`
