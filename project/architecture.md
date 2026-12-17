# Architecture as found: upstream v5.0.2

## How to read this file
A description of the system **as it is today**, so later changes and ADRs have a baseline. It records what the code does, not what anyone intended. Where the reason for something isn't in the repo it says **no rationale known**; it never guesses. The reasons belong to upstream (Greig and Rocky), and the open questions are listed in section 11 for them.

- **Baseline:** upstream v5.0.2, commit `246f3e7` (also the fork's `next` branch at the time of writing). Written for INTV-2.
- **References** are `file:line` and are only valid for that commit. Re-check them after upstream syncs.
- **Paths** are relative to the repo root. `Raspberry Pi/www/intvlm8r.py.new` is shortened to `intvlm8r.py.new`, and `Raspberry Pi/setup.sh` to `setup.sh`.
- **(unverified)** marks anything read from the code that hasn't been seen running on a Pi, camera and Arduino.
- **Out of scope:** Arduino firmware and the PCB are covered only where the Pi touches them (D-002).

## 1. Overview
A Raspberry Pi Zero W or Zero 2 W sits between a DSLR and an Arduino Pro Mini.

- The **Arduino** keeps the schedule, fires the shutter, powers the Pi up and down, and holds the real-time clock.
- The **Pi** runs a web interface, manages the camera over USB with gphoto2, and copies images off the camera and out to a remote service.
- The Pi is normally **off**. The Arduino switches it on for a configured hour each day (`wakePiHour`) or when a reed switch is triggered.

```mermaid
flowchart LR
  B[Browser] -->|HTTP :80| N[nginx]
  N -->|unix socket| G[gunicorn, 3 workers]
  G --> F[Flask app<br/>intvlm8r.py]
  N -->|:8080, localhost jobs| G
  F <-->|broker, results, cache| R[(Redis)]
  R <--> C[Celery worker<br/>concurrency 8]
  C --> F2[same app code<br/>copyNow, transferNow,<br/>newThumbs, heartbeat]
  F -->|I2C 0x04, 32-byte ASCII| A[Arduino Pro Mini]
  F2 -->|USB, gphoto2| CAM[DSLR]
  A -->|GPIO: power, shutdown, running| PI[(Pi power)]
  A --- RTC[RTC, EEPROM schedule]
  CRON[cron + systemd units] -->|HTTP :8080 /copyNow, /heartbeat| N
  CRON --> PT[piTransfer.py] -->|FTP, SFTP, rsync,<br/>Dropbox, Google Drive| REM[(Remote)]
  F2 --> PH[(~/photos)]
  PT --> PH
```

## 2. Pi and Arduino contract
### 2.1 I2C
- The Arduino is the I2C **slave at address `0x04`** (`Wire.begin(SLAVE_ADDRESS)`, `Arduino/intervalometer.ino/intervalometer.ino:133`). The Pi opens bus 1 with `smbus2` (`intvlm8r.py.new:129-131`).
- **Pi to Arduino (commands):** `writeString` sends an ASCII string as an I2C block write to register 0, retrying once after 1 s (`intvlm8r.py.new:154-166`). Commands (`intervalometer.ino:919-958`) are `WC` (wake camera), `ST=` (set date and time), `SI=` (interval), `SP=` (wake-Pi time), `RA` (reset Arduino), `GT` (read temperatures now), `RN` and `RX` (reset temperature minimum and maximum) and `EX` (reset alarm 2). Each only sets a flag; `loop()` acts on it.
- **Pi from Arduino (queries):** `readFromArduino` writes a single character as the register and reads 32 bytes, retrying once. It stops at the first null byte and caches every reply in Redis (`intvlm8r.py.new:168-204`). The sketch answers (`intervalometer.ino:846-913`):

  | Query | Reply |
  |---|---|
  | `0` | RTC date, `20YYMMDD` |
  | `1` | RTC time, `HHMMSS` |
  | `2` | last and next shot, `last:next` |
  | `3` | days, hours and interval string |
  | `4` | temperature values string |
  | `5` | Pi wake hour and duration, `HHDD` |
  | `6` | Arduino version |
  | `7` | last 24 hours' temperatures |
  | `8` | last 24 hours' voltages |
  | `9` | minute at which the Pi will be shut down |
  | other | `Bad request - <code>` |

- If the RTC returns zeros, the date reply is the string `20000000` (the faulty-RTC case in upstream #122). The Pi code does not treat that specially *(unverified)*.
- The `receiveEvent` handler (`intervalometer.ino:829`) is an interrupt routine. Its own comment says to do the absolute minimum there, yet the `0` query calls `rtc.update()` inside it (`intervalometer.ino:852`). **No rationale known.**
- `receiveEvent` tells a query from a command by the byte count: exactly one byte is a query (`intervalometer.ino:846`).
- The sketch reports version 5.0.1 and the repo is 5.0.2. That's upstream's state and out of scope (`CLAUDE.md`).

### 2.2 GPIO handshake and power
- The sketch drives `PI_POWER` (take low to power the Pi), reads `PI_RUNNING` (the Pi holds it high while running) and drives `PI_SHUTDOWN` (take low to ask the Pi to shut down) (`intervalometer.ino:150-152`).
- On the Pi, `setup.sh` adds device-tree overlays to the boot config: `gpio-shutdown` on **GPIO17** (active low, pull-up) and `gpio-poweroff` on **GPIO27**, which is high while running and low when shutdown is complete (`setup.sh:1115-1121`). A migration step rewrites an older `gpio-poweroff` line to `gpio-led` (`setup.sh:1127-1145`). *(Why the migration is needed: no rationale known.)*
- The Arduino also reads a reed switch (wake the Pi by hand), a maintenance header and the RTC alarm interrupt. It wakes from sleep on the RTC and reed interrupts (`intervalometer.ino:248-249`).

### 2.3 State on the Arduino
The shooting schedule (interval, days, start and end hour, Pi wake hour and duration) and a temperature history are held in the Arduino's **EEPROM** (`intervalometer.ino:171-206`). The Pi has no copy of the shooting schedule; it always asks the Arduino (queries `3` and `5`).

### 2.4 Time
Three actors share the clock: the Arduino's RTC, the Pi, and optionally NTP.
- If `systemd-timesyncd` is active, the Pi's time is trusted and **pushed to the Arduino** through `/setArduinoDateTime`. Otherwise the Arduino's time is read through `/getTime` and **set on the Pi** with `/bin/date --set` (`setTime.py:39-62`, `setTime.py:64-96`).
- `setTime.py` calls the local web app on **port 8080** rather than talking I2C itself.

## 3. Web tier
- **nginx** (`Raspberry Pi/intvlm8r`) serves two `server` blocks that both proxy to the unix socket `/home/pi/www/intvlm8r.sock`:
  - **Port 80:** the public interface. Static-looking files (`css`, `jpg`, `jpeg`, `cr2`, `nef`, `ico`) get one-year `immutable` cache headers; everything else is `no-cache`.
  - **Port 8080** (`listen 8080 default_server;`, so every interface *(unverified: depends on the firewall)*): only `/getTime`, `/copyNow`, `/setArduinoDateTime`, `/heartbeat` and `/trnTrNow`. This is the path for the cron and systemd jobs.
- **gunicorn** (`intvlm8r.service`): `--workers 3 --reload --timeout 300 --log-level debug`, bound to the socket, running as `pi:www-data`. `wsgi.py` does `from intvlm8r import app`.
- **Flask app** (`intvlm8r.py.new`, 3,045 lines): one file with the routes, background tasks, camera and image helpers, I2C helpers and INI helpers together (section 10).
- **Login:** `flask-login`. Users are the `users` dict in the source (`intvlm8r.py.new:122-124`). See INTV-35 for the plain-text password problem. The session cookie is signed with `app.secret_key`, a placeholder that `setup.sh` replaces with a random UUID (`intvlm8r.py.new:69`, `setup.sh:695-706`).

### 3.1 Pages and routes
| Route | Methods | Login | Template | What it does |
|---|---|---|---|---|
| `/login`, `/logout` | GET, POST | open / yes | `login.html` | Session handling |
| `/` | GET, POST | yes | `main.html` | Home: status from the Arduino, latest preview image |
| `/thumbnails` | GET | yes | `thumbnails.html` | Recent thumbnails |
| `/camera` | GET, POST | yes | `camera.html` | Camera settings through gphoto2 widgets; preview |
| `/intervalometer` | GET, POST | yes | `intervalometer.html` | Interval, days, hours (sent to the Arduino) |
| `/transfer` | GET, POST | yes | `transfer.html` | Copy and transfer settings; 'Copy now' and 'Transfer now' |
| `/thermal` | GET, POST | yes | `thermal.html` | Temperature history and thresholds |
| `/monitoring` | GET, POST | yes | `monitoring.html` | Heartbeat URL and frequency |
| `/system` | GET, POST | yes | `system.html` | Time, reboot, shutdown, versions, disk, Wi-Fi mode |
| `/iniview` | GET | yes | `iniview.html` | Displays the INI file |
| `/network` | GET | yes | `network.html` | Interfaces and Wi-Fi scan (`sudo iwlist`) |
| `/trnCopyNow`, `/trnTrNow`, `/monHbNow` | POST | yes | none | Start background tasks; return a task id |
| `/backgroundStatus/<task_id>` | GET | yes | none | Poll task progress |
| `/getTime`, `/setArduinoDateTime`, `/copyNow`, `/heartbeat` | GET | **no**, but each checks that the caller is `127.0.0.1` through `X-Real-IP` | none | Called by the jobs in section 6 |
| `/robots.txt` | GET | no | none | Static |

Lists come from `intvlm8r.py.new` lines 271-3032 and the `127.0.0.1` checks at 504, 519, 1082 and 1435. The `/getTime` and `/setArduinoDateTime` checks are at 504 and 519 and `/copyNow` at 1082; the check at 1435 belongs to `/heartbeat`.

## 4. Background work
- **Celery** with **Redis** (`redis://localhost:6379/0`) as broker, result backend **and** the Flask cache (`intvlm8r.py.new:65-81`). *No rationale known for using one database for all three.*
- Worker: `celery.service` runs `celery -A intvlm8r.celery multi start` with `--concurrency=8 --time-limit=300` (`Raspberry Pi/celery.conf`). Logs go to `/var/log/celery/celery_worker.log`.
- Tasks (all in `intvlm8r.py.new`):
  | Task | Line | Time limit | What it does |
  |---|---|---|---|
  | `transferNow` | 1117 | 1800 s | Runs `sudo <python> piTransfer.py copyNow` as a subprocess |
  | `initiateHeartbeat` | 1455 | 60 s | Requests the monitoring URL and logs the result |
  | `copyNow` | 2562 | 1800 s | Sends `WC` to wake the camera, claims the USB device (6 tries, 1 s apart), copies new images, optionally deletes and renames |
  | `newThumbs` | 2645 | 1800 s | Builds thumbnails and EXIF data (RAW through `rawpy`) |
- **Every page load asks the Celery workers what they are doing.** A `before_request` hook (`getCeleryTasks`, `intvlm8r.py.new:2749-2784`) broadcasts an `inspect().stats()` and `.active()` to `celery_worker@<hostname>` through Redis, so the page can show a running task's progress. With no workers or no Redis, each request waits about six seconds in the test harness (measured on a laptop, not a Pi). *No rationale known for inspecting on every request rather than only when a task has been started.*
- The Celery `--time-limit=300` and the tasks' own `time_limit=1800` differ. Which one wins in practice is not checked *(unverified)*.
- `/copyNow` builds the chain `copyNow` then (if `transferDay == 'afterCopy'`) `transferNow` then `newThumbs` (`intvlm8r.py.new:1085-1091`).

## 5. Camera access
- `python-gphoto2` (`import gphoto2 as gp`), built from source against a `libgphoto2` also built from source, by `setup.sh` (`setup.sh:326-390`). The app uses about 30 `gp.check_result` calls plus widget get and set calls to read and write camera config.
- Only one process can hold the USB device. The web app, `copyNow` and `get-camera-attributes.py` all open it, and there is no lock between them (INTV-36).
- The camera's USB can be switched off with `enableCameraUsb` in the INI file (read by `cameraTransfer.py`).

## 6. Scripts, units and timers
All run as user `pi` (rewritten to the installing user by `setup.sh`) from `/home/pi/www`.

| Script | Trigger | Does |
|---|---|---|
| `cameraTransfer.py` | cron `0 * * * *` (`setup.sh:945`); `cameraTransfer.service` at boot with `bootup` | Decides whether it's time to copy (day and hour match `copyDay`, and `copyHour` or `wakePiHour`; or bootup with `copyOnBootup`), then calls `http://localhost:8080/copyNow` |
| `piTransfer.py` | cron `0 * * * *` (`setup.sh:959`); `piTransfer.service` at boot with `bootup`; Celery with `copyNow` | Decides the same way using `transferDay`, `transferHour` and `transferOnBootup`, then uploads by FTP, SFTP, rsync, Dropbox or Google Drive. 947 lines |
| `heartbeat.py` | `heartbeat.timer` every 5 minutes (`OnCalendar=*:0/5`) | If it's heartbeat time, calls `localhost:8080/heartbeat`, which queues `initiateHeartbeat` |
| `setTime.py` | `setTime.service` at boot (after a 30 s sleep); cron `30 3 * * *` (`setup.sh:973`) | Section 2.4. See INTV-37 for the privilege issue with the cron run |
| `myIp.sh` | `myIp.service` at boot | Prints the IP address to the console |
| `get-camera-attributes.py` | manual | Lists camera settings |

- The boot units are `Type=oneshot` with `ExecStartPre=/bin/sleep 30` and `Requires=intvlm8r.service`. Why a 30 s sleep rather than a readiness check: no rationale known.
- The overlap between cron, boot units and Celery is in INTV-36.

## 7. Install and upgrade (`setup.sh`, 2,509 lines)
Run as root with a subcommand (`setup.sh:2444-2509`): `start` (packages and services), `web` (the website and nginx), `login` (change web login), `ap` / `noap` (access-point mode), `time` (time source), `remoteit`, `update`, `test`, `dev`.

- **`start`** (`install_apps`, line 109): Python virtual environment (when the OS requires one), apt packages, `pip` packages for Flask, Celery, Redis, paramiko, Dropbox, Google, sysrsync, and `libgphoto2` and `python-gphoto2` built from source when the installed version is behind. Some transfer packages are optional, chosen by prompt.
- **`web`** (`install_website`, line 597): copies service files, enables units, writes the nginx site, writes the cron entries, adds the GPIO overlays, sets `i2c` and USB permissions, patches the user name into the files when it isn't `pi`, and sets the web login and secret key.
- **Access point:** two parallel implementations, `make_ap` (hostapd and dnsmasq, line 1337) and `make_ap_nmcli` (NetworkManager, line 1485), with matching `unmake_` functions. The `ap` and `noap` cases pick on `VENV_ACTIVE` (`setup.sh:2444-2509`), and comments at `setup.sh:97`, `234` and `294` say `VENV_REQUIRED` might be the better test. **No rationale known.**
- **Upgrades and `intvlm8r.py.new`.** The repo ships the web app as `intvlm8r.py.new`. On install or upgrade `setup.sh` copies it to `intvlm8r.py` (`setup.sh:122-181`), after saving any existing `intvlm8r.py` as `intvlm8r.old` (line 129). It then re-injects the saved secret key and extra users from `intvlm8r.old` (`setup.sh:655-706`). At the end of `web` it deletes the `.new` file (`setup.sh:1209-1211`). **No rationale known** for naming it `.new` rather than keeping a separate settings file; the effect is that user settings live inside the program file and have to be carried across by `sed`.
- `setup.sh` is bash, branches by OS release (Bookworm and Trixie, with legacy paths), and has many `sed -i` edits of live files.

## 8. Where state lives
| What | Where | Written by |
|---|---|---|
| Shooting schedule, temperature history | Arduino EEPROM | Arduino, on commands from the Pi |
| Web, copy, transfer, monitoring settings | `intvlm8r.ini` in the app folder (`intvlm8r.py.new:133`); sections `Global`, `Transfer`, `Copy`, `Monitoring` | `getIni` and `setIni` (`intvlm8r.py.new:2474-2543`), and read directly by the helper scripts |
| Web login, secret key | In the source file `intvlm8r.py` | `setup.sh` (section 7) |
| Transfer credentials (FTP, SFTP passwords, tokens) | `intvlm8r.ini`, read at `piTransfer.py:185-189`; file permissions not checked *(unverified)* | Transfer page |
| Photos | `~/photos` (`intvlm8r.py.new:99`), plus `default_image.JPG` for the home page | `copyNow` |
| Thumbnails and EXIF data | Under the web app folder *(unverified)* | `newThumbs` |
| Logs | `~/www/static/piTransfer.log`, `~/setTime.log`, `~/heartbeat.log`, `/var/log/celery/celery_worker.log`, `~/www/gunicorn.error` | the respective scripts |
| Cache, task state | Redis | Flask, Celery |

`piTransfer.log` sits under `static/`, so nginx and Flask can serve it to anyone who asks for the path *(unverified; the route `/static/` is public by default in Flask)*.

## 9. Key dependencies
- **System:** Raspberry Pi OS Bookworm or Trixie, nginx, Redis, supervisor, jq, cron, rsyslog, hostapd and dnsmasq or NetworkManager.
- **Python:** Flask, flask-login, Flask-Caching, gunicorn, Celery with Redis, smbus2, python-gphoto2, Pillow, rawpy, psutil, packaging, requests, and optionally paramiko, dropbox, the Google API client and sysrsync.
- **Built from source:** libgphoto2 and python-gphoto2 (`setup.sh:326-390`), because the packaged versions lag. rawpy is fetched by release check (`setup.sh:415-441`).
- There is no `requirements.txt`; versions are whatever `pip` resolves at install time.
- Substantial dependencies need a short assessment before they're adopted, kept or replaced (D-008); none has been written yet.

## 10. Observations about structure
Facts only, with no judgement about whether any of it should change.
- `intvlm8r.py.new` mixes routes, Celery tasks, I2C helpers, camera helpers (lines 1789-2130), image helpers (2230-2420), INI helpers (2474-2543) and the network scan in a single module, with no tests. The `/system` POST handler is short (`1658-1733`); most of the length between 1735 and 2543 is helpers. *No rationale known for the single file.*
- The same constants (`/home/pi/...`, the INI file name) are repeated in each script rather than shared.
- Two entry points (`piTransfer.py`, `cameraTransfer.py`) are launched both by cron and by systemd with different arguments, so the same code decides on each run whether it is the right time.
- Presentation (templates and one `main.css`), logic and configuration are separate directories but not separate layers: the Flask view functions read and write settings and talk to hardware directly.

## 11. Open questions for upstream
Recorded for Greig (and Rocky). None of these is answered by the repo, so none is guessed.

1. **Boot services and cron.** `cameraTransfer` and `piTransfer` run both from hourly cron and from boot services. Is the cron job for the normal schedule and the service only for 'copy on bootup'? Is it intended that both can fire when the Pi is woken at the copy hour? (INTV-36.)
2. **3:30am `setTime`.** The cron entry runs without `sudo`, while the boot service uses `sudo`. Does the nightly run work on a Pi without NTP? (INTV-37.)
3. **Why does `transferNow` shell out to `sudo python piTransfer.py copyNow`** instead of calling the transfer code directly? A comment shows the `systemctl start piTransfer` route was removed in 4.6.3. What needs root?
4. **gunicorn:** are `--reload`, `--log-level debug` and three workers deliberate for a Pi Zero in production?
5. **Celery and Redis:** is `--concurrency=8` with `--time-limit=300` deliberate, given the tasks set `time_limit=1800`? Is one Redis database for broker, results and cache intended? What stops two `copyNow` tasks running at once?
6. **`setTime.service`:** `ExecStart=sudo ...` with `User=pi`. Is the `sudo` needed there, and does the 30 s sleep serve a purpose beyond the other boot units?
7. **Port 8080.** nginx listens on every interface and the guard is a `127.0.0.1` test on `X-Real-IP` inside Flask. Is the 8080 block intended to be reachable from the network, and is there a firewall in front of it?
8. **AP-mode test.** `setup.sh` says it doesn't know whether `VENV_ACTIVE` or `VENV_REQUIRED` is the right test for choosing `make_ap_nmcli`. Which was intended?
9. **Duplicate wiring.** Is anything beyond `setup.sh` needed to keep `.new`, `.old` and `.py` in step, or is `setup.sh` the only mechanism?
10. **Interrupt routine.** `receiveEvent` calls `rtc.update()` for query `0` although the comment asks for minimum work in the interrupt. Is that safe on the hardware, and was it tested with a failing RTC (the `20000000` reply)?
11. **Per-request Celery inspection.** Is the `inspect()` broadcast in `getCeleryTasks` on every request deliberate, and how long does it take on a Pi Zero when the worker is busy?
12. **Passwords.** Is plain-text storage in `intvlm8r.py` intended, or is the commented-out `check_password_hash` path the intended future? (INTV-35.)

## Related tickets
INTV-2 (this document), INTV-10, INTV-15, INTV-35 (plain-text passwords), INTV-36 (overlapping transfer triggers), INTV-37 (nightly `setTime` without root).
