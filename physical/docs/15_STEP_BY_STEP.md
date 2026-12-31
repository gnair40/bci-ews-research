# The whole physical experiment, step by step

Written 31 December 2026 for the apparatus as it now stands: Raspberry Pi 4
set up, camera working, Samsung TV connected (1920 × 1080), the pattern drawn
full screen with the grid in the centre, a box built, the camera about 25 cm
from the screen, the Pi outside the box.

Every command is typed **on the Pi**, in a Terminal window connected with
`ssh`, unless a step says **on the Mac**. Type one line, press Enter, wait for
it to finish, then type the next.

**If anything prints an error or a check fails: stop, copy the whole message,
and fix that one thing before going on.** Do not change several things at
once.

| Part | What | Who must be there | Roughly how long |
|---|---|---|---|
| 0 | Every time you sit down | you | 2 minutes |
| A | One-time preparation | you | 1 hour |
| B | Aim the camera, photograph, seal | you | 1 to 2 hours |
| C | Wire the temperature sensor (and motor) | you | 30 minutes |
| D | Acceptance checks | you | 1 hour |
| E | Calibration (experiment P-1) | you | an afternoon |
| F | Decisions before any experiment | you | before Part G |
| G | Fault-free campaign (P-2) | **nobody**, overnight | 8.4 hours |
| H | Degraded sessions (P-3) | partly; you for filter and tape faults | about 8.4 hours |
| I | Faults nobody designed (P-5) | you **and an adult** | about 1 hour |
| J | Other configurations (P-7) | **decision needed first**, see J | about 10 hours |
| K | Analysis (P-4, P-6 and the rest) | you | an evening |
| L | Back-ups and GitHub | you | 10 minutes each time |

---

## Part 0. Every time you sit down

1. Plug the Pi into **wall power** (never into the laptop). Turn the TV on and
   choose the Pi's **HDMI** input with the Source button.
2. Wait 2 minutes.
3. **On the Mac**, open Terminal and connect:
   ```
   ssh yourusername@bci-rig.local
   ```
   Type the Pi's password. Nothing shows while you type it.
4. Check the line now starts with `yourusername@bci-rig`. If it shows the
   Mac's name, you are not on the Pi.
5. On the Pi:
   ```
   cd ~/bci-ews-research
   export DISPLAY=:0
   git pull
   ```
   `export DISPLAY=:0` lets programs draw on the TV. It has to be typed every
   time you connect.
6. In the logbook (sheet C, daily record): date, start time, temperature,
   who is present, and what you plan to do.

To leave the Pi: type `exit`. To switch the Pi off: `sudo shutdown -h now`,
wait for the green light to stop, then unplug it.

---

## Part A. One-time preparation

**A1. Extra tools.**
```
sudo apt install -y tmux python3-matplotlib gh
```
`tmux` keeps long recordings running after you disconnect. `matplotlib`
draws the graphs at the end. `gh` lets the Pi save files to GitHub.

**A2. Let the Pi save to GitHub.** The plans for each campaign must be saved
to GitHub **before** the recording, as proof that they existed first.
```
git config --global user.name "Gayathri Nair"
git config --global user.email "the email address on your GitHub account"
gh auth login
```
For `gh auth login`, choose **GitHub.com**, then **HTTPS**, then **Yes** to
authenticate Git, then **Login with a web browser**. It shows an eight-letter
code. **On the Mac**, open github.com/login/device, sign in, and type the code.

**A3. TV picture settings** (Menu, Picture and Menu, System or General):

| Setting | Set to |
|---|---|
| Picture Mode | Standard or Movie |
| Eco Solution / Energy Saving / Eco Sensor / Ambient Light Detection | Off |
| Dynamic Contrast / Contrast Enhancer | Off |
| Auto Motion Plus | Off |
| Picture Size | Screen Fit (or Fit to screen) |
| Auto Power Off / Sleep Timer / No Signal Power Off | Off |
| Backlight and Brightness | a middle value |
| Source list: rename this HDMI input | PC, if offered |

Write the **Backlight** and **Brightness** numbers in the logbook (sheet B).
They must not change again.

**A4. Screen blanking off** (already done once; check it survived):
`sudo raspi-config`, Display Options, Screen Blanking, **No**, Finish.

---

## Part B. Aim the camera, photograph, seal

**B1. Show the grid and take a photo with the camera.** Hold the box against
the TV, or tape it lightly with tape that peels off. Then:
```
python3 physical/code/stimulus.py --frames 1500 --depth 0.3 --out /tmp/aim_test.csv &
sleep 5
rpicam-still -n -t 2000 -o ~/aim.jpg
```
`--depth 0.3` makes the squares easy to see, for aiming only. `-n` stops the
camera opening a preview window on the TV.

**B2. Look at the photo.** **On the Mac**, in a second Terminal window that
is not connected to the Pi:
```
scp yourusername@bci-rig.local:~/aim.jpg ~/Desktop/
```
Open `aim.jpg` on the Desktop.

| The photo shows | Do this |
|---|---|
| The whole grid, even black border on all four sides | Done; go to B3 |
| Grid edges cut off | Move the camera back a little |
| Grid small, lots of black | Move the camera closer |
| Grid off-centre | Move the camera sideways or up and down |
| Grid a trapezoid | The camera is at an angle; face it straight at the screen |
| Upside down | Fine, as long as it stays that way |
| Blurred | See decision F1 |

Repeat B1 and B2 until it is right.

**B3. Fix the camera for good.** Glue or tape the mount. Press it gently: it
must not move at all.

**B4. Measure and record.** The distance from the front of the lens to the
TV's glass, and the width and height of the grid on the TV, in centimetres.
Logbook, sheet B.

**B5. Photographs for the paper** (Part II of the completion manual; no hands
or faces in any of them):

- PH-8: the inside of the box, with a tape measure showing the camera distance
- PH-3: the whole setup with the box still open

**B6. Seal.** Tape the box to the TV all round the screen, tape the ribbon
slit on both sides, and tape every seam.

**B7. Photograph the sealed setup** (PH-4).

---

## Part C. Wire the temperature sensor (and the motor)

**Shut the Pi down and unplug it first:** `sudo shutdown -h now`, wait for the
green light to stop, unplug. Never connect wires while it has power.

Pin 1 is the corner pin nearest the SD card end, on the inner row. Odd numbers
run along the inner row, even numbers along the outer edge. Count twice.

**C1. Temperature sensor (DHT22), three wires:**

| Sensor | Pi pin |
|---|---|
| DATA (or OUT) | pin 7 |
| VCC (or +) | pin 1 (3.3 V) |
| GND (or −) | pin 6 |

Put the sensor **outside** the box, beside the wall where the camera is, so
it measures the air around the apparatus without another hole in the box.

**C2. Stepper motor, six wires** (needed only for the rotation fault in P-5):

| Driver board | Pi pin |
|---|---|
| IN1 | pin 11 |
| IN2 | pin 13 |
| IN3 | pin 15 |
| IN4 | pin 16 |
| − | pin 9 |
| + | pin 2 (5 V) |

**C3. Photograph the wiring** before closing anything (PH-5 from directly
above, PH-7 for the sensor). PH-6 is made later from PH-5.

**C4. Test.** Power on, reconnect (Part 0), then:
```
python3 rig/logtemp.py --once
```
It must print two numbers, temperature and humidity, such as `21.4,38.0`. A
lone comma means it could not read the sensor: check the three wires.
```
python3 rig/motor.py --degrees 2
python3 rig/motor.py --degrees -2
```
The motor should turn a little and back. Record the results in the logbook.

---

## Part D. Acceptance checks

None of these is a result. They prove the apparatus is sound. Recordings made
here are marked **calibration** and are kept out of every result.

**D1. Darkness (gate G-a).** Turn the **TV off** (Pi stays on). Then:
```
python3 physical/code/bench.py darkframe
```
Pass: average pixel below 2, no pixel above 5. If it fails, add tape where
light gets in and run it again. Turn the TV back on (HDMI input) afterwards.

**D2. First recording.**
```
python3 physical/code/run_session.py --session 0 --block 1 --calibration --frames 3000
```
One minute. The screen goes black with the grid in the middle, now looking
almost plain grey: the real change in brightness is tiny on purpose.

**Block numbers.** Every recording needs a new `--block` number (1, 2, 3,
...). The program refuses to record over an old one. Write each block number
in the logbook with what it was for.

**D3. Did it arrive intact? (gate G-b)**
```
python3 physical/code/bench.py frames --session 0 --block 1
```
Pass: late frames under 1%, dead channels under 5%, clipped under 1%. Dead
channels mean the grid does not fill the camera's view: go back to Part B.
Late frames mean the Pi cannot keep up: tell me.

**D4. Timing (gate G-c).** Two more one-minute recordings, then the delay on
all three:
```
python3 physical/code/run_session.py --session 0 --block 2 --calibration --frames 3000
python3 physical/code/run_session.py --session 0 --block 3 --calibration --frames 3000
python3 physical/code/bench.py lag --session 0 --block 1
python3 physical/code/bench.py lag --session 0 --block 2
python3 physical/code/bench.py lag --session 0 --block 3
```
Write down all three delays. They must agree. If not, stop and tell me.

**D5. Can the camera see the change? (gate G-d)**
```
python3 physical/code/bench.py dither --session 0 --block 1
```
Pass: median agreement above 0.02, positive on more than 80% of channels. A
small number is correct.

---

## Part E. Calibration (experiment P-1)

The goal: make decoding on the bench about as hard as it was with the real
brain data. The target **margin is 36.1°, within 6°** (30.1° to 42.1°). You
change one setting, the depth, until it lands there.

**E1. Read the margin:**
```
python3 physical/code/bench.py margin --session 0 --block 1
```

**E2. Adjust, one step at a time.** Too big a margin means too easy: lower
the depth. Too small means too hard: raise it. Halving the depth roughly
doubles the error. Each try is a new block:
```
python3 physical/code/run_session.py --session 0 --block 4 --calibration --frames 3000 --depth 0.0015
python3 physical/code/bench.py margin --session 0 --block 4
```
Logbook, sheet B: block, depth, margin, for every try.

**E3. When it lands in range, record five full calibration sessions** at that
depth (five minutes each, so leave `--frames` off), each a new block:
```
python3 physical/code/run_session.py --session 0 --block 10 --calibration --depth 0.0015
```
These five also build the decoder and the monitor.

**E4. Check all five gates at once** on one of them, and screenshot the
output for the paper (SS-2):
```
python3 physical/code/bench.py check --session 0 --block 10
```

**E5. Lock the depth.** This writes it to a file that every later recording
reads. A recording will refuse to start without it, and refuse a different
depth typed by hand:
```
python3 physical/code/lock_settings.py --config A --depth 0.0015 --session 0 --block 10
```
(Use your real depth and block.) Write it in the logbook and the research
log. **It never changes again.**

**E6. Save to GitHub** (Part L).

---

## Part F. Decisions before any experiment

These cannot be made after recording starts.

- **F1. Camera focus.** The camera program never sets the focus. I have
  proposed locking it at 25 cm in the code. **Decide before Part D**, because
  calibration depends on it.
- **F2. The recovery step (P-8).** Draft in `physical/recovery/`. To count as
  preregistered, it must be added before any experiment session is recorded.
- **F3. Experiment P-7.** See Part J: as designed, two of its three
  configurations do not fit a fixed camera.

---

## Part G. The fault-free campaign (P-2), overnight

**G1. Draw all 101 plans** (fixes everything in advance, with checksums):
```
python3 physical/code/run_campaign.py plan --session 10 --healthy 101
```

**G2. Save the plans to GitHub before recording** (Part L). This is the
proof they existed first.

**G3. Start it inside tmux**, in the evening:
```
tmux new -s campaign
cd ~/bci-ews-research
export DISPLAY=:0
python3 physical/code/run_campaign.py record --session 10
```
Press **Ctrl-b**, let go, press **d**. It keeps running. Close the laptop.

**G4. Change nothing while it runs.** Do not open the box, touch the camera,
move the TV, or change a TV setting.

**G5. In the morning:**
```
ssh yourusername@bci-rig.local
cd ~/bci-ews-research
python3 physical/code/health_check.py
python3 physical/code/run_campaign.py status --session 10
```
If it stopped early, run G3 again: it carries on from where it stopped and
never records over anything. To see the tmux window: `tmux attach -t
campaign`; type `exit` in it when finished.

**G6. Back up** (Part L).

---

## Part H. The degraded sessions (P-3)

**H1. Draw all 101 and see which need you:**
```
python3 physical/code/run_campaign.py plan   --session 20 --degraded 101
python3 physical/code/run_campaign.py status --session 20
```
`status` lists which blocks are filter or tape faults (by hand).

**H2. Save the plans to GitHub** (Part L).

**H3. The automatic ones, overnight, inside tmux** (as in G3):
```
python3 physical/code/run_campaign.py record --session 20 --software-only
```

**H4. The by-hand ones, with you there.** For each block `status` lists:

1. Have the filter (signal loss) or the right piece of tape (dropout) in your
   hand. Practise the movement first: under a second, without knocking the
   camera.
2. Start it:
   ```
   python3 physical/code/run_session.py --session 20 --block 7
   ```
3. Watch Terminal: it counts down **60, 30, 10, 5**, then **APPLY THE FAULT
   NOW**. Apply it.
4. Let it run to the end.
5. Logbook, sheet D: block, fault, the clock time you acted, how late.

If you were late, record it again under a new block number with a note, and
say so in the logbook:
```
python3 physical/code/run_session.py --session 20 --block 7 --note "filter applied about 4 s late"
```

**H5. Finish every by-hand block.** Leaving them out would leave out the
harder half of the test.

---

## Part I. Faults nobody designed (P-5), with an adult present

Ten sessions. For each one:

1. Start it, saying what you are about to do:
   ```
   python3 physical/code/run_session.py --session 30 --block 1 --undesigned "half-unseated the camera ribbon and re-seated it"
   ```
2. Note the clock time it prints, and **write down the exact second you act,
   while you act.**
3. Cause the fault, then let it run to the end.
4. Immediately enter the time:
   ```
   python3 physical/code/note_onset.py --session 30 --block 1 --at-clock 21:47:12 --fault CONNECTOR
   ```

The five kinds: loosen and re-seat the camera ribbon; slide the filter in; a
fingerprint on the **edge** of the lens (clean it after); turn the stage with
the motor; warm air from a hair dryer on its **lowest** setting, at least
30 cm away, no more than 60 seconds, with **an adult present**.

A session without its noted time cannot be analysed.

---

## Part J. Other apparatus configurations (P-7): decision needed first

The plan has three extra configurations: B (exposure doubled, depth halved),
C (squares 24 pixels instead of 40), and D (a 12 × 8 grid, 96 channels).

**Problems found on 31 December 2026, before anything was recorded:**

- **C and D draw a smaller grid on the screen.** The camera is fixed and aimed
  at the 960 × 640 grid. C's grid is 576 × 384 pixels and D's is 480 × 320, so
  the camera would see mostly black and fail the dead-channel check, unless
  the camera were moved and re-aimed. Moving it changes the apparatus between
  configurations in a second way at the same time.
- **D would stop with an error.** The channel-direction file is shared by all
  configurations and holds 384 channels. D needs 96, and the program checks
  the count and stops.

**B works as designed.** Its settings would be locked the same way:
calibrate it (session 40), then
`lock_settings.py --config B --depth <depth> --exposure 16000 --session 40 --block <n>`,
and record with `run_campaign.py record --session 41 --config B`.

P-7 is second in the plan's cut order. What to do about C and D is a decision
for the researcher, and nothing here should be recorded until it is made.

---

## Part K. Analysis

It runs on the Pi; nothing needs installing on the Mac.

**K1. Remove any rehearsal files, then build the table:**
```
python3 physical/code/dryrun.py --cleanup
python3 physical/code/make_session_table.py
```
Read its printout: group sizes, the margin, the fault-free hours, any
recording it could not read.

**K2. The analyses, in this order:**
```
python3 physical/code/analyze_falsealarm.py
python3 physical/code/analyze_leadtime.py
python3 physical/code/analyze_leadtime.py --undesigned
python3 physical/code/analyze_correlation.py
python3 physical/code/analyze_decision_rate.py
python3 physical/code/figures.py all
```
Reports go to `physical/data/results/`, graphs to `physical/data/figures/`.
Never edit a report by hand.

**K3. The check with the other decoder:**
```
python3 physical/code/make_session_table.py --decoder per-session --tag _persession
```

**K4. Save everything to GitHub** (Part L), then fill in the paper using the
completion manual, Parts IV to VI.

---

## Part L. Back-ups and GitHub

**After every recording day: copy the raw recordings to the USB drive.**
Plug it into the Pi, then:
```
ls /media/$USER
```
That shows the drive's name. Then (with that name):
```
rsync -a physical/data/raw/ /media/$USER/DRIVENAME/raw/
```

**Save plans, results and settings to GitHub.** The raw recordings are left
out automatically (the repository ignores `physical/data/raw/`), because they
are too big:
```
git add physical/data
git commit -m "Describe what was added, e.g. plans for P-2 drawn"
git push
```

---

## If something goes wrong

1. Write down what you saw **before** changing anything.
2. Change one thing.
3. Re-run that one check.
4. Write down what fixed it, and what did not.

`physical/docs/10_TROUBLESHOOTING.md` covers the common problems.
