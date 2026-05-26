# B21: Design and Implement a Cybersecurity Learning Activity

## Activity title

**"SQLi in 90 Minutes" a hands-on workshop teaching SQL injection through a guided attack-and-defend exercise.**

## Learning objectives

By the end of the workshop, a participant who has completed it should be able to:
1. Explain in plain language what SQL injection is and why parameterised queries prevent it.
2. Exploit a basic SQLi vulnerability using `' OR '1'='1` and `UNION SELECT` patterns.
3. Identify the specific code change that fixes the vulnerability.
4. Recognise the same pattern in unfamiliar code.

These are deliberately small, testable objectives. The trap with cyber education is to attempt to teach "cybersecurity" as a whole bit one focused topic per session lands better.

## Audience

University students with introductory Python experience and no prior security background. Designed for a 90-minute lab slot for 8–20 participants.

## Format

**Tabletop format:** participants pair up, one machine per pair, working through a structured workbook with checkpoints.

Structure (90 min):
- 10 min: intro & motivation (real-world incidents: Talk-Talk 2015, Heartland 2008)
- 15 min: guided demo: instructor walks through the first exploit
- 30 min:pairs work through the vulnerable app's three challenges
- 15 min: fix the vulnerability (write the patched code)
- 10 min: discussion of why other "fixes" (e.g., escape with regex) don't work
- 10 min: wrap-up, links to follow-up resources

## Implementation artifacts in this directory

- `workshop_app/` is the deliberately-vulnerable Flask web app (login + product search)
- `workshop_app/Dockerfile` runs the app in isolation
- `workbook.md` the participant workbook
- `facilitator_guide.md` instructor notes with timing, expected answers, common stumbling blocks
- `assessment_rubric.md` how to assess completion

## Why this design works pedagogically

1. **Concrete before abstract.** Participants type a payload that returns the admin row before they ever see the words "tautology-based SQLi."
2. **Fix is by the participant.** They modify the code themselves. This is the moment understanding consolidates.
3. **Failure modes are anticipated.** The facilitator guide names the three classic wrong fixes participants will try and explains why each fails.
4. **The bridge to real code.** The closing 10 minutes asks participants to find an analogous pattern in their own past coursework code. This is the transfer-of-learning move.

## Why I designed it this way (CITS2006 application)

Tied directly to the unit's emphasis on defensive cybersecurity: this activity teaches an offensive technique only as the lever to teach the defensive pattern. 