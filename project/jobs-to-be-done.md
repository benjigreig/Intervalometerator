# Jobs to be done: Intervalometerator (Benji's fork)

> Status: approved by Benji, 2026-12-17. Related: [problem-statement.md](problem-statement.md) · [user-stories.md](user-stories.md)

## How to read this file
Each job is a goal a person is trying to reach, written as **When** (the situation) · **I want to** (the motivation) · **So I can** (the outcome). Jobs describe needs, not features, so they stay true even if the solution changes. Every user story links to at least one job by its ID (J1, J2 …). Jobs marked *future* are recorded so they aren't lost, but they're outside the current round (see D-002).

## Builders

| ID | When… | I want to… | So I can… |
|---|---|---|---|
| **J1 · Set up** | I've finished building the hardware | get the Pi software installed and talking to the camera and Arduino | deploy it without becoming a Linux administrator |
| **J2 · Keep current** | a new intvlm8r release or Raspberry Pi OS version comes out | upgrade with confidence | get fixes without losing my settings, logins or photos |
| **J3 · Plan a shoot** | I'm setting up at a site | set the schedule and camera settings and prove them with a test shot, from my phone | walk away confident it'll capture what I need |
| **J4 · Check on it** | I'm away, or I've just arrived on site | see at a glance that it's shooting on time, the clock's right and nothing needs attention | know whether to act, or leave it alone |
| **J5 · Get the photos** | shots have built up on the camera | have them copied off and uploaded reliably | avoid losing footage or making a trip to fetch it |
| **J6 · Recover** | something goes wrong | get a plain explanation and a clear next step | fix it myself, ideally remotely |
| **J7 · Shoot for the subject** *(future)* | I'm capturing something with changing light or special needs, such as astro, sunrise and sunset, or day-to-night | choose a shooting profile made for that purpose, including exposure ramping, instead of hand-tuning a fixed schedule | get good results for that kind of shot without deep time-lapse expertise |

J7 relates to upstream [#103](https://github.com/greiginsydney/Intervalometerator/issues/103) (night-only shooting) and [#164](https://github.com/greiginsydney/Intervalometerator/issues/164) (manual exposure, automatic aperture). It likely needs Arduino and scheduling changes, so it's parked in the Plane module "Backlog: future capabilities".

## Maintainers

| ID | When… | I want to… | So I can… |
|---|---|---|---|
| **M1 · Less support load** | builders hit problems | have fewer environment-specific install and upgrade failures | spend time improving the project instead of supporting broken installs |
