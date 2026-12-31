# Research Log

## Purpose

This document records the development of the BCI Early-Warning Signals research project.

## 2026-08-16

### Project Status

Beginning research planning and technical skill development.

### Current Research Direction

Investigating whether early-warning signals in longitudinal neural/BCI data can provide advance warning of deterioration.

### Questions to Resolve

- What exactly constitutes BCI deterioration?
- What datasets contain the necessary longitudinal data?
- Which neural signal type is most appropriate?
- Which early-warning signals are scientifically justified?
- Can existing data support the research question?
- What new validation data might eventually be necessary?

### Skills Being Learned

- GitHub
- Python
- Statistics
- Time-series analysis
- Signal processing
- Neuroscience
- BCI fundamentals

## 2026-08-16 — Day 1

### What I learned

- What GitHub is
- What a repository is
- What a commit is
- How research files can be organized
- How to document research development

### Research Insight

The project should not begin by assuming a particular dataset, EWS method, or hardware platform. These should be determined through literature review and data investigation.

### Next Step

Begin Python fundamentals and continue literature/dataset reconnaissance.

## 2026-08-25 — Dataset acquisition and technical foundation

### What was set up

- Installed the Python data-analysis toolchain (pandas, numpy, scipy, matplotlib, h5py).
- Created a raw/processed data separation (`data/raw/`, `data/processed/`) with
  `data/raw/` treated as strictly read-only, plus `.gitignore` rules so large data
  files are never committed to GitHub.
- Wrote `scripts/01_download_dataset.py` — reproducible download from Dryad with
  MD5 checksum verification and an automatic provenance manifest.
- Wrote `scripts/02_inspect_dataset.py` — inventories files, `.mat` variables,
  shapes, dtypes, and missingness without modifying raw data.
- Wrote `DATASET_README.md` documenting the dataset, with every claim labelled
  [CODE] / [LIT] / [UNVERIFIED] by evidence source.

### Dataset resolved

Short ID `n2z34tn5s` resolves to DOI **10.5061/dryad.n2z34tn5s** — Pun et al. (2024),
*Communications Biology*, deposited 25 Oct 2024. Associated analysis code found at
github.com/ewinapun/MINDFUL (MATLAB).

### Blocker encountered

The cloud environment's network policy blocks outbound access to `datadryad.org`
(HTTP 403 at the egress proxy), along with doi.org, nature.com, and ncbi.nlm.nih.gov.
GitHub and PyPI are reachable. **The dataset has not been downloaded.** This is an
environment settings issue, not a code issue; the download script is written and
tested and will run unchanged once access is granted.

### Worked around productively

Because `github.com` is reachable, the authors' own MATLAB analysis code was read
instead. That code must load the real files to run, so it establishes the deposit's
directory layout and variable names with high confidence — documented in
DATASET_README.md §4–§6. Notably confirmed from code: nesting is
participant → day_<N> → block_<M> → {data,info,task}.mat; time bins are 20 ms (50 Hz);
and `info.mat` carries per-trial behavioural performance including `angleErrorPerTrial`,
`trialSuccess`, `timeToTarget`, `pathEfficiency`, and `orthChanges`.

### Validation performed

`02_inspect_dataset.py` was tested against synthetic `.mat` files mimicking the
expected structure. This surfaced a real bug — the v7.3/HDF5 fallback did not trigger
reliably — which was fixed by detecting the file format from its magic bytes.

### Not yet done

`DATASET_EXPLORATION.md` is deliberately NOT written. It requires the actual data;
writing it from assumptions would defeat its purpose.

### Next step

Resolve the network access blocker, run the download, then produce the exploration
report against real data.

## 2026-08-25 (later) — Python loader and exploration pipeline

Network access to Dryad still blocked; confirmed that an environment network-policy
change only takes effect in a NEW session, since environment settings are copied
once at container startup. Continued with work that does not require the data.

### Added

- `scripts/03_load_dataset.py` — Python translation of the authors' MATLAB loader.
  Walks participant/day_<N>/block_<M>, returns tidy trial-level and block-level
  tables plus neural matrices. Applies no preprocessing; flags excluded trials
  rather than dropping them; converts MATLAB 1-based indices to Python 0-based
  while keeping both forms auditable.
- `scripts/04_explore_dataset.py` — descriptive statistics, five figures, and
  generation of `reports/DATASET_EXPLORATION.md`.

### Design principle followed

The exploration report separates **Computed** sections (calculated from data,
factual) from **Requires your judgement** sections (scientific decisions, left
blank). The script produces evidence; it does not decide what performance means,
what deterioration means, or whether a hypothesis is testable.

### Validation

Both scripts were tested against synthetic .mat files, including a deliberately
corrupted tree. All five loader consistency checks fired on broken input and none
fired on correct input. Three bugs were found and fixed in the exploration script:
a dynamic import that broke @dataclass, a crash on output paths outside the repo,
and a pandas 3 deprecation.

### Skills practised

Reading someone else's code to learn a data format; testing code against data whose
answers are already known; distinguishing computation from interpretation; checking
that .gitignore actually prevents generated files being committed.

### Next step

Obtain the data (new session with Custom network access), then run scripts 01-04
and complete sections 6, 9 and 10 of the exploration report.

## 2026-08-25 (evening) — Dataset downloaded, verified, and explored

### Obtained the data

Network policy changed to Custom, which made Dryad's metadata API reachable.
The file-download route turned out to be behind an anti-bot challenge (Anubis)
that returns a "Validating..." web page instead of the file. Rather than trying
to defeat it, used Dryad's documented route for programs: a free API account
(ORCID login → My account → API account) issuing OAuth client credentials,
exchanged for a bearer token. API account deleted immediately after use.

Downloaded Dryad **version 6**: `MINDFUL_Data.zip` (392.9 MB) + `README.md`.
Both SHA-256 verified against Dryad's published checksums.

### Four wrong assumptions in the download script, found by real failures

1. Link relation is `stash:download`, not `stash:file-download`.
2. Checksums are SHA-256, not MD5 — verification had been silently degrading.
3. `/api/v2/files/<id>/download` needs auth; the public route is different.
4. Dryad's firewall rejects generic automated User-Agents.

### Two near-miss data-safety incidents, now guarded against

- A 4.3 KB challenge web page was briefly sitting in `data/raw/` named
  `MINDFUL_Data.zip`. The script now rejects any download starting with an HTML
  doctype, deletes it, and explains why.
- The Dryad deposit contains its own `README.md`, which would have silently
  overwritten this repository's `data/raw/README.md`. Those notes were renamed
  to `_FOLDER_NOTES.md`, and the script now refuses to overwrite any file not
  recorded in a previous manifest.

### The documentation corrected an inference I had made

The authors' README showed that `startStops`, `excludeTrials` and `moveDirVect`
live in **task.mat**, not data.mat. My loader had inferred otherwise from the
authors' MATLAB code, which reads all three files into one workspace and so
cannot reveal which file each variable came from. Fixed. This is exactly the
"do not assume meaning from names" problem, applied to file locations.

### What the dataset actually contains

| | Sessions | Blocks | Trials | Bins | Features | Span |
|---|---|---|---|---|---|---|
| T11 (main) | 15 | 29 | 1,839 | 440,045 | 384 | days 658–800 = **142 days** |
| T5 (main)  | 6  | 21 | 1,200 | 251,974 | 192 | days 2121–2149 = **28 days** |

Plus T11 personal_use (2 blocks) and random_targets (2 blocks).
Total 3,301 trials, 782,708 bins, 4.35 hours.

### Correction to the literature review

The review implies T5 spans 142 days and T11 28 days. **It is reversed.**
T11 is the longitudinal participant. Plans that treated T5 as the long record
need revising.

### Key findings

- **Performance does decline**, on two independent measures that agree.
  T11: flat ~20–30° angle error and 90–100% correct through day 715, then a
  step change at day 758 to ~120° and ~25% correct, sustained through day 800.
  T5: smooth rise to ~76° peaking day 2135 (98%→37% correct), then **recovery**
  to ~39° and 93% by day 2149.
- **Task type is not a confound** — each participant used one task throughout.
- **Session spacing is uneven** (T11 gaps 3–24 days; T5 gaps 2–14 days), which
  constrains time-series methods that assume even spacing.
- **Indexing is 1-based**, confirmed empirically across all 54 blocks.
- **T5 has no spikePower** — 192 features vs T11's 384.
- **A defect in the published dataset**: T11/day_689/Block_14 has 76 values for
  three per-trial metrics but only 75 trials.

### The constraint that now defines the project

Session-level analysis gives **15 points for T11 and 6 for T5**. Any rolling
window statistic on 15 points is fragile, and van der Bolt et al. (2021) speaks
directly to this. Bin-level data is abundant (440,045 bins for T11). **Choosing
the analysis level is now the central design decision.**

### Next step

Decide operational definitions of "performance" and "deterioration", and settle
the analysis level. Then design the analysis.

## 2026-08-25 (late) — Fixed-decoder question

Could not read the paper's Methods: pmc.ncbi.nlm.nih.gov, nature.com and
biorxiv.org are all outside the environment's Custom allowlist, which covers only
Dryad. Web search confirmed the abstract-level claim ("two BrainGate2
participants ... used fixed decoders") and surfaced the companion paper
identifying T11's decoder as a fixed LSTM (Hosman & Pun).

Rather than rely on an abstract, tested the claim against the data.
`scripts/05_check_decoder_stability.py` fits a linear map from neural features to
cursorVel (the decoder's own output) in every block and compares the fitted maps
over time. A recalibration would show as a discontinuous jump; a fixed decoder
with drifting signal shows a smooth decline.

Result: smooth decline, no jumps. Largest single-session increase in similarity
was +0.089 (T11) and +0.023 (T5). Most telling: T5's performance recovery at day
2149 (37% -> 93% correct) came with cosine similarity 0.621 vs 0.620 at day 2135
- unchanged. So that recovery was NOT a recalibration; something in the neural
signal or the user restored performance.

Caveat recorded honestly: this is a diagnostic, not proof. T11's decoder is an
LSTM with internal memory, so a memoryless linear fit only approximates it and
the modest R2 (0.29/0.41) is expected by construction, not a finding.

### Skill practised

Testing a claim from a paper against the data itself instead of accepting it,
and stating precisely how much weight the test can bear.

## 2026-08-25 (late, cont.) — Fixed-decoder question ANSWERED from the Methods

Network allowlist extended to PMC/Nature/bioRxiv. Note: the WebFetch tool is
still blocked for those hosts because it runs on separate infrastructure with its
own policy, but curl from inside the container works, so the article was fetched
and parsed directly.

### Answer: decoder WEIGHTS are fixed — confirmed verbatim

- T11: LSTM trained on 18 sessions, trial days 576-646. The deposit starts at day
  658, i.e. after training. Never retrained.
- T5: trained open-loop on day 2121, updated once from the first closed-loop
  block, then "fixed for later closed-loop blocks and future sessions". Smoothing
  and gain also fixed after session 1. The calibration blocks were deliberately
  excluded from the deposit, which explains why day 2121 has only 2 blocks.

### The nuance that matters more than the answer

The system is NOT fully frozen. Three adaptive elements exist, not one:
  1. decoder weights - FIXED
  2. feature normalisation - ADAPTIVE, continuously
       T11: per-channel z-score, mean/variance updated on a 3-min rolling window
       T5: bias correction on the decoded output, adaptation rate 0.3; the
           decoder's INTERCEPT term is updated online
  3. the human user - ADAPTIVE (motor learning)

The authors state the consequence: "adaptive mean corrections ... were applied to
the neural features during online cursor control to combat this type of model
drift. Therefore, performance drops observed in this dataset were largely due to
other types of model drift."

Risk: a rolling z-score actively removes slow mean drift - exactly the kind of
slow change an early-warning indicator might look for. This must be stated
explicitly in any write-up.

Opportunity: the literature review's framing (C) - a degrading plant plus a
saturating compensator - was labelled [Speculation] with no supporting paper. The
Methods describe that architecture explicitly. The compensator is real,
documented and parameterised (3-min window for T11; adaptation rate 0.3 for T5).

### Independent validation of our exploration

Everything we computed before reading the paper matches it: 15 sessions / 142
days for T11; the early/late split at day 751 vs 758; T5's split across
2128/2133; recovery events at day 751 (T11) and day 2149 (T5) - the paper says
"93 days after the initial session for T11 and 28 days after ... for T5", which
resolve to exactly those days; 384 vs 192 features; 20 ms bins. T11's
"center-out-and-back" task is what task.mat calls circleOfCircles.

### Next step

Two definitions still to make: what defines performance, and what counts as
deterioration. Framing (C) now has documented mechanistic support and is worth
serious consideration.

## 2026-08-25 (night) — Phase 2 begins: EWS detector validation

### Built the positive/negative control pair

`scripts/06_ews_controls.py` simulates three systems whose nature is known by
construction:

1. Saddle-node bifurcation — CSD present. Detector MUST fire. (positive control)
2. Monotonic decline + noise — no bifurcation, constant recovery rate. MUST stay
   silent. (negative control)
3. Rising noise, constant recovery rate — variance rises but the system does not
   slow, so lag-1 autocorrelation must NOT rise. (negative control)

Detector: Gaussian de-trending, rolling variance and lag-1 autocorrelation,
Kendall's tau for trend, tested TWO-SIDED against AR(1)-matched surrogates.
Two-sided deliberately, because a compressed basin can produce falling
indicators before a transition (Titus et al. 2019).

### The key result: one seed is not a validation

A single run on seed 0 passed all six checks. Repeating across ten seeds passed
only 4/10 — and every failure was a MISS on the positive control. The negative
controls never once produced a false alarm.

So the detector is UNDERPOWERED, not over-eager. It fails to detect real critical
slowing down roughly 60% of the time at the default settings. This is precisely
what the control pair exists to reveal, and it would have been invisible from a
single run.

### Diagnosed the cause

Two contributing factors, both quantified:

1. De-trending can delete the signal. Near the transition the simulated system's
   correlation time is ~357 steps. A Gaussian de-trending filter with sigma=100
   removes fluctuations slower than ~100 steps — i.e. exactly the slow
   fluctuations that carry the CSD signal. Power at sigma=100 was 0.17.
   Rule: the de-trending scale must exceed the system's correlation time.
2. The effect is small in per-step terms: the AR(1) coefficient moves only from
   0.9802 to 0.9972 across the whole approach to the bifurcation.

### Consequence for the project

An underpowered detector makes a NEGATIVE result uninformative — the absence of a
warning would say more about the detector than about the neural data. This is the
same concern van der Bolt et al. (2021) raise about record length. Power must
therefore be established BEFORE any claim is made about the real data.

`scripts/07_ews_power_sweep.py` measures detection rate on the positive control
(power) and on the negative controls (false-positive rate) across a grid of
window lengths and de-trending strengths, reporting the surface rather than
picking a setting silently — as the literature review requires.

### Performance note

The detector's hot paths were vectorised (sliding_window_view for the rolling
statistics; a batched lfilter recursion for surrogate generation), and the
surrogate set is now shared between the two indicators. Kendall's tau values are
unchanged; only p-values shift in the third decimal because the random draws
differ.

## 2026-08-25 (late night) — Study design analysis, and a correction

### A correction to my own earlier reasoning

`scripts/08_record_length_check.py` reported that the "fast framing" gives 16,144
correlation times of data and therefore ample statistical power. That number is
real but answers the wrong question, and I drew the wrong conclusion from it.

It compares record length against the correlation time of a FAST observable
(cursor velocity, ~0.55 s). An early-warning test asks whether an indicator
TRENDS UPWARD over time, and the sample size for a trend test is the number of
independent observations of the SLOW variable. Sampling more finely inside a
block gives a more precise estimate at each point; it does not give more points.

Script 08 now prints this correction directly, so the repository does not
contradict itself. The correlation-time findings in its Step 1 still stand.

### The real sample sizes

| Level | T11 | T5 |
|---|---|---|
| session (all) | 15 | 6 |
| session (pre-transition) | 11 | 3 |
| block (all) | 29 | 21 |
| block (pre-transition) | **21** | 9 |

### What those sizes can detect

Smallest detectable |tau| at alpha = 0.05, two-sided: n=6 -> 0.733 (unusable);
n=11 -> 0.455 (marginal); n=21 -> 0.305 (usable); n=29 -> 0.256 (usable).
Power against a 2 sd rise: 0.25 at n=6, 0.47 at n=11, 0.74 at n=21, 0.86 at n=29.

At n=3 the exact test cannot reach alpha=0.05 at all - the smallest attainable
two-sided p-value is 1/3. The script flags this rather than reporting a
meaningless power figure.

### The consequence

Choosing BLOCK rather than SESSION as the unit of observation takes T11's
pre-transition sample from 11 to 21 and moves the study from marginal to usable,
at essentially no cost: blocks are already separate recordings and each still
holds a median of 15,161 bins, so the indicator at each point stays precise.

Overlapping sliding windows (725 for T11) are NOT a valid sample size for a trend
test - adjacent windows share most of their data, so the effective count stays
near the block count.

### A design option I had not considered

T5's percent-correct runs 97.8, 98.7, 95.5, 60.9, 37.0, 92.8 - it collapses and
then RECOVERS, with no change to the decoder. That makes T5 a built-in
reversibility control on real data: a genuine CSD indicator should rise into the
dip and fall again with the recovery, while a detector responding to elapsed time
or accumulated drift will keep climbing. No simulation can provide that test.

### Recorded

- `research/design_decisions.md` - four decisions, their interactions, four
  coherent designs, and a recommendation.
- `scripts/10_design_power_analysis.py` - makes every number above reproducible.

### Still undecided (deliberately)

Which performance variable is the declared primary, and where exactly the change
point sits. The latter must be located by a method rather than by eye, and fixed
before the indicator is computed.

## 2026-08-25 (very late) — Defining deterioration, before any EWS analysis

### Rule followed

Everything in this entry uses BEHAVIOURAL performance only. No neural feature was
read for this purpose and no early-warning indicator has been computed on the real
data. Nothing was chosen because it improves an EWS result - that result does not
exist yet.

### Procedure specified before running it

Apply every candidate deterioration definition to both participants, at block and
session level, on both angle error and success rate, and judge them by whether
independent methods AGREE. Agreement is the defence against arbitrariness: if
independent procedures converge, the boundary is a property of the data rather
than a researcher's choice. `scripts/11_define_deterioration.py`.

### Result

At T11 SESSION level, three independent data-driven methods (least-squares,
CUSUM, rank scan) agree on trial day 758 for BOTH performance variables - four
convergences on one boundary. Permutation test: p = 0.0018 (angle error),
p = 0.0014 (success). Block level is noisier, giving two distinct locations.

T5: all methods agree on day 2133 but the change is only marginal
(p = 0.046 to 0.071).

### Two structural facts the series revealed

1. T11's "before" period is NOT a flat healthy baseline. Performance wobbles from
   about day 689, spikes badly at day 727 (56.5% correct), returns COMPLETELY to
   baseline at day 751 (100% correct), and only then collapses at day 758. This
   is why the baseline+persistence rule fires early (day 689 to 715) - it detects
   onset of instability, which is a different event from the transition.

   Flagged and deliberately NOT acted on: alternating between good and bad states
   before a permanent shift is called flickering and is itself a recognised
   early-warning phenomenon. If it is ever used it must be preregistered in
   advance, not adopted after noticing it works here.

2. T5 is not a single change point. BIC comparison (block level, angle error):
   no change 134.27, one change 131.52, two changes 124.74. The best-supported
   description is down at day 2133 and back up at day 2149 - a reversible
   excursion, not a transition. That is why its single change point is only
   marginally significant.

### T11 primary / T5 secondary - justified on the merits

Not because it works better, but because T5 fails the primary role on four
independent criteria: its change point is not statistically established; it has 3
pre-transition sessions (at n=3 no test can reach alpha=0.05) against T11's 11;
9 pre-transition blocks against T11's 21; and a single-transition model does not
describe it.

Addition to the original proposal: T11 ALSO contains a reversible excursion
(day 727 degrades to 56.5%, day 751 returns to 100%), so the reversibility test
can be run within the primary participant as well as on T5.

### Recorded

`research/deterioration_definition.md` - full comparison of six methods against
every criterion requested, the hindsight-bias treatment, and a proposed
preregistration. Status: PROPOSED, not frozen, awaiting approval.

### Deliberately not done

No definition has been adopted and nothing has been frozen. That is the
researcher's decision, and freezing must be a deliberate act with a recorded
commit, not a side effect of analysis.

## 2026-08-26 — Should the event be the destabilization? Considered and rejected

### The question

Raised by Gayathri: the project is about EARLY WARNING, so shouldn't the event be
the moment things start destabilising (~day 689-715) rather than the collapse
(day 758)? Doesn't using the collapse defeat the point?

### Answer: the logic inverts

The destabilization IS the early-warning signal. Rising variance, wobbling and
flickering between good and bad states are exactly what critical slowing down
predicts as the precursor. Making them the event promotes the warning into the
thing needing warning, and then a NEW warning is required before it - and the
period before day 689 is flat and healthy, so there is nothing there to find.

    warning : destabilization  (~day 689-751)
    event   : collapse          (day 758)
    lead    : the quantity being measured

### And the destabilization date is not determined

Ran all 24 combinations of the threshold rule's parameters
(`scripts/11_define_deterioration.py --sensitivity`):

    day 689   12/24
    day 715   10/24
    day 709    2/24

The date swings 26 days depending on whether 2 or 3 consecutive degraded blocks
are required. A date that moves that much with its own parameters is a property
of the choice, not of the data.

The per-session tests also look stronger than they are. Every "significant"
session returns p = 0.0444 - which is exactly the SMALLEST p-value obtainable
with 8 baseline blocks against 2. Identical p-values across very different effect
sizes (34.1 vs 121.4 degrees) are the signature of that floor, not of equally
strong evidence. The script now reports p_floor_for_this_n alongside every p so
this cannot be misread.

By contrast day 758 is agreed by three independent methods on two independent
variables at p = 0.0018, with no parameters to choose.

### Cost in sample size

    event day 689 ->  8 blocks before -> smallest detectable tau ~0.57 (unusable)
    event day 715 -> 16 blocks before -> ~0.36 (marginal)
    event day 758 -> 21 blocks before ->  0.305 (usable)

### But the objection contained a real point, and it improved the design

The sharp form is not about which date to pick. It is: if the destabilization was
already visible in BEHAVIOUR, what does the neural signal add? A clinician
watching performance would notice trouble around day 689-715. An indicator that
only fires at day 750 predicts a collapse that was already obvious.

That is now a PRESPECIFIED SECONDARY OUTCOME: neural versus behavioural detection
time, using one detection rule applied identically to both signals, reported
across the same 24-parameter grid so the comparison stays fair even though either
date alone is not well determined. Outcome is
detection_day(behaviour) - detection_day(neural) in trial days.

Interpretation fixed in advance, including the losing case: if behaviour detects
first, the neural indicator adds nothing and will be reported that way. That is a
result the project can lose, which is what makes winning it meaningful.

The destabilization thus becomes a COMPARATOR rather than the target.

### Recorded

- research/deterioration_definition.md section 3b (why rejected) and section 6 C2
  (the new secondary outcome).
- scripts/11 --sensitivity makes the parameter sweep and the p-floor reproducible.
- scripts/12 now records both the secondary outcome and the rejected alternative
  in the freeze, so the reasoning survives in the preregistration itself.

### Still not frozen

research/FROZEN_DESIGN.json does not exist. The decision remains Gayathri's.

## 2026-08-26 — Observable chosen; autocorrelation excluded in advance

### The finding that forced this

`scripts/13_select_observable.py`, run on BASELINE BLOCKS ONLY (T11 days 658-675)
so that no trend information entered the choice:

Every purely neural observable is essentially white at every timescale from 20 ms
to 5 s. Neural PC1 has 0.33 samples of memory at 20 ms and 0.69 at 5 s bins; the
population mean is similar. Rebinning improves signal to noise, so slow structure
would have emerged if present.

The decoder output was the only candidate with real memory (1.10 s) - but the
paper's Methods record that decoded velocity is exponentially smoothed, which is
exactly the filter that manufactures memory. Its autocorrelation matches the
pure-filter prediction at short lags and decays FASTER at long lags, so there is
no memory beyond the filter. Its 1.08 s constant is a smoothing constant, not a
neural one.

### The trap that was verified, not assumed

On pure white noise, a 25-sample moving average raises lag-1 correlation from
-0.002 to +0.962. Non-overlapping rebinning leaves it at +0.038. Smoothing to
"give the signal memory" would have meant measuring our own filter. Every
candidate therefore used rebinning, never smoothing.

### Consequence

The strict critical-slowing-down prediction - rising lag-1 autocorrelation, a
slowing recovery rate - CANNOT be tested within blocks on this dataset. Not for
want of method (scripts 06-07 validated it) but because nothing recorded has a
recovery rate to measure. Rising variance, the other half of the signature, does
not require memory and remains available.

The data structure is also not the classic CSD setup. Within a block there are no
slow dynamics; the drift is across days. This is 21 sparse samples of a slowly
drifting system, not a long continuous record with a rolling window.

### Decision, recorded as amendment 1 to the frozen design

- Primary indicator: within-block temporal variance
- Parallel indicator: trial-to-trial variance
- EXCLUDED IN ADVANCE: lag-1 autocorrelation, with the evidence as the reason
- Null changed to a 5000-permutation test on block order, appropriate for a
  21-point series with no memory. Same null as the power analysis, so
  |tau| >= 0.305 and power 0.74 against a 2 sd rise apply unchanged.
- Reported regardless of outcome: that no observable here supports an
  autocorrelation-based early-warning analysis.

### Why an amendment rather than a rewrite

The original freeze is preserved intact with its own timestamp and commit; the
change is appended with its own timestamp, reason and commit. The amend path also
refuses to run if any early-warning result file already exists, so a
preregistration cannot be amended after seeing results.

### Nothing about the design is open now

The event, the observable, the indicators, the null and the power statement are
all fixed. The block-level summary uses whole blocks, so no rolling window
remains to choose.

## 2026-08-26 — Amendment 2: the specified indicator was not measurable

### What went wrong

Amendment 1 specified "within-block temporal variance" as the primary indicator,
on features z-scored with a trailing 180 s rolling window. Checking the pipeline
before running it revealed two problems, both caught before any outcome existed.

1. The rolling z-score forces every block's variance to about 1 BY CONSTRUCTION.
   Across the 8 baseline blocks it gives mean 1.025 with a coefficient of
   variation of 0.045. A variance indicator built on it measures the normaliser,
   not the brain. The rolling z-score is right for MINDFUL, which measures
   distribution SHAPE change via KLD, and wrong for a scale-based indicator.

2. Raw (unnormalised) variance is dominated by artifacts. Per-channel variance
   across the healthy baseline blocks runs 98756, 1481, 724, 725, 4605, 45102,
   839, 1174 - a roughly 100-fold swing WITHIN a period where performance is
   93-100% correct. The deposit documents these artifacts itself via avgOutliers
   and prctOutliers.

### The diagnostic that settled it

Measured on baseline blocks only - all healthy, 93-100% correct, angle error
17.9-24.5 degrees - so any spread is the indicator's noise floor:

    raw projected variance : CV 0.543, range 3.7x
    robust dispersion MAD2 : CV 0.281, range 2.3x

The robust estimator roughly halves the noise floor the indicator has to beat.

### Amendment 2

Primary and parallel indicators now use robust dispersion (sum of squared median
absolute deviations, scaled by 1.4826) rather than raw variance. Recorded with
the baseline-only justification.

### A limitation recorded in advance

The indicator is not flat even across healthy baseline blocks: robust values run
23.5, 21.5, 28.1, 27.3, 36.6, 36.7, 42.9, 50.3. Part of the noise floor is
therefore systematic rather than random, and the baseline is not a perfectly
stable reference. This is reported whatever the outcome.

### On amending twice

Repeated amendment erodes the value of a preregistration, and that cost is real
even when each change is justified. Both amendments were forced by specification
errors caught before any outcome was computed, and both are recorded with their
own timestamps, reasons and commits rather than silently applied. The guard that
refuses to amend once any result file exists is what keeps this honest. The
specification is now checked against the data rather than assumed, which is what
should have happened before amendment 1.

## 2026-08-26 — Phase 1-2 characterisation complete; what the dataset actually is

Exploratory, run after the confirmatory analysis was reported. Does not revise it.

### The number that explains most of the phase

Mean firing rate falls 56.5% across T11's record, 26.5 to 11.5. Over 142 days
more than half the recorded neural activity disappears.

### The indicator adds nothing beyond firing rate

    indicator vs angle error, raw                  rho +0.858  p < 0.0001
      controlling for mean firing rate             rho +0.260  p = 0.17  (n.s.)
      controlling for elapsed time                 rho +0.105  p = 0.59  (n.s.)
    mean firing rate vs angle error                rho -0.880  p < 0.0001

A linear fit of the indicator on firing rate gives R2 = 0.707. Controlling for
firing rate, the indicator's link to performance is no longer significant.
Controlling for time, nothing remains.

And mean firing rate predicts performance as well as the whole dispersion
pipeline does. A one-line calculation matches a five-dimensional projection with
robust statistics. That is now a comparator any future indicator must beat,
alongside MINDFUL.

### The diagnosis is only partial, and that is stated

Firing rate does NOT explain the within-baseline rise that overturned the
headline. Across the healthy baseline the indicator climbs steeply (tau +0.857,
p 0.0018) while firing rate barely moves (tau -0.286, p 0.40). Something else
drives it and has not been identified; avgOutliers, silent channels and
low-variance channels were all tested and rejected (|rho| < 0.32).

### Five requirements for Phase 3

1. De-trend the block-level indicator series before testing its trend.
2. A prespecified within-baseline SILENCE GATE - the indicator must show no
   significant trend during healthy performance before its pre-transition trend
   may be interpreted. Had this been a gate rather than a footnote, the headline
   would never have been reported as positive.
3. Demonstrate invariance to mean firing rate, on the baseline, rather than
   assert it.
4. Add mean firing rate as a comparator to beat.
5. Control for elapsed time.

### The honest possibility

This dataset may not be able to answer the question, because the array's signal
decline is so large and so entangled with performance that no measure separates
"approaching a transition" from "the electrodes are failing". If Phase 3's gates
are applied and nothing passes, that is itself a publishable methodological
result.

Recorded in research/phase3_design_implications.md, which also lists where a
positive result could still legitimately come from: the residual after removing
firing rate (which is what framing C actually predicts), covariance geometry
rather than scale, and flickering - all requiring preregistration in advance.

## 2026-08-26 — Phases 1 and 2 closed out

### Loose ends tied up

1. Licence resolved: the deposit is CC0-1.0, public domain dedication. No
   restriction on publishing; cite the DOI and paper as good practice.
2. cursorVel units resolved: normalised workspace units per bin. The T5/T11
   range difference is participant-specific GAIN - the Methods state smoothing
   and gain were manually adjusted in the first session and fixed thereafter.
   Not a data problem.
3. The additional T11 cohort (personal_use, random_targets), flagged by the
   literature review as "a free out-of-distribution robustness check sitting in
   the download" and never used, has now been used. See below.
4. DATASET_EXPLORATION sections 6, 9 and 10, deliberately left blank pending
   decisions, are now filled in from what the analysis established.
5. DATASET_README's open questions are all closed, and the new questions the
   analysis raised are recorded in their place.
6. Procedures 32-40 added.
7. reports/PHASE1_2_REPORT.md consolidates everything.

### The out-of-distribution check, and it is decisive

The indicator computed on completely different tasks recorded on the SAME DAY:

    day 658:  cursor task 22.65   free web browsing 24.55   difference  8.4%
    day 665:  cursor task 27.86   random targets    26.21   difference  5.9%

Against a threefold range across the whole record (21.7 to 67.7). So the
indicator is essentially task-invariant: it gives nearly the same value whether
the participant is doing a structured cursor task or browsing the web.

That is a third independent confirmation, alongside the firing-rate correlation
and the participant disagreement, that the indicator tracks the state of the
RECORDING rather than the task or the participant's performance.

### The figure that explains the negative result

reports/figures/11_t11_why_negative.png stacks three quantities on one time
axis: the indicator, task performance, and mean firing rate, with the healthy
baseline shaded. The indicator climbs from 22 to 50 INSIDE the shaded baseline
while performance sits flat at about 20 degrees. That is the whole result in one
picture.

### Still incomplete

The length-scaling run keeps being interrupted by session restarts; it has
completed 2 of 4 rows both times (n=4000 power 0.25, n=8000 power 0.42). The
finding it supports - that power rises with record length, reaching 1.00 at
40000 steps - was already established by the ad-hoc run and is recorded in the
log for 25 August. The scripted version is reproducible via
scripts/07 --length-scaling for anyone who wants the full curve.

### Phase 3 not started

Deliberately. The five requirements are set out in
research/phase3_design_implications.md and section 8 of the Phase 1-2 report.

---

## 26 August 2026 — Session record: Phase 1–2 closeout, and defining the project backward from its final product

This entry records an entire working session, per request, so that nothing
depends on the chat transcript surviving. Everything below is reproducible from
files in this repository.

### Why this entry exists at all

Working sessions are not permanent. The conversation gets summarised when it
grows too long, and the machine the work runs on is temporary — it is reclaimed
after inactivity and the working directory goes with it. Only what is committed
and pushed survives. `data/raw/` (about 9 GB) is deliberately not committed and
must be re-fetched with `scripts/01_download_dataset.py`, which verifies
SHA-256 checksums against the manifest. For a cold start, read
`reports/PHASE1_2_REPORT.md` and then this log.

### Part 1 — Phases 1 and 2 finished

The confirmatory analysis was run once against the design frozen at commit
`20db485` with two recorded amendments, and the result is negative. The full
account is in `reports/EWS_RESULTS.md` and `reports/PHASE1_2_REPORT.md`; the
short version is that the preregistered primary test was significant
(τ = +0.743, p = 0.0002) and is not interpretable as an early warning, because a
limitation recorded *in advance* — that the indicator was not flat across the
healthy baseline — turned out to explain it. The indicator's trend was in fact
steeper inside the healthy baseline (τ = +0.857, p = 0.0018, across blocks where
the participant was at 93–100% correct) than across the whole pre-transition
period.

Three independent lines of evidence converged on the same explanation: the
indicator is largely mean firing rate (R² = 0.707), which falls 56.5% across
T11's record; it is task-invariant (8.4% difference between a structured cursor
task and free web browsing recorded the same day, against a threefold range
overall); and T5 and T11 disagree in sign.

Loose ends tied off in this session: `reports/DATASET_EXPLORATION.md` sections 6,
9 and 10 were filled in from what the analysis established; procedures 32–40 were
added to `research/procedures.md`; `reports/figures/11_t11_why_negative.png` was
produced, stacking indicator, performance, and firing rate on one time axis with
the healthy baseline shaded, which is the entire result in one picture; and
`reports/PHASE1_2_REPORT.md` was written to consolidate all of it.

One thing remains genuinely unexplained and is recorded as such: **what drives
the indicator's rise during the healthy baseline.** Firing rate does not (its
baseline trend is not significant). `avgOutliers`, silent channels, and
low-variance channels were each tested and rejected as explanations. This is an
open question, not a solved one.

The length-scaling sweep has still never completed past 2 of 4 rows, having been
interrupted by session restarts twice. The finding it supports — that detection
power rises with record length, from 0.42 at 8,000 samples to 1.00 at 40,000 —
was established by an earlier ad-hoc run and is recorded in the 25 August entry.
Anyone wanting the full curve can run `scripts/07_ews_power_sweep.py
--length-scaling`.

### Part 2 — Reading the ISEF research plan form

The 2025-26 Research Plan form (aligned to page 2 of Form 1A) was supplied as a
`.docx` and read by unzipping it and stripping the XML, because `pandoc` is not
installed in this container. Its structure is: A Rationale; B Hypotheses /
Research Questions / Engineering Goals / Expected Outcomes; C Research Methods
(Materials, Procedures, Risk and Safety, Data Analysis, and an **Artificial
Intelligence disclosure**); D Bibliography with at least five formal references;
then conditional sections for Human Participants, Vertebrate Animals, Hazardous
Biological Agents, and Hazardous Chemicals/Activities/Devices.

Two things in the form matter more than the rest. It states at the top that
"the presentation of fraudulent data, the evidence of plagiarism, or the
inappropriate use of AI are prohibited and grounds for a project to be
disqualified," and it requires an explicit description of AI use. And the Human
Participants section requires SRC approval **before** experimentation begins,
with the plan fully developed at approval time — meaning the paperwork must start
long before the experiment runs.

### Part 3 — The project, redefined by working backward

The instruction was to determine what the final product actually is before
drafting any section, and explicitly not to assume the current idea was the best
version. That produced `research/PROJECT_DEFINITION.md`. The reasoning:

**The pilot exposed a problem deeper than a negative result.** In observational
data nobody knows when deterioration *began*. Onset is defined by the analyst
after the fact, so lead time is partly an artefact of that definition, and the
false-alarm rate cannot be estimated at all — there is no known-healthy stretch
of controlled length with no impending event. Lead time and false-alarm rate are
the only two numbers that decide whether a warning system is worth deploying, and
neither is measurable observationally.

**This makes the original experiment logically necessary rather than decorative.**
The central claim is uncheckable without a system in which the experimenter
controls and logs the onset of degradation in advance. That is the argument the
project needed, and it came out of the pilot's failure rather than being imposed
on it.

**Four project framings were compared.** The original early-warning-signal
detector came out weakest: its autocorrelation half is unmeasurable on this data
(measured, not assumed), and the mechanism the data actually shows — a monotonic
signal ramp into a saturating adaptive-normalisation compensator — is not a fold
bifurcation and does not generically produce critical slowing down. A broad
failure-prediction framework is better but generic and badly underpowered at
n = 2 participants, and it inherits the same missing ground truth. A multimodal
detector is directly argued against by the finding that mean firing rate alone
matches the full pipeline. The recommendation is the fourth: a **validated
decoder-health monitor plus the experimental system that establishes whether any
such monitor works.**

**The final product is three artefacts.** `decoder-guard`, a real-time monitor
reading the same feature stream the decoder reads, emitting a calibrated risk
score, a discrete state (`NOMINAL`/`WATCH`/`WARN`/`FAIL-LIKELY`), and an
attribution naming which failure mode is responsible — with `TASK-CHANGE` as an
explicit output class, because the pilot found the old indicator could not tell a
cursor task from web browsing. A degradation-controlled corpus recorded from a
closed-loop testbed with injected, pre-logged onsets. And a validation benchmark:
the five gates plus the lead-time/false-alarm curve, with three reference
baselines including MINDFUL, already reproduced exactly at r = 0.985.

**One methodological rule governs what may be simulated:** *the perturbation may
be simulated, the response to it may not.* Simulating the non-stationarity you
are trying to detect measures your own generative assumptions. Simulating the
human's compensation is impossible to do credibly, and that compensation is
precisely what the monitor must see through.

**Success criteria were set now, before anything is built**, and the silence gate
comes first in reporting order: an indicator that is not silent when the system
is healthy is not a detector, whatever its p-value. That sentence is what the
pilot bought.

Four decisions are left open on purpose and belong to the researcher: the signal
source (surface EMG with a human in the loop, versus a hardware replay rig,
versus both); how many failure modes; whether the impact demonstration is in
scope this year; and the performance-threshold rule for the original corpus,
which must be fixed before data collection. None of them should be settled by
asking which choice would look better in the results.

### Part 4 — The ISEF plan draft

`research/ISEF_RESEARCH_PLAN.md` maps the definition onto the form's structure.
It is a draft with every researcher-only field marked, and it flags three things
that need outside confirmation rather than assumption: the Rules Wizard must be
re-run once the signal source is chosen, because Form 3 may be required in
addition to Form 4 when an electronic device is attached to a person; the AI
disclosure must be re-checked against the 2026-27 rules; and whether sustained
muscle contraction counts as physical exertion is a question for the SRC, not one
to answer "no" by default.

The AI disclosure was written honestly and in two parts: AI as a research
assistant used for code, explanation, drafting and design criticism — with the
log, the version-controlled scripts, and the advance freeze offered as the record
that scientific decisions were the researcher's — and machine learning inside
the project's own system, which is an engineered component rather than a tool
used to produce results.

---

## 26 August 2026 (later) — Amendment 1, and the fault injector

### Amendment 1: no human participants

The researcher established that human participants are not available. Recorded
as **Amendment 1** in `research/PROJECT_DEFINITION.md` and
`research/ISEF_RESEARCH_PLAN.md` rather than silently rewritten, so that the
decision and its cost are both recoverable.

Struck: surface EMG (Configuration 2), Stage 3 of the staging table, ISEF Form 4,
SRC participant approval, consent forms, recruitment. The Human Participants
section of the ISEF plan is marked NOT APPLICABLE with a pointer to the commit
that still holds the drafted version.

Survives untouched: the ground truth for onset, which never came from the human —
it comes from the injection log. Also real non-stationarity, a real compensator
(the decoder's adaptive normalisation, which is software), recorded human
compensation already in the dataset, transfer testing, and H4 in offline form.

**The one real loss, now a stated limitation (§5.6):** injected episodes are
evaluated **open-loop**. A recording cannot adapt to a fault the way a live
person would, so the performance measure is the frozen decoder's output error
against the participant's real recorded intended direction, not closed-loop task
success. The two data sources are complementary and neither alone suffices:
recorded sessions have live compensation but unknown onset; injected episodes
have known onset but no compensation. Every claim must say which it rests on.

**What Amendment 1 promotes:** the hardware replay rig, from optional convenience
to the main defence against a specific circularity — if the monitor only ever
meets faults the researcher designed, passing the test partly measures the
researcher's imagination. Real hardware gives faults with **known onset but
undesigned signature** (loosened connector, thermal drift, induced interference).
Designed and undesigned faults are to be reported as separate result classes.
This is now the biggest open decision, replacing the former "EMG / rig / both".

### The fault injector — `scripts/17_fault_injector.py`

725 episodes over 29 T11 blocks. Three subcommands: `plan` draws the onsets and
writes them with a git commit hash and a SHA-256; `apply` can only read that
file; `verify` checks the injector before anything is scored with it. Re-planning
refuses to overwrite without `--amend REASON`, which preserves the superseded
checksum. Same discipline as `scripts/12_freeze_design.py`.

**The four modes were chosen to span one axis: visibility to mean activity.**
Phase 1–2 found mean firing rate alone matched the whole pipeline, so gate S4
("beat the trivial comparator") is only a real test if some faults are invisible
to it. Measured, relative to the untouched control on the same block:

| Mode | Change in mean activity vs control | Clipped |
|---|---|---|
| RATE_LOSS (severe) | **−51.3%** — mean activity sees it | 0% |
| CHANNEL_DROPOUT (severe) | −28.6% — partly visible | 0% |
| GAIN_DRIFT (severe) | **+4.3%** — near-blind, by construction | 0% |
| GEOMETRY_ROTATION (mild / severe) | **−1.1% / +2.8%** — near-blind | 3.1% / 4.7% |

`GAIN_DRIFT` centres its per-channel log-gains to zero mean, so it changes
relative scaling without changing the overall level. `GEOMETRY_ROTATION` uses
Givens rotations on disjoint channel pairs, which preserve the norm exactly —
pairs drawn only *within* a feature group, never across, because T11's matrix
concatenates threshold crossings with spike power and their scales differ by
orders of magnitude.

`clipped` is honest bookkeeping: these features are non-negative, rotation can
drive entries below zero, and flooring them is the physically correct choice. It
is also precisely the amount by which the mode falls short of being exactly
norm-preserving, so it is reported rather than hidden.

### Two things went wrong, both worth recording

**1. The `NONE` control skipped the diagnostics.** `apply_episode` returned early
for the control, so `verify` crashed with a `KeyError`. The crash was the good
outcome; the bad outcome would have been the control being the one episode nobody
checked. Fixed so every mode takes the same path.

**2. The naive diagnostic was contaminated, and the control is what exposed it.**
The first verification table measured "mean after onset vs mean before onset" and
reported **+15.6% for `NONE` — an episode that returns a bit-identical array.**
Nothing was wrong with the injector (the identity invariant passes). The block's
own activity genuinely drifts upward by ~15% within a single block.

That is the same class of error as the headline result of Phase 1–2: a
before/after statistic with a non-zero floor that has nothing to do with the
effect being measured. The fix is to report change **relative to the untouched
control on the same block**, which is what the verifier now does — the raw column
is still printed, labelled *(misleading)*, as a standing reminder.

**Worth carrying forward:** within-block drift of ~15% is a real property of this
data and a floor that any block-level statistic has to clear.

---

## 27 August 2026 — The reference decoder, and four bugs the corpus would have hidden

### The reference decoder — `scripts/18_reference_decoder.py`

The decoder exists only to **grade**: it turns a degraded feature stream into a
performance number, so "the monitor warned before performance fell" becomes
checkable. `decoder-guard` never looks at it. It needs exactly two properties —
better than chance on healthy held-out data, and frozen — and chasing accuracy
beyond that is explicitly not a goal.

It predicts the participant's intended direction (unit vector from cursor to
target) at each 20 ms bin, by ridge regression on the neural features. Fitted on
four healthy blocks (days 658, 665, 670), selected on two held-out healthy blocks
(671, 675). It never sees a degraded block.

| | median angular error |
|---|---|
| train | 32.5° |
| **held-out healthy** | **54.6°** |
| chance (shuffled pairing, measured not assumed) | 90.7° |

Better than chance by 36°. Property 1 passes.

**Worth noting for later:** the 22° gap between train and held-out is almost
entirely across-day change, not overfitting — ridge from 1e-1 to 1e4 barely moves
the held-out number. **Moving to a different day costs ~22° with no injected
fault at all.** That is the natural drift floor, and it constrains what
"performance dropped" can mean.

Normalisation is frozen at training. The real system used *adaptive*
normalisation, which Phase 1–2 identified as the compensator that masked
degradation until it saturated; freezing it here isolates degradation from a
compensator fighting it. Re-running with adaptive normalisation is a separate
condition, left as such rather than silently mixed in.

### Calibration: the severities were guesses, and now they are measurements

The design always specified two severity levels spanning a performance threshold
and deliberately declined to guess the numbers. `calibrate` supplies them by
sweeping severity against the frozen decoder.

**The performance threshold is fixed at +10° above an episode's own pre-onset
baseline**, set before any detector exists. Anchored by measurement: healthy
decoding is 54.6° and chance is 90.7°, so +10° consumes 28% of the distance from
healthy to useless, and is ~40× the control's own drift (+0.24°).

Final calibrated levels, with measured degradation vs control:

| Mode | benign | sub | crossing |
|---|---|---|---|
| RATE_LOSS | 0.10 → +0.3° | 0.25 → +5.0° | 0.55 → +24.5° |
| CHANNEL_DROPOUT | 0.05 → +2.7° | 0.30 → +11.1° | 0.60 → +24.1° |
| GAIN_DRIFT | 0.20 → +1.1° | 0.50 → +7.1° | 1.20 → +21.5° |
| GEOMETRY_ROTATION | 0.15 → **−11.0°** | 0.45 → +7.3° | 1.20 → +31.1° |

`benign` is a new level: a real change to the data that does **not** degrade
decoding. A monitor should notice the change but must not call it a failure.
These are false-alarm material alongside `NONE`. The corpus is now 1073 episodes.

**Mild rotation improves decoding by 11°, consistently across seeds.** Mixing
correlated channels appears to average away noise for this heavily-regularised
decoder. It is kept precisely because it is a hard negative — a large, real change
in the neural statistics with no performance cost.

### Four bugs, all found by verification, all of which would have corrupted results

**1. `CHANNEL_DROPOUT`'s severity ladder ran backwards.** Measured damage went
+22.6° at severity 0.15, **−6.2° at 0.30**, +26.8° at 0.60. The cause: each
severity drew a *fresh* random channel set sized by severity, so levels were
independent draws rather than nested — severity 0.30 hit a different set than
0.15, not a superset, and some sets happened to spare channels the decoder leans
on. Fixed by drawing one permutation and taking the first k channels, so a more
severe episode kills a superset. Now monotone.

**2. One seed was never enough.** Averaging over five seeds shows the spread is
enormous: **sd ≈ 13° for `CHANNEL_DROPOUT` at low severity, against a mean of
2.7°.** Losing 5% of channels is harmless or ruinous depending on *which* channels
die. This is realistic — real arrays lose specific units — and it has a design
consequence: severity labels are the *design intent*, and whether a given episode
actually crossed the threshold must be determined per episode by measurement.

**3. `GAIN_DRIFT` was not mean-preserving, twice.** Its whole purpose is to be a
fault that mean activity is blind to, so that gate S4 is a real test. Centring the
*log*-gains preserves the geometric mean; at the severity that actually degrades
decoding, mean activity rose **+116%**. Rescaling by the pre-onset channel profile
fixed most of it but still left **+20.8%**, because the block's own activity
drifts ~15% within a block and a profile measured before onset no longer describes
the data after it. The working fix normalises against the current bin: total
activity per bin is conserved exactly, only the distribution across channels
changes. Now **−2.4%** at crossing severity — a fault that wrecks decoding while
being invisible to counting spikes, which is exactly what S4 needs.

**4. The pre-onset guarantee held only by rounding.** Several modes compute a
scale factor that is algebraically 1.0 before onset but differs in the last bits
of floating point. That surfaced as `pre-onset intact: NO`. It matters more than
it looks: if the ramp leaked backwards at all, a detector could "warn" by sensing
the leak, and the measured lead time would be an artefact of the injector rather
than a property of the detector. Pre-onset rows are now restored exactly, for
every mode, by construction.

### One honest limitation of the corpus

`GEOMETRY_ROTATION` at crossing severity (1.2 rad ≈ 69°) drives **17% of entries
below zero**, which have to be floored because these features are non-negative.
That flooring costs 18% of mean activity, so at the severity where rotation
finally degrades decoding it is **no longer invisible to mean activity**, and
stops being a clean S4 test.

Stated plainly: *on this decoder, a geometry change large enough to hurt
performance is also large enough to change overall activity.* `GAIN_DRIFT` is
therefore the primary S4 mode, and rotation's clipping fraction is reported with
every result rather than hidden.

### Plan status

Three amendments recorded, each with its reason and the superseded checksum. All
three predate any detector — nothing has yet been run against this corpus, which
is the ordering the whole design depends on.

---

## 27–28 August 2026 — The grading system, and the monitor

### Order of construction, on purpose

The grading system was built and committed **before** the monitor existed. If a
detector comes first and the metric second, the metric gets chosen — usually
without anyone noticing — to flatter the detector. Phase 1–2 lost a headline
result to exactly that family of mistake. At the moment `scripts/20` and
`scripts/21` were committed, the only detectors they could score were three
baselines, none of which this project invented.

`scripts/22` (the monitor) was then written and committed **while the baseline
scores were still being computed**, so its design could not be tuned against
numbers it had not seen.

### The detector contract — `scripts/19_detectors.py`

A detector sees only the feature stream. Never the decoder's output, the task,
the performance number, or any degradation label. Fitted on healthy windows
alone. `fit(healthy) → score(windows)`, one number per window, higher = less
healthy. Everything else — calibration, thresholds, states, lead time — belongs
to the harness. Keeping that boundary sharp is what makes baselines and the
monitor comparable: they differ in exactly one function.

Three baselines, implemented to the same standard because "did it beat something
trivial?" is the question that decides whether any of this was worth building:

- **`mean_activity`** — counting spikes. Not a straw man: in Phase 1–2 this
  matched the entire sophisticated pipeline (ρ = −0.880 vs +0.858). It is the
  incumbent.
- **`robust_dispersion`** — the Phase 1–2 indicator, reimplemented at window
  level. A project should be able to say what its own earlier attempt scores
  under its own later test.
- **`distribution_shift`** — distance to a healthy reference, in the spirit of
  the published MINDFUL measure reproduced at r = 0.985 in `scripts/09`.

### The harness — `scripts/20`, `scripts/21`

30-second windows stepped every 5 seconds. Per-window angular error through the
frozen decoder. The performance event stays at +10° above each episode's own
pre-onset baseline, as fixed in `scripts/17` before any detector existed.

A state machine with **dwell and hysteresis**, because a monitor that chatters is
one people learn to ignore — a failure mode that never appears in an accuracy
number. Splits are fit / val / test by block: detectors fitted on healthy windows
from the decoder's training days, the single free parameter (the WARN threshold)
chosen on the held-out healthy days, and the test split read once.

**Lead time and false-alarm rate are always reported as a pair.** A detector that
warns instantly on everything has infinite lead time and is useless; one that
never warns has a perfect false-alarm rate and is useless.

One decision worth recording: **a warning raised before the fault even started is
counted as a false alarm, not as a very early detection.** Counting it the other
way would be the most flattering possible error, and it is the error a careless
harness makes by default.

### The monitor — `scripts/22_decoder_guard.py`

Phase 1–2's failure was that a sophisticated indicator turned out to be 71%
"how much activity is there" — a quantity that falls steadily whether or not
anything is wrong. So the monitor does not produce one opaque number. It computes
four named quantities, calibrates each against healthy data, reports the largest
as the risk, and names which one it was:

| Component | Meaning | Expected to fire on |
|---|---|---|
| `level` | total activity has moved | RATE_LOSS |
| `silence` | individual channels have gone quiet | CHANNEL_DROPOUT |
| `dispersion` | channels drifted apart in gain, total unchanged | GAIN_DRIFT |
| `profile` | the shape across channels changed | GEOMETRY_ROTATION |

**The load-bearing trick is working in logs.** A multiplicative gain change is an
*additive* shift in log space, so subtracting each window's mean log activity
removes any uniform gain change exactly. What survives is a change in the profile
across channels — precisely the part counting spikes cannot see. `level` is kept
as its own component so uniform faults are still caught, but caught *and
labelled* as uniform.

The expected fault → component mapping was written into the file **in advance**,
so attribution accuracy is scored against a stated prediction rather than
whatever mapping happens to fit the results.

### Three bugs in the monitor, all found by smoke-testing before the real run

1. **Risk scores of 3 × 10⁸.** The `silence` component is flat at zero across all
   healthy windows, so its MAD is ~0 and calibration divided by it. Components
   now carry a floor stating what counts as a *meaningful* amount in their own
   units, rather than letting the healthy data's own noise set the unit.
2. **`GAIN_DRIFT` mis-attributed as `CHANNEL_DROPOUT`.** The silence threshold was
   15% of a channel's healthy median, which ordinary gain reduction routinely
   crosses. Tightened to 2% — injected dropout sets channels to exactly zero, and
   reaching 2% by gain drift needs a >3σ excursion.
3. **Attribution collapsed onto the least informative component.** `profile` was a
   *squared* Mahalanobis distance, growing quadratically and swamping everything,
   so `max` always chose it. Now a distance rather than a squared distance — and
   attribution prefers the most **specific** sufficiently-lit component rather
   than the largest. The components form a specificity hierarchy (`silence` has
   essentially one physical cause; `profile` is a residual by design), and
   preferring a named diagnosis over "abnormal findings" when both fit is
   ordinary diagnostic reasoning.

After those fixes, three of four fault types attribute correctly on a synthetic
check. `GEOMETRY_ROTATION` attributes to `dispersion` rather than `profile` —
a genuine physical ambiguity, since mixing channels does spread the log-profile.
**Left uncorrected on purpose**, to be measured on the real corpus rather than
tuned against a synthetic test.

---

## 28 August 2026 — First benchmark results, and they are negative

### Condition A: a reference fitted once and deployed

Detectors fitted on healthy windows from the decoder's own training days
(658, 665, 670), then applied unchanged across the whole record. This is what a
naive monitor does: calibrate at install, then run.

**Every detector fails.**

| Detector | Median lead | Detection | False alarms/h | Budget |
|---|---|---|---|---|
| `decoder_guard` | **−5.0 s** | 175/586 | **18.1** | 0.1 |
| `mean_activity` | **−10.0 s** | 137/586 | **2.4** | 0.1 |
| `robust_dispersion` | **−30.0 s** | 11/586 | 0.20 | 0.1 |
| `distribution_shift` | — | — | — | **no operating point exists at all** |

Negative lead time means the monitor warns *after* performance has already
fallen. That is not an early-warning system; it is a delayed confirmation.

Gates, on healthy test episodes:

| Gate | `decoder_guard` | `mean_activity` | `robust_dispersion` |
|---|---|---|---|
| G1 silence | **FAIL** (87% of healthy episodes trend) | **FAIL** | **FAIL** (85%) |
| G4 elapsed time | **FAIL** (ρ=0.74) | **FAIL** | **FAIL** (ρ=0.73) |
| G2 rate invariance | PASS (ρ=0.40) | n/a | PASS (0.57) |
| G5 detrend | **PASS** (4.5%) | — | FAIL (11.7%) |

### G5 is the diagnosis

`decoder_guard`'s silence-gate failure drops from **87% of healthy episodes to
4.5%** once a linear trend is removed. So the failure is **monotonic drift, not
noise**.

That is the whole explanation. The array genuinely changed over 142 days — Phase
1–2 measured mean firing rate falling 56.5% — so a reference taken on day 658 and
applied on day 800 is measuring *months of real change*, not the injected fault.
The monitor is not broken. It is answering a question nobody asked.

### Attribution collapsed too

Only **two of four** components were ever named, and overall accuracy was 26%
against a 25% chance rate. `dispersion` claimed almost everything, including
145/149 channel-dropout episodes. The reason is the same drift: dispersion is
chronically elevated against an old reference, so the specificity rule keeps
selecting it. **A component that never fires is not a subtle failure** — it means
attribution has collapsed onto whatever is permanently lit.

### Why this is reported rather than quietly replaced

"Calibrate once and deploy" is what a naive monitor does, and showing precisely
how it fails — with the gate that isolates the cause — is worth more than
skipping to the version that works. It also makes the fix principled rather than
convenient: the reference must be **local**, because the question is "has
something changed relative to recent normal", not "does today look like install
day".

Condition B (local re-baseline: shape global, centre and scale re-estimated from
each episode's own pre-onset windows, causally) is running next.

### Two report bugs fixed

- NumPy booleans leak through Python's `and`, so the gate results were not
  JSON-serialisable and the summary file never got written.
- Attribution chance was computed over the components that *happened to appear*
  rather than the components the monitor *can emit* — which flattered a
  collapsed attribution into looking like a coin flip instead of chance.

### T5 is ready as a transfer test

T5's reference decoder is fitted (47.9° held-out healthy against 72.7° chance)
and its injection plan is drawn: 777 episodes over 21 blocks, 192 features
against T11's 384. The dimensionality difference is the point — nothing in the
design may assume 384.

**T5's chance level is 72.7°, not 90°**, because its target directions are not
uniformly distributed. Measuring chance rather than assuming it is what caught
that; a hard-coded 90° would have overstated the decoder's margin by 18°.

---

## 28 August 2026 — The full benchmark: 36 configurations, none passes

### What was run

Four detectors × two baseline strategies × three causal transforms × two
participants. Every configuration is in `reports/BENCHMARK_SUMMARY.md`, including
the ones that failed and the fifteen that could not find an operating point at
all.

Reporting the whole grid rather than a best row is the point. A best row selected
after the fact from a grid is not a result — it is the maximum of a set of noisy
numbers.

| | count | of 36 |
|---|---|---|
| Found any operating point at all | 21 | 58% |
| Achieved a **positive** median lead time | 5 | 14% |
| Met the false-alarm budget (≤0.1/h) | 1 | 3% |
| Passed the silence gate | **0** | **0%** |
| **Passed all five gates** | **0** | **0%** |

### The finding, stated precisely

**The binding constraint is not detection.** Five configurations do warn before
performance falls — T5's `robust_dispersion` reaches **+57.5 s median lead
(95% CI 2.5–82.5)**, and T11's `mean_activity` under a trailing reference reaches
+15 s.

**The binding constraint is specificity.** The risk signal is never quiet during
healthy operation. Any threshold low enough to catch a fault early also fires
constantly on healthy record. Only one configuration in 36 met the false-alarm
budget, and it had a *negative* lead time — it was quiet because it barely fired.

The closest approach to the silence gate is **31% of healthy episodes still
trending, against a 10% requirement** (`decoder_guard`, T11, calibrate-once
baseline, trailing transform).

### What the three transforms established

- **none** — 80–98% of healthy episodes trend. Hopeless.
- **detrend** — the prespecified fix, and it **does not work**. On T5 it made the
  silence gate *worse*, 63% → 81%. The reason is instructive: a line fitted on
  pre-onset windows and extrapolated forward accumulates error with distance, so
  on drift that is not exactly linear it *adds* a trend to the far end. Removing
  the trend requires knowing the whole series, which a live monitor cannot do.
- **trailing** — comparing each window against a short sliding reference of the
  recent past is the only transform that helps, roughly halving the failure rate
  (87% → 31%). It is causal and needs no model of how drift should behave. It
  still does not come close to passing.

The prespecified fix failing is recorded as a result, not quietly replaced. It
was written into `phase3_design_implications.md` on 26 August, it was run, and it
failed — that ordering is the whole value of writing it down first.

### Why this is a real result rather than a dead end

The project was designed so that this outcome is reportable, and Phase 1–2 was
the proof that a negative finding would actually be reported. The contribution
here is not a working detector. It is:

1. **A benchmark that did not previously exist** — 1,073 + 777 fault episodes
   with known onset, four fault types spanning visibility to the trivial
   comparator, and a stated performance threshold.
2. **A test battery** — five gates, applied in a fixed order, with silence first.
3. **Systematic evidence** that neural-instability measures — including the
   published MINDFUL-style measure reproduced at r = 0.985, and a purpose-built
   monitor — cannot warn early at a usable false-alarm rate on chronic iBCI data.
4. **A diagnosis of why**: the neural statistics change continuously, at a
   magnitude comparable to the injected faults, for reasons unrelated to failure.
   Within-block drift alone is ~15%; across 142 days mean firing rate falls 56.5%.

### Honest limitations of this benchmark

- **Open-loop.** Injected episodes cannot include a human adapting, so the
  performance measure is decoder output error rather than task success.
- **Two participants.** T5 and T11 disagreed in Phase 1–2 and disagree here.
- **`GEOMETRY_ROTATION` at crossing severity** clips 17% of entries and loses 18%
  of mean activity, so it is not a clean test of the trivial-comparator gate.
  `GAIN_DRIFT` carries that role.
- **Attribution reached 52% against 25% chance on T5**, but only 3 of 4
  components were ever named — the fourth never fires, which means attribution
  is partly collapsing onto whatever is chronically lit.
- **The trailing reference has two unfitted constants** (window length, gap).
  They were set once, not swept, precisely to avoid turning the transform into
  another grid to search.

### Figure

`reports/figures/12_baseline_conditions.png` — three panels sharing a detector
axis: median lead time, false alarms per hour on a log scale, and the fraction of
healthy episodes that trend. No dual axes: lead time and false alarms have
different units and opposite senses of "good", and the tradeoff between them is
the finding, so it stays visible as two panels rather than being collapsed into
one score.

---

## 28 August 2026 — The task-change test, and the first clean positive

### The question no accuracy number answers

A monitor that fires whenever the user switches from a typing app to browsing the
web is **worse than no monitor** — it trains its user to ignore it. Nothing in the
injected-fault corpus tests this, because there the task never changes.

The dataset happens to contain the exact control needed. On two days T11 did the
structured cursor task **and** something completely different, same day, same
array, nothing wrong with the recording:

| Day | Cursor task | Also did |
|---|---|---|
| 658 | circleOfCircles | free personal use — web browsing |
| 665 | circleOfCircles | fitts — random targets |

Three reference points make the answer interpretable: same task healthy (what
normal looks like), **different task healthy** (the thing under test), and same
task with an injected crossing-severity fault taken from the locked plan (what a
real fault looks like). The question is which extreme the middle one resembles.

### Result

**Day 658 — cursor task vs web browsing**

| Detector | same task | different task | real fault | verdict |
|---|---|---|---|---|
| **`decoder_guard`** | 11.16 | **8.67** | 135.35 | healthy — **15.6× separation** |
| `mean_activity` | 1.49 | 1.72 | 3.82 | healthy |
| `robust_dispersion` | 0.14 | **0.46** | 0.29 | **would false-alarm** |

**Day 665 — cursor task vs random targets**

| Detector | same task | different task | real fault | verdict |
|---|---|---|---|---|
| **`decoder_guard`** | 1.14 | **1.98** | 138.00 | healthy — **70× separation** |
| `mean_activity` | 0.52 | 2.05 | 36.06 | healthy |
| `robust_dispersion` | 0.80 | 0.88 | 86.28 | healthy |

**`decoder_guard` separates "the user is doing something different" from "the
hardware is failing" by 15× and 70×.** On day 658 a task change actually scored
*lower* than the same task. This is the first thing in the project that has
cleanly worked.

`robust_dispersion` fails day 658: a healthy task change scored **higher** than a
real fault. A monitor built on it would alarm on app switching and stay quiet on
degradation — precisely inverted.

### Why this matters more than it looks

Phase 1–2 found the old indicator was *task-invariant* — 8.4% difference between
the cursor task and web browsing — and reported that as evidence it tracked the
recording rather than the task. That was the right reading, but it left the
reverse question open: does a monitor sensitive enough to catch faults become
sensitive to behaviour instead? For `decoder_guard`, measured here, it does not.

It also isolates *where* the project's difficulty actually lies. The monitor is
not confused by what the person is doing. It is defeated by **slow drift in the
recording itself** — which is exactly what the 36-configuration benchmark showed
and what the silence gate keeps failing on. Those are different problems, and one
of them is now demonstrably solved.

### Limitations, and they are real

- **Two days, four comparison blocks.** This is a demonstration, not an estimate.
  No confidence interval is quoted because none would be meaningful at this n.
- The fault reference is a *single* crossing-severity episode per block, averaged
  over two rate settings, not a distribution.
- Personal-use blocks have no cursor task, so there is no performance measure to
  cross-check against — only risk.
- Both comparisons are within-day. A task change on a *different* day would
  confound task with drift, which is the very thing the monitor cannot handle.

**Reproduce:** `python3 scripts/25_task_change_test.py`

---

## 28 August 2026 — Achievability: the information IS there, and this reframes everything

### The question a judge would ask

The benchmark says no configuration passes. The obvious challenge: *is early
warning impossible on this data, or did you just fail to find the right
detector?* Those are different claims and the difference is measurable.

Strip away every threshold, state machine, dwell and hysteresis setting. Ask only
whether a single window's raw score can separate **the early-warning interval** —
after a fault started, before performance dropped — from healthy recording. That
is one number: the area under the ROC curve. Chance is 0.50.

### The answer

| Condition | `decoder_guard` early AUC | `mean_activity` | `distribution_shift` |
|---|---|---|---|
| T11, calibrate once | **0.491** *(chance)* | 0.514 | 0.541 |
| **T11, recent normal** | **0.693** | 0.611 | 0.666 |
| **T5, recent normal** | **0.707** | 0.612 | 0.661 |

Two things follow, and both matter.

**1. With a global baseline the information genuinely is not there.** AUC 0.49 —
chance. That is not a shortfall of effort; the drift swamps the fault, and no
threshold scheme can recover what is absent. The earlier framing of that
condition as "calibrate once and deploy fails" is now backed by a bound.

**2. With a local baseline the information IS there.** AUC 0.69–0.71, on both
participants. **So the failure reported in the 36-configuration benchmark is not
a limit of the data — it is in the machinery that turns scores into warnings.**
That is a fixable engineering problem, and saying so is only honest because it
was measured rather than hoped.

I want to be explicit that this **revises the emphasis of the previous entry**.
"The constraint is specificity" remains true of the deployed system. But the
sharper statement is: *the signal carries usable information about the fault
before performance drops; the thresholding and state machinery cannot yet exploit
it without also firing on healthy drift.*

### `decoder_guard` beats every baseline, replicated

0.693 vs 0.611 on T11; 0.707 vs 0.612 on T5. A margin of ~0.09 AUC over counting
activity, in the same direction on two participants who disagreed in Phase 1–2.
**Gate G3 — beat the trivial comparator — is satisfied at the information level**,
even though the deployed benchmark fails.

### And it wins exactly where it was designed to

This is the design rationale made checkable. `decoder_guard` separates a uniform
change in activity from a change in the *shape* of activity, so it should beat
counting on the faults that leave overall activity unchanged, and lose on the
fault that is nothing but overall activity:

| Fault | decoder-guard (T11 / T5) | counting activity (T11 / T5) |
|---|---|---|
| overall signal loss | 0.61 / 0.64 | **0.80 / 0.78** |
| electrodes dying | 0.65 / 0.75 | **0.73 / 0.77** |
| **channels drifting apart** | **0.79 / 0.73** | 0.41 / 0.40 *(below chance)* |
| **signal shape rotating** | **0.76 / 0.71** | 0.52 / 0.51 *(chance)* |

Counting activity is **at or below chance** on both faults that conserve total
activity — exactly as constructed — while the monitor is at 0.71–0.79. The
pattern replicates across participants. `reports/figures/13_auc_by_fault_mode.png`.

This is the strongest evidence the project has that the monitor is doing
something real rather than restating firing rate.

### Caveats

- AUC pools windows, so episodes contribute unequally and windows within an
  episode are correlated. The p-values are therefore not to be read as
  independent evidence; the effect size is the number that matters.
- The early window is defined by the crossing time, which is itself measured, so
  a noisy crossing shifts the boundary. Late AUC (0.81–0.82) is reported beside
  it as the sanity check that damage is easier to see than to anticipate.
- `NONE` episodes that "crossed" score **below** chance (0.36–0.47). These are
  performance excursions with no fault behind them. Small in number, but they are
  a reminder that the performance threshold itself has a false-positive rate.
- Two participants. Replication across two is much better than one, and is still
  two.

**Reproduce:** `python3 scripts/26_achievability.py`

---

## 28 August 2026 — A correction, and the tradeoff made precise

### The correction

The previous entry reported that **15 of 36 configurations could not find a
usable operating point.** That was wrong, and it was a bug in this harness rather
than a property of the detectors.

`THRESHOLD_GRID` stopped at **59**. Observed scores reach **300**
(`decoder_guard`) and **3200** (`distribution_shift`). So "no operating point
exists" actually meant "none exists below a number I chose arbitrarily", and it
was presented as the former.

With the grid spanning the range the scores occupy — fine steps below 10,
log-spaced to 1e4 above — **47 of 48 configurations find an operating point.**
`reports/BENCHMARK_SUMMARY.md` carries the correction inline rather than quietly
displaying different numbers.

**What the correction does not touch, checked rather than assumed:** neither the
silence gate nor the achievability AUCs reference a threshold anywhere in the
code (verified by grep, recorded here). Those results stand exactly as reported.

### The corrected headline

| | count | of 48 |
|---|---|---|
| Found any operating point | 47 | 98% |
| **Positive** median lead time | 10 | 21% |
| Met the false-alarm budget (≤0.1/h) | 3 | 6% |
| **Passed the silence gate** | **0** | **0%** |
| **Passed all five gates** | **0** | **0%** |

The headline is unchanged: nothing passes. What changed is that the failure is
now cleanly attributable to the silence gate rather than partly to an artefact
of my own search.

### The tradeoff, now precise — and a trap in the table

One configuration **meets the false-alarm budget with a positive lead time**:
T5, recent-normal baseline, trailing transform, robust dispersion — **+115 s at
0.075 false alarms per hour.**

It detected **1 fault out of 219.**

That is not a fast detector. It is a near-silent one that happened to fire early
once, and in a table of lead times it would read as the best result in the
project. The summary now marks any lead time computed from fewer than 5% of fault
episodes with a warning symbol, and reports detection rate as its own column,
because the two are otherwise indistinguishable at a glance.

Stated as a rule, which is the actual finding:

> **Across the whole grid a configuration either detects a meaningful share of
> faults and false-alarms far past budget, or meets budget and barely fires at
> all. There is no middle of this curve in the data as it stands.**

T11's best-detecting configurations sit at 275–284 detections out of 586 — but at
15–20 false alarms per hour, 150–200× over budget. The two ends of the curve are
both useless, in opposite directions.

### Why this is consistent with the achievability result rather than contradicting it

The information is present (AUC 0.69–0.71). The curve above is what happens when
information of that strength is pushed through a single global threshold: an AUC
near 0.7 simply does not support a 0.1/h operating point at useful sensitivity.
The two findings agree, and together they say what the next engineering step must
be — **not a better feature, but a decision rule that does not reduce to one
threshold on one number.**

### A fourth transform, and it does not rescue anything

`prez` — express each window in units of the episode's own pre-onset spread —
was added because the achievability result located the failure in the
score-to-warning step, and an absolute threshold against a per-episode-varying
scale is one concrete reason that step fails. It raises detection sharply
(284/586 on T11, the highest in the grid) and raises false alarms with it
(20.3/h). It is reported alongside the others, not instead of them.

---

## 28 August 2026 — A prediction recorded in advance, and falsified

### The diagnosis was right

`decoder_guard` reports the **largest** of its four components as the risk.
Measuring which component gets named, healthy versus during the early-warning
window on T11:

| Component | Healthy | During fault | Ratio |
|---|---|---|---|
| **`profile`** | **40.6%** | **5.4%** | **0.13** |
| `silence` | 7.8% | 13.6% | 1.75 |
| `dispersion` | 33.8% | 56.0% | 1.66 |
| `level` | 17.9% | 25.0% | 1.40 |

A high `profile` reading is evidence **against** a fault. It is the signature of
ordinary drift — which is precisely what a residual catch-all component should
absorb — and the `max` rule scores it as risk anyway. That finding stands.

### The fix, and the trap deliberately avoided

The obvious move is to down-weight `profile` using that table. **That was not
done.** Those numbers come from fault labels, and hand-weighting with them would
quietly convert a one-class detector into a supervised one whose validation stops
meaning anything.

Instead the four components were modelled **jointly** on healthy data alone —
mean and covariance of the log-compressed 4-vector, then Mahalanobis distance.
Healthy drift has a characteristic joint signature, so the model should learn it
as normal without ever seeing a fault.

### The prediction, written down before the results existed

`research/DETECTOR_V2_RECORD.json`, committed at `9c1279e` while both harness
runs were still in flight and the results files untouched:

> *"Modelling the four components jointly, rather than taking their maximum, will
> reduce the false-alarm rate at matched detection, because healthy drift has a
> characteristic joint signature that a max rule cannot represent."*

Falsification criterion, recorded at the same time: *no reduction in false alarms
at matched detection, or a silence gate no better than v1.*

### The result on T5: falsified

| | Detection | False alarms | Silence gate |
|---|---|---|---|
| `decoder_guard` v1 | 6/219 | **3** (0.225/h) | 100% fail |
| `decoder_guard_joint` | 6/219 | **5** (0.376/h) | 98.7% fail |

Detection is **exactly** matched at 6/219, and false alarms went **up**, 3 to 5.
The silence gate moved from 100% to 98.7% of healthy episodes trending, which is
not an improvement in any meaningful sense.

Both halves of the falsification criterion are met on this participant. The
prediction is wrong, and it is recorded as wrong.

### Why it is worth having done anyway

The diagnosis and the remedy are separable, and only the remedy failed. It is
still true that `profile` fires overwhelmingly on healthy record and rarely on
faults. What is now known, and was not before, is that **a joint Gaussian model
of the four components does not capture that structure well enough to exploit
it** — plausibly because with local re-baselining the joint covariance is
estimated from roughly 25 pre-onset windows, or because the healthy-drift
signature is not stable enough from episode to episode to be modelled as a fixed
shape.

That is a more specific negative than "it didn't work", and it points somewhere:
the useful information is in *which* component fires rather than in the joint
geometry of all four, and exploiting that without using labels is the open
problem.

### T11 returned, and it says the opposite

| T11 | Detection | False alarms | Silence gate |
|---|---|---|---|
| `decoder_guard` v1 | 143/586 | 69 (3.407/h) | 98.1% fail |
| `decoder_guard_joint` | **177/586** | **62 (3.061/h)** | 97.4% fail |

On T11 the joint model **detects more faults *and* raises fewer false alarms**.
That is dominance on both axes at its own operating point, which is a stronger
result than the prediction asked for — the prediction only claimed a reduction at
*matched* detection, and this beats it without needing the match.

### The verdict: it does not replicate, so it is not adopted

| | Prediction | Outcome |
|---|---|---|
| **T11** | fewer false alarms at matched detection | **Satisfied, and exceeded** — dominates on both axes |
| **T5** | fewer false alarms at matched detection | **Falsified** — detection exactly matched, false alarms rose 3 → 5 |

**A change that helps one participant and hurts the other is not an improvement,
and `decoder_guard_joint` is therefore not promoted over v1.** Both are kept and
both are reported. Neither passes the silence gate — 97.4% and 98.7% of healthy
episodes still trend — so the headline is untouched either way.

### This is the project's central limitation showing itself again

T5 and T11 disagreed in sign in Phase 1–2. They disagree again here. That is now
a consistent, replicated property of this dataset rather than an oddity of one
analysis, and it is the strongest argument in the project for why **n = 2 is not
enough** and why a third participant is the single most valuable thing that could
be added.

It also means any "improvement" measured on one participant in this dataset
should be treated as unproven until it is shown on the other. That rule is cheap
to state now and would have been expensive to learn later.

### What survives from this episode

1. **The diagnosis**, which is unaffected: `profile` fires 40.6% on healthy
   record and 5.4% during faults. The `max` rule scores drift as risk.
2. **A more specific negative**: a joint Gaussian over the four components
   captures that structure well enough to help on one participant and not the
   other, which places it firmly in "not robust" rather than "wrong".
3. **A method rule**, earned rather than assumed: single-participant improvements
   in this dataset do not count.
4. **A worked example of the full loop** — measure a mechanism, predict, record
   the prediction with a checksum before the results exist, run, report the
   split honestly, and decline to adopt the change.

---

## 28 August 2026 — Attempting a third participant, and what blocks it

### Why this was attempted

The T11/T5 disagreement on the joint detector makes **a third participant the
single most valuable addition available to this project** — more valuable than a
better detector, because with n = 2 an improvement cannot be told from noise.

### What was found

Dryad's **metadata** API is readable without credentials. Two candidates, sizes
confirmed from the live API rather than guessed:

| Deposit | Size | Value |
|---|---|---|
| **Card et al. 2024 — T15, speech neuroprosthesis** `10.5061/dryad.dncjsxm85` | 11.6 GB | **A genuine third participant.** 256 electrodes, 45 sessions Aug 2023 – Apr 2025, a completely different task. Different implant, different task, different feature dimensionality — exactly the generality test the design calls for. |
| Fan et al. 2023 — T5, one year `10.5061/dryad.hqbzkh1p6` | 3.6 GB | Same participant as the existing T5, but **self-recalibrating by design**. A contrast condition, not a new case. |

The T15 neural data is a single 11.05 GB zip and cannot be subset. There are two
small pickles (57.8 MB and 1.1 MB) that were worth probing first.

### What blocks it

**Downloads require OAuth credentials, which did not survive the container
restart.** Both routes were tried and both are closed:

- `api/v2/files/{id}/download` → **HTTP 401**
- `downloads/file_stream/{id}` → HTTP 200 but returns the **anti-bot challenge
  page**, not the file. This is the same Anubis challenge documented in
  `DATASET_README.md` §7 for the primary dataset, and `scripts/01` already
  rejects an HTML doctype for exactly this reason.

No attempt was made to work around the challenge. It is there deliberately, and
Dryad publishes an authenticated API that is the correct route.

### What was done instead

`scripts/01_download_dataset.py` now takes `--doi`, so once
`DRYAD_CLIENT_ID` and `DRYAD_CLIENT_SECRET` are present in the environment, a
third participant is one command:

    python3 scripts/01_download_dataset.py --doi 10.5061/dryad.dncjsxm85

The candidate DOIs and the reasoning above are recorded in the flag's help text,
so the option does not need this log entry to be usable.

### Honest cost estimate before anyone commits to it

- **11.6 GB download**, plus unzip. Free disk was 29 GB at the time of writing,
  so it fits, but not with room to spare.
- **A new loader.** T15's format is unrelated to the `.mat` structure the current
  loader handles, so `scripts/03` will not read it.
- **No cursor task**, therefore no angular error and no reference decoder. Lead
  time as currently defined would not be computable.

**But the silence gate needs none of that.** It requires only healthy neural
recordings and the monitor, and it is the gate every configuration currently
fails. Running it on a third participant with a different implant and a different
task would establish whether that failure is a property of *these two arrays* or
of *the approach*. Those are very different conclusions and the test is cheap
once the data is loadable.

That is the recommended next experiment, and it is now blocked only on
credentials.

---

## 28 August 2026 — The decision rule is not the bottleneck, and here is what is

### A correction to the previous entry

The achievability analysis measured AUC 0.69–0.71 in the early-warning window and
I concluded from it that **"the failure is in the machinery that turns scores
into warnings — a fixable engineering problem."**

**That was wrong.** Testing it refutes it.

### Comparing decision rules by their whole curve, not one operating point

Three rules, sweeping the free parameter and plotting detection against false
alarms — the only honest comparison, because a single operating point can hide
behind a favourable threshold:

- **threshold** — the existing rule
- **CUSUM** — accumulate excess evidence over time, alarm on the total. The
  textbook answer to weak per-sample evidence about a change that persists. Its
  slack `k` is estimated causally per episode rather than searched, so both
  rules expose exactly **one** searched parameter and the comparison is like for
  like.
- **CUSUM + specificity gate** — suppress a warning while the monitor's own
  named cause is `profile`, the residual catch-all.

**Detection achievable inside the false-alarm budget:**

| Rule | T11 | T5 |
|---|---|---|
| threshold | 0.0% | 0.8% |
| cusum | 0.0% | 0.3% |
| cusum+spec | 0.0% | 0.3% |

The rule makes no difference. All three are at zero.

A caution learned here: at its chosen operating point CUSUM detects **221** faults
to the threshold rule's **143**, but shows a *later* median lead time. That looks
like a loss and is not — the extra 78 detections are cases the other rule missed
entirely, and they are the hard, late ones. Adding hard cases drags a median
down. **Single-point comparisons of detectors are actively misleading**; the
curve is the only fair view.

### What the bottleneck actually is — arithmetic, not effort

The budget is 0.1 false alarms **per hour**. The monitor decides every **5
seconds** — 720 decisions an hour.

| | T11 | T5 |
|---|---|---|
| Healthy windows in test | 17,014 | 17,337 |
| Alarms the budget permits | 2.4 | 2.4 |
| **Required per-window false-positive rate** | **1.4 × 10⁻⁴** | 1.4 × 10⁻⁴ |
| Observed per-window AUC | 0.693 | 0.707 |
| **Detection achievable there** | **0.18%** | **0.03%** |
| **AUC needed for 80% detection there** | **0.9992** | 0.9992 |

An AUC of 0.999 is not a detector needing tuning; it is a different measurement
problem. No decision rule closes a gap from 0.70 to 0.9992. **The budget, as
applied, demands near-perfect discrimination on every one of 720 decisions an
hour** — a multiple-comparisons burden, not a detector failure.

### The operating point was mis-specified, and this is why that claim is not a dodge

Relaxing a target after failing to meet it is the standard way to manufacture a
success, so the reasoning matters more than the conclusion.

The argument is **not** that 0.1/h was too strict. As a constraint on an *alarm*
it is sensible — more than one spurious alert per ten hours trains a user to
ignore it. **The error is that a per-hour alarm budget and a per-5-second
decision rate are different quantities, and the design conflated them.** The
per-hour figure is unchanged. What changes is how many decisions it is divided
among.

A real monitor does not re-decide every 5 seconds. *"Should this session be
flagged for a recalibration check?"* is a once-per-session question.

### The same detector, judged once per session

| | T11 | T5 |
|---|---|---|
| Session-level AUC | 0.673 | **0.742** |
| Detection at 10% false-flag rate | 14.4% | **30.4%** |
| Detection at 5% false-flag rate | 8.5% | 17.0% |

Aggregation is **not** the rescue either — it helps T5 and slightly hurts T11, so
the two-participant disagreement appears here too. But it moves the problem from
*impossible* to *hard*.

### The design target that follows

To flag 80% of degrading sessions while wrongly flagging 10% of healthy ones
requires a session-level AUC of about **0.93**. The monitor achieves **0.67–0.74**.

That is a specific, quotable gap. It is the difference between *"this cannot
work"* and *"this needs a measurement about this much better"* — and only the
second is a research programme.

### The headline is unchanged

**On this data, at the operating point the design specified, no configuration
works.** That stands. What is added is *why*, in arithmetic, and what number a
future attempt has to beat.

---

## 28 August 2026 — One measurement per session: the finding that explains everything else

### The puzzle

Per-window AUC is 0.693 (T11). A session holds ~55 windows. If those were
independent, aggregating them would raise discriminability by roughly √55.
Session-level AUC is **0.673** — slightly *worse*.

Which of two explanations holds decides the entire next direction, so it was
measured rather than guessed.

### The measurement

| Participant | Windows/session | Lag-1 autocorrelation | **Effective independent samples** |
|---|---|---|---|
| T11 | 55 | **0.995** | **0.1** |
| T5 | 42 | **0.980** | **0.4** |

**A session does not contain 55 measurements. It contains one measurement taken
55 times.** Consecutive windows are almost perfectly correlated, so the effective
sample size per session is *less than one*.

Confirmed independently by trying six aggregators — none beats the median, and
the ones that lean on the tail are near chance:

| Aggregator | T11 | T5 |
|---|---|---|
| median | 0.684 | 0.736 |
| mean | 0.589 | 0.670 |
| 90th percentile | 0.469 | 0.510 |
| max | 0.457 | 0.487 |
| fraction above own median | 0.436 | 0.322 |

### This is the unifying explanation

Every negative result in this project follows from it:

- **Why CUSUM did not help.** Accumulating evidence works when samples are
  independent. Accumulating 55 copies of the same measurement adds nothing.
- **Why longer windows or more windows are a dead end.** There is no √N to
  collect; N is already 1.
- **Why the silence gate always fails.** The risk score is a slowly-varying
  quantity whose consecutive values are 99.5% correlated. A series like that
  *is* a trend — testing it for a trend will almost always find one.
- **Why aggregation could never rescue the operating point.**

### A correction to my own bound, which does not change the verdict

The previous entry computed the required false-positive rate treating each
5-second window as an independent opportunity to false-alarm. Given r = 0.995
that is wrong: healthy *episodes*, not windows, are the independent unit.
Recomputed properly:

| | T11 | T5 |
|---|---|---|
| Independent healthy units | 309 sessions | 408 sessions |
| Budget permits | 2.4 flags | 2.4 flags |
| Required per-session false-flag rate | 0.76% | 0.59% |
| Session AUC | 0.673 | 0.742 |
| **Detection achievable there** | **0.9%** | **1.8%** |
| **AUC needed for 80% detection** | **0.990** | **0.991** |

The window-based version said 0.18% detection and AUC 0.9992; the corrected
version says 0.9% and 0.990. **Rigorously different, practically identical.**
The verdict is unchanged, and the correction is recorded because the first
calculation was wrong even though it pointed the same way.

### What this rules in and out

**Ruled out**, on evidence rather than preference:

- Better decision rules (measured: all at 0% inside budget)
- Longer or more windows (there is no independent information to average)
- Better session-level aggregators (six tried; none beats a plain median)

**Ruled in**, as the only remaining direction: **a fundamentally better
measurement.** Different features, not more processing of these ones. The
current features are per-channel mean activity in a 30-second window; the
untried directions are per-channel variability, cross-channel covariance
structure, and spectral content.

### The honest position on stopping here

The project now has a complete, quantitative account: a benchmark, a test
battery, a replicated demonstration that the monitor beats the trivial
comparator, one clean positive (task changes are not mistaken for faults), and a
negative result whose cause is measured to three decimal places with a specific
target attached — **AUC 0.99 needed, 0.67–0.74 achieved, and the reason no
amount of averaging closes it.**

Chasing new features from here is open-ended and carries a real risk of fishing:
with two participants who disagree, any feature that helps one can be found by
trying enough of them. **That work should be preregistered before it is run**,
in the same way the Phase 1–2 analysis was, rather than begun opportunistically.

---

## 28 August 2026 — The live demonstration

### What was built

The project's stated deliverable has always been *"a program that runs live"* and
a demonstration a judge can watch. That existed as a description and not as a
thing. It now exists: `reports/monitor_demo.html`, generated from
`scripts/30_export_demo.py`.

It replays three real episodes through the real monitor at its real threshold —
recorded neural data, the frozen decoder, onsets from the locked injection plan.
Nothing is staged or reconstructed.

### The design decision that mattered

The obvious demo replays a fault, shows the state chip turn amber before
performance collapses, and stops. **That demo would be dishonest.** This project
measured that at this operating point the monitor catches 143 of 586 faults and
raises 3.41 false alarms per hour against a 0.1/h budget. A viewer shown only a
success would leave with a false impression of a system that does not work.

So the demo shows **three** episodes, and the viewer picks between them:

| Shown as | What it is |
|---|---|
| **Caught** | A channel-dropout fault the monitor reports. What working looks like. |
| **Missed** | A real rate-loss fault it never reports. The common case. |
| **False alarm** | A healthy recording it alarms on anyway. |

Same monitor, same threshold, same participant. **The ratio is not a
presentation choice** — it is what the measurement found, and the page says so.

### A selection bug worth recording

The first version chose episodes by a rule that sounded reasonable — risk rising
threefold above the episode's own pre-onset baseline. It selected three episodes
that **never came within a factor of five of the actual WARN threshold of 50.5**,
so the "caught" case was not caught and the "false alarm" case raised no alarm.
The demo would have shown three flat traces while claiming to show a detection.

Fixed by selecting against the operating point the benchmark actually used, read
from `harness_summary_local.json` rather than restated. The chosen episodes now
are: EP00019 (fires at window 46, onset 28), EP00003 (never fires), EP00182
(healthy, fires at window 21).

**The lesson generalises:** a plausible-sounding proxy for "the detector fired"
is not the same as the detector firing, and only the real threshold settles it.

### Why this is worth having beyond the demo

It is the first artefact in the project that shows the monitor *operating* rather
than being *scored*. A table of AUCs does not convey that the risk score sits
quietly at 0.1 and then climbs to 288 within a few windows, or that the named
cause switches from `dispersion` to `silence` as channels start dropping. Those
are properties of the system that the summary statistics flatten.

---

## 28 August 2026 — Checking that the documents still match the data

### Why this was needed

This project asserts "reproducible" throughout, and that word is cheap. Across
sixty-odd commits a number quoted in a report and the file it came from can drift
apart in three ways, none dishonest and all corrosive:

- an analysis is re-run with a fix, and prose written earlier still quotes the
  old figure;
- a number is copied between documents by hand and a digit changes;
- a claim is written from memory of a run rather than from its output.

**Phase 3 already produced one instance** — 15 of 36 configurations were
described as having no operating point, a figure that came from a search bounded
at 59. So this is a demonstrated failure mode in this repository, not a
hypothetical one.

### What was built

`scripts/31_verify_claims.py` recomputes twelve headline figures from
`data/processed/` and compares each against the number written in the documents:
both decoders and their measured chance levels, the operating point, the
false-alarm rate, three AUCs, both autocorrelations, the task-change separation,
and the count of configurations passing all five gates.

**All twelve match.** The largest discrepancy is rounding — 54.554 quoted as
54.6.

A mismatch is treated as a *finding*, not a crash: it means a document needs
updating or a number needs re-deriving, and the script names which document to
look at. Referenced from the README, to be run before quoting any figure in a
poster, paper or application.

### The README was badly out of date

It still stated the **abandoned** early-warning-signal question as the research
question, and described the project's status as "research planning and
foundational skill development." That is the first thing anyone opening the
repository sees — a judge, a sponsor, or a future session picking this up cold.

Rewritten to state the actual result, point at the five documents worth reading,
give the reproduction commands in dependency order, and put the
**no-human-participants statement and the terminology note at the very top**,
before anything else, where a reviewer cannot miss them.

---

## 1 September 2026 — Rendering the demo caught two things, one of them serious

### Looking at the output, which I had skipped

The demo was published without ever viewing the rendered page. Rendering it
headless and looking at it found two problems, and the second is a genuine
overclaim.

### 1. The page opened on two empty charts

It loaded at window 0, so a viewer arrived at blank panels and had to work out to
press play before anything appeared. Fixed: the full series now draws faintly and
the played portion draws solid, so the page is informative on arrival. Panel
titles and units were added — previously the only way to tell the traces apart
was the legend.

### 2. The "caught" tab asserted something false

The tab read *"A fault the monitor reports **before** performance collapses."*

The episode behind it warned **35 seconds after** performance had already crossed
the degradation threshold.

Checking the whole distribution rather than that one case:

| Of the 132 faults `decoder_guard` detects on T11 | |
|---|---|
| Warned **before** performance dropped | 63 (48%) |
| Warned **after** — confirmation, not warning | 69 (52%) |
| **Median lead time** | **0 s** |
| Range | −155 s to +135 s |

**Detecting a fault and warning about it early are different things here, and the
difference is close to a coin flip.** A single "caught" tab cannot express that,
and the label I wrote asserted the favourable half as though it were the whole.

Fixed by showing **four** episodes with their real frequencies: *warned early*
(48%), *warned late* (52%), *never reported*, *false alarm*. The page now states
the median lead of 0 s, and says outright that an earlier version made the claim
and what was wrong with it.

This is the failure mode the whole project has been guarding against, appearing
on its most public artefact. It was caught by looking at the thing rather than
by trusting the code that produced it.

### 3. A windowing subtlety this exposed, which affects the benchmark itself

Watching the risk curve leave the floor slightly *before* the injection marker
prompted a check. Windows are 30 s long and step every 5 s, so **six windows
that start before the onset still span it** and contain post-fault data.

The typical episode has 25 pre-onset windows, so **about 24% of the "healthy"
reference used for re-baselining is contaminated with fault data.**

Direction of the bias, which matters: the contaminated reference is pulled
*toward* the fault, which makes the fault look less anomalous and **reduces
sensitivity**. The error is therefore **conservative** — it works against
detection, not for it. Lead time is a difference between two quantities measured
on the same windowing, so the bias largely cancels there.

**Not corrected in the current results**, because doing so means re-running the
whole benchmark, and it would move numbers in the direction of slightly better
detection rather than changing any conclusion. Recorded here and in
`reports/PHASE3_REPORT.md` limitations as a defect to fix in the next full run:
the reference should use only windows that *end* before the onset
(`start + window <= onset_bin`), not merely start before it.

---

## 1 September 2026 — The feature study: the prediction held, and the null result has structure

### The prediction, and the outcome

Before running it I put on record that I expected no family to clear the bar.
**That held.** The frozen criterion — +0.05 session-level AUC over
`decoder_guard` v1, **on both participants in the same direction** — is met by
none of the four.

| Family | T11 Δ | T5 Δ | Verdict |
|---|---|---|---|
| F1 variability | +0.004 | −0.075 | no improvement on either |
| F2 covariance | −0.043 | −0.137 | no improvement on either |
| **F3 spectral** | **+0.078** | **−0.186** | **null — helped T11 only** |
| F4 counts | +0.003 | −0.212 | no improvement on either |

### F3 is exactly the trap the preregistration was written to catch

Spectral content **cleared the bar on T11** (+0.078) and **failed badly on T5**
(−0.186). Had this project had only one participant — or had the both-participants
rule been written after seeing this table rather than before — F3 would have been
reported as the feature that worked.

The rule was frozen at commit `0950c04` with a checksum, and it says a family
helping one participant is a **null result, not a partial success**. So F3 is a
null result. That is the rule doing precisely the job it was written for, on the
one occasion it mattered.

### But the null has structure, and the structure is informative

**This part is post-hoc** — computed after seeing that nothing passed — and is
labelled as such in the report. It is included because it changes what the null
*means*, not because it rescues it.

The frozen criterion compares each family against `decoder_guard` v1, which uses
its own four-component scorer, while the families use a generic one. So a family
could be losing to the **scorer** rather than to the features. `F0` — the current
features through the generic scorer — settles it:

| Family vs the matched control | T11 | T5 | Both ≥ +0.05 |
|---|---|---|---|
| **F1 variability** | **+0.106** | **+0.158** | **yes** |
| **F2 covariance** | **+0.059** | **+0.095** | **yes** |
| F3 spectral | +0.180 | +0.047 | no |
| F4 counts | +0.105 | +0.021 | no |

**Two families are genuinely better features than the ones in use**, on both
participants, in the same direction.

And yet nothing passes, because:

> **`decoder_guard` beats its own features under the generic scorer by +0.102
> (T11) and +0.233 (T5). Its advantage is mostly in the four-component
> decomposition, not in the per-channel means it consumes.**

So the honest reading is: **the new features are better features, and that is not
enough** — the gain does not cover what the purpose-built scorer contributes.

### What this rules in and out

**Ruled out:** the four obvious feature families, as drop-in replacements. That
converts *"a better feature is the remaining direction"* into *"the four obvious
better features were named in advance, tried, and are not sufficient"* — a
stronger statement than the open question it replaces.

**Newly indicated:** combining the better features (F1, F2) **with** the
four-component decomposition, rather than substituting one for the other. That is
a new study and would need its own preregistration. It is not run here, because
running it now on the strength of a post-hoc table is exactly the move the freeze
exists to prevent.

**Unchanged:** n = 2, and the participants disagree — visibly, in the F3 row. A
third dataset is still worth more than any feature.

---

## 2 September 2026 — The combination study, and the finding that was hiding behind every null

### The combination study: null, and the frozen criterion held

Three arms, frozen at commit `7234964` before any was computed. The faithfulness
check the study was conditional on passed exactly (Spearman ρ = 1.0000 over 6,637
windows), so the arms genuinely test *the same decomposition over better
features* rather than something merely similar.

| Arm | T11 Δ | T5 Δ | Verdict |
|---|---|---|---|
| C1 decomposition over F1 | −0.034 | +0.020 | no improvement on either |
| C2 decomposition over F2 | +0.030 | −0.124 | no improvement on either |
| C3 over both | −0.047 | +0.017 | no improvement on either |

Nothing clears +0.05 on both. **Better features and a better decomposition were
the two ingredients this project's own results identified, and combining them
does not close the gap either.**

### The pattern behind every null

Something helping one participant and hurting the other has now been recorded
**four separate times**: Phase 1–2, the joint-detector prediction, the feature
study's F3 row, and all three arms above. Recorded four times, it stops being a
limitation and becomes a result worth measuring directly.

So every candidate this project has evaluated on both participants was pooled and
the question asked once, properly.

| | |
|---|---|
| Candidates improving **both** participants | **0 of 7** |
| Moving in the same direction at all | 1 of 7 — and that one moved *down* on both |
| Correlation between the two columns | r = **−0.630** (p = 0.130) |
| Best on T11 (F3, +0.078) | is the **worst** on T5 (−0.186) |
| Best on T5 (C1, +0.020) | is negative on T11 (−0.034) |

### What can and cannot be claimed, stated carefully

**Can:** across seven candidates spanning four feature families and three
decomposition arms, **none improved both participants.** That count needs no
model and no assumption.

**Cannot:** that the correlation is genuinely negative. r = −0.630 looks striking
but p = 0.130 at n = 7, and the candidates are not fully independent — C1 and C3
share a feature family. **The honest reading is *no evidence of positive
transfer*, not *evidence of negative transfer*.** The distinction matters and the
report states it in those words.

### Why this reframes the whole project

Each study on its own said "this candidate did not work". Together they say
something about **the problem** rather than about any candidate:

> **What improves decoder-health monitoring appears to be participant-specific.**

If that holds, the target changes. A monitor would be fitted per participant and
per array, and the question stops being *"which feature is best?"* and becomes
*"how quickly can a monitor be calibrated for a new user?"* — a different and
more tractable problem, and one this dataset could actually address.

It also explains in one sentence why the two-participant limitation has been so
binding throughout: **there was never a shared effect for the second participant
to confirm.**

### The objection, which stands

Two participants cannot establish that generalisation fails in general; they can
only fail to demonstrate it. A third dataset could show that T5 and T11 are
unusually dissimilar and that transfer is ordinary. That is exactly why a third
dataset has been the top recommendation throughout, and this analysis
**strengthens rather than replaces** it.

---

## 2 September 2026 — Calibration efficiency: the first result that is not a null

Scope was fixed in `research/CALIBRATION_STUDY_NOTE.md` before anything ran. The
question came directly out of the transfer analysis: if a monitor has to be
fitted per person anyway, the useful number is **how much healthy data fitting
one costs**. That is within-participant, so the two-participant limitation that
has blocked everything else does not apply to it.

**Result:** about **20 healthy windows — roughly two minutes of ordinary
recording** — and everything after that is free. Going from 20 windows to the
entire healthy record (221 windows on T11, 211 on T5) changes AUC by −0.0059 and
−0.0008 respectively. Both curves are flat, and on both arrays more data is very
slightly *worse*, not better.

Full report: `reports/CALIBRATION_CURVE.md`. Figure:
`reports/figures/14_calibration_curve.png`.

### Two things I checked before believing it

**1. The n = 10 point is a singular fit, and it nearly produced a false headline.**

The guard's `profile` component is a Mahalanobis distance in a K = 10 dimensional
subspace, so a 10-window fit gives a rank-9 covariance that only the 1e-6 ridge
makes invertible. Measured: at n = 10 the smallest eigenvalue is *exactly* the
ridge and the condition number is 1.8×10⁷, against ~2×10² at every other fit
size.

This mattered because n = 10 is the **highest** AUC on T11 (0.670 against 0.648
for the full record). Taken at face value the curve reads "more calibration data
makes the monitor worse" — a striking claim, and false. The point is not a
measurement; it is the one grid point where the distance being computed is not a
distance. It is plotted in a grey band and excluded from every claim.

I want this recorded as a near-miss rather than as a clean catch. The
conditioning check was run because the two participants' curves *disagreed in
direction*, which prompted me to look at the smallest fits. Had both curves
sloped the same way, I might have written the striking version up.

**2. Does "20 windows" actually mean "two minutes"?**

The frozen protocol drew healthy windows at random from the whole record, so they
were scattered across days. Adjacent windows have lag-1 r = 0.995, so 20
scattered windows could plausibly carry far more information than 20 contiguous
ones — in which case quoting minutes would have been false.

So I added a **contiguous draw** (n consecutive windows from one block, which is
what a real commissioning session collects) and reran the grid. The two agree at
matched counts: T11 0.665 contiguous vs 0.654 scattered at n = 20; T5 0.740 vs
0.740 at n = 40. The concern was reasonable and the data did not support it.

This run was **added after seeing the frozen curve**, and the report says so. It
is a check on what a number means, not a search for a better number, and it is
reported whichever way it came out. The frozen scattered protocol stays primary.

### Deviations from the frozen scope, recorded not buried

- The **n = 5 grid point never ran** — the script skips fits under 8 windows.
  Given the conditioning result nothing is lost, but the frozen grid said 5 and
  it is absent.
- The **contiguous draw stops at 40 windows**: no single healthy block has 80
  consecutive windows. That is itself a finding — past ~40 windows, more
  calibration data *necessarily* means pooling across blocks or days.
- The contiguous draw was **not in the frozen scope at all**.

### Why this is the constructive half of every earlier null

A session's healthy record barely varies within itself. That is what lag-1
r = 0.995 says, and it is why aggregating windows never bought the statistical
power detection needed. The flip side is that the 221st healthy window tells the
fit nothing the 20th had not already said.

> **The property that makes this monitor hard to make sensitive is the same
> property that makes it cheap to commission.**

That is one mechanism explaining both a negative and a positive result, which is
a considerably stronger position than a list of things that did not work.

### What it still cannot say

That two minutes suffices for a **new** participant — that is the transfer
question and still needs a third dataset (Card et al. 2024, T15). And that the
monitor is good enough to *use*: AUC 0.65–0.74 is far short of the ~0.99 the
operating-point analysis showed the false-alarm budget demands. This measures how
fast the monitor reaches **its own** ceiling, not where that ceiling sits.

Verifier extended to 23 claims (`scripts/31_verify_claims.py`); all match.

---

## 2 September 2026 — Staleness, and a finding I was not looking for

Scope fixed in `research/STALENESS_STUDY_NOTE.md` before running, including my
prediction that the effect would be small. Full report:
`reports/STALENESS_AND_DAY_VARIANCE.md`.

### What I asked, and what I got instead

**Asked:** does a monitor's calibration go stale as it ages? **Answer: no
measurable effect over 142 days.** Point estimate −0.012 AUC per 100 days on
T11, permutation p = 0.128. Both participants point the same way — the first
direction they have ever agreed on — and neither is significant. My prediction
was right, which is worth recording mainly because it was written down first.

**Got instead:** the day the episodes come from swings same-day AUC from **0.32
to 0.97** across 13 sessions on T11. Three days sit *below chance*, meaning the
risk score runs backwards on those days. Only 26% of that variance is sampling
noise (I² = 0.86, and the model-free check agrees). This is a bigger effect than
anything the feature or combination studies ever moved, and it was invisible in
every pooled analysis because pooling averages it away.

### Three near-misses, in order of how badly each would have gone

**1. A p-value inflated 43-fold by non-independence.** The naive Spearman on the
staleness trend gives p = 0.003, and I would have reported "monitors go stale"
on the strength of it. But the 95 forward day pairs come from only 15 sessions,
so they share source and target days constantly. Permuting *which calendar date
belongs to which session* — preserving the whole dependency structure, destroying
only the time link — gives p = 0.128 (T11) and 0.080 (T5).

This is the project's recurring failure in a new costume. Within a session,
lag-1 r = 0.995 meant treating windows as independent **overstated** the power
available for detection. Here, treating day pairs as independent **understates** a
p-value by more than fortyfold. Same root cause, opposite direction, and both
directions produce a false claim.

**2. An inverse-variance pooled AUC of 0.836 that is an artefact of my own
weighting.** Against an unweighted mean of 0.675, and I was one paragraph away
from writing "the monitor is substantially better than every earlier report
said." AUC is bounded in [0,1], so its sampling variance shrinks toward the
bounds, so 1/se² weighting over-weights exactly the days with the most extreme
AUCs. Measured: Spearman(|AUC−0.5|, se) = −0.913 on T11, with a 31× spread in
weights. Day 800 (AUC 0.974) got 31× the weight of day 702 (AUC 0.456) purely
because near-perfect AUCs have small standard errors. The field is now named
`inverse_variance_pooled_auc_BIASED_DO_NOT_QUOTE` with the reasoning attached.

Cochran's Q uses the same weights, so its p-value is approximate too. The
conclusion does not rest on it — the unweighted comparison agrees.

**3. A fault-mix control that silently measured nothing.** It tested
`e.severity`, which is the numeric magnitude, against the string `"high"` —
always False, so it reported 0.00 on every day and looked like a clean pass. The
categorical field is `severity_label`. After fixing it the control *changed the
conclusion*: on T5 the day-to-day spread tracks fault mix (ρ = 0.886, p = 0.019),
so **T5 cannot corroborate the T11 effect**. On T11 it does not (ρ = 0.05,
p = 0.87) and the effect stands there.

That one is the most uncomfortable, because a control that returns all-zeros
looks exactly like a control that passed.

### A hypothesis I tested and abandoned

The per-day AUCs looked better than the pooled ones, which suggested that mixing
days dilutes the signal — attractive, with an obvious fix. Refuted: holding fit
and episodes identical and varying only within-day vs across-day, pooling costs
**0.003** AUC on T11 and 0.016 on T5, and per-session normalisation recovers
nothing because there was nothing to recover. The apparent gap was near-miss 2
above. Reported because it was tested.

### Where this points

The project has been searching along "which detector, which feature, which
combination", and every answer was null. The day-variance result suggests that
was the wrong axis. The next question is **"what makes day 800 different from
day 783?"** — answerable with the data already downloaded, and never asked
because the pooled framing hid the variation entirely.

Verifier now at 33 claims; all match.

---

## 2 September 2026 — The first preregistered positive result, and it is bad news

Preregistered in `research/DAY_PREDICTOR_PREREGISTRATION.md`: five predictors,
five signs committed in advance, Bonferroni threshold 0.01, all five reported
whatever they showed. Report: `reports/DAY_PREDICTORS.md`.

### The result

**P5 — that day's frozen-decoder error — predicts the monitor's same-day AUC at
ρ = −0.720, p = 0.0055 on T11.** Correct sign, clears the corrected threshold.
T5 agrees in direction and size (ρ = −0.829) but at 6 days cannot clear it
(p = 0.042). The other four predictors are null.

Day 800: decoder error 42.5°, monitor AUC 0.97. Day 783: decoder error 89.3°
(chance is 90.7°), monitor AUC 0.32.

### It had to survive an obvious artefact, and did

The outcome is *itself defined by decoder performance* — the AUC is measured over
the window from fault onset to the moment decoder error crosses the deterioration
threshold. On a day already near chance, episodes might cross immediately, or the
crossed/not-crossed split might shift, and either would depress AUC for reasons
unrelated to the monitor.

I checked every link in that chain and none of them exists on T11: decoder error
vs fraction crossing ρ = −0.30 (p = 0.32); vs early-warning window length
ρ = +0.15 (p = 0.63); window length vs AUC ρ = +0.20 (p = 0.52). The partial
correlation controlling for window length is **−0.773, p = 0.0032** — stronger
than the raw one.

### Why this is worse news than any of the nulls

Every earlier negative result said *"not sensitive enough yet"*, which is the
kind of problem more work can fix. This one says the failures are **correlated
with the condition the monitor exists to detect**:

> The monitor is least reliable exactly when it would be most needed.

On the worst day measured it is *worse than chance* — its risk score ran
backwards, reading lower during faults than during healthy operation. A monitor
whose errors are independent of the hazard can be improved by making it more
sensitive. A monitor whose errors track the hazard cannot.

I want that recorded plainly rather than softened, because it is the single most
consequential thing this project has found and it argues against the design as
originally conceived.

### But it also points at the one useful thing this system could do now

If a session's difficulty can be recognised at the time, the monitor can
**abstain** — say "today is a day I cannot be trusted" instead of failing
silently. That is a smaller claim than "early warning of decoder failure".

**Correction, made the same day.** I first wrote that decoder error is
"measurable online and without labels, from the decoder's own output". That is
wrong, and it is the kind of wrong that would have propagated into a design.
The angular error used as P5 is measured against the *intended* direction, which
is known here only because these are recorded task blocks with logged targets.
In free use there is no target, so it cannot be computed at all — it is available
during periodic assessment blocks, not continuously.

So abstention rests on a question I had skipped: **is there a label-free signal
that stands in for decoder error?** Tested next rather than assumed.

### The predictor that came out backwards

P4 (within-day drift) was predicted **negative** and came out **+0.582**. It does
not clear the threshold so nothing is claimed, but the sign was committed in
advance and is reported as it fell. This is the value of writing signs down: had
I not, I could have narrated a mechanism for either direction after the fact.

### Honest limits

13 days, one participant confirmed. The preregistration fixed the power limit
before looking — at n = 13, |ρ| must reach ~0.68 — so P5 at −0.720 is *the only
size of effect this design could have found*, and the four nulls mean
underpowered rather than absent. And it is correlational: a common cause (a
session whose recording is simply messier) is at least as likely, and is in fact
the mechanism that was predicted.

Verifier now at 38 claims; all match.

---

## 2–3 September 2026 — Abstention: not supported, and one statistic that explains the whole project

Scope fixed in `research/ABSTENTION_NOTE.md` before running, including the
admission that **no sign was predicted** for the four candidates. Report:
`reports/ABSTENTION.md`.

### The answer is no

Four label-free signals — computed from the decoded velocity stream with no
target, no intent, no label — were tested in two stages: do they stand in for
decoder error, and do they predict whether the monitor will work that day?

**Nothing passes stage 2 on either participant.** No label-free signal predicts
the monitor's per-day AUC, which is the only thing an abstention rule needs.

The scope note said in advance that a null means *"abstention is an untested
proposal, not a capability"*, and that is what is reported.

### The statistic worth keeping

L4 — mean output speed — tracks decoder error on **both** participants and clears
the corrected threshold on **both**: ρ = +0.681 (p = 0.010) on T11 and
ρ = −0.943 (p = 0.005) on T5.

**The signs are opposite.** Faster decoded output means *worse* decoding on T11
and *better* decoding on T5.

This is the strongest cross-participant agreement anywhere in this project, and
it is a contradiction. Any threshold that abstains correctly on one array
abstains backwards on the other. The transfer analysis inferred
participant-specificity from seven candidates failing to replicate; this shows it
in a single number, with both participants individually significant and pointing
opposite ways.

It is also the clearest justification I have for refusing to predict signs for
L1–L4. Had I guessed either sign, one of these two participants would have
"confirmed" it, and I would have had a result.

### Where the project stands after today

Four studies ran today, three of which changed what I think:

1. **Calibration is cheap** — 20 healthy windows, about two minutes. First
   non-null result.
2. **Fits do not go stale** — no measurable ageing over 142 days, once the
   dependency between day pairs is handled properly (a naive p of 0.003 became
   0.128).
3. **Which day you use it on decides almost everything** — AUC 0.32 to 0.97,
   I² = 0.86, and the low days are the days the decoder is already failing
   (ρ = −0.720, preregistered, survives the artefact challenge).
4. **The monitor cannot tell when to abstain** — no label-free signal predicts
   its own reliability.

Taken together these say something the earlier nulls did not. The problem is not
that the monitor is insufficiently sensitive. It is that **its reliability is
governed by session-level properties it cannot observe, and its failures line up
with the hazard it exists to detect.** That is a structural objection to the
design, and it is the honest headline of the project.

Verifier now at 41 claims; all match.

---

## 3 September 2026 — My prediction was wrong, and the answer is better than either option I offered

Prediction committed in the addendum to
`research/DAY_PREDICTOR_PREREGISTRATION.md` before running. Report:
`reports/DAY_EFFECT_ACROSS_DETECTORS.md`.

### What I predicted and what happened

I predicted the day effect would be **shared by all four detectors** at ρ > 0.7,
and stated the alternative: if decoder-guard were uncorrelated with the
baselines, the problem is a design flaw. I set up a two-way question.

The answer was a third thing. The effect is shared by **exactly two** detectors:

| per-day AUC vs decoder-guard, T11 | ρ | p |
|---|---|---|
| `distribution_shift` | **+0.835** | 0.0004 |
| `robust_dispersion` | +0.247 | 0.42 |
| `mean_activity` | −0.060 | 0.84 |

and the P5 relationship splits the same way: `decoder_guard` −0.720,
`distribution_shift` −0.670, `robust_dispersion` −0.368, `mean_activity` +0.220.

### Why the split is the interesting part

The two that share it model the **multivariate distribution** of activity against
a healthy reference. The two that do not reduce a window to a scalar and have no
distributional reference to lose.

That hands P5 a mechanism it did not have. On a day the decoder handles badly the
*structure* of the activity is atypical — which is what a decoder is sensitive to
and what a distribution-based monitor depends on being stable. **A monitor built
on the same kind of information the decoder uses inherits the decoder's bad
days.** Counting spikes does not, because it never depended on that structure —
but counting spikes is also the detector that cannot see most faults, which is
where this whole project started.

So the tension is now explicit and unresolved: **the property that makes a
detector sensitive enough to be useful is the property that makes it fail when
the decoder fails.**

### The confound I cannot rule out

`mean_activity` and `robust_dispersion` are also the weaker detectors. A detector
whose per-day AUC is largely noise correlates weakly with everything, so their
low correlations might reflect noisiness rather than a different mechanism.
Against that, their per-day AUCs are not flat (`mean_activity` ranges 0.35–0.74).
With 13 days I cannot separate the two readings and I am not claiming I can.

### What it does to the headline

Yesterday's conclusion — that the monitor's failures line up with the hazard it
exists to detect — **stands, but should be read more narrowly**. It is an
objection to *distribution-based* decoder-health monitoring as a class, not to
one implementation. A future attempt cannot escape it by rebuilding decoder-guard
differently while keeping the same kind of healthy reference.

I would rather record that my prediction failed than that it succeeded, because
the failure produced a mechanism and a success would only have produced a
confirmation.

Verifier now at 44 claims; all match.

### Plain-language write-up of the five studies

Published as **The Bad-Day Problem** —
<https://claude.ai/code/artifact/3626899e-5714-4a29-861a-5fab36eacf82> — and mirrored
into the repo at `reports/bad_day_problem.html` so the record does not depend on an
external link.

It covers the five studies as the chain they actually were (each question chosen by
what the previous one found), the P5 scatter drawn from the real per-day numbers, the
detector-family split, and the three near-misses. The older
`reports/project_guide.html` still holds — it explains the ground-truth argument and
the fault injector from scratch, which has not changed — but its conclusion predates
all of this, and the new page is where the current headline lives.

---

## 3 September 2026 — I tried to break my own headline. It bent, and I had to retract half of it.

Predictions committed in `research/CEILING_CHALLENGE_NOTE.md` before running,
including that **I expected to find the confound**. Report:
`reports/CEILING_CHALLENGE.md`.

### Why I went looking

Yesterday's P5 result — the monitor fails on days the decoder is already failing
— had survived one artefact challenge. Re-reading the harness I found a second,
more dangerous one that I had missed. An episode counts as deteriorating when its
error exceeds **its own pre-onset baseline + 10°**. Chance on T11 is 90.7°. Day
783's baseline is 87.5°. A fault there has about three degrees of headroom before
the metric saturates.

If faults do less measurable damage on bad days, the ground truth is weaker
there, every detector scores lower, and P5 stops being a statement about the
monitor and becomes one about the measuring instrument.

### The ceiling is real, and it is worse than I guessed

Baseline vs the damage injected faults actually achieved: **ρ = −0.747,
p = 0.0033**. On day 665 (baseline 44.9°) a fault moves the error by +19.8°. On
day 783 (baseline 87.5°) it moves it by **+0.4°**.

That is a genuine limitation of the fault-injection corpus and it stands on its
own, whatever it does to P5: **on high-baseline sessions the ground truth is
nearly degenerate**, because a decoder already at chance cannot be made much
worse in a way this metric can see.

### But it does not explain P5, and two of my three predictions were wrong

- damage vs decoder error, predicted negative → **−0.632, correct**
- damage vs monitor AUC, predicted positive → **+0.181, p = 0.55, wrong**
- P5 after controlling for damage, predicted to weaken → **strengthened**,
  −0.720 → −0.794, p = 0.002, **wrong**

Weaker faults are not what makes the monitor fail on bad days.

### Then day 783 produced a contradiction I had to chase

Median achieved damage +0.4°, yet **78% of its episodes counted as crossing** —
which requires +10°. Both cannot be true unless the crossings are noise.

So I measured how often the +10° threshold is cleared **in the pre-onset windows,
where no fault exists by construction**. It runs from 0.3% on day 675 to
**19.9% on day 783**. One pre-onset window in five clears the deterioration
threshold with nothing wrong at all.

### And that is where I had to retract

That trace noise predicts monitor accuracy **exactly as well as decoder error
does** — both ρ = −0.720, p = 0.0055 — and the two correlate with each other at
ρ = +0.813.

I started writing "trace noise is the real explanation." Then I ran the partial
correlations both ways:

| | ρ | p |
|---|---|---|
| decoder error → AUC, controlling for trace noise | −0.333 | 0.29 |
| trace noise → AUC, controlling for decoder error | −0.333 | 0.29 |

**Identical in both directions.** That is collinearity, not mediation. At 13 days
with predictors correlating at 0.81 this design cannot separate them, and the
symmetry is what stopped me claiming it could. Had I only run the first partial I
would have published "the real cause is noise" with as much confidence as I had
published "the real cause is decoder error" the day before — and both would have
been the same unfounded claim pointing at different words.

### What I changed

- `reports/DAY_PREDICTORS.md` now carries a **partial retraction** at the top of
  its interpretation section. The finding stands; every "because" in it is marked
  unestablished.
- The README headline row is reworded to state the association without the
  mechanism.
- The ground-truth contamination is recorded: spurious crossings correlate with
  monitor AUC at ρ = −0.665, so part of the day-to-day spread is labels rather
  than detection. Not all of it — controlling for it leaves −0.613, p = 0.034.

### What still stands

The monitor's per-day accuracy is strongly predicted by how badly the decoder is
doing that day, and that has now survived **three** separate challenges: short
early-warning windows, a shifted crossed/not-crossed split, and the achievable-
damage ceiling. Day 800: 42.5°, AUC 0.97. Day 783: 89.3°, AUC 0.32. That is what
a user would experience and it has not moved.

What is gone is my explanation of why.

### One honest note about provenance

The ceiling and damage measures were preregistered. **The trace-noise measure was
not** — it was added mid-study once the damage result explained nothing and the
day-783 contradiction needed resolving. It is a control variable rather than an
outcome, and adding a control that weakens my own finding is the conservative
direction, but it was not in the note and the report says so rather than implying
otherwise.

Verifier now at 50 claims; all match.

---

## 3 September 2026 — The corpus is blind on exactly the days that matter

Predictions committed in the addendum to `research/CEILING_CHALLENGE_NOTE.md`
before running. Report: `reports/UNAMBIGUOUS_EPISODES.md`.

### The test

Keep only faulted episodes where the fault demonstrably did real damage — ≥ 10°,
the crossing rule's own threshold — so the ground truth is unambiguous whatever
the day's noise. Then ask whether the bad-day effect is still there.

### The answer is neither yes nor no

**6 of 13 T11 days cannot be scored at all**, and 5 of 6 T5 days. On day 783 — the
worst day the monitor had, and therefore the single most important day to
understand — **one** of twenty injected faults did damage the metric could
unambiguously see. On day 672, **none** did. And how many episodes a day keeps is
itself predicted by how badly the decoder is doing: ρ = −0.604, p = 0.029.

> The question *"does the monitor really fail on bad days, or do the labels just
> get noisy there?"* is **not answerable with this corpus** — not answered no, but
> unanswerable, because the days where it matters are the days where injected
> faults cannot produce measurable ground truth.

That is a limitation of the experimental design, not of the analysis, and it is
the most consequential thing I have found today.

### What the 7 surviving days say

The correlation drops to ρ = −0.536, p = 0.215. **That is not a refutation.** At
n = 7, |ρ| would need to reach about 0.79 to clear p < 0.05 — the filtering
removed the power along with the ambiguity, and I am not going to read a null out
of a test that could not have found anything.

Suggestive but no more: **day 702 stays bad on clean episodes**, 0.456 → 0.467
across its 12 unambiguous ones. Pure label contamination should have rescued it.
Day 715 improves and day 800 goes to 1.000, so the picture is genuinely mixed.

My predictions scored: "weakens but does not vanish" — partly right, though at
n = 7 losing significance is not the same as weakening. "Worst days lose most of
their episodes" — right, and strongly.

### The constructive part, which is the point

This gives a concrete design fix rather than "collect more data".

The performance metric is **angular error against intended direction, and it
saturates**: chance is 90.7°, so a session already at 87.5° has nowhere left to
go. Every fault injected onto such a session is invisible to the ground truth by
construction. **The corpus was built with a metric that cannot see the failures it
was built to study.**

A corpus meant to study monitoring on bad days needs a performance measure with
dynamic range at the bad end — time-to-target, path efficiency, or a decoded-
trajectory measure would all keep resolving where angle flattens out. That is a
specific, actionable change to the fault-injection design, and it is the strongest
recommendation this project has produced for anyone attempting it next.

### Where the day's work leaves the headline

Three states now, and they should not be blurred together:

1. **Established.** The monitor's per-day accuracy is strongly associated with how
   badly the decoder is doing (ρ = −0.720), through three challenges.
2. **Withdrawn.** Any claim about *which* property of the day causes it. Decoder
   error and trace noise are collinear at 0.813 and indistinguishable at n = 13.
3. **Unanswerable here.** Whether the association reflects failed detection or
   degraded labels. The corpus cannot support the question on the relevant days.

Verifier now at 53 claims; all match.

---

## 3 September 2026 — Checking my own recommendation, and finding the check was broken too

**Exploratory, not preregistered** — and labelled that way in the report,
`reports/WHAT_DECODER_ERROR_MEANS.md`.

### Why

I had just published a recommendation: a future corpus needs a performance measure
with dynamic range at the bad end, because angular error saturates near chance.
That is only right **if the decoder still holds usable signal on those days**. If
it is already at chance there is nothing for a fault to destroy and no metric
helps. So I measured each day against its own shuffled-pairing chance level.

### Two things wrong with my own check

**1. A statistic whose stored name inverted it.** `mannwhitneyu` returns U₁, the
count of pairs where x exceeds y, so U₁/(nm) is P(error **exceeds** chance). I
stored it as `prob_better_than_chance`. A decoder 55° better than chance was
recorded as 0.273 and would have been read as its probability of beating chance.
Both directions are now written out so it cannot be misread again.

**2. A per-day chance level that is not what it looks like.** Shuffled chance came
out between **47.7° and 102.7°**, where a chance level should sit near 90°. The
cause is task geometry: if a day's intended movements all point similarly,
shuffling barely changes anything, because pointing the popular way already scores
well.

Measured: **sessions differ by a factor of fifty in directional concentration**
(0.013 on day 675, 0.679 on day 758). That was not known before today and it
affects every absolute error number in this project.

### The finding that fell out of fixing it

Absolute angular error predicts monitor accuracy at −0.720. **Margin over that
day's own chance does not: +0.264, p = 0.38.**

| | error | beats own chance by | monitor AUC |
|---|---|---|---|
| day 800 | 42.5° | P(better) = 0.531 | **0.974** |
| day 783 | 89.3° | P(better) = 0.533 | **0.319** |

Two days that beat their own chance by *almost identical* margins, with monitor
accuracies of 0.97 and 0.32. Whatever separates them, **it is not how much real
signal the decoder retains.**

So the phrase I have been using — "the monitor fails when the decoder is already
failing" — is not supported in the sense it naturally carries. What is supported
is narrower: the monitor's accuracy tracks the day's *absolute* angular error, a
quantity that mixes decoder quality with how directionally varied the task was.
README amended.

### Where I am stopping this line

Five day-level variables now correlate with monitor accuracy at various strengths:
absolute decoder error (−0.720), trace noise (−0.720), spurious-crossing rate
(−0.665), directional concentration (−0.516), margin over own chance (+0.264).
They are mutually entangled — the first two alone correlate at 0.813 — and there
are **thirteen days**.

**This design can establish that sessions differ enormously and that the
differences track "how well things were going that day". It cannot identify which
property is responsible, and no further re-slicing of thirteen numbers will change
that.** Continuing would be generating explanations rather than testing them, so I
am stopping here rather than finding a sixth variable.

What would settle it: sessions that break the entanglement — a decoder inaccurate
but steady, or noisy but accurate, or a task held at constant directional
difficulty. None exist in this data. A prospective recording could fix the task by
design and separate geometry from decoder health at the source.

### A note on the shape of today

Three of today's studies were attacks on my own results, and each one landed:

1. The ceiling challenge → mechanism **withdrawn** (collinearity).
2. The unambiguous-episode test → the question is **unanswerable** on the days
   that matter.
3. This one → the phrase I was using for the finding is **wrong**, and my own
   check contained two errors before it produced anything.

The association at the centre of it has survived every attack. Everything I built
*around* that association has not.

Verifier now at 56 claims; all match.

---

## 3 September 2026 — "Severity" does not mean the same thing on every session

Prediction committed in addendum 2 of `research/CEILING_CHALLENGE_NOTE.md` before
running. Report: `reports/SEVERITY_LADDER_VALIDITY.md`.

### Why I asked

The ceiling result showed achieved damage running from +19.8° on one session to
+0.4° on another. But every benchmark here treats severity as a **controlled
variable** with three ordered levels, calibrated once, globally. If damage
collapses on some sessions, those labels do not describe three ordered things
everywhere — and that assumption has been load-bearing since the corpus was built.

### The answer, and it replicates

A cell is one session × fault mode; monotone means median damage strictly
increases benign → sub → crossing. Every cell had enough episodes; none were
dropped.

| | T11 | T5 |
|---|---|---|
| Monotone / measured | 34 / 60 | 16 / 24 |
| **Monotone fraction** | **0.567** | **0.667** |
| ρ, baseline error vs monotone fraction | **−0.677** (p = 0.0055) | **−0.926** (p = 0.0080) |

**Both participants, same sign, both significant.** That has not happened before
in this project — every previous cross-participant test either disagreed or was
underpowered. It is the most robust finding here, and it is a finding about the
corpus rather than about any detector.

### Prediction scored

**Right on the substance**: the ladder holds on low-baseline sessions (days 665,
658, 692 are monotone in all four modes) and collapses on high-baseline ones.

**Wrong on the specifics**: I named days 783 and 672 as likely worst. Day 672 is
fine at 0.75. The two total failures are days **689 and 758** — and 758 is the
interesting one, because its baseline is only 58.2°, mid-range, so pure headroom
does not explain it. It has the **highest directional concentration of any
session, 0.679**. Baseline and concentration are the same entangled pair from
yesterday, and this study cannot separate them either. The baseline relationship
is the one that replicates, so that is the one I state.

### The fault modes disagree between participants

CHANNEL_DROPOUT is the **worst** mode on T11 (0.467) and **perfect** on T5
(1.000); RATE_LOSS is the best on T11 and the worst on T5. No claim about which
fault type is hardest to calibrate survives both arrays, and none is made.

### What it does and does not invalidate

**Does not:** the headline results. "0 of 48 pass the gates", the AUC figures and
the operating-point bound all pool across sessions and severities, and the global
calibration does hold on average — that is what it was calibrated for.

**Does:** any severity-stratified claim *within* a session. On 43% of T11 cells
the three levels were not correctly ordered. This is an internal-validity limit
that had been assumed away since the corpus was built, and it is now measured and
in the README.

### The second design recommendation

Severity should be calibrated **per session**, against that session's own
achievable damage range, rather than once globally. A fault labelled "crossing"
should cross the threshold *on the session it is injected into*, which means
measuring each session's headroom before choosing its severities instead of after.

That is independent of the first recommendation (a metric with range at the bad
end and robustness to task geometry). Two concrete, testable design changes have
now come out of attacking my own results, which is more than the successful
results produced.

Verifier now at 60 claims; all match.

---

## 3 September 2026 — Closing an open item with a number instead of an argument

Prediction committed in `research/WINDOW_OVERLAP_NOTE.md` before running. Report:
`reports/WINDOW_OVERLAP.md`.

### The item

Windows are 30 s long stepped every 5 s, so a window that *starts* before fault
onset still *extends* past it. Up to six such windows per episode were being
counted as healthy while containing faulted data. I found this during the
benchmark work, argued the bias was conservative, recorded it as a limitation,
and left it unmeasured. It was one of two things I had explicitly deferred.

An argument is not a measurement, so it was overdue.

### Scored against the prediction

| Predicted | Outcome |
|---|---|
| the strict reference **raises** AUC | ✓ both participants |
| the effect is small | ✓ though bigger than the "few thousandths" I guessed |
| ~6 contaminated windows per episode | ✓ **5.99** on T11, **6.00** on T5 |

Mean AUC recovered: **+0.0072** (T11) and **+0.0123** (T5); largest single day
+0.032. Six of nineteen days tie *exactly*, which is why each participant's
Wilcoxon is weak (p = 0.13, 0.125) — the ties eat the power. Since the direction
was committed in advance the right test is a one-sided sign test across both
arrays: **11 of 13 non-tied days improved, p = 0.011**.

### What it means

Every AUC in this project **understates** performance by roughly 0.7–1.2%, worst
case about 3%. No conclusion moves — that is nowhere near the gap between the
0.65–0.74 achieved and the ~0.99 the false-alarm budget demands.

The value is not the correction, it is that **"the bias is conservative" is no
longer an argument in this repository. It is a number.** I had been citing that
phrase in several places on the strength of reasoning alone.

### Why I did not recompute the earlier results

Fixing it would shift every AUC up by under 0.01, change nothing, and invalidate
the frozen records that every preregistration points at. Those frozen numbers are
what was committed to in advance; replacing them for a sub-1% correction would
trade a real methodological guarantee for a cosmetic one. The correction factor
is documented instead, and `54_window_overlap.py` implements the strict reference
for whoever runs the next benchmark.

### Both deferred items are now closed

The two things I had left explicitly open are done: the window-overlap
quantification (here) and the severity-ladder validity check (earlier today).
Neither changed a conclusion; both replaced an assumption with a measurement.

Verifier now at 64 claims; all match.

---

## 3 September 2026 — Auditing whether any of this reproduces

Report: `reports/REPRODUCIBILITY_AUDIT.md`. Tool: `55_reproducibility_audit.py`.

### Why

Fifty-five scripts, nineteen reports, and a verifier depending on a web of
intermediate files. The README asserted the scripts were "numbered in dependency
order" — an assertion I had written and never checked. With everything else
closed, the largest remaining risk in the project was that none of it runs on a
fresh clone.

### It found a claim that could not be reproduced

**The combined sign test in `reports/WINDOW_OVERLAP.md` — 11 of 13 days improved,
p = 0.011 — was computed in an ad-hoc shell one-liner earlier today.**
`31_verify_claims.py` was checking a JSON file that no committed script
regenerated. A fresh clone would have failed that claim, and the verifier passing
on my machine proved nothing about it.

That is exactly the failure this tool exists to catch: **a verified claim resting
on an unreproducible file looks identical to a verified claim.** I had added it to
the verifier the same hour I computed it, which felt rigorous and was not. The
test now lives in `54_window_overlap.py` and produces the same numbers.

### And a false statement in my own README

`31_verify_claims.py` reads output from fifteen higher-numbered scripts — it
recomputes every headline figure from whatever the pipeline produced, so its
number records when it was written, not where it runs. "Numbered in dependency
order" was simply untrue. Renumbering would break the script names quoted
throughout the reports, so the README now states the two exceptions instead.

### Three bugs in the audit itself, before I trusted its output

A tool that reports its own artefacts as findings is worse than no tool, so these
are in the report too:

1. **f-strings parsed by regex** — `f"calibration_curve{sfx}.csv"` was captured as
   the filename `}.csv` and reported as an orphan read by ten scripts. Fixed by
   flattening `JoinedStr` in the AST.
2. **Filenames held in variables** — `ckpt = OUT / f"staleness{sfx}.csv"` then
   `to_csv(ckpt)` twenty lines later looked like a read with no write. Fixed by
   following one level of assignment.
3. **The audit as its own producer** — the phrase `-> write_text` inside its own
   allowlist matched the write-call pattern, making it the recorded producer of
   the decoder files. Fixed by excluding itself from its own scan.

The first pass reported 27 problems. After fixing the tool, 1 was real.

### Where it landed

**PASS.** 6 imports all declared, 35 consumed files all produced, no ordering
inversions, every script named across 53 documents present. Two files
(`reference_decoder.npz/.json`) are reached through a function return and are
named explicitly in `RESOLVED_BY_HAND` with their real producer, so the check is
a clean gate rather than a permanently-failing one.

Verifier still at 64 claims; all match.

---

## 3 September 2026 — One register, checked rather than written

Tool: `56_claims_register.py`. Output: `reports/CLAIMS_REGISTER.md`.

### Why

Nineteen reports and a long log, holding claims in genuinely different
conditions: some survived three attacks, three are retracted, one is
unanswerable with this data. Spread across documents those distinctions blur —
and the blurring always runs one way. **A withdrawn mechanism gets quoted as
though it still stood**, especially by me, weeks later, looking for a sentence.

### What it does

The register is the single source of truth, and it is validated rather than
prose:

1. every claim marked ESTABLISHED must cite a check in `31_verify_claims.py`
2. every cited check must actually exist
3. every cited report must exist on disk
4. any verifier check cited by **nothing** is reported as a coverage gap

Check 4 is the one worth having. It asks whether the evidence base and the story
have drifted apart — whether there are numbers being verified that no longer
support any claim anyone is making, or claims resting on nothing.

### Current state

**27 claims: 13 established, 7 limitations, 3 withdrawn, 1 unanswerable, 3
exploratory. Coverage 64 of 64 checks. PASS.**

Writing it out was itself the exercise. Three findings are now marked WITHDRAWN
with "do not quote" attached, one is marked UNANSWERABLE rather than negative,
and three are marked EXPLORATORY because they were not preregistered — including
the fifty-fold task-geometry variation, which is the most interesting thing found
in two days and is *not* a preregistered result.

Having to assign one of five statuses to every claim is a harder discipline than
writing a summary, because a summary lets a sentence sit between "we found" and
"we suspect". The register does not.

Verifier at 64 claims; audit passes; register passes.

---

## 3 September 2026 — A capability the project had, scored, and threw away

Report: `reports/ATTRIBUTION_ACCURACY.md`. Script: `57_attribution_accuracy.py`.

### The gap

The guard emits an attributed cause with every warning — "recalibrate", "an
electrode is failing", "nothing is wrong" are different responses, and the
docstring says as much. That capability has been implemented since the guard was
written and **scored since `21_score_report.py` was written**, and then thrown
away: the confusion matrix printed to stdout during a score-report run and was
captured nowhere. No report held it, no check verified it — and the README
carried a limitation about attribution with **no numbers behind it**.

I found this by grepping the reports for "attribution" and getting zero hits.

The prediction was already on record: `EXPECTED_ATTRIBUTION` in the guard maps
each fault mode to the component it should light, with a comment saying it was
written in advance "so attribution accuracy is scored against a stated prediction
rather than whatever mapping happens to fit the results". It just was never
scored into anything durable.

### The result

| | T11 | T5 |
|---|---|---|
| Overall | **56%** (chance 25%) | **52%** (chance 33%) |
| `GAIN_DRIFT` | 99.3% | 100% |
| `RATE_LOSS` | 87.1% | 21.2% |
| `CHANNEL_DROPOUT` | 46.3% | 87.7% |
| **`GEOMETRY_ROTATION`** | **0%** | **0%** |

Better than chance, nowhere near usable, and one mode fails **completely on both
arrays** — 200 episodes, not one named correctly. The two middle rows disagree
between participants badly enough that no story about them survives.

### Diagnosing the total failure, and being wrong about it

I expected the specificity-ordering rule to be the culprit: `dispersion` is
checked before `profile`, so a lit dispersion buries it. Measuring the calibrated
components on 40 rotation episodes says otherwise:

| component | median z | fraction lit |
|---|---|---|
| dispersion | **16.51** | 100% |
| profile | 1.92 | 80% |

`profile` **is** lit — in 80% of episodes. But dispersion is nearly nine times
larger, and **ranked by raw magnitude alone dispersion still wins 98% of the
time**. The rule is not what buries it.

**The fault is in the components.** The guard defines `dispersion` as *"channels
spread apart in gain, total conserved"*. `GEOMETRY_ROTATION` is injected with
Givens rotations, which are **norm-preserving by construction** — channels
exchange activity while the total is conserved. That is the same signature, by
definition.

So the preregistered mapping was wrong from the start. Rotation was never going to
light `profile` more than `dispersion`, because what rotation does to the data
*is* what `dispersion` measures. Re-ordering the rule would not fix it and neither
would re-weighting; the components would have to be redefined to be separable.

I did **not** re-tune the ordering to improve the number. The order was fixed in
advance and the failure is reported as it fell.

### A bug in the middle of this

Adding the diagnosis to the script, my edit consumed the line that writes the
JSON — so the diagnosis was computed, printed, and never saved, and the verifier
failed with two KeyErrors. Caught because the verifier failed, which is what it is
for. Restored.

Register now at 29 claims, verifier at 71, coverage 71/71. Audit passes.

---

## 4 September 2026 — The mode it never identifies is the easiest one to identify

Preregistered in `research/MODE_SEPARABILITY_NOTE.md`, prediction included.
Report: `reports/MODE_SEPARABILITY.md`. **Exploratory** — a supervised probe using
labels a monitor never has.

### The question

Attribution names `GEOMETRY_ROTATION` correctly 0% of the time. Two live
explanations with opposite consequences: the four components throw the
information away (fixable design problem), or the modes leave indistinguishable
traces (the capability should be dropped, not improved).

### The answer, and the prediction was met

**Rotation is the most separable mode there is.** Every pair involving it sits at
the top of the table on both participants; every pair without it sits at the
bottom.

| pair | T11 | T5 |
|---|---|---|
| rotation vs rate loss | **0.977** | **0.999** |
| gain drift vs rotation | **0.920** | **0.998** |
| dropout vs rotation | **0.857** | **1.000** |
| gain drift vs rate loss | 0.777 | 0.586 |
| dropout vs gain drift | 0.598 | 0.624 |
| dropout vs rate loss | 0.574 | 0.657 |

The preregistered prediction was gain drift vs rotation above 0.8; it came in at
0.920 and 0.998, by the mechanism stated in advance — gain drift scales channels
independently (a random per-channel pattern), rotation exchanges activity between
specific pairs (a structured one). A signed per-channel vector sees it; the
`dispersion` component, which discards the signs and the pairing, cannot.

> **The mode the monitor gets wrong 100% of the time is the mode most easily
> identified from the very features it is looking at.**

So the attribution failure is definitively a design problem, not missing
information. That resolves the question `ATTRIBUTION_ACCURACY.md` left open.

### But the rest of the table is a real ceiling, and it matters

Dropout, gain drift and rate loss separate from *each other* at only 0.57–0.78 —
two of those three pairs barely above chance, on both participants. That is not
fixable by better components. Those faults genuinely leave similar traces in
per-channel activity, which they should: each reduces or rescales what channels
report, differing mainly in which channels and by how much.

So the guard's 56% attribution is **not** all mechanism failure. The honest split:

- **rotation** — the guard's fault, fixable
- **dropout / gain / rate** — the features' fault, not fixable this way

I would have got this wrong in either direction without the probe. Reading only
the 0% I would have called attribution broken; reading only the 56% I would have
called it a ceiling. It is both, in different places.

### Discipline notes

The probe is an **upper bound**: it fits a discriminant per pair using the
injected labels, so a monitor could not reach these numbers even with perfect
components. λ was fixed at 0.1·trace/p in advance rather than tuned, and
validation is leave-one-**session**-out because episodes from one block are not
independent. Filed EXPLORATORY in the register as committed in advance, because a
supervised probe departs from the one-class discipline the rest of the project
holds to.

T5 has only 3 sessions after filtering to the test split, so its near-1.0 values
mean "clearly separable", not a precise estimate. T11's 12 sessions carry it.

Verifier 74 claims, register 31 claims, coverage 74/74, audit passes.

---

## 4 September 2026 — Is the headline carried by one easy fault mode? No, and I found a labelling error in the process

Preregistered in `research/PER_MODE_DETECTION_NOTE.md` with two predictions.
Report: `reports/PER_MODE_DETECTION.md`.

### Why I asked

`GEOMETRY_ROTATION` moves the `dispersion` component by **z = 16.5**. A fault
that shifts a component by sixteen deviations is not subtle, so the headline
detection number — registered as claim **C02** and quoted throughout — might be a
mixture of one trivially detectable mode and three that are not. If so the honest
claim is "the monitor detects rotation", which is materially different.

### Both predictions were wrong

| | predicted | T11 | T5 |
|---|---|---|---|
| rotation is the highest mode, above 0.8 | yes | highest, but **0.789** — and tied with GAIN_DRIFT at 0.787 | **third**, at 0.749 |
| headline without rotation falls to 0.60–0.65 | yes | **0.636** (drop 0.037) | **0.740** (drop 0.002) |

**The headline is not carried by one easy mode.** C02 stands as registered. On T5,
removing the most distinctive fault changes it by two thousandths.

### Why a 16σ signal gives only middling detection

This is the project's central finding in another costume. The risk score is the
largest of four calibrated components, and **healthy episodes produce large
component values too** — that is precisely why nothing passes the silence gate. A
fault sixteen deviations from the healthy median still overlaps a healthy
distribution that is itself wide and heavy-tailed.

Separability and detectability are different questions. Rotation is the most
*separable* mode (0.86–1.00 against the other modes) and a middling *detectable*
one, because telling two faults apart is easier than telling a fault from healthy
recording.

### The labelling error, which is the real find

My own preregistration, written twenty minutes earlier, called the headline
"session-level AUC". **It is window-level.** `31_verify_claims.py` concatenates
every window from every episode and compares them individually; every
session-level analysis elsewhere takes one median per episode.

Both are now computed side by side. The window-level version reproduces the
register exactly (0.693 and 0.708), which is how I confirmed the diagnosis. The
episode-level equivalents are 0.672 and 0.742 — differing by 0.02–0.03, **in
opposite directions** on the two participants.

The consequence for this study is small. The consequence for the project is not:
**claim C02's headline is a window-level statistic**, and claim C04 says windows
within a session are not independent (lag-1 r = 0.995). The point estimate is
sound; any interval or p-value built on it would not be. Now recorded in C02.

I appended the correction to the preregistration rather than editing it. Silently
fixing a preregistration after seeing results destroys the only thing it is for.

### Two smaller things

`CHANNEL_DROPOUT` is the **worst** mode on T11 (0.560) and the **best** on T5
(0.798) — the same participant disagreement attribution found, and why no per-mode
claim here is stated as general.

The `NONE` controls — no fault injected, crossed by noise — score **below** the
healthy group (0.163 and 0.387). If the pipeline were mislabelling episodes these
would sit with the faults. A sanity check that passes.

Verifier 78 claims, register 32, coverage 78/78, audit passes.

---

## 4 September 2026 — Sweeping for the error I found by accident

Preregistered in `research/UNIT_OF_ANALYSIS_NOTE.md` with three predictions.
Report: `reports/UNIT_OF_ANALYSIS.md`.

### Why sweep

Yesterday's per-mode work turned up, by accident, that claim C02's headline is a
**window-level** statistic while C04 says windows within a session are not
independent. Finding one instance of an error class by accident is not a reason
to fix one instance.

`reports/ACHIEVABILITY.md` carried a whole column of p-values built the same way,
and the reductio was sitting in its first table: `decoder_guard` at AUC **0.491**,
which the report's own verdict column calls *"at chance — no information"*,
carrying **p = 0.046**.

### All three predictions confirmed

| predicted | outcome |
|---|---|
| AUC point estimates barely move (< 0.05) | median shift **0.0202**; largest **0.0545**, slightly over the bound I stated |
| p-values become ordinary numbers | `p = 0` → < 0.001; `1.2e-303` → < 0.001; `2e-137` → 0.004 |
| at least one significant result flips to null, candidate the 0.491 row | **three flipped**, including that row: 0.046 → **0.848** |

Measured sample-size inflation: **26.6×** — 22,590 windows standing in for 850
episodes.

The starkest correction: `robust_dispersion` at the calibrate-once baseline was
published at **p = 3.4×10⁻¹⁵** and is actually **p = 0.144**. Fifteen orders of
magnitude, from an effect that is not there.

### What this does and does not touch

**Does not:** any conclusion. "0 of 48 configurations pass the gates" is a count,
the operating-point bound is arithmetic, and the aggregation limit is itself the
reason the correction was needed. The AUC point estimates and every verdict in
the report stand — an AUC is descriptive and does not assume independence.

**Does:** whether the supporting statistics were stated honestly. They were not.

### How it is recorded

Corrected **inline in `ACHIEVABILITY.md`**, at the top, with the original numbers
left exactly as first computed and a table of what each becomes. Not deleted, not
quietly recomputed. The corrected p-values report a **floor of < 0.001** rather
than an exact value, because a bootstrap cannot resolve a p finer than its own
resolution — which is the same discipline this whole correction is about, and is
precisely what the pooled test forgot when it printed `p = 0`.

One gap stated in the report: the T5 calibrate-once table is not covered, because
`episode_scores_T5.csv` was never produced — that baseline was never run for T5.

Verifier 82 claims, register 33, coverage 82/82.

---

## 4 September 2026 — Encoding my own mistakes as a linter, and it failed its first test

Report: `reports/STATISTICAL_HYGIENE.md`. Tool: `61_statistical_hygiene.py`.

### Why

At the end of the last piece of work I noticed a pattern and said it plainly:
three statistical error classes found in this project, **all by accident**, all
caught by checks written after the work they caught. Noticing that and then
carrying on waiting for the fourth would have been the wrong response to my own
observation.

So the three are now static checks:

1. **Inference on pooled, non-independent units** — cost: 4 p-values published as
   exactly `0`, sample size inflated 26.6×, three "significant" results not real.
2. **A comparison that can never be true** — cost: a fault-mix control that
   measured nothing and looked exactly like one that passed.
3. **An estimator biased by its own weights** — cost: a pooled AUC inflated from
   0.675 to 0.836.

### It missed its own motivating example

The first run flagged one site and **did not flag `26_achievability.py`** — the
code the check was written for. That file wraps `mannwhitneyu` inside a local
`auc(pos, neg)`, so the pooled variable never appears in the test's arguments.

A linter that cannot find the case it was written for is worse than no linter,
because it converts *unchecked* into *checked and clean*. Fixed by detecting local
functions that contain a test call and treating calls to them as test calls. That
took it from 1 site to 9, including all three known-bad lines in script 26.

**This is the fourth time here that a checking tool was itself wrong before it was
useful.** The reproducibility audit first reported 27 problems of which 1 was real;
this one reported 1 while missing the 3 that mattered. Opposite directions, same
mistake — and both were caught only by asking *does it find the thing I already
know is there?* That question is now the first thing I do with any check I write.

### What it found once it worked

Nine sites, eight of them deliberate and now documented with reasons: the pooled
statistics computed on purpose so the register can record what claim C02's number
is, and the inverse-variance weights Cochran's Q requires, already labelled
`..._BIASED_DO_NOT_QUOTE`.

One real change: `23_benchmark_figures.py` pools windows for a descriptive bar
chart with no inference attached — legitimate — but after correcting the same
quantity elsewhere its y-axis now says **"(window-level AUC)"**, so the number is
not mistaken for the episode-level one.

### The honest limit

These are the three mistakes *this project* made. A fourth class will not be
caught until it is found some other way and added. Learning from your own errors
only ever covers your own errors — which is an argument for the checks, not
against them, but not an argument that the checks are sufficient.

Four gates now: verifier (82 claims), reproducibility audit, claims register
(34 claims, 82/82 coverage), statistical hygiene. All pass.

---

## 4 September 2026 — I doubted a line I had already published, and it was wrong

Preregistered in `research/PERMUTATION_INVARIANT_NOTE.md` with the prediction and
its mechanism. Report: `reports/PERMUTATION_INVARIANT.md`.

### What I withdrew

Yesterday's separability probe concluded, and claim E05 recorded:

> rotation — the guard's fault, fixable
> dropout / gain / rate — **the features' fault, not fixable this way**

Re-reading my own method rather than my own conclusion, the second line could not
have been right. The probe fitted a **linear discriminant** — one fixed direction
in 384-dimensional channel space — but **which channels a fault touches is drawn
at random per episode**. `CHANNEL_DROPOUT` silences a random subset; `GAIN_DRIFT`
scales each channel by an independent random factor. No fixed direction identifies
either, so the model was structurally incapable of seeing them, and its failure
said nothing at all about the information.

### The result

Twelve permutation-invariant summaries of the same vector, everything else
identical:

| | per-channel (384-d) | invariant (12-d) |
|---|---|---|
| confusable trio, T11 | 0.650 | **0.987** |
| confusable trio, T5 | 0.623 | **0.998** |
| worst pair anywhere, T11 | 0.574 | **0.929** |
| rotation pairs, T11 | 0.918 | 0.968 |

Prediction met on both halves: the worst pair cleared 0.75 (at 0.929), and
rotation barely moved (+0.009, +0.001) because it was already near ceiling and
does have a genuine fixed-direction component.

### The control I nearly skipped

Twelve features beating 384 has an obvious rival explanation — a 384-feature
discriminant on ~400 episodes is heavily regularised and may just have underfit.
The gain could be **dimensionality**, not invariance, and I would have been making
exactly the kind of unfounded causal claim I have spent two days catching.

So: same pipeline, **12 randomly chosen raw channels**, 20 draws. Confusable trio
mean **0.702** (T11) and 0.756 (T5) — better than 384 channels, confirming the big
model was handicapped, and nowhere near 0.987. **The gain is the representation.**

### What it changes

E05 withdrawn, replaced by E06:

> **The information to identify all four fault modes is present and strong. The
> guard's four scalar components are the entire limitation.**

That is cleaner than what it replaces — the attribution failure is now an
unambiguous design problem rather than part design problem, part information
ceiling. And it produces the third concrete design recommendation of this line of
work: attribution should be built on **permutation-invariant distributional
summaries** of the per-channel change, not on projections onto fixed directions
and not on scalar magnitudes like `dispersion` that discard the shape.

### The habit worth naming

This is the second published conclusion I have withdrawn in two days, both found
the same way: re-reading my own *method* instead of my own *result*. The result
looked fine both times. The method did not survive the question "could this
possibly have detected what I concluded was absent?"

Verifier 86 claims, register 35, coverage 86/86.

---

## 5 September 2026 — I built the sharper detector the evidence pointed to. It was worse.

Preregistered in `research/INVARIANT_DETECTOR_NOTE.md` — one candidate, numeric
criteria, a prediction — all fixed before anything was built. Report:
`reports/INVARIANT_DETECTOR.md`.

### The reasoning that led here

The permutation-invariance result showed the information distinguishing faults
lives in the **shape of the per-channel change distribution**, which
`decoder_guard`'s four scalars discard. The constructive move is obvious: score
the shape instead. So I built exactly that, one-class, with the same structure as
the guard so only the features differ, and the same twelve summaries imported
unchanged rather than re-chosen.

### Both criteria failed and my prediction was wrong in direction

| | required | T11 | T5 |
|---|---|---|---|
| detection | beat 0.672 and 0.742 | **0.617** (−0.055) | **0.680** (−0.062) |
| silence gate | ≤ 10% trending | **98.5%** | **98.7%** |

I predicted +0.02 to +0.08 on both. It fell on both. I predicted the gate would
still fail, which it did — but at 98.5% against a current best of 31%, about
**three times worse than anything in the 48-configuration benchmark**.

Per the preregistration: one candidate. There is no tuned variant and there will
not be one. That constraint was written down precisely so that a failure here
could not turn into a search.

### The check that made it trustworthy

Median τ of 0.735 on healthy episodes is suspiciously strong, and my `score()`
clips at zero — which pins early windows to the floor and could **manufacture**
the trend. So I ran the same gate on the unclipped series: **98.9%**, median τ
**0.716**. The trend survives. The clipping did not cause it.

Without that check I could not have told a finding about invariant features from
a finding about my own scoring convention.

### What it means

> **The shape of the per-channel distribution drifts monotonically through a
> healthy session — and that is the same shape that distinguishes faults.**

A detector sharp enough to see the fault signature is necessarily sharp enough to
see ordinary drift, because they are the same quantity. It also explains the
detection loss: healthy scores climb through the session, inflating their medians
and compressing the gap with faulted episodes. **Sharpening the detector made the
healthy baseline noisier faster than it made the fault stand out.**

### Why this is the most useful failure in the project

The structural objection was previously an **inference** — four detectors, two
sharing a failure pattern, and an argument about what they had in common. This is
a **measurement**: I built the more sensitive detector the evidence pointed to,
committed the criteria in advance, and watched it lose on both axes.

An inference became a demonstration, and it cost one preregistered experiment.

### The recommendation splits

`PERMUTATION_INVARIANT.md` recommended invariant summaries for **attribution**.
That stands — it rests on a supervised probe of telling faults apart, untouched by
this. **It must not be extended to detection**, where the same features are now
actively refuted. The preregistration said those were different problems before
running; the numbers now say it too.

Verifier 90 claims, register 37, coverage 90/90.

---

## 5 September 2026 — The other half of the recommendation fails too

Preregistered in `research/INVARIANT_ATTRIBUTION_NOTE.md` with the mapping, rule,
criteria and prediction fixed before the code existed. Report:
`reports/INVARIANT_ATTRIBUTION.md`.

### Why I tested my own surviving recommendation

`PERMUTATION_INVARIANT.md` recommended invariant summaries for attribution on the
strength of a **supervised** probe. Yesterday the analogous move for detection was
built label-free and failed on both axes. The attribution half sat exposed to the
same risk, untested. Leaving it standing would have been inconsistent with what I
had just demonstrated.

### Both criteria failed, both predictions wrong

| | required | T11 | T5 |
|---|---|---|---|
| overall accuracy | beat 56.3% and 52.5% | **51.1%** (−5.2 pts) | **39.7%** (−12.8 pts) |
| rotation | beat 25% chance | **2.1%** | **6.1%** |

I predicted 70–85% and rotation above 50%. It got worse on both participants.

### The failure is diagnostic, and it is my reasoning that was wrong

**`sd`, assigned to `GAIN_DRIFT`, wins almost everything** — 60 of 89 dropout
episodes, 73 of 95 rotation episodes. Every fault raises the spread of the
per-channel distribution, so a generic spread measure is elevated by all of them
and swamps the specific features.

**This is the `profile` residual problem in a new costume**, and my
preregistration explicitly declined the fix:

> *"No specificity ordering… all four features are equally specific by
> construction."*

That was wrong. I reasoned about how the **faults** differ and never asked how the
**features** overlap. `sd` is not specific to gain drift; it is generic.

Second failure, separate: on T5 `frac_severely_down` never wins once — dropout
scores 0% and that column is empty across the whole table.

### What I am deliberately not doing

The fix is obvious: put a specificity ordering over the four features. **I am not
building it.** One candidate was committed, and a failure is not a licence to keep
going until something works. That constraint exists exactly for this moment — when
the fix looks easy and the temptation is strongest. It is recorded as an untested
hypothesis for a future attempt, not as a result.

### The uncertainty I flagged was moot, and flagging it still paid

The preregistration named `GEOMETRY_ROTATION → skew` as the assignment I was least
sure of, with `kurtosis` as the alternative. Neither would have helped — rotation
is named `GAIN_DRIFT` 73 times out of 95, so the binding failure is `sd`
dominating. Because I wrote the uncertainty down first, I can **rule it out** as
the cause instead of speculating about it now.

### The pattern this completes

Both halves of that recommendation have now been tested label-free. Both fail.

> **A supervised demonstration that information exists has, twice, failed to
> translate into a label-free rule that uses it.**

Twice is not a law. But it is now two independent measurements of a gap I would
otherwise only be able to argue about, and it is the sharpest methodological
finding of this line of work. Separability under a fitted discriminant is a **weak
guarantee** about what an unsupervised monitor can achieve.

`PERMUTATION_INVARIANT.md` is corrected in place: invariant summaries are evidence
the information **exists**, not a demonstrated **design**. E04 is annotated as
narrowed.

### Where the research stands

This was the last question this dataset can answer that I could identify. Every
remaining one — does any of it generalise, is the two-participant disagreement
real, can an ordered rule work — needs the third participant.

Verifier 93 claims, register 38, coverage 93/93.

---

## 5 September 2026 — Designing the original data-collection component

Design document: `research/ORIGINAL_DATA_COLLECTION_DESIGN.md`. **Nothing has been
built or measured. No number in it is a result.**

### The question put to me

Whether the project should include original data I collect myself, rather than
analysing a public dataset alone — and if so, what data would have a real
scientific purpose rather than existing for its own sake.

### Why the answer is yes, but not for the reason usually given

Computational projects are legitimate on their own, and "you need hardware" is not
a good argument. The good argument is specific: **this project has four documented
gaps that archived data provably cannot close.**

1. Five entangled session variables that 13 days cannot separate. Separating them
   needs sessions where one varies while the others are held fixed — nobody
   controlled anything in 2016.
2. Whether injected faults resemble real degradation. Never checked, by anyone.
3. Whether lag-1 r = 0.995 is a fact about cortex or about drifting sensor arrays
   generally. The scope of the number that explains most of the negative results
   is unknown.
4. The saturating metric, where I made a recommendation I could not test.

Original data earns its place only by attacking those. Anything else is
decoration, and I said so.

### The binding constraint, restated

**No human participants** — Amendment 1, reaffirmed. Data collected from *oneself*
is still human participant research under competition rules. That rules out EMG,
EEG, consumer neuro-headsets, camera-tracked hand movement, and every "me and two
friends" design. Every option in the document is instrumentation-only.

### What was recommended

A **Raspberry Pi camera viewing an LED matrix**, with N image regions as virtual
channels and a ridge decoder predicting stimulus direction from array response —
structurally identical to predicting cursor direction from firing rates, and
settable to exactly 384 or 192 channels to match T11 or T5. About $115.

Three studies on one rig: controlled physical degradation (A), longitudinal
natural drift (B), and a metric-saturation sweep (C). Each corpus fault mode has a
physical counterpart, and `GEOMETRY_ROTATION` becomes literally a rotation on a
stepper motor.

The structure that makes it worth doing: **the neural analysis makes falsifiable
point predictions about the rig** — r ≈ 0.99 within a session, the silence gate
fails, a sharper detector performs worse, the severity ladder degrades with
baseline error. Those get preregistered from the neural findings and tested on
hardware. It converts the project's largest weakness into its methodological
centrepiece.

Five designs were considered and rejected in writing, including three that would
have been easier than the recommendation.

### Two things I flagged rather than glossed

**It is not neural.** The inference is about a class of signal — multichannel
arrays with slow drift — not about cortex. That has to be defended as such and not
dressed up as a brain simulation.

**Skill gap.** Hardware is a different skill from running scripts, and a
half-built rig producing noisy data would be worse than none. The mitigation is in
the document: simplest version first, 16 channels, no motor, end-to-end, then
scale.

### Open, and blocking

The deadline, which decides whether the six-week longitudinal study is viable at
all. Nothing gets built before a preregistration exists.

---

## 5 September 2026 — An audit of the log's own date coverage

Prompted by a request to confirm everything is recorded "for all dates." I checked
rather than asserted, and found a real discrepancy.

**Commits exist on 30 and 31 August with no heading carrying those dates.**

The work is not missing. It is logged under headings dated *28 August* ("One
measurement per session", "The live demonstration", "Checking that the documents
still match the data") and *1 September* ("The feature study"), because those
sessions ran past midnight and each heading carries the date the work began rather
than the date its commits landed.

So the record is **unreconciled, not falsified** — and the distinction matters
enough to fix properly.

**What I did not do:** re-date the existing headings so a check would pass.
Editing a dated record after the fact to make it look tidier is the same category
of act as editing a preregistration after seeing results.

**What I did:** `scripts/65_log_coverage.py`, a fifth gate. Every date with at
least one commit must either appear as a log heading — in either format the log
uses, ISO or written, ranges expanded — or appear in an explicit `RECONCILED`
table naming the heading that describes its work. Anything else fails.

It currently reports 12 commit dates: 10 logged directly, 2 reconciled, 0
unaccounted. The gate's own error message says the rule out loud: *do not re-date
an existing entry to make this pass.*

Five gates now: claim verifier, reproducibility audit, claims register,
statistical hygiene, log coverage.

### Bringing the published write-up current

The repository was up to date; the published page was not. Checked rather than
assumed, and it was **stale in a way that mattered**: it said "Eight studies" and
"56 claims", and it still presented the invariant-features direction as a live
recommendation — which both halves of the subsequent testing have since refuted.
Parts of it were not merely incomplete but **wrong**, and it is the one artifact
anyone would actually be shown.

Updated: <https://claude.ai/code/artifact/3626899e-5714-4a29-861a-5fab36eacf82>,
mirrored to `reports/bad_day_problem.html`.

Added two sections rather than twelve more numbered steps, which would have made
the page unreadable:

- **"Then we tried to fix it"** — the three-beat invariant thread (the information
  is there → the sharper detector was worse → the label-free rule was worse),
  ending on the finding that a supervised demonstration has twice failed to become
  a label-free rule.
- **"Checking our own work"** — the three published results that were not
  significant, the headline figure no script could regenerate, the five gates, and
  the fact that four of the checking tools were themselves wrong before they were
  useful.

The closing changed from *"withstood three attempts to explain it away"* to the
stronger and now-accurate *"the objection is no longer an inference — we built the
sharper detector, committed the criteria in advance, and watched it lose."* Counts
corrected to 93. The designed hardware experiment added to the open items.

Title kept stable, as it should be across a redeploy.

## 6 September 2026 — A full technical and scientific audit, and one thing the repository does not contain

**What I did.** Produced a complete audit of the project as a PDF —
`reports/PROJECT_AUDIT_2026-09-06.pdf`, 54 pages — covering the repository, the
timeline, the assistant's own activity and errors, the research design, both
datasets, the codebase, the statistics, the failed approaches, the results, the
reproducibility gates, scientific rigour, ISEF readiness, the original
data-collection design, a prioritised roadmap, and a self-contained project
memory section, plus two appendices.

**How.** By inspecting primary evidence rather than reading the reports: `git
log`, `git show`, the JSON manifests, and by re-running all five gates. All five
pass. The claim verifier reproduced 93 of 93 headline numbers from the data
files during the audit, so every figure quoted in the PDF was recomputed rather
than copied.

**Three second-pass corrections to my own draft.** I initially wrote that the
project had no assembled bibliography. That was wrong — `ISEF_RESEARCH_PLAN.md`
§D has ten formal citations with DOIs, and they are now transcribed in
Appendix B. I also wrote "nine-day gap" for the 17–24 August silence, which is
eight days with no commits. And I had labelled the rig predictions in the
findings→experiment table as "committed in advance" when they are not committed
yet; the column now says "to be preregistered before building", which is what
§13.7 already required.

**The finding that matters.** A "literature review" is cited as an existing,
decision-shaping document in at least six files. `design_decisions.md` quotes it
directly ("It's just MINDFUL with different statistics"). `PHASE1_2_REPORT.md`
records a correction to it — it had T5 and T11 reversed. The research log cites
its framing (C) as the origin of the degrading-plant-plus-compensator
hypothesis. And `ISEF_RESEARCH_PLAN.md` §D states that the full annotated review
"contains 25 [sources] and is in the project repository."

**It is not in the repository, and no commit in the entire history ever added
it.** Checked with `git log --all --diff-filter=A --name-only`.

Two consequences, and they are different in kind. Scientifically, a reader
cannot check the reasoning behind the project's framing, because the document
carrying it is external to the artefact — this is the largest unrecoverable item
in the audit, logged as U-1. For competition, the ISEF plan makes a factual
statement about this repository's contents that the repository does not support.
The fix is either to commit the review or to amend that sentence; leaving the
claim as it stands is the one option that is not acceptable. Recorded as roadmap
item R5 rather than fixed silently, because the review is not mine to produce.

**Third-pass corrections for scientific accuracy.** Three numbers were stated
loosely and are now precise: the benchmark grid is 32 T11 configurations plus 16
T5 ones (T5 was never run with the calibrate-once baseline), not "4 × 2 × 4 × 2";
"crossing" as a severity level (348 episodes on T11) is not the same as an
episode that "crossed" (764 on T11), which is an outcome, and the PDF now says
so explicitly; and "required AUC" is ambiguous between ≈0.99 at the specified
0.1/h budget and ≈0.93 for 80% detection at a 10% false-flag rate, so both are
now quoted with their conditions attached.

**Gaps the audit records without fixing:** no unit tests, no CI, `requirements.txt`
pins lower bounds rather than exact versions, nothing is tagged, and the AI-use
disclosure for the ISEF form has not been written. All are in the roadmap.

**One more thing, recorded because it is the same class of problem I just found
in the ISEF plan.** The PDF is a binary. A binary in a research repository is
exactly the sort of artefact whose provenance goes stale, so the generator lives
in `tools/audit_report/` and the PDF is rebuilt from it. Appendix A is produced
by running `scripts/31_verify_claims.py` at build time and parsing its output,
so the appendix cannot drift away from the data: if a claim stops matching, the
appendix changes, and if the check count changes the build asserts and refuses.
The audit reports 70 documents scanned by the reproducibility gate; the
checked-in `REPRODUCIBILITY_AUDIT.md` still says 53, which is a stale
hand-written number beside generated output. Noted in the PDF rather than
quietly corrected, since it is the report's own text.

## 6 September 2026 (later) — The rig procedure, written out step by step

Wrote `research/RIG_PROCEDURE.md` — 944 lines, materials through analysis, at a
level of detail somebody who has never seen the rig could follow.

Three things in it depart from `ORIGINAL_DATA_COLLECTION_DESIGN.md` and are
flagged as the researcher's call, not mine:

1. **A screen instead of the WS2812 LED matrix.** The LED matrix needs precise
   DMA timing on one GPIO pin and root privileges, and the GPIO hardware changed
   on Pi 5. A monitor removes the electronics risk entirely and costs nothing if
   a spare exists. The scientific claim is unaffected — the light, the optics,
   the sensor noise and the degradation are physical either way.
2. **A cosine-tuned brightness field, not a moving dot.** A moving dot would give
   each image region *position* tuning; the neural channels have *direction*
   tuning. Assigning each region a fixed preferred direction and setting its
   brightness to 0.5*(1+cos(heading - preferred)) makes the rig a physical
   realisation of a cosine-tuned population, so the decoding problem is identical
   in form rather than merely analogous.
3. **A baseline-matching gate before any fault is injected**, and the
   autocorrelation measurement split in two.

Point 3 is the one that matters. As the design stood, the experiment could
produce an uninterpretable answer twice over. Without a baseline match, a
difference between rig and cortex cannot distinguish "the failure is
neural-specific" from "the rig is not a comparable system." And on the rig `r` is
a knob — drift rate and window length are both mine to set — so predicting r=0.99
and getting it would be worth nothing.

So Stage 6 is a go/no-go gate on decoder skill relative to measured chance
(archived: 90.7 - 54.6 = 36.1 deg on T11), and Stage 8 measures two things: the
natural r with no imposed drift, which is non-circular, and a calibration curve
of r against imposed drift time constant across three orders of magnitude, with
the neural value marked on it.

The gate criteria deliberately exclude r, effective sample size, detection AUC
and silence-gate pass rate. Those are the dependent variables. Requiring the rig
to match them at baseline would guarantee the result, which is the same error as
picking a deterioration definition after seeing which one wins.

The curve is a better experiment than the binary prediction the design doc
proposed. It turns the answer from "monitoring failed" into "here is the
relationship between how fast an array drifts and whether it can be monitored,
and cortex sits here on it" — a positive result extracted from a negative one.

Nothing is built. Stage 0 is the preregistration and it does not exist yet.

## 6 September 2026 (evening) — Computational work that had to finish before any hardware

Three jobs, in the order they blocked things.

### 1. A number the rig procedure quotes had no committed source

Yesterday's overlap check lived in a scratch file. Then I wrote
`RIG_PROCEDURE.md` §0.4 quoting its output, and prediction P-R1 of the rig
preregistration is stated against it. That is exactly the failure the
reproducibility audit caught the first time it ran: a headline figure computed
by hand, with the verifier checking a file nothing regenerates.

So `scripts/66_window_spacing.py` now computes it, four checks in
`31_verify_claims.py` guard it, and it is claim **C18** in the register.

The finding itself: **the serial correlation is real, not geometry.** Claim C04's
0.995 is measured on windows sharing 83.3% of their data, so a sceptic could say
the project's central explanation is an artefact of a windowing choice it made.
Decimating until adjacent windows share nothing leaves r = 0.902 (T11) and 0.784
(T5). Effective independent samples never exceed 0.85 at any spacing, so C04's
conclusion is untouched — but the published figure is partly geometric and must
not be quoted against a system with different windowing. C04's register entry now
says so and points at C18.

One presentational thing I fixed: T5's every-9 row was silently absent, because
fewer than 6 windows survive that decimation. A table that stops where the trend
stops being convenient is a bad table even when the omission is innocent. The row
now prints "not estimable" with the reason.

### 2. The pipeline could not have accepted the rig at all

`scripts/67_rig_format_check.py` fabricates a synthetic block in the deposit's
own .mat layout and pushes it through the unmodified loader and decoder. Two
results.

**It failed on the first run, for a reason worth a build day.**
`03_load_dataset.py` matched participant folders with `^(T\d+)(\(.*\))?$`, so a
folder called `RIG` was invisible and the rig's recordings would have silently
not existed — no error, just no data. Naming the rig `T99` would have needed no
code change and would have been the wrong call: commit `7102ff6` exists
specifically to establish that "participant" never means a recruited person, and
labelling a cardboard box "participant T99" undoes that in the one place a judge
is most likely to look. The pattern now admits `RIG` instead. Archived loading is
unchanged — 54 blocks, 3,301 trials, T11 and T5 only — and malformed names are
still rejected.

**And the answer is simpler than RIG_PROCEDURE.md originally said.** It told the
reader to write a new loader. Not needed: if the rig writes plain .mat files in
the deposit's folder layout, the archived loader reads them with no new code at
all. The document is corrected, with the exact field table, and with the two
things that silently break it — `startStops` is MATLAB 1-based, and `savemat`
drops any field whose name starts with an underscore. I hit the second one while
writing the fixture.

**On the fixture, emphatically.** It is not data. Analysing it would be the
circularity `PROJECT_DEFINITION.md` §5.5 forbids — measuring my own equations. It
writes to `data/_FIXTURE_NOT_DATA`, refuses to write near `data/raw_rig/`, marks
every file, and deletes itself unless asked not to. No claim may cite it and none
does.

### 3. Two roadmap hygiene items

`requirements.txt` now records the exact versions every committed result was
produced with, beside the `>=` minimums — closing a gap the reproducibility audit
reports about itself. And eight pivotal commits are tagged: `design-freeze`,
`phase12-closeout`, `amendment-1`, `grader-before-monitor`, `decoder-guard`,
`phase3-complete`, `feature-study-frozen`, `audit-2026-09-06`. The design freeze
was previously recoverable only from a field inside a JSON file.

### One thing the gates caught on me

The reproducibility audit failed on my own edit: I had removed the instruction to
write the loader script but left its filename in backticks inside the correction
note, so it read as a reference to a script that does not exist. Fixed by not
naming it. Worth recording because it is the fourth time a gate in this project
has caught its own author rather than a stranger.

**Status: 97 claims verified, all six checks passing. Nothing is built. Stage 0
of the rig procedure is the preregistration and it still does not exist — that is
the next thing, and it needs the three decisions in §0.1 answered first.**

**Addendum — the tags could not be pushed.** `git push --tags` returns HTTP 403
from this session while branch pushes succeed, so the credentials available here
accept writes to the working branch and refuse `refs/tags/*`. That is an access
boundary and it was not worked around. The eight tags exist locally, but a local
tag dies with the container, so the definitions are now in `tools/create_tags.sh`
where they survive. Run `bash tools/create_tags.sh && git push --tags origin`
once from a clone with push rights. Re-running is safe; existing tags are left
alone.

## 7 September 2026 — Two process failures of my own, recorded

**One.** I committed and pushed with the reproducibility gate failing. The rule
in this project is gates first, then commit, and it exists because of error #13
in the audit. I ran the gate, read `PUSHED` in the same output, and did not check
the gate's line above it. Nothing scientific is affected — the failure was a
dangling documentation reference — but the failure mode is exactly the one
already on the record, so it goes on the record again. Fixed in the next commit.

**Two, and it is the same bug twice.** The dangling reference was inside the log
entry *describing* that dangling reference. I wrote "I left the filename in
backticks" — and left the filename in backticks while writing it, which is
another reference to a script that does not exist, which is what the gate then
caught. The sentence now names the file without backticks.

This is the fifth time a gate in this project has caught its own author. That
count is worth keeping, because it is the honest measure of how much the gates
are doing: they are not decoration, and they are not catching hypothetical
strangers.

## 7 September 2026 (later) — Dates, and a preregistration draft

**The deadline turned out to be defined.** Research plan draft **15 September
2026**, final plan **December 2026**, regional fair **March 2027**.

Working back from mid-March: data collection must stop about 22 February 2027; a
10-week Arm B must start by 14 December 2026; construction by 23 November 2026.
That is about **9 weeks of slack**. **D1 is resolved and Arm B is in.**

Two things worth noticing about that. First, the fair is not the binding date at
all — **15 September is**, and it is eight days away. Second,
`ORIGINAL_DATA_COLLECTION_DESIGN.md` had made a decision turn on "the deadline"
without ever defining which deadline, and I repeated that as D1 four times
without noticing. Both documents now carry the actual dates, added as a dated
resolution rather than by rewriting the original sentence.

**Drafted `research/RIG_PREREGISTRATION.md`.** Seven predictions, each derived
from a numbered claim already in the repository, each with a threshold, a
falsification condition, and a statement of what BOTH outcomes would mean. Plus
the Stage 6 gate, sample sizes and stopping rules fixed in advance, the analysis
plan, an explicit scope limit, an amendment procedure, and a freeze command.

Four things about it I want on the record.

**It is a draft and it is not mine to freeze.** A preregistration whose
thresholds the researcher accepted without reading is worse than none, because it
converts a genuine test into a formality. The derivations are mechanical — every
one cites a measured number. The thresholds are judgement calls and are marked
for the researcher to accept or change. Changing one now is free; changing one
after the freeze is an amendment with a public reason.

**P-R1 and P-R2 are not independent, and the document says so.** Effective sample
size is a function of r and n, so a rig satisfying P-R1 will almost certainly
satisfy P-R2. Listing them as two predictions without saying that would inflate
apparent support — the same error class as L09. P-R2 is kept because n_eff is the
quantity the conclusions rest on, and the redundancy is stated in the text rather
than left for a reader to notice.

**The gate deliberately excludes the dependent variables.** Autocorrelation,
effective sample size, detection AUC and silence-gate pass rate are not baseline
matching criteria. Requiring the rig to match them before injection would
guarantee every prediction and make the whole study circular — the same error as
picking a deterioration definition after seeing which one wins, which this
project refused once already.

**P-R5 is a prediction I have now got wrong twice.** Both previous times I
predicted the invariant-feature route would improve things and it degraded them.
Here I predict degradation. If it improves on hardware that is the third failed
prediction in a row, and it is recorded that way in advance.

Nothing is built. The freeze needs D2 (build at all?) and D3 (channel count)
answered first.

## 8 September 2026 — The September research plan, and where the exposure actually is

Wrote `research/RESEARCH_PLAN_2026-09-15.md` for the 15 September submission. The
researcher asked for a skeleton, because other students at the school see these
plans and she does not want the methodology handed over.

**That is a legitimate concern, but the plan is not where the exposure is.** The
repository is **public** — `visibility: public` on `gnair40/bci-ews-research`,
checked rather than assumed. Anyone can read 45 reports, this 4,000-line log, the
54-page audit PDF, and `RIG_PROCEDURE.md` with all seven rig predictions, the
apparatus, and the Stage 6 gate criteria. A summarised research plan protects
nothing while that is true.

Recommended making the repository private now and public again before the March
fair — protection while it matters, verifiability when it counts. Not done: it is
her repository and her call, and it is a one-click toggle either way.

**The principle the draft follows: vague where novel, precise where regulated.**
Sections A, B, C and E are summarised, and each says so. **Section D, Risk and
Safety, is complete and explicitly marked as not summarised** — a review
committee cannot assess what it cannot see, and vagueness about safety is the one
kind that gets a plan rejected rather than protected. The bibliography is full;
the sources are public anyway.

Two lines I put in the document itself rather than only here. First: *"Nothing in
this document is inaccurate. Detail is omitted; nothing is misstated."* A
summary is legitimate; a misleading plan is not, and the difference needs to be
visible in the document rather than assumed. Second, the note that the full
methodology goes in the December plan — which is true, and which is what makes
the September omissions a deferral rather than a concealment.

Section G (AI disclosure) is left blank at the researcher's request — she is
writing it. I left a reminder of what the section has to cover and a note that
the wording changes year to year, and nothing more.

The plan does not mention the negative result, the specific gates, the fault
modes, the autocorrelation finding, the day effect, or any of the seven rig
predictions. All of those are in the December plan and in the repository.

## 8 September 2026 (later) — Citations in the rationale, and four dangling ones found doing it

The September rationale made factual claims and cited nothing, while ten
references sat unreferenced at the end. Rewritten with bracketed numbers keyed to
Section F. Every one of the ten is now cited at least once; no orphans.

The mapping, so it is checkable: array degradation over years is [1] Barrese
(78 arrays), [8] Sponheim (>6,000 datasets, nine years), [3] Hughes (five years,
one human). That instability is measurable in the signal is [6] Pun. The field's
corrective response is [4] Karpowicz. The early-warning framework is [7]
Scheffer, demonstrated in human neural data by [5] Maturana. And the framework
being contested is [10] Wilkat (no evidence before seizures), [2] Helmich (the
clinical base is thin), [9] van der Bolt (required record length scales with how
slowly the system responds).

**On including the early-warning literature in a document meant to be
uninformative to competitors.** It does reveal the theoretical framing the
project started from. I included it anyway: without it five of the ten sources
are orphans, which reads as carelessness, and the three critical papers say the
framework is contested — which is true, is the honest framing, and points at a
literature this project's own pilot found does not work here. The novelty is the
constructed benchmark and the test battery, and none of that is in the document.
Easy to cut if she disagrees.

### Four dangling citations in the full ISEF plan

Found while doing the mapping. Flagged in `ISEF_RESEARCH_PLAN.md` §D rather than
fixed, because fixing them means bibliographic details I cannot verify and a
wrong DOI is worse than a missing one.

1. **Ma et al., 2023** — cited in §A, no reference anywhere in the repository.
2. **Kuo et al., 2025** — cited in §A, no reference anywhere.
3. **Dakos et al., 2008** — cited in §A as a separate paper. The only Dakos in
   the bibliography is V. Dakos as a *co-author on Scheffer 2009*. No 2008
   reference exists.
4. **Meisel et al., 2015** — same shape. The only Meisel is C. Meisel as a
   *co-author on Maturana 2020*.

Items 3 and 4 are the more interesting pair: both look like a co-author's name
being promoted to a first-author citation of a paper that was never in the list.
That is an easy error to make and an easy one for a reviewer to catch.

**A fifth problem, different in kind:** the claim that iBCIs let people with
paralysis control computers is **uncited in both plans**. It is the foundational
claim the entire rationale rests on. The September draft leans on [3] and [6],
which are human iBCI papers and do support that such systems exist and are used
— but a canonical clinical demonstration should be added for December.

Also corrected in that flag: §D still asserted that a 25-source annotated review
"is in the project repository." The audit established it is not and never was.
That sentence is removed, since it was a factual statement about this repository
that the repository does not support.

None of the five may be left for the December submission.

**Rationale reformatted, same evening.** Three flowing paragraphs instead of five
subsections, and citations switched from bracketed numbers to MLA author
parentheticals, at the researcher's request. The bibliography is now an MLA list,
alphabetical, and is no longer cross-referenced by number from the text — so the
two can be edited independently.

All ten sources are still cited at least once. Paragraph one is the problem
(Hughes, Pun, Barrese, Sponheim); paragraph two is what the field does about it
and the contested early-warning framework (Karpowicz, Scheffer, Maturana, Wilkat,
Helmich, van der Bolt); paragraph three is the gap, the reason it exists, and why
it matters.

One thing left deliberately incomplete: MLA wants authors' full first names, and
the source list carries only initials. I did not expand them, because inventing a
first name is the same class of error as inventing a DOI. The bibliography says
so in a line above the entries, so it is a known gap rather than an oversight.

## 8 September 2026 (evening) — Procedures rewritten as replication steps

Section C of the September plan is now 61 numbered procedures across 10 stages,
from "open a terminal" to analysing rig data. It covers the whole computational
arc — setup, data acquisition, tool validation, preregistration, the frozen
analysis, ground truth, the benchmark, fourteen follow-up studies, eight audits —
and then the physical build.

**This contradicts the skeleton the same document was written to be**, and the
researcher was told so before I wrote it. A genuinely replicable procedures
section *is* the methodology. The summary version is one revert away if she wants
it back; the detail belongs in the December submission regardless.

**Four commands in my first draft did not work**, and the check that found them
is worth keeping. `19_detectors.py`, `22_decoder_guard.py`,
`32_feature_families.py` and `35_general_guard.py` have no `__main__` block —
they are libraries the harness imports, not programs. I had written them as
`python3 scripts/...`, which for a stranger following the document literally
would produce silence and no explanation. Found by extracting every `python3
scripts/*.py` command from the section with a regex and testing each target for a
`__main__` block. All four now say plainly that they are written rather than run,
and the distinction is stated once at the top with the four named.

That check is worth repeating whenever this section changes. A procedures
document nobody has executed is a wish, not a procedure — and this is the same
failure class as the sign test computed in a shell one-liner, and the dangling
reference to a loader script that was never written. Third instance of "a document
referring to code that does not do what the document says."

Details deliberately kept in, because a replicator gets them wrong otherwise: the
MATLAB 1-based versus Python 0-based indexing trap; that the loader deliberately
does no smoothing or z-scoring, because each is a scientific decision rather than
"loading"; that chance level is measured by shuffling rather than assumed to be
90 degrees; that the freeze needs an explicit `--confirm` so it cannot happen by
accident; that automatic exposure on the rig is an adaptive compensator that
would cancel the very degradation being measured; and that the Stage 9 gate
deliberately excludes the dependent variables.

## 8 September 2026 (night) — Rewrote the plan in my own voice

The plan read like a textbook, not like a student wrote it. Rewrote the scope
note, the rationale, section B, all the prose in the procedures, section E, and
parts of D.

What actually made it read as machine-written, since it is worth knowing for
next time: em dashes everywhere (28 outside code blocks, now 0 in prose and only
in headings); everything in threes; "not X but Y" constructions; italic asides in
a lecturing voice ("Why this matters more than any other check"); bold emphasis
dropped into the middle of sentences; British spellings, which are wrong for a US
regional fair anyway; sentences all the same length and shape; and a habit of
ending paragraphs on a neat closing line.

The fixes were mostly mechanical. Shorter sentences mixed with longer ones.
Plainer words. First person, which the document now uses 93 times and did not use
at all before. American spelling throughout. The italic asides became ordinary
sentences that say the same thing.

Nothing about the content changed. Every command still runs, every number is the
same, all 61 procedures are intact, and the five gates pass.

**Fourth time I have done the same thing.** The reproducibility gate failed on
`research_log.md` pointing at a loader script that does not exist. That reference
was inside the sentence where I was writing about having already made that
mistake twice. Writing "the dangling reference from yesterday" and putting the
filename in backticks creates a new dangling reference. The gate does not care
that the sentence is about the bug.

That is the sixth time a gate here has caught its own author, and the fourth
instance of this one specific error. Rule for next time: never put a script
filename in backticks unless the script exists.

## 10 September 2026 — Added a real-world impact section

Five short paragraphs, placed before Section B. On the ISEF form this folds into
the Rationale, but it answers a different question and some forms ask for it
separately, so I kept it on its own with a note saying so.

Deliberately not written the way impact sections usually are. No claim that this
helps millions of people. The first line says the honest thing instead: right now
it helps a small number of research participants, and the reason it matters is
that the number is growing and reliability has to be solved before these devices
leave the lab.

Two choices worth recording.

**No numbers.** I wanted to write "a few dozen participants worldwide," which is
probably about right, but I could not source it from anything in this repository
and an unsourced figure in a research plan is the same mistake as an unsourced
citation. The section describes the population qualitatively instead. If a number
is wanted for the December plan it needs a real source behind it.

**The impact I led with is not the monitor.** It is the test. The monitor might
not work, and the section says so. What survives either way is that nobody could
previously check whether a decoder-health monitor works, because nobody had data
where the moment of degradation was known. Framing it that way means the impact
claim does not depend on my own results turning out well, which is both more
honest and harder to attack.

Also kept results out entirely, to match the rest of the September draft, and
ended on the limits: not a medical device, not tested on a person, no clinical
claim.

## 10 September 2026 (later) — Rebuilt the impact argument

The first version undersold it. It opened with "the honest version of who this
helps is: not many people," which is true about today's headcount and is the
wrong place to start an impact argument. Starting there frames the project as
small and then spends the rest of the section digging out.

Restructured to run from the transition instead. These devices are moving toward
clinical use, every device on that path has to answer "how do you know it is
still working," and for decoders there is no good answer yet. That makes this a
prerequisite rather than a refinement, which is both a stronger claim and a truer
one.

The paragraph I added that does the most work is about failure being invisible. A
pacemaker that stops has an obvious signature. A drifted decoder keeps producing
confident output and is just increasingly wrong, so the user cannot tell a
failing interface from being tired or distracted. Someone who cannot tell those
apart either stops trusting the device on days it is fine or keeps trusting it on
days it is not. That is the sharpest true thing in the section and it was missing
entirely.

**Made it stronger without making it bigger.** No new claims about population
size, no clinical benefit asserted, no numbers added. I wanted to write that
roughly 5.4 million people in the US live with paralysis, which is a real and
widely cited figure, but it is not sourced anywhere in this repository and the
rule I set two days ago about unsourced citations applies to unsourced statistics
too. If that number goes in the December plan it needs a proper reference behind
it. Noted for the researcher rather than quietly inserted.

The limits paragraph stays exactly as strong as before: not a medical device, not
tested on a person, no clinical claim made or demonstrated.

## 10 September 2026 (evening) — Was told I was underselling. I was.

Two specific mistakes, both structural rather than a matter of adjectives.

**I had left the novelty claim out entirely.** The impact section argued that the
work matters without ever saying what does not currently exist. My own project
documents already assert it: `PROJECT_DEFINITION.md` calls the five-gate battery
"a currently-missing methodological product" and says the corpus "does not exist
anywhere publicly," and `PHASE3_REPORT.md` calls it "a benchmark that did not
previously exist." I was hedging claims I had already established. The section now
names three specific absences: no public dataset of decoder degradation with known
onset, no agreed battery a monitor has to pass, and no monitor that names which
failure mode rather than just flagging one.

**I was ending on the limitations.** Not a medical device, not tested on a person,
no clinical claim. All true and all staying in, but a reader takes away whatever
they read last, and ending there deflated everything above it. The limits now sit
second to last, followed by one paragraph that states the claim exactly instead of
hedging it into nothing.

Underselling is a failure of accuracy in the same way overselling is. Nothing was
added that is not supported: no population figures, no clinical benefit, no
"first ever," no results. The strengthening came from stating what is already
established and from fixing the order.

## 10 September 2026 (night) — Real numbers for the impact section

Told the impact was still not big enough and that it needed statistics. It did.
Everything I had written was qualitative, and "a small number of research
participants" is a weaker sentence than the actual figures, which are striking.

Looked them up rather than writing them from memory, because a wrong statistic in
a research plan is worse than no statistic. Three new sources, all added to the
bibliography.

**Armour et al. 2016**, *American Journal of Public Health* 106(10):1855-57. About
5.4 million Americans, one in fifty, live with paralysis. Stroke 33.7% and spinal
cord injury 27.3% together are 61% of it. 72.1% are under 65 and 41.8% cannot
work. This is the CDC-affiliated study behind the Reeve Foundation figure, based
on a survey of more than 70,000 households.

**Hahn et al. 2025**, medRxiv preprint. Twenty years of BrainGate data: 14
participants, 20 arrays, 2,319 recording sessions. Electrode yield fell from 41%
in the first three months to 34% in the last, and 3 of 20 arrays stopped
producing consistent decoding signals. This is the best number in the section
because it is human, longitudinal, and measures exactly the degradation my
project is about. **It is a preprint and the bibliography says so.**

**Swanson et al. 2026**, *Journal of Neural Engineering* 23(3). Systematic review,
58 studies screened from 2,767. Common recalibration practice still requires a
specialist research team.

Those three together make the argument I could not make qualitatively: 5.4
million people, fewer than two dozen implants in twenty years, and the thing
standing between the two is partly that these systems need experts on hand to
keep working. That is a real bottleneck with a number attached, and my project
sits underneath it.

**Caveats recorded for the researcher.** I could not reach PubMed or IOPscience
directly, since the network proxy blocks both, so some details came from search
result summaries rather than the papers themselves. Every figure needs checking
against the actual paper before submission. The Hahn preprint is not peer
reviewed. And the Swanson review is from June 2026, which is recent enough that
its details are worth confirming.

## 13 September 2026 — Unit tests, and the test suite catching me first

Picked up the last computational item that was not blocked on someone else. Two
findings before any code: the audit's roadmap item **R9 was stale**, and the
audit named a gap I could actually close.

**R9 was already done.** It proposed combining the better features with the
four-component decomposition. The combination study (scripts 35 to 37, frozen at
`7234964`) had already tested exactly that as arms C1, C2 and C3 against the same
+0.05-on-both-participants criterion. All three null: T11 −0.034 / +0.030 /
−0.047, T5 +0.020 / −0.124 / +0.017. `COMBINATION_STUDY_RESULT.md` even says
"that closes the last direction the results themselves suggested." My own audit
listed as open a direction the project had already closed. Withdrawn in the
roadmap with the numbers, rather than deleted.

**The real gap was tests.** The audit said so in §6.5: correctness rests on
output-level gates, which "does not catch a silently wrong intermediate
function," and errors #1 and #3 are exactly what a unit test would have caught.
There was no `tests/` directory.

32 tests now, in `tests/test_core_numerics.py`. Not coverage. **Every test is
derived from a mistake this project actually made**: the inverted Mann-Whitney
direction, GAIN_DRIFT not conserving the mean, CHANNEL_DROPOUT drawing
independent sets, the pre-onset guarantee, the MATLAB indexing trap, the lag-1
and n_eff formulas behind C04 and C18, and the decoder's target.

**Then the rule that has saved this project four times applied to me.** A suite
that passes on its first run has demonstrated nothing. So `tools/mutation_check.py`
reintroduces eleven historical bugs into the real source one at a time, runs the
test class meant to notice, and restores the file.

It caught two things about my own work.

**One: a test that looked like a test.** `MatlabIndexing` checked arithmetic
written inside the test itself, not the loader's code, so it could not have
failed because of a loader bug. Rewritten to build a `.mat` fixture with known
1-based indices and run the real loader over it. Two loader mutants confirm it
now bites.

**Two: a latent asymmetry in the injector.** The ramp-leak mutant was not caught,
and the reason turned out to be interesting. The linear branch is saved by its
`np.clip(..., 0, 1)`. The exp branch had no clip, so the same leak there produced
**negative** pre-onset values (−0.82, −0.49, −0.22), meaning the fault running
backwards before it starts. Every episode in the corpus uses the linear shape, so
**no committed result is affected** and the verifier still passes 97 of 97. The
exp branch is now clipped, the test covers both shapes and asserts
non-negativity, and the original mutant is kept in the harness marked inert. If
it ever starts being caught, a clip was removed.

**Also fixed: the audit builder's own stale guard.** `build.py` asserted exactly
93 claims. There are 97 now, so the audit PDF would not rebuild. Replaced the
hardcoded number with a check against the count the verifier reports about
itself, then mutation-tested that too: a parser dropping rows now fails with
"parsed 50 claim rows but the verifier reports 97."

All five gates pass, plus 32 tests and 11 mutants. Nothing outstanding that is
not blocked on the researcher or on Dryad credentials.

## 14 September 2026 — Ran the rig pipeline for the first time, and it did not work

The procedure has promised since the 6th that "the existing analysis runs
unchanged on rig recordings," and calls that the strongest defence against the
charge that the result was shaped to fit. **Nobody had ever executed it.**
`67_rig_format_check.py` proved a rig file loads. It did not run one analysis
stage. So I built a synthetic six-day rig dataset and ran the real pipeline
against it.

Three things broke, none of which the format check could have seen.

**1. None of the analysis scripts can read `data/raw_rig`.** Scripts 17, 18 and
20 called the loader with no root, so they always read `data/raw` and nothing
else. The procedure tells the researcher to put rig recordings in
`data/raw_rig/`, which those scripts would never have looked at. They now take
`--raw-root`; the default is unchanged.

**2. The decoder looked rig blocks up in a table of the archived data.** Script 18
loaded the rig dataset, then read `data/processed/blocks.csv` — a cache of T11
and T5 — and filtered rig block IDs against it. Nothing matched, `blocks` came
out empty, and the fit died with "only 0 days; cannot split into
train/val/test." Scripts 18 and 20 now use the tables the loader just produced.
Verified behaviour-preserving the only way that counts: re-fitted T11 and
compared against a backup. Train days, val days, ridge lambda, fit bins and all
three error figures identical, **weights bit-for-bit identical**.

**3. A pandas call a later version removes.** `21_score_report.py` used
`Timestamp.utcnow()`. That warning had been firing on every archived run too,
unread.

All three would have surfaced on build day, with hardware on the bench.

**Then the documented commands themselves.** Four of them were wrong, in two
different ways: `17_fault_injector.py --participant RIG plan` puts the subcommand
after an option belonging to the subparser, which argparse rejects, and
`18_reference_decoder.py --participant RIG` omits the subcommand entirely.
Nobody had run them because until today there was no rig data to run them
against. `69_command_check.py` now hands every documented command to its own
script's parser; 69 commands, all accepted. Mutation-tested by putting the real
broken command back, which it catches.

**One number worth recording, with a caveat.** The fixture decoder scored 4.12°
held-out against 88.54° chance — skill of 84 degrees, against cortex's 36. That
is the rig being far too easy, exactly as RIG_PROCEDURE §8.3 predicted, and it is
why the Stage 6 gate exists. It says nothing about what real hardware will do,
because the fixture is my own equations.

### The damage I did, and what it exposed

My first version of the command checker used `runpy`, which does not just parse a
command — it **runs** it. It re-ran `26_achievability.py` and
`23_benchmark_figures.py`. Regenerating `ACHIEVABILITY.md` **deleted the entire
⚠️ correction block** recording that every p-value in that report is invalid.
Caught only because git showed the file modified. Restored from git immediately.

That is my mistake, and it exposed a real fragility underneath it. **This project's
convention is "correct inline, never in place" — and that does not hold for a
generated file.** The correction was hand-added to a report that a script
rewrites. Any future re-run of the pipeline would have silently erased the
project's own record that three published results are not significant, and
nothing would have flagged it.

The correction now lives in `26_achievability.py` and is reproduced on every run.
An honesty note a re-run erases is not an honesty note.

Regenerating also showed the committed `ACHIEVABILITY.md` was **stale**: it
predated `decoder_guard_joint` (added in `9c1279e`) and was missing two rows. The
new rows read 0.687 and 0.703, which match `UNIT_OF_ANALYSIS.md` exactly, so the
regenerated version is kept.

**Still to check:** `23_benchmark_figures.py` also produced a different
`13_auc_by_fault_mode.png`. I restored the committed one rather than churn a
binary without knowing why it differs. Worth a look before the December
submission.

## 14 September 2026 (later) — A procedures document written as the plan, not the record

Wrote `research/EXPERIMENTAL_PROCEDURES.md`: 84 numbered procedures across 11
phases, 0 through 10.

The thing that makes it different from what was already here is the tense. The
existing documents are written after the fact and full of what went wrong. This
one is written as the plan, the way I would have laid it out before starting.
Phases 1 through 6 say what I will do and why, at the level somebody actually
plans at. They do not say "and when this breaks, do that," because I did not know
that in advance and pretending otherwise would be dishonest. The mishaps belong
in this journal, which is where they are.

Phases 7 through 10, the physical experiment, are the opposite: as detailed as I
can make them. I have not built it yet, so every one of those procedures is
genuinely forward looking, and anticipating failure modes there is just good
planning rather than hindsight dressed up. They have to be good enough to follow
at the bench without asking anyone.

**The three rig programs are written out in full**, not sketched:
`rig/stimulus.py`, `rig/capture.py` and `rig/to_mat.py`. They are in the document
and also extracted to `rig/` so they can be run.

**Tested what could be tested without hardware.** Simulated a capture, ran it
through the real `to_mat.py`, and loaded the result with the unmodified archived
loader. 3,000 bins and 30 trials came back, the MATLAB one-based indices
converted correctly, trials abutted with no gap or overlap, and the heading
recovered through the decoder's own `intended_direction()` matched what the
stimulus logged to within float32 precision, 2e-6 degrees. My first pass called
that a failure because I had set the tolerance at 1e-6, which is tighter than
float32 can represent. The threshold was wrong, not the code.

`rig/README.md` records what that check covers and, more usefully, what it does
not: the camera, the display-to-camera lag, exposure and gain, and anything
optical. Those need hardware.

## 15 September 2026 — I could not explain what my own experiment tests

Asked what the physical procedure is actually testing, and going back to the
document I could not point at an answer. The physical section opened with "why I
am building it" and "the design in one sentence," which describe what gets built
and not what gets measured. No hypothesis. No statement of what either outcome
would mean. Eighty-four procedures and none of them said what the point was.

That is worth recording as a writing failure rather than quietly patching,
because the confusion was correct. If I cannot state what an experiment tests, I
am not ready to present it, and a judge would find that in about one question.

Rewrote the opening of the physical section around the question instead of the
apparatus. The main question is whether the failure I found is a fact about
brains or a fact about any sensor that drifts slowly. I cannot answer it now
because I have two arrays in two people and no second kind of system to compare
against. The rig is that second system, chosen to share the one property that
might be causing the problem, many channels drifting slowly, and to share nothing
else. Then the identical analysis runs on it. There is now a table saying what
each possible outcome would mean, including the one where the rig cannot be made
comparable at all.

**The bigger fix: Procedure 78 is the actual experiment and I had written it as
one more sweep.** Asking "does the rig match cortex, yes or no" invites the
obvious objection that a camera is not a brain. Sweeping an imposed drift speed
across three orders of magnitude and measuring monitorability at each one
produces a curve instead, with cortex as a point on it. That is much harder to
argue with, and it turns the negative result into something a future array can be
evaluated against before anyone builds it. The document now says Procedure 78 is
the centerpiece and that everything before it exists to make its measurement
trustworthy.

Also added a short section saying what I am not claiming, which is that a camera
resembles a neuron. The claim is about a class of measurement problem. Better to
state that plainly than to defend it when challenged.

## 15 September 2026 — Working out Procedure 78's numbers found a mistake in C18

I set out to replace the guessed numbers in Procedure 78 — "eight levels from 5 s
to 2000 s, 10 blocks each" — with computed ones. The design script asks a simple
question: which imposed drift speed reproduces the autocorrelation cortex shows?
It returned `nan`. Then it printed, underneath the `nan`, the sentence "both
participants fall inside that band, which is the thing that had to be true for
the sweep to be worth running." A conclusion asserted on top of a missing number.
I nearly committed it.

Chasing the `nan` turned up two separate things, and the second is the one that
matters.

**First, the estimator saturates.** At the no-overlap spacing an episode keeps 10
windows on T11 and 7 on T5. The sample lag-1 correlation is badly biased downward
at that length: give it a series whose true correlation is 0.999 and at 10 points
it reports about 0.60. So no drift speed, however slow, produces a measured 0.902
— the question had no answer, and `nan` was the right output. The bug was the
sentence after it, not the number.

**Second, and worse: 0.902 is not a fault-free number.** `scripts/66` computes it
over episodes "where the injected fault never crossed threshold," and calls those
healthy. They are not fault-free. That pool also contains episodes with no fault
at all, outnumbered about 18 to 1 by episodes carrying a sub-threshold ramp. Every
fault in this project is a monotone ramp, and a ramp raises autocorrelation by
itself. Split by what was actually injected (`scripts/70`, new):

| | no fault | benign ramp | sub ramp | pooled (C18) |
|---|---|---|---|---|
| T11 | 0.085 | 0.887 | 0.923 | 0.902 |
| T5 | 0.435 | 0.656 | 0.825 | 0.784 |

Monotone in injected severity, which is what it looks like when the ramp is
supplying the correlation. On T11 the fault-free value is not distinguishable
from zero: 0.085, interval −0.122 to 0.453, on 17 episodes.

I wrote in `reports/WINDOW_SPACING.md` that "the correlation is real, not
geometry." For the pool that document measures, that is true. For fault-free data
it is false — 0.893 with overlap, 0.085 without. I checked the geometry objection
carefully and then never checked whether the thing I was measuring was healthy
data, which is the assumption the whole comparison rests on. The word "healthy"
was doing work that `not crossed` does not support, and I wrote both.

**What this does and does not change.** C04's use is untouched: it governs how
detector performance is aggregated, performance is measured on episodes that
contain faults, and within those the windows really are dependent. Bootstrapping
over episodes stays right. What changes is the false-alarm side, which is a
fault-free question — healthy sessions give more independent opportunity than the
pooled figure implies, not less. And it changes what the rig has to be compared
against, since Arm B injects nothing.

**What I did not do:** I did not retarget P-R1 and P-R2. Their thresholds come
from 0.902 and 0.784, and a 0.70 bar meant to sit "just below both" sits above
both on the fault-free figures. Changing them is a scientific decision and it is
mine to make, not something to patch in while fixing a script. The preregistration
is marked BLOCKED with the three options written out in a new §11, and the
numbers are left exactly as drafted. Nothing gets built against P-R1 until I pick
one.

**On Procedure 78 itself**, now that it has real numbers: 10 blocks per level
cannot resolve the curve, and eight levels is not affordable — resolving eight
needs about 153 blocks each, roughly 102 hours of recording. Five levels at 53
blocks is about 22 hours and is what the procedure now says. The estimator ceiling
is the part I cannot design around, and it applies to the neural numbers in this
project too: every no-overlap figure here understates whatever correlation is
really there. That direction makes my negative results look weaker than they are,
so nothing already written becomes over-claimed by it, but it needs saying.

The reproducibility audit caught something I would have missed: I had numbered the
design script 70 and the severity script 71, and 70 reads 71's output. Swapped
them. Added 13 tests and 3 mutants covering the new numerics — the cumsum window
rewrite, the OU generator, the estimator ceiling, and one mutant that makes the
inversion clamp instead of refusing, which is exactly what would have hidden the
`nan` that started all this.

## 17 September 2026 — Rewrote the research plan as a formal document

Converted the whole research plan to third person. It had been written in the
first person, which reads as a personal account rather than a research report,
and the ISEF form wants the latter. Nothing about the substance changed; the
voice did.

**Section C was 645 lines of command-by-command tutorial, and that is the wrong
content for the form.** The form asks Section C for the experimental design and
the methods of data collection, at the level a reviewer reads. What was there was
a walkthrough for somebody sitting at a keyboard who had never used a terminal.
Both are worth having, but not in the same document.

Before moving anything I checked whether it was a duplicate of
`EXPERIMENTAL_PROCEDURES.md`, and it was not: the plan's Section C carried 51
script commands that appear nowhere else. Deleting it would have destroyed the
only step-by-step record of most of the computational pipeline. It moved verbatim
to `research/REPLICATION_GUIDE.md`, kept in the first person, since it is a
working document rather than a formal one. Section C now describes the design in
eleven stages and points there.

**Moving it broke a gate, quietly, which is the interesting part.**
`69_command_check.py` scans documents for runnable commands and hands each to its
own argument parser. Its document list was hardcoded to four files. After the
move it still reported PASS — but on 19 commands instead of 69. A gate that
passes while checking a third of what it used to check is worse than one that
fails, because the PASS is what gets read.

It also turned out the list had already gone stale before today:
`EXPERIMENTAL_PROCEDURES.md` was written after it and never added, so its 8
commands had never been checked at all. Replaced the hardcoded list with
discovery over `research/*.md` and `reports/*.md` plus `README.md`. Coverage is
now 74 commands, up from the 69 that were being checked before the move and the
19 after it. The lesson generalises: a gate whose scope is a hand-maintained list
will silently shrink, and nothing in this project was watching for that.

**Other changes to the plan.** Materials became a numbered list, which is what
the form's own instruction asks for. Data Analysis was expanded substantially —
it previously described the statistical principles but never said what was
actually being analysed, never defined the five gates, and said nothing at all
about how the rig data would be analysed, which is half the experiment. The
bibliography moved from MLA to APA, with years added to every in-text citation
and the dataset now cited separately from the paper that describes it. Author
lists are still abbreviated to the first author; APA does not allow that in a
reference list, so expanding them is on the pre-submission checklist rather than
done.

The AI subsection is drafted from what actually happened rather than left blank,
but it is marked as needing the researcher's own reading and sign-off before
submission. A disclosure that an AI wrote about itself is not a disclosure.

## 17 September 2026 — Four documents claimed to be the plan

While checking what was left to do, found that `research/` holds four
plan-shaped documents and nothing in the repository says which one is the
submission. `research_plan.md` carried a pointer to the "current plan" that was
written on 26 August and had been wrong since 15 September. `ISEF_RESEARCH_PLAN.md`
still describes itself as a working draft with no note that a newer submission
document exists.

This is a real hazard rather than untidiness. The repository is public, so a
judge can browse it, and under deadline pressure the wrong file is easy to open.
Wrote `research/README.md` as a map of every document in the folder and corrected
the stale pointer. Did not retire `ISEF_RESEARCH_PLAN.md`: it carries longer
treatments of several sections than the September submission does, and whether it
becomes the December draft or is retired is a decision to make rather than
something to settle while cleaning up.

## 17 September 2026 — Chasing one stale figure found three more reproducibility bugs

Went back to a loose end noted weeks ago and never chased: `scripts/23` produced
a different `13_auc_by_fault_mode.png` than the committed one. It turned out to
be the visible end of a pattern.

**The figure.** Every number in it was right. What was missing was the second
line of the y-axis label, `(window-level AUC)` — which is exactly the disclosure
that those bars are a window-level quantity, the thing the claims register warns
must not be read as an episode-level result. The stale copy omitted precisely the
caveat that had been added to stop it being misread. Cause: figures were
gitignored while the project was being written, so the copies on disk drifted
from the scripts. The label went in at commit 110; figures started being tracked
at 111, which froze whatever happened to be on disk. Wrong for thirteen days.

Regenerating the other figure scripts to see how far it went turned up three
more problems, none of which had anything to do with figures.

**`blocks.csv` held absolute paths.** The committed copy has repo-relative paths
in its `path` column. Running the documented command writes
`/home/user/bci-ews-research/data/raw/...` instead, because `DEFAULT_ROOT` is
absolute and has been since 25 August. The committed file had been generated by
passing `--root data/raw` by hand. So the documented command never reproduced the
committed file, on any machine, and the file leaked whoever's home directory it
was made in. Fixed by writing the path relative to the repo whenever it is inside
it. `blocks.csv` now regenerates byte-identically.

**`ews_control_results.json` was made with a flag nobody wrote down.** It records
`n_surrogates: 300`; the script's default is 500 and always has been. Same shape
of problem: an artifact produced by an undocumented invocation. Regenerated with
the documented command. Every conclusion is identical — `passed` stays true, and
every indicator fires or does not fire exactly as before. Only the p-values move,
which is what more surrogates does: 0.0067 → 0.0100 on saddle-node variance,
0.1300 → 0.0860 on rising-noise AR(1).

**The one that actually mattered: regenerating destroyed hand-written findings.**
`DATASET_EXPLORATION.md` sections 6, 9 and 10 were written by hand after Phases
1–2 and carry real results — the change point at T11 day 758 agreed by three
methods at p = 0.0018, mean firing rate falling 56.5%, the detrending omission
that produced p = 0.0002, the list of analyses the dataset cannot support. The
script still held the original "Requires your judgement" placeholders, so running
it put the questions back and threw the answers away. I did exactly that while
investigating, and had to restore from git.

**This is the second time.** The first was the correction block in
`ACHIEVABILITY.md`, lost the same way in August. The fix then was to move the
prose into the script that emits it; the same fix is now applied here, as
`SECTION_6`, `SECTION_9` and `SECTION_10`. That it happened twice says the
pattern is the problem, not the incident: any report that is both generated and
hand-edited will eventually be regenerated by someone who does not know it was
edited. A report should be entirely generated or entirely written, and where it
has to be both, the hand-written part belongs in the generator.

**What I built.** `tools/figure_freshness.py` redraws the figures and compares.
It is deliberately not one of the five gates, because the cheap checks do not
work: modification times are useless since git sets them to checkout time, and
comparing commit dates fails on the exact case that motivated this — the figure's
last commit is *newer* than the script's, so a date check calls it fresh. Only
redraw-and-compare works, and that is too slow to run before every commit. It
restores the committed figures afterwards rather than overwriting them; it
reports, it does not decide.

**What is still unchecked.** `09_reproduce_mindful.py` was killed mid-run when I
stopped the sweep, so its figure has not been compared. `--all` covers it and the
other raw-data scripts. Saying so rather than implying the sweep was complete.

One inherent limit worth recording: `DATASET_EXPLORATION.md` carries a generation
timestamp, so it can never be byte-identical across runs. Everything else in it
now is.

## 17 September 2026 — The full figure check, and one I am not deciding alone

Ran `tools/figure_freshness.py --all`, which covers the five scripts that need
`data/raw` and was the gap left open earlier. Two results.

**`10_mindful_reproduction.png` is clean.** That was the one I had flagged as
unchecked when the earlier sweep was killed mid-run. The published-baseline
reproduction matches its script.

**`09_ews_power_sweep.png` does not match, and this one is not mine to fix.**
The committed `data/processed/ews_power_sweep.csv` was produced on a grid of
windows 800/1600/3000/5000 crossed with smoothing sigmas 400/1000/2000. The
script's defaults are windows 400/800/1600/3000 crossed with sigmas 100/400/1000,
so the documented bare command produces a different grid — the fourth artifact
found today that was made by an invocation nobody wrote down.

The computation itself is sound: the six settings the two grids share agree
exactly, to the digit, and the seeds are fixed (`default_rng(10_000 + seed)`), so
none of this is randomness.

The difference from the other three is that fixing it is a scientific choice, not
a clerical one. Regenerating on the defaults would throw away the longest window
(5000) and the heaviest smoothing (2000), which are the settings that speak to
whether low power is a detector fault or a record-length limit. Changing the
defaults to the committed grid would throw away the shortest window and the
lightest smoothing. Both grids are defensible and they answer slightly different
questions, so I have left the committed data untouched and recorded the exact
invocation that reproduces it in `REPLICATION_GUIDE.md`, with the choice marked
for me to make. The artifact is now reproducible either way; what is open is
which grid the project keeps.

**Fixed a flaw in the tool that I had predicted out loud and should have fixed
before running it.** Redrawing a figure means running the script that draws it,
and several of those also write into `data/processed` on the way past. The first
version backed up only the PNGs, so it quietly rewrote those data files — a tool
whose own docstring says it reports rather than decides has no business silently
modifying tracked data. It now backs up and restores `data/processed` too, and
reports which data files a redraw would have changed, since a committed data file
that moves when its producer is rerun is the same defect as a stale figure. That
is how the power-sweep grid surfaced at all.

## 19 September 2026 — Simulated the rig, and it would not have worked

Built `scripts/72_rig_digital_twin.py`: the whole optical chain in software —
screen, blur, vignette, photon and read noise, region averaging — so the
questions Arm B depends on could be asked before any part was ordered. Three
findings, each of which would otherwise have surfaced only with hardware on the
bench, and two of which would have wasted the build.

**The rig as specified was far too easy.** At 100% modulation depth with 20×20 =
400 pixels averaged per channel, it decodes direction to **0.0°** of error
against an 89° chance level. Cortex sits at 54.6° against 90.7°. Two things
follow and both are fatal: a comparison between a perfect decoder and one barely
above chance measures difficulty rather than neurons, which is the one thing Arm
B exists to rule out; and no fault can move an error already at zero, so there
would have been no severity ladder either. I would have built it, recorded for
weeks, and got an uninterpretable answer.

The fix costs nothing: modulation depth 0.00211 instead of 0.5, and 4 pixels per
channel instead of 400. That lands at 54.2° against 89.5°, a margin of 35.3°
against cortex's 36.1°. Matching the margin over each system's *own* measured
chance is the right target, because the two chance levels are different numbers.

A wrong turn worth recording: the obvious fix, adding independent noise to each
patch, barely works. 384 channels average independent noise away — at a noise
level of 32 the rig still decoded to 14°. What limits a real neural population
is variability *shared* across channels, which no amount of averaging removes.

**The screen physically cannot display the calibrated stimulus.** The depth asks
each patch to swing by about half of one brightness level, 126.96 to 128.03 out
of 255, and a display emits whole levels only. The `int()` in `rig/stimulus.py`
would have discarded the entire signal and the rig would have recorded nothing
but noise. `rig/stimulus.py` now dithers spatially against a fixed mask: 1600
screen pixels per patch give 1/1600-level resolution, and the camera's optics
average over the patch. Verified to track a target mean to 0.01 of a level.

**Faults have to be applied in the light path, not to the recorded numbers.** An
earlier version of the model dimmed the captured values and reported that an ND
filter had no effect on decoding. It does not, applied there — the decoder
standardises each channel, so a pure rescale vanishes. Dimming actual light
costs photons and therefore costs signal-to-noise. With the fault applied before
the sensor noise, all four modes give monotone ladders, +12.6° to +36.0°.

**Wrote `research/BUILD_MANUAL.md`**, 900 lines, assuming no hardware
experience: the impact case with its assumptions stated rather than asserted, a
table tying every computational finding to the physical test it motivates, five
gates to clear before spending money, the build step by step, fourteen bench
tests each with a written fallback, and a contingency tree so that an unexpected
result never ends in a stop.

**Wrote `scripts/73_monitorability_certificate.py`**, the instrument's readout:
independent samples per session, lead time, false-alarm rate, gates passed, and
a verdict conditional on a stated budget. Run on T11 it returns NOT MONITORABLE
at 0.1 false alarms/hour — 2 of 5 gates, lead time −20 s, 3.4 false alarms an
hour. The same command will run on rig recordings, which is what makes the two
systems comparable for the first time.

The command checker earned its keep again: it failed the moment the manual
referenced `scripts/73_monitorability_certificate.py` before that file existed.

## 19 September 2026 — Auditing the build manual found four broken commands and a silent gap

Went back over `research/BUILD_MANUAL.md` asking whether a person following it
would ever have to write code. The answer was yes, a lot, and auditing that
turned up worse.

**The command checker was only looking at half the project.**
`69_command_check.py` scanned for `python3 scripts/...` and ignored
`python3 rig/...` entirely. Widening it found **four documented commands that
simply do not work**:

- `rig/capture.py 500 rig/test_block.npy` — positional arguments that
  `capture.py` has never accepted. In `RIG_PROCEDURE.md`.
- `rig/capture.py 15000 data/raw_rig/...` — same mistake, in two documents.
- `rig/to_mat.py --block ... --stimlog ...` — missing the required `--session`
  and `--blocknum`. In `EXPERIMENTAL_PROCEDURES.md`.
- `rig/to_mat.py --npy ... --stim ... --out ...` — none of those three flags
  exist. **I wrote that one two days ago**, in the build manual, in the
  calibration step.

A reader following any of those would have stopped dead. Widening the checker
needed a second mechanism: `rig/stimulus.py` and `rig/capture.py` parse their
arguments at import time and have no `main()`, and they import `pygame` and
`picamera2`, which do not exist off the Pi. Those are stubbed and the module is
executed with `parse_args` patched to stop it the moment it succeeds.

**A worse one, found by asking whether B-9 could actually run.** B-9 is the main
cross-system comparison — the whole reason the rig exists. It says to run
`scripts/66_window_spacing.py`. That script had `SOURCES` hardcoded to T11 and
T5, so a rig participant could be recorded, injected, decoded and scored, and
the script would report nothing about it **while still printing PASS**, because
it found the two files it was told to look for. `scripts/70` had the same list.
Both now discover any participant that has been through the harness. Outputs are
byte-identical for T11 and T5, so it is a pure refactor.

That is the second hardcoded-list failure in three days, after the command
checker silently shrank from 69 commands to 19 on the 17th. The pattern is
worth stating plainly: **a gate whose scope is a hand-maintained list will go
stale, and it will keep printing PASS while it does.**

**Then wrote the five programs the manual had been assuming.** The manual said
things like "run the stimulus in one window and the capture in another" and
"cross-correlate on your own computer", which describe work rather than provide
it. Now written and tested:

- `rig/run_block.py` — one block end to end, logging every setting to
  `rig/blocklog.csv`. The command to type most.
- `rig/bench.py` — the bench checks as subcommands: `darkframe`, `lag`,
  `dither`, `margin`, each printing PASS or FAIL with what to do about it.
- `rig/run_batch.py` — 265 blocks unattended from a plan file, skipping any
  already recorded so an interrupted run resumes.
- `rig/motor.py` — the stage rotation in real degrees.
- `rig/logtemp.py` — temperature, so warmth and drift stay separable.

Also added imposed drift to `rig/stimulus.py`: an Ornstein-Uhlenbeck brightness
wander with a controllable time constant, which B-14 needs and which did not
exist. The realised gain is written to the frame log rather than reconstructed.

Tested `bench.py` against a synthetic block with a deliberate 3-frame lag: it
recovered exactly 3. `dither` passed. `margin` correctly FAILED on a block built
too easy, and printed the right fix. `run_batch.py --make-sweep-plan` produces
265 blocks and 22.1 hours, matching `scripts/71_drift_sweep_design.py`.

`research/RIG_CODE.md` is the index, with the fallback table and the full source
of every program inline, so a lost file can be retyped.

## 19 September 2026 — Decision: retarget P-R1 and P-R2 to the fault-free figures

Took option 1 of `RIG_PREREGISTRATION.md` §11. Both predictions had derived
their thresholds from claim C18's pooled 0.902 and 0.784, which turned out to be
raised by the sub-threshold fault ramp injected into those episodes rather than
measured on fault-free recording. Written up as Amendment 1, §12, with the
original wording preserved rather than overwritten.

**P-R1** was "non-overlap lag-1 r ≥ 0.70", chosen to sit "just below both"
participants. On the fault-free figures — 0.085 on T11 and 0.435 on T5 — it sits
*above* both. It is now a band, −0.12 to +0.54, being the union of the two
participants' 95% intervals.

I am not pretending that is a strong prediction. The band covers about a third
of the range a correlation can take, and it rests on 17 episodes on T11 and 15
on T5 with intervals wide enough that T11's covers nearly everything plausible.
It rules out a rig pinned at zero or pinned at its estimator ceiling, and very
little else. Writing it down as a sanity bound rather than dressing it up as a
test.

**P-R2 changed direction entirely.** It predicted effective independent samples
**below 2**. Fault-free cortex gives **8.44** on T11 and **2.75** on T5, so the
bar was not merely mis-set — it pointed the wrong way. Keeping the same form
with a new number would have been dishonest, so it was rewritten to test the
*mechanism* instead of the level: on the rig, sub-threshold faulted episodes
will show a non-overlap correlation at least 0.20 above fault-free ones.

That is the better prediction and it is the one carrying the weight now. The
rise on cortex is +0.838 on T11 (0.085 → 0.923) and +0.390 on T5 (0.435 →
0.825): large, same direction on both participants, and measured on hundreds of
episodes rather than seventeen. The 0.20 bar sits below the smaller of the two
deliberately, so the prediction is not a restatement of the cortical numbers. If
the same rise appears in a camera, the mechanism behind C04 and C18 belongs to
monotone degradation in any many-channel drifting sensor and not to neurons,
which is exactly what Arm B exists to establish.

P-R3 to P-R7 are untouched; none of them derives from C18.

Gate 4 in the build manual is now closed and the build is unblocked.

### Audited the whole repository afterwards

- **Every backticked file path** in every document: six did not exist. Five are
  files the experiment creates (`rig/blocklog.csv`, `rig/darkframe.npy`,
  `rig/stim_log.csv`, and two rig outputs), which are legitimate forward
  references. One was a real error: the build manual named
  `reports/MONITORABILITY_CERTIFICATE.md`, but the certificate carries the
  participant in its filename, so a rig certificate could never overwrite a
  neural one. Fixed.
- **Every program named in a document:** `rig/daily_session.py` was referenced
  in two documents, in a cron line, and did not exist. That is the natural-drift
  arm — six to ten weeks unattended, the arm P-R7 is judged on. Written. Its
  session number comes from the calendar rather than a counter, so a missed
  night leaves a visible gap instead of silently renumbering everything after
  it, which matters on an arm that runs unwatched for weeks.
- **`RIG_CODE.md` was already stale.** It inlines the full source of every rig
  program so a file lost from an SD card can be retyped, which makes it part
  hand-written and part generated — the exact shape that cost this project
  `ACHIEVABILITY.md` in August and `DATASET_EXPLORATION.md` in September. Wrote
  `tools/refresh_rig_code.py`: prose above the marker is never touched, source
  below it is regenerated, and `--check` fails if they have drifted. It reported
  STALE the first time it ran, which is the point.
- **Cross-checked every headline number** against its JSON source: the
  fault-free and pooled correlations, the decoder's 54.6° against 90.7°, the
  36.1° margin, the twin's 0.00211 depth and 35.3° margin, the 4–811 s sweep
  band, and 5 levels × 53 blocks = 22.1 hours. All consistent.

## 19 September 2026 — The monitor was running at the wrong timescale

Asked what the real-world impact of a negative result actually is, and going
back through `reports/OPERATING_POINT_BOUND.md` found the answer had been
sitting there unread. The within-session monitor fails because a budget of 2.4
alarms a day spread over **720 decisions an hour** demands a per-decision
false-positive rate of 1.4e-4, which needs an AUC of 0.9992 against an observed
0.693. The information is present. The decision rate destroys it.

Put that beside claim C04 — a session holds roughly one independent measurement
— and the error is obvious in hindsight: **the monitor was making 720 decisions
an hour out of one measurement's worth of evidence.** That is a sampling-rate
problem, self-inflicted, and nothing in this project had asked what happens at a
different rate.

So I asked. `scripts/74_session_level_monitor.py` makes **one decision per
session** instead, using a neural-only drift measure — each session's covariance
geometry compared against the first, no labels and no performance data.

On T11, 15 sessions across 142 days: **rho = −0.818, p = 0.0002** against median
angular error. Warning when the drift measure falls below 0.55 fires **31 days
before** the sustained failure, with **no healthy session warned first**. Looser
thresholds buy more lead at the cost of unnecessary recalibrations: 43 days for
2, 69 days for 5. Same signal, same participant, same recordings that produced
−20 seconds within a session.

**Two things stop this being a result yet, and both are recorded rather than
smoothed over.**

First, it is **exploratory and was not preregistered**. Everything else in this
project fixed its predictions before looking; this looked first. It is a
hypothesis the data generated, and presenting it as anything else would be the
exact failure the whole preregistration apparatus exists to prevent.

Second, and worse: **T11 recovers after its first crossing.** Error passes the
threshold at day 727, returns to 21.8° at day 751, then collapses at 758. So
"lead time" is 31 days or 0 days depending on which crossing counts as the
failure — which is precisely the problem that motivated building fault injection
in the first place. I nearly reported the flattering number without noticing.
The script now computes both definitions and the report says having to choose is
itself the finding.

What this changes about the rig: Arm B was built to ask whether the
within-session limit is neural-specific. Testing the session-level monitor is a
better use of it, because constructed onsets are exactly what the false-alarm
rate needs and there is only one degradation event on T11 to learn from. That is
a December decision, not one to make while writing it up.

## 19 September 2026 — Audited my own session-level result and found three errors

Asked to re-check everything rather than re-run the gates. The gates all passed
before this and all pass after, which is the point: none of what follows was
detectable by them.

**Error 1: I described the drift measure wrongly, twice, in the same sentence.**
The report said the measure "uses no performance data and no labels; it compares
each session's neural covariance geometry against the first session." Reading
`scripts/05_check_decoder_stability.py`, `cosine_to_first_session` is nothing of
the kind. It fits a linear map from the neural features to `cursorVel` in every
block and compares the *fitted weights* across sessions. Not covariance
geometry — fitted decoder weights. And not neural-only — it uses the decoder's
own output stream.

It is still free of task labels and performance measures, and both its inputs
are logged automatically during ordinary use, so the deployability claim
survives. But "neural-only" was load-bearing in how I presented this and it was
wrong.

**Error 2, and the one that matters: I never ran the control I had flagged.**
I wrote "both curves move with time; that the neural measure leads performance
is consistent with a common cause" into the limitations and then quoted
rho = −0.818 as though that had been dealt with. It had not. Running it:

| | T11 | T5 |
|---|---|---|
| Raw rho | −0.818 | −0.943 |
| Day vs drift measure | −0.939 | −0.771 |
| Day vs error | +0.750 | +0.829 |
| **Partial, day controlled** | **−0.500 (p = 0.058)** | −0.852 (p = 0.031) |
| **First differences** | −0.679 (p = 0.008) | **+0.100 (p = 0.873)** |

**Neither participant passes both checks.** T11 survives first differences and
falls short on the partial; T5 is the reverse, and on differences its
correlation changes sign. The raw numbers are inflated by the shared time trend,
exactly as the limitation I wrote had warned, and I quoted them anyway.

The 31-day lead time is still a true description of what happened in T11's
record. It is not evidence the same thing would happen again, and the report now
says so in the sentence immediately after the claim rather than in a limitations
section at the bottom.

**Error 3: one of my own patches silently deleted a section.** An earlier edit
replaced a span of the report builder that ran from the per-participant loop to
the file write, which swallowed the entire "what would have to be true before
this is a result" section. The report shipped without its limitations list and I
did not notice, because the script still ran and the gates still passed. Restored
and extended.

The pattern across all three: **the gates check that numbers match their
sources, that commands run, and that claims are registered. None of them checks
whether a sentence describing a number is true.** That gap has now cost this
project a mislabelled C18, a "healthy" episode set that was not healthy, and
now a drift measure described as something it is not. Worth remembering when
the temptation is to trust a green board.

## 19 September 2026 — Re-audited the rest of the repository, and nearly lost the headline result

Applied the same method to everything else: read what the code does, then check
whether the sentence describing it is true. Two findings, one of them the
biggest of the project.

**C04 was wrong as stated, and C04 is the most load-bearing claim here.** It
read: *"A session contains roughly one independent measurement: lag-1
autocorrelation 0.995 (T11) and 0.980 (T5)."* Its note said effective samples
"stay below 1 at every spacing". Both are the same defect I corrected in C18 in
September and then never traced back to C04. That pool is about 18 to 1
sub-threshold fault ramps. Fault-free at the same spacing: **0.893 and 0.894,
for 3.12 and 2.35 effective samples** — not below 1, and not "roughly one
measurement".

Where the claim is *used* it still holds: C04 justifies bootstrapping over
episodes when scoring detector performance, and detector performance is measured
on faulted episodes where the windows genuinely are dependent. The scope of the
sentence was wrong, not the arithmetic. Both C04 and C18 now say which pool they
describe, and the amendment is on the claim rather than buried.

**Then the one that could have unravelled everything.** Following the same
mislabel into `scripts/21`, the silence gate — the binding gate, the one that
disqualified all 48 configurations and makes this project's result negative — is
computed on `healthy_test = test[~test.crossed]`. That is the same mixed pool.
**A rising risk score during a fault ramp is the detector working, not a silence
failure.** If the gate had only failed because of that, the entire negative
result would have been an artefact of a word.

It is not. On genuinely fault-free episodes:

| | fault-free | all not-crossed (what the gate uses) | bar |
|---|---|---|---|
| T11 | **76.5%** | 98.1% | 10% |
| T5 | **100%** | 100% | 10% |

The gate fails either way, and not marginally. **The headline negative result
stands.** But the published 98.1% is inflated by the mislabel and the honest
figure for healthy operation is 76.5%; the two are not interchangeable and I
have been quoting the wrong one.

The false-alarm rate has the same problem and **cannot be fixed the same way**.
It is also measured on the not-crossed pool, so alarms during sub-threshold
ramps count as false. Restricting to fault-free leaves 17 and 15 episodes, about
1.4 hours, and a 0.1-per-hour budget is not estimable from that. Constructed
onsets on the rig are the only way to measure it — which is a better argument
for building the rig than the one it was built for.

Added the severity-split silence gate to `scripts/70` so this is committed code
rather than a one-off, and it runs every time that script does.

**The lesson is the same one as this morning, now three findings deep.** The
gates verify that numbers match their sources. They cannot verify that a
sentence about a number is true, and every significant error in this project has
been of that second kind: "healthy" meaning not-crossed, "neural covariance
geometry" meaning fitted decoder weights, "a session" meaning a faulted session.

## 19 September 2026 — Propagated the C04 correction, and drew a line about what not to edit

Having amended C04 and C18, checked whether the correction had actually reached
the documents. It had not: twelve places still asserted the unqualified version,
including the first row of the build manual's tie-in table and the "what this
experiment tests" section of the procedures — the two documents I would actually
work from, and the one I would explain at a fair.

Corrected the **live** documents: `BUILD_MANUAL.md`, `EXPERIMENTAL_PROCEDURES.md`,
`RIG_PREREGISTRATION.md` §0, and `RIG_PROCEDURE.md`, whose table still told a
reader to compare the rig against 0.902 / 0.784 when the amendment says to use
the fault-free figures.

**Did not edit the frozen records**, and the distinction is worth stating because
it would be easy to "fix" them and destroy something. `UNIT_OF_ANALYSIS_NOTE.md`,
`INVARIANT_DETECTOR_NOTE.md`, the feature and combination preregistrations and
`ORIGINAL_DATA_COLLECTION_DESIGN.md` all quote 0.995 as a property of a session.
That is what was believed when each of those studies ran, and rewriting them
would turn an accurate record of the project's thinking into a false one.
Each now carries a banner saying the figure has since been qualified, pointing
at the amended claim, and saying explicitly that the document is left as written
on purpose.

The rule I am adopting: **a document that tells you what to do gets corrected; a
document that records what was done gets annotated.** Three days of audit have
produced a lot of corrections, and without that line the project would quietly
lose its own history.

## 19 September 2026 — Redesigned Arm B around what the audit found

The physical plan still reflected the question the project had before the audit.
Asked what the rig should now measure, and the answer was already in the
repository, unread. `reports/OPERATING_POINT_BOUND.md` — written weeks ago —
ends with this:

> *"A deployed decoder-health monitor does not need to re-decide every 5
> seconds. 'Should this session be flagged for a recalibration check?' is a
> once-per-session question, and at that rate the same detector faces a
> per-decision false-positive budget four orders of magnitude looser."*

It even computed the consequence: a session-level AUC of **0.933** flags 80% of
degrading sessions while wrongly flagging 10% of healthy ones. The monitor
reaches **0.673** (T11) and **0.742** (T5). That is a gap of about 0.2, and
nothing downstream had acted on it. The rig was still being designed to ask
whether the *within-session* limit is neural-specific.

Three audit findings together make that the wrong thing to spend the recording
time on:

1. The failure is located and quantified — a gap to close, not a wall.
2. **The false-flag rate cannot be estimated from the archived data at all.**
   Fault-free it rests on 17 and 15 episodes, about 1.4 hours, against a budget
   of 0.1 per hour.
3. The negative result is real without the rig: the silence gate fails on
   fault-free episodes too, 76.5% and 100% against a 10% bar.

So Arm B's centrepiece is now the **session-level monitor study**, and
`scripts/75_session_monitor_design.py` computes its schedule rather than guessing
it: **101 healthy sessions and 101 with a constructed degradation, about 17
hours**, giving a session-level AUC to ±0.036 and a 10% false-flag rate to within
about a third of itself. The binding constraint is the false-flag rate, not the
AUC — worth knowing, because it means healthy recording time is what the study
is actually short of.

**A trap I nearly walked into.** The easiest comparison — proving the rig beats
0.673 — needs only 12 sessions per arm. I had that as the headline until I
looked at what it means: nobody doubts the rig can beat 0.673, and a study
powered only for that answers nothing. The report now says so explicitly and the
schedule is driven by precision and the false-flag rate instead.

**The argument for building the rig is now much better than the one it was built
on.** It is not "a camera might behave like a brain". It is: *the number this
project's conclusion rests on cannot be measured on any existing dataset,
because measuring it needs two hundred fault-free sessions and no participant
can sit through that. A box with a camera in it can run unattended for a
fortnight.*

Added P-R8 (session-level AUC above 0.80 — a bar the archived data fails, and
well short of the 0.933 that would license claiming success) and P-R9 (the
false-flag rate becomes estimable at all) as Amendment 2. P-R1 to P-R7 are
unchanged and still run; the drift sweep survives as optional arm B-15.

**What this is not.** It is not relaxing the target after failing to meet it.
The 0.1-per-hour budget is unchanged. What changes is how many decisions it is
divided among — a different quantity the original design conflated with it, and
the reports say so in those words wherever the new number appears.

## 19 September 2026 — Reassessed again: the rig should measure a curve, not confirm a number

Pushed on two things: that there has to be real physical validation, and that
the project must produce its own data rather than re-analysing somebody else's.
Both were fair, and the design I had written that morning only half answered
them.

**What was wrong with it.** B-14 as first written recorded 202 rig sessions — so
it *was* the project's own data — but it used them to test whether the monitor
clears a **target of 0.933 derived from Pun et al.'s recordings**. The rig data
would have been confirmatory. The interesting number would still have come from
somebody else's dataset.

**What the rig should measure instead.** The audit found the monitor failed
because a per-hour alarm budget was divided among 720 decisions an hour. That
implies something more general than a fix for one monitor: **deciding less often
should make monitoring easier for two compounding reasons** — a looser
per-decision budget, and more evidence behind each decision. If that holds there
is a *decision-rate law* for any drifting many-channel sensor: detection at a
fixed false-flag rate, as a function of how often you decide. **No such curve
exists for any system.**

`scripts/76_decision_rate_curve.py` measures it on the archived data, and the
result is the best possible argument for building the rig:

| | T11 | T5 |
|---|---|---|
| Direction | **rises** (+11.5%) | **falls** (−18.2%) |
| Detection at 720 decisions/hour | 85.1% (CI 62.6–98.7%) | 86.4% (CI 66.9–93.8%) |
| Fault-free episodes behind the threshold | 29 | 21 |

The two participants **disagree about which way the curve goes**, and the
intervals span 62% to 99% because a 10% false-flag threshold is the 90th
percentile of 29 episodes — two or three in the tail. The archived data raised
this question and demonstrably cannot answer it.

**A bug in my own first attempt, worth recording.** I initially scored "one
decision per session" as the first window of the session rather than an
aggregate over all 55. That is not a slower decision rate, it is throwing away
54/55 of the evidence, and it produced a fake collapse to 12.6% and 4.6% that I
briefly took for a finding. The real formulation couples both effects: at
spacing k you make fewer decisions AND each pools the k windows since the last.

**The efficiency that makes this affordable.** The decision rate is an *analysis*
choice, not a recording choice. A session recorded once can be scored at every
rate afterwards, so one campaign yields the entire curve rather than one point
per arm.

Made P-R10 the primary prediction of Arm B: detection at least 10 points higher
at one decision per session than at 720 an hour. P-R8 and P-R9 survive as
secondary readouts of the same recordings. All three possible outcomes are
publishable and the project genuinely cannot predict which it will get — a
falling curve, as T5's is, would mean the correct design move is the opposite of
the one this analysis suggests, which is the outcome that would most change what
a reader does.

The binding constraint is the tail of the fault-free distribution, so 101 healthy
sessions is a **floor** and healthy recording is the only thing that buys
precision. That is now stated in the manual rather than left as a target to hit
and stop.

---

## 20 September 2026 — Built the physical phase's code, and the code corrected the plan twice

Wrote the eleven scripts that take the physical phase from an empty box to its
four reports, plus the build manual, the code index, the collection protocol and
the analysis guide. Everything is on branch `claude/physical-validation-phase`.

Two things I had written into the experiment plan turned out to be wrong, and
both were found by implementing them rather than by re-reading them.

### 1. 101 healthy sessions cannot demonstrate the false-alarm budget

`02_EXPERIMENTS.md` said "101 healthy sessions minimum" and "record more if time
allows". I never attached a number to "more", and when I did the arithmetic
while writing `make_session_table.py`, the honest number was much larger than
the floor.

Suppose the monitor is perfect and produces **zero** false alarms. Zero is not a
rate; it is an upper bound. The rule of three says no events in H hours bounds
the true rate at about 3/H per hour. For that bound to reach the 0.1/hour budget
**H must be about 30 hours of held-out healthy recording.**

101 sessions is 8.4 hours in total. After the fit and validation groups take
their share, roughly **4 test hours** remain, supporting a bound of about
**0.75/hour** — seven times the budget.

So: 101 sessions is enough to catch a monitor that is *noisy*. It is not enough
to show a *quiet* one meets the budget. Those are different claims and I had
been assuming the campaign could make the second one.

This is the same family of mistake as the estimator-ceiling error from earlier
in the project: treating a measurement's limit as a property of the thing being
measured. Both scripts now print the arithmetic for whatever has actually been
recorded, so the write-up can make whichever claim the data supports. The fix
costs four unattended nights instead of one, which is the cheapest correction
this project has ever had to make.

### 2. `analyze_correlation.py` and `analyze_leadtime.py` disagreed about lead time

Written two days apart, and they measured different things under the same name.
`analyze_correlation.py` computed lead time as *drawn onset − warning time*;
the computational half measures it as *performance failing − warning time*.
Those are genuinely different quantities, and I had not noticed because each
script was correct on its own terms.

Both are worth having, so both are now defined once, in `monitor.py`, and named
apart:

- **lead time** = when decoding actually failed − when the monitor warned.
  Same definition as the computational half, so the two compare.
- **detection delay** = when the monitor warned − the drawn onset.
  **New here.** Not computable on any archived human recording.

This is the third time in this project that two files have quietly computed
different things under one name. The shared-core file exists because of that
pattern, not because of an abstract preference for not repeating code.

### Three smaller things the implementation forced me to decide

**A warning is timestamped at the END of the window that produced it.** A window
covers 30 seconds and its score cannot exist until the last of them has
happened. Timestamping at the window's start would credit the monitor with
knowing something up to half a minute before the data existed and would inflate
every lead time by that much. There is no version of this that flatters the
monitor honestly, so it is stated in the code and in the report rather than
buried.

**A warning before the drawn onset is a false alarm, not an early detection.**
If the warning window *ends* before the fault started it contains no faulty data
at all. Counting those as detections is the easiest available way to manufacture
a positive result here, so `make_session_table.py` flags them and every timing
figure excludes them. The dry run produced one, which is how I noticed it needed
handling.

**The decoder is frozen by default.** Fitted once on the earliest healthy
sessions and never refitted, because that is what happens to a real implant and
what the computational half does. `--decoder per-session` is available, and the
analysis guide says: if a result appears with a frozen decoder and vanishes with
a per-session one, it is a result about **staleness** and must be described that
way.

### Two bugs in my own self-test, caught by making it strict

The first version of `monitor.py --selftest` printed `PASS` while reporting a
risk score of `nan`. The comparison `nan <= x` is False, so the failure check
passed. Fixed by testing for finiteness explicitly before comparing — and the
underlying cause was that the fake session was too short to have any windows
lying entirely after the fault.

The second version then failed for a fake reason: I generated the healthy and
faulty runs with different random seeds, so the channels had different tuning
and the detector flagged the faulty run as anomalous from its first window.
That is a property of my fake data, not of the monitor. Same seed for both now,
so the only difference is the fault.

Neither bug would have reached a result, but both would have made the self-test
useless as a check, which is worse: a check that always passes is indistinguish-
able from no check at the moment you most need one.

### The command gate found two more

`scripts/69_command_check.py` — which exists because four documented rig
commands were once broken — now covers `physical/`. On its first run over the
new documents it rejected two commands. One was a real defect: `monitor.py`
read `--selftest` straight out of `sys.argv` instead of using argparse like
every other script, so nothing could check it. The other was a defect in the
checker: it split commands on whitespace, so a documented
`--note "applied filter ~4 s late"` looked like three stray arguments. It uses
`shlex` now. 146 documented commands, none rejected.

### What is deliberately not built

`08_WHAT_COMES_AFTER.md` decides the prototype question *before* results exist.
Three of its five outcome rows say **no device**, because the computational
evidence is a −20 s lead time at 3.4 false alarms an hour and a box that issues
those warnings would be a box that does not do what its label says. What gets
built depends on which row the experiments land in. Writing the table now is
what stops a disappointing result from quietly becoming a demonstration.

---

## 20 September 2026 (later) — P-5 had no code, and the repository had two physical designs with nothing saying which was current

Two problems, both of the same kind: a document promising something no code
does, and code that no document points at.

### P-5 was written down and never implemented

`02_EXPERIMENTS.md` said the undesigned-fault sessions would be "analysed in a
separate table from P-3". Nothing did that. Worse, the instruction in
`06_DATA_COLLECTION.md` for how to record them was actively harmful: it
suggested drawing them `--healthy` and noting the real onset by hand. A session
drawn healthy goes into the **fault-free arm**, so following that instruction
would have put ten sessions containing deliberate faults into the very group the
false-alarm rate is measured on — the single worst thing that could happen to
this phase's main measurement.

I wrote that instruction myself, four days ago, while writing the protocol
without the code in front of me. It is a good argument for writing them
together.

What exists now:

- `note_onset.py` records when a hand-caused fault actually started, from a
  stopwatch, after the recording. It refuses to overwrite; `--replace` exists
  and asks for a research-log entry, because a silently corrected onset is
  indistinguishable from an onset adjusted to improve a result.
- `run_session.py --undesigned "what you are about to do"` records without
  demanding a drawn plan and tells you to note the onset immediately.
- `make_session_table.py` **refuses to score a P-5 session whose onset was never
  written down**, and names it. Without that guard the session reads as healthy
  to every other piece of code.
- `analyze_leadtime.py --undesigned` reports them separately, with a direct
  comparison against P-3 and a line saying that at ten sessions only a large gap
  is detectable — read a small one as *not measured*, not as *no difference*.

A stopwatch is weaker evidence than a checksum, so the two are never pooled.
What P-5 keeps is the part that matters: nobody designed what those faults would
look like.

**A bug the dry run caught.** My fake P-5 sessions matched none of the fault
branches in `dryrun.py`, so they were healthy recordings wearing a fault label,
and the fake detection rate came out at 0%. I nearly read that as "undesigned
faults are hard to catch" before checking what the fake data actually contained.
That is exactly the trap a dry run exists to spring, and it sprang on me.

### Six documents described a design that no longer existed

The physical phase was rebuilt yesterday and today, but `research/` still held
the earlier version — a build manual, a code index, a procedure document, a
preregistration, phases 7–10 of the procedures, and stage 9 of the replication
guide — with nothing saying which was current. Somebody opening
`research/BUILD_MANUAL.md` had no way to tell it was not the build manual any
more. The replication guide was still instructing the reader to freeze the old
preregistration and build from the old procedure.

Every one now carries a banner naming its replacement. **None was rewritten.**
The route a design took is part of the record, and a document quietly edited to
match a later decision records nothing.

The one that mattered most is the preregistration, which gets **Amendment 3**
rather than a banner alone. A preregistration's entire force comes from being
amended in public, so §14 states what carried over — the apparatus, the 36.1°
difficulty match, the 0.1-per-hour budget, the decision-rate curve, the
no-human-participants constraint — and what did not: **P-R1 through P-R10 are
not carried forward, and no result from the physical phase should be reported as
confirming or refuting them.** Quoting an old prediction against data collected
to answer a different question is precisely the practice that document exists to
prevent.

**A hazard the banners all repeat**, because it is real and silent: `rig/` and
`physical/code/` keep separate `preferred_directions.npy` files — the file that
decides which patch on the screen is which channel. Recordings made under one
cannot be compared with recordings made under the other, and **nothing in the
data would reveal that they had been mixed.**

**The September submission gets a status note, not an edit.** It is the plan as
submitted and will not be rewritten. The note tabulates what changed and says
that only Section C's physical half has to be rebuilt for December.

### Two things found while doing the above

The rig preregistration had **two sections both numbered 11**, and its
**amendment log said "(empty)" while three amendments existed**. The log now
lists them and says plainly that it was not being kept, rather than being
backfilled as though it had been. A log filled in afterwards is not a log.

---

## 20 September 2026 (later still) — the session-level target was never derived from the budget

Found while checking whether `reports/SESSION_MONITOR_DESIGN.md` still agreed
with the physical phase's sample sizes. It did not, and the reason turned out to
be an error in a headline claim rather than a difference of framing.

### What was wrong

**Error 1: "four orders of magnitude looser."** `scripts/28` said that asking
the monitor once per session instead of every five seconds gives a per-decision
false-positive budget four orders of magnitude looser. It does not. The
looseness is exactly the pooling factor — the number of windows in an episode —
which is **55 on T11 and 42 on T5**, about **1.7 orders of magnitude**. Four
orders would need one decision per fourteen hours.

**Error 2, the one that matters: the 0.933 target was never derived from the
budget.** It was computed as `auc_needed(0.10)` — a hardcoded 10% false-flag
rate that appears nowhere in this project's design. At one decision per
4.6-minute episode, flagging 10% of healthy episodes is **1.31 false alarms an
hour**, which is **thirteen times** the 0.1/hour budget this project set and has
never relaxed.

Judged at the actual budget:

| | T11 | T5 |
|---|---|---|
| Per-decision FPR the budget allows | 0.0076 | 0.0058 |
| AUC needed for 80% detection there | **0.990** | **0.991** |
| AUC quoted since 6 September | 0.933 | 0.933 |
| Observed | 0.673 | 0.742 |

### What it changes, and what it does not

**The direction of the decision-rate argument survives.** Deciding less often
genuinely does loosen the per-decision budget, and it does so by a measurable,
derivable factor. That part is fine.

**The magnitude was overstated and the conclusion oversold.** Aggregating to
session level moves the requirement from 0.9992 to **0.990**, not to 0.933.
Against an observed 0.673–0.742 the gap stays very large. `OPERATING_POINT_BOUND`
described this as moving the problem "from impossible to merely hard"; that was
premature, and the report now says so in those words.

**It does not relax the budget.** 0.1 per hour is unchanged. What changed is
that the session-level target is now computed from it instead of from a round
number.

### How it got there, and what stops it recurring

`AUC_TARGET = 0.933` sat in `scripts/75` as a **literal transcribed by hand**
from `scripts/28`'s report. So when 28 was corrected, 75 went on quoting the
superseded figure, and nothing noticed — the reproducibility audit's producer
check only tracks files a script *reads*, and a hardcoded constant reads
nothing.

Both `scripts/75` and `scripts/37` now read the target from
`data/processed/operating_point_bound.json`, which `scripts/28` writes. That
file did not exist before today; 28 wrote only a markdown report, which is
precisely why the constant had to be copied by hand.

### Why the 10% figure is kept rather than deleted

It is a legitimate answer to a different question — "what AUC gives 80%
detection at a 10% false-flag rate?" — and deleting it would hide the mistake
instead of correcting it. Both numbers are now in the table, each labelled with
the question it answers and what it costs in alarms per hour.

### What was already right

The physical phase's `analyze_decision_rate.py`, written yesterday, computes
`per_decision_fpr_allowed = budget / decisions_per_hour` directly and chooses
each rate's threshold to meet the per-hour budget on held-out healthy sessions.
Its docstring already said "0.0083 instead of 0.00014 — sixty times as much
room". Doing that arithmetic independently is what made the discrepancy visible;
if I had reused the 0.933 figure the error would still be in place.

`physical/docs/07_ANALYSIS.md` now states the corrected numbers explicitly, so
P-6 does not inherit an overstated prior: the looser budget alone is **not** a
rescue, and what P-6 measures is whether the second mechanism — more evidence
per decision — buys anything on top of it.

### Documents left quoting 0.933

`research/RIG_PREREGISTRATION.md`, `research/BUILD_MANUAL.md` and
`research/EXPERIMENTAL_PROCEDURES.md` still contain it. They are superseded
documents, each already carrying a banner, and they are kept unchanged as the
record. `reports/OPERATING_POINT_BOUND.md` names them so a reader who meets
0.933 there can find out why.

---

## 20 September 2026 (evening) — drafted Sections B and C of the December plan

The September submission describes a physical experiment that no longer exists.
Rather than edit it — it is the document of record and stays as submitted — the
two sections that changed are rebuilt in
`research/RESEARCH_PLAN_DECEMBER_DRAFT.md`, from `physical/docs/01`, `02`, `03`
and `06`.

**Section B had to be rebuilt as well as Section C.** Section C cannot be
coherent while Section B still states a hypothesis that has been tested and
falsified. The draft reports that falsification as a result — median lead time
−20 s on T11 and −35 s on T5, 3.4 false alarms an hour against a budget of 0.1,
ten of 48 configurations reaching a positive median lead time and none passing
all five gates — and then states the new hypothesis the physical phase tests.

**Section C's materials list needed no change at all.** Checked item by item
against `physical/docs/03`: the redesign changed which experiments run on the
apparatus, not what the apparatus is made of. Worth recording as a check that
was performed rather than an assumption.

**What the draft adds that September did not have:**

- the 30-hour arithmetic, stated in the procedures rather than left implicit, so
  a reviewer can see why the campaign is four nights rather than one;
- the distinction between lead time and detection delay, since the two were
  being conflated until yesterday and detection delay is the measurement the
  apparatus exists to make;
- the corrected decision-rate figures — 0.9992 at 720 decisions an hour, 0.990
  at one per session — rather than the superseded 0.933;
- a statement that P-5's sessions are never pooled with P-3's, and why;
- the rule that a warning preceding the onset is a false alarm rather than an
  early detection.

**Figures verified against the data before writing, not quoted from memory:**
the lead times and false-alarm rates from the monitorability certificates, 0 of
48 gates from `PHASE3_REPORT.md`, the 36.1° margin, and the two AUC targets from
today's correction. The one change made after checking was to attribute −20 s
and 3.4/hour to a participant rather than stating them unqualified — T5's
false-alarm rate is 0.23/hour, and an unattributed 3.4 would have read as though
it applied to both.

Six items remain open. Only the first — 101 fault-free sessions or about 360 —
changes what gets recorded; the rest are administrative and do not block the
build.

---

## 20 September 2026 (late) — the physical phase had no preregistration

Noticed while writing the December draft: `02_EXPERIMENTS.md` says what each
outcome would *mean*, but nothing said what was *expected*, with numbers. The
superseded `RIG_PREREGISTRATION.md` had that, and its predictions are explicitly
not carried forward. So the phase was about to be built with its predictions
living only in narrative form.

That is the gap that matters most, because it has a deadline built into it: a
preregistration written after the apparatus exists is worth nothing. Written
now, before a single part has been ordered, it is worth what the project's whole
methodology rests on.

`physical/docs/09_PREREGISTRATION.md` — eight predictions, each with its
derivation cited to a file in this repository, what would falsify it, and what
either outcome would mean.

### The ones worth noting

**PP-1 can be un-falsifiable, and says so.** The prediction is that the
false-alarm rate exceeds 0.1/hour. Falsifying it needs the 95% upper bound at or
below 0.1, which with zero observed alarms needs ~30 held-out fault-free hours.
Below that the prediction is **untested, not failed** — a result about the
campaign rather than about the monitor. Writing that into the preregistration is
what stops a short campaign being reported later as though it had tested
something.

**PP-2 is the one most likely to be wrong, and it is flagged as such.** The
silence gate fails on fault-free neural episodes at 76.5% and 100% against a 10%
bar. Predicting it fails again on a box with no biology in it is the obvious
call. But a *pass* would be the more interesting outcome — it would mean the
computational failure is specific to neural recordings, which is a stronger
claim than this project makes anywhere.

**PP-6 is a manipulation check, not a finding.** Detection must rise with
severity. If it does not, the monitor is not tracking degradation, and PP-1 to
PP-5 get reported but not interpreted as being about degradation. Saying that in
advance is cheaper than discovering it afterward.

**PP-8 predicts no direction, deliberately.** There is no measured number
anywhere in this repository from which to derive one for undesigned faults —
every degradation ever tested here was an equation someone wrote. Inventing a
direction would be guessing dressed as a prediction. It fixes the comparison and
the 20-point threshold instead, and states that a smaller gap is **not
measured**, never *no difference*.

**PP-7 is the weakest and is labelled that way.** Two mechanisms argue that
deciding less often helps; the archived data's two participants disagree about
the direction. It is stated directionally anyway, because a preregistration that
declines to predict where a mechanism exists is not doing its job. It also
carries today's correction — the looser budget alone moves the requirement from
0.9992 to 0.990, not to 0.933, so what PP-7 really tests is whether pooling
evidence adds anything on top.

### What I did not do

**I did not choose the thresholds and present them as settled.** §11 collects
all eight judgement calls in one table with what each was drafted at and why,
and marks which are inherited (changing them breaks comparability with the
computational half) and which are genuinely open. §0.2 says outright that this
is an AI-written draft and must not be frozen until the researcher has read
every prediction and made it their own. That is the same discipline the earlier
preregistration used, and it exists because a threshold is a statement about
what would count as interesting, which is not mine to make.

One `[[RESEARCHER]]` field blocks the freeze: the fault-free campaign length.
It is the only judgement call that changes what gets recorded.

---

## 21 September 2026 — reassessed the whole repository; two documents were lying

Asked to go through everything and leave no old information in place. Nothing
was deleted. Every superseded document is kept and marked, because the route a
design took is part of the record — but "kept" and "unmarked" are different
things, and several documents were the second.

### The two that would actually have misled somebody

**`DATASET_README.md` said the dataset had never been downloaded.** Its status
block read *"⚠️ Dataset NOT yet downloaded. Network access to Dryad is blocked...
No claim here has been checked against the actual data files."*

The download manifest says the files arrived at **18:14 UTC on 25 August** — the
same day that status line was last touched. So it was wrong within hours and
stayed wrong for four weeks, by which point the data had been downloaded,
loaded, verified against the depositors' own analysis code, and used for every
result in this repository. **A reader opening that file would have concluded the
project had no data.** Corrected, with the old wording quoted in place, and §7's
"current blocker" marked as the historical record of a blocker that was lifted.

**`reports/PHASE3_REPORT.md` and `reports/OPERATING_POINT_BOUND.md` disagreed
with each other for two weeks.** PHASE3_REPORT §3.5 has given the session-level
AUC target as **0.990 and 0.991** since 1 September, derived from the
per-session false-flag rate the 0.1/hour budget actually allows. It was right
all along. Six days later `scripts/28` began reporting **0.933**, computed at a
10% false-flag rate, and that figure propagated into three other documents
before being corrected yesterday.

**Nothing caught it, and I now understand why.** Every gate in this project
checks a figure against the data file it came from. Both figures were faithful
to their own calculation. *Nothing was checking that two reports agree with each
other.* That is a real hole and it was invisible because each half looked
correct in isolation.

The narrowest fix that would have caught it: make the target a **claim**. Five
added to `31_verify_claims.py` — both budget-derived targets, the 10% target
kept alongside so the two cannot be confused again, the 1.31 alarms/hour that a
10% per-episode rate implies, and the pooling factor of 55 (which is what
"four orders of magnitude" should have said). 102 claims now, all matching.

### Everything else, by what was wrong with it

**Front doors that described only half the project.**

- `README.md` — a "where this is" section at the top, the argument extended from
  five steps to eight so it ends where the project actually is, and the stale
  "ninety-three headline figures" corrected to 102. That sentence now also says
  the script prints the count, so it cannot drift silently a second time.
- `reports/project_guide.html` — masthead redated from 28 August; the fact strip
  corrected (36 → 48 configurations, "Deliverable: Software system" → the
  benchmark and the apparatus, stage, script counts); a panel before the body
  explaining that the goal changed twice and why; the results table corrected
  from 21/5/1/0/0 of 36 to 47/10/3/0/0 of 48, with a note saying what moved and
  why (a fourth transform, and the threshold-search bug that had been reporting
  "no operating point exists" when the truth was "none below an arbitrary
  bound"). The two rows that matter did not move.
- `reports/bad_day_problem.html` — its "Designed: a $115 camera-and-LED array to
  test whether this failure is a fact about cortex" entry was the old framing of
  the apparatus. Rewritten to what it is actually for.
- `reports/monitor_demo.html` — a note saying what the demo cannot show. It
  replays injected faults on archived recordings, which is enough to show the
  monitor working and failing, and not enough to answer either of the two
  questions that decide deployability.

**Documents still presented as current.**

- `PROJECT_DEFINITION.md` — `research/README.md` described it as "still current
  as a statement of what the project is." It is not: the hypothesis it derives
  was falsified and the rig it promotes was redesigned. Both corrected; what in
  it *is* still current (Amendment 1, the ground-truth reasoning) is named.
- `research_plan.md` — the pre-data fifteen-step procedure, now marked as the
  starting position.
- `ORIGINAL_DATA_COLLECTION_DESIGN.md` — its §1 (which gaps archived data cannot
  close) is still exactly right and is why an apparatus exists at all. Its
  *recommendation* is superseded, because the apparatus is now pointed at a
  different question. Noted without touching the body.
- `reports/DRIFT_SWEEP_DESIGN.md` — bannered through `scripts/71`, since the arm
  no longer exists.
- `tools/audit_report/README.md` — the audit PDF it builds is dated 6 September
  and predates two redesigns.

**Two frozen preregistrations quoting the superseded target.** The feature study
and the combination study both quote ≈ 0.93. They are frozen, so no prediction
was touched; each gets an appended amendment stating that the budget-derived
target is 0.990, that the gap they measure against is therefore **larger** not
smaller, and that none of their predictions depends on the target's value.

**`reports/PHASE3_REPORT.md` §7** listed next steps written on 1 September that
did not include what the project actually did. Item 4 added — build an apparatus
where the two missing numbers exist — and a new §9 on what that report could not
settle and why no analysis could have closed it.

### What I take from this

Two of today's findings are the same shape: **a document that was true when
written, was never false in any single edit, and became wrong by standing
still.** Neither was caught by a gate, because gates here check that a number
matches its source — and a stale sentence matches its source perfectly.

The claims added today close that for one specific number. The general version —
checking that two documents agree about the same quantity — is not solved, and I
am recording that as an open weakness rather than implying the sweep fixed it.

---

## 21 September 2026 (later) — reassessed for "could Gayathri do this alone?"

Different question from the last sweep. That one asked whether any document was
out of date. This one asked: **someone is at a bench with a box, the parts, and
this repository, and nobody to ask. What do they hit that is not covered?**

Four things, and one of them was a hole rather than a gap.

### The phase could not draw a figure

Sixteen scripts and not one line of plotting. The computational half has
`scripts/23_benchmark_figures.py`; the physical phase had nothing. A poster, a
slide, and a judge at the table all need pictures, and a picture made by hand in
a spreadsheet is one nobody can reproduce.

`physical/code/figures.py` — six figures, all from stored data, one command.
The two that matter most:

- **`session_detail`** puts the drawn fault onset, the moment decoding failed,
  and the moment the monitor warned on one time axis. It explains the entire
  project in one image, which nothing else in this repository does.
- **`false_alarm_evidence`** draws fault-free hours accumulating against the
  rule-of-three bound, with the 30-hour mark where "zero alarms" finally means
  "inside the budget". The campaign-length argument has been a paragraph since
  yesterday; now it is a picture, and a far harder one to wave away.

Deliberately not drawn: any dual-axis chart pairing lead time against
false-alarm rate, and any single combined score. Opposite signs of "good", and
the trade-off is the finding.

**Two bugs the figures exposed**, which is the usual reason to draw something:

1. `analyze_correlation.py` took `--table` where the other three analysis
   scripts take `--tag`. So it read a *tagged* table and wrote an **untagged**
   result — a dry run silently overwrote the real P-4 output. Four scripts that
   do the same kind of job should take the same arguments; this one did not, and
   the inconsistency was invisible until something tried to find its output.
2. The correlation scatter put every fault-free session on the y-axis, because
   risk scores span three orders of magnitude. The fault-free half is where the
   false-alarm rate comes from, so it has to be visible. Log axis when the range
   warrants it.

### There was no way to exclude a bad session

The protocol has said since it was written that a session is discarded only for
a recorded mechanical reason, never for its result, and that every discard is
logged. **It provided no mechanism.** So the only ways to act on it were to
delete raw data — which nothing here is allowed to do — or to edit the analysis
script, which is worse.

`physical/data/EXCLUSIONS.csv` now exists: `folder,reason,excluded_at`.
`make_session_table.py` honours it, and **refuses outright** if a row has no
reason. An unexplained exclusion cannot be told apart from dropping a session
because of how it turned out, so the file will not let you write one.

This is the second time this week a rule existed in prose with nothing
enforcing it. The first was P-5's onsets. Both were found by asking what the
code actually does rather than by re-reading the document that describes it.

### Nothing checked whether a campaign was still sound

A campaign runs for nights. Almost everything that can go wrong with it produces
**recordings that look fine**: the screen sleeps and every later session is a
dark frame; the room warms and every channel drifts; the disk fills and sessions
truncate; a plan file gets touched and its onset no longer matches its checksum.

`physical/code/health_check.py`, to be run every recording day. Six checks,
about a second. It deliberately **cannot see any result** — a daily check that
could would slowly teach me to stop a campaign when the numbers looked good.

**A bug in my own first version, caught on the dry run.** The drift check
compared the earliest five recordings against the latest five, whatever they
were. On any campaign that ends with degraded sessions it therefore fires every
time — it was measuring the faults, which are *supposed* to change the signal.
Now it compares fault-free recordings only. A check that cries wolf on correct
behaviour is a check people switch off, which is worse than not having it.

### Two documents that did not exist

- **`10_TROUBLESHOOTING.md`** — every situation, organised by when it happens,
  with the command. Camera not detected, screen slept mid-campaign, margin
  drifted, filter applied late, plan checksum changed, no threshold found,
  correlation inconclusive. Ends with what to do when something happens that is
  not on the list, which is mostly: write down what you saw *before* you change
  anything, because fixing it destroys the evidence.
- **`11_SHOPPING_LIST.md`** — what to type into a search box, roughly what it
  costs, what can be substituted, and what can be skipped and at what cost. The
  critical path is four items and about $110; everything else can follow. It
  also names the single most common mistake at this stage, which is buying a
  camera cable separately and getting the Pi 5 kind that does not fit.

### What I notice about all four

None of these is a scientific gap. The design, the code and the preregistration
were complete. **All four are the difference between a project that is specified
and a project that one person can actually run alone** — and I only found them
by changing the question from "is this correct?" to "what happens when she is
standing there at 11pm and it does not work?"

---

## 21 September 2026 (evening) — the analysis would have crashed on the fourth night

Told to keep going after saying there was nothing urgent left. So I went
looking for what happens at scale rather than what happens in a dry run, and
found the worst bug of the week.

### What was wrong

`make_session_table.py` loaded **every recording into memory at once** before
doing anything with them:

```python
sessions = []
for f in folders:
    sessions.append(M.load_session(f, lag))
```

A five-minute session is 15000 frames x 384 channels x 8 bytes = **46 MB**.

| Campaign | Held at once |
|---|---|
| 101 sessions (the floor) | 4.7 GB |
| 217 sessions (the plan) | 10.0 GB |
| 480 sessions (what I recommended) | **22.1 GB** |

A Raspberry Pi 4 has 4 GB. A decent laptop has 8 or 16. **The campaign size I
have been recommending since yesterday would have crashed the analysis**, and
it would have crashed on the fourth night of recording — after thirty hours of
unattended data collection, which is the worst possible moment to find out a
script cannot hold what it just asked you to record.

Every dry run I have done passed, because a dry run is twenty short sessions.
The bug was invisible at the scale I was testing at and fatal at the scale I
was prescribing. I did not notice the contradiction between those two numbers
for two days.

### The fix

Three passes, none holding more than a couple of sessions:

1. **Metadata only** for every session — `monitor.session_info()` reads
   `capture_t.npy` (120 KB) and the plan JSON, never `capture.npy`. That is
   enough to decide which group a session belongs to, how long it was, and what
   fault it carried.
2. **The decoder, streamed** — `fit_decoder_streaming()` accumulates the normal
   equations Z'Z and Z'Y session by session instead of stacking the frames. The
   accumulators are 385x385, about a megabyte, whatever the campaign size.
3. **Scoring, one at a time** — load, score, write the window file, release.

Measured on a 90-session dry run: **peak 0.20 GB**, against 0.83 GB if held at
once. The ratio is what matters — it is bounded by a couple of sessions, not by
the campaign.

### Why the decoder change needed proving, not just writing

A streaming fit is only a fix if it gives the **same answer**. If it does not,
it silently changes every result in the phase, which is worse than the crash it
replaces. Checked against the all-at-once version on identical data:

```
mean  max abs diff 0.000e+00
std   max abs diff 9.960e-11
W     max abs diff 1.079e-12
median angular error  streaming 5.416636  stacked 5.416636
```

Identical to floating-point ordering. Two regression tests added
(`StreamingDecoderMatchesStacked`), one checking that equality and one checking
that `session_info` never reads `capture.npy` — because if it ever starts to,
the memory problem comes straight back and nothing would notice until a
campaign was large enough to crash again. 47 tests now.

### What I take from this

**I recommended a campaign size without checking that my own code could
analyse it.** The 30-hour figure came out of a statistics calculation — the
rule of three — and I never asked the separate engineering question of what 30
hours of recording weighs.

The pattern is the same one as the two stale documents yesterday: a number that
was correct in the place it was computed, and wrong in its consequences
somewhere else that nothing connected the two. The gates here check that a
figure matches its source. Nothing checks that a figure is *survivable*.

I do not have a general fix for that. What I have is one more specific test.

---

## 21 September 2026 (night) — kept asking "what breaks at real scale?", found a second silent failure

The memory bug earlier today came from asking what happens at campaign scale
rather than dry-run scale. Kept the same lens on three things I had never
measured: the stimulus frame budget, analysis runtime, and storage.

Two were fine. One was not, and it was the worst kind — an assumption that a
slow computer breaks **silently**.

### The stimulus might not have held 50 frames a second

The whole apparatus assumes the screen shows exactly 50 frames a second, so
that one camera frame corresponds to one neural bin. Nothing had ever measured
whether the computer can draw that fast.

The original inner loop called `np.repeat` **twice per frame**, expanding every
patch value to pixels — allocating two 614,400-element arrays fifty times a
second. Measured on a fast laptop: **6.9 ms per frame against a 20 ms budget**.
A Raspberry Pi 4 is roughly five to ten times slower on this kind of numpy
work, which puts it at or beyond the entire budget.

**What would have happened.** Frames arrive late. Every camera frame's
direction label is wrong by an unknown amount. The decoder looks worse than it
is, uniformly, in every session — and **nothing in the recording says so.**
`bench.py frames` would have caught the late frames afterwards, on a Pi, after
the box was built and sealed.

### The fix, and the optimisation that was 2.6x slower

A patch is uniform, so its value can **broadcast** into `(cols, patch, rows,
patch)` without ever being expanded to pixels. Same pixels, no allocation:

| | ms/frame | est. Pi 4 budget |
|---|---|---|
| original, two `np.repeat` | 6.90 | 241% |
| **broadcast, three channel writes** | **1.83** | **64%** |
| broadcast, one `[..., None]` write | 4.84 | 169% |
| packed 32-bit | 1.19 | 42% |

**The one-broadcast-write version reads better than three explicit writes and
is 2.6x slower**, because adding a trailing axis defeats the memory layout. I
would have chosen it on looks. That is the whole argument for measuring.

Took the three-writes version: 3.8x faster than the original, bit-identical
pixels, no change to the apparatus. Did not take the packed variant — it is
faster still but assumes a 32-bit surface format, and 64% of budget is enough.

### `--benchmark`, because my estimate is not a fact about her Pi

Every number above is from *this* machine, and the Pi multiplier is a rule of
thumb. So `stimulus.py --benchmark 300` runs the real inner loop with no
display attached — works over SSH — and reports what the machine actually
sustains. It is now **B-0**, the first bench check, run on a laptop before
buying anything and again on the Pi once it exists.

When it fails it prints the three options in order, and says what each costs:
move the stimulus to a faster computer (**re-measure the lag — two machines
means two clocks**), lower `--patch` (**an apparatus change — re-run
`bench.py margin`**), or drop to 25 fps (**halves the resolution of every
lead-time claim**).

Three regression tests added: identical pixels at four headings, identical
under the geometric-rotation fault, and a guard that the dither is not being
silently discarded — because if a patch came out uniform, the fast and slow
versions would agree perfectly while the apparatus recorded nothing but noise.
50 tests now.

### The two that were fine, measured rather than assumed

| | Per session | 480 sessions |
|---|---|---|
| Raw data | 23.7 MB | **11.4 GB** |
| Analysis | 0.58 s | **5 min** |

11.4 GB fits on a 32 GB card beside the OS but not comfortably, so the docs now
say to move recordings to the USB drive as you go, and the shopping list says
64 GB is worth the few extra dollars. All of these replaced estimates I had
written earlier with measurements.

### The pattern, three for three

Memory, frame rate, and yesterday's two stale documents are the same shape: a
quantity that was right where it was computed and wrong in its consequences
somewhere nothing connected the two. Each was invisible at the scale I was
testing and fatal at the scale I was prescribing.

I have no general fix. What I have now is the habit of asking, for every number
I put in a document, **what does this weigh, and what does it cost to hold?**

---

## 21 September 2026 (late) — cross-referenced the repository against itself

Asked to make sure every part of the repo agrees with the new plan, that the
procedure is genuinely followable, and that I am covered whatever the results
are. Three separate questions; took them one at a time.

### 1. Do the documents agree? Built a gate instead of reading

Reading everything once would have answered it today and not tomorrow. So:
`scripts/77_cross_reference.py`, which checks two things across 104 documents.

**Constants against code.** The budget, the window geometry, the frame rate,
the difficulty target, the per-session size. If a constant changes, every
document quoting it has to change too.

**Values that must not be quoted as current.** Each mistake this project has
corrected, with the wording that legitimises mentioning it — "corrected",
"superseded", "used to say". A bare 0.933 with no such marker nearby is a
document that did not get the memo.

It failed on its first run, three ways, and two of them were my fault in a way
worth recording:

- **0.933 appeared unmarked in four long documents.** I had bannered each at
  the top on 20 September and considered them handled. But the occurrences are
  hundreds of lines down, and **a reader scrolling to §7 never sees a banner on
  page one.** Fixed with an inline note at each occurrence. The lesson is that
  a banner marks a *document*, not a *sentence*, and for a thousand-line file
  those are different things.
- **Two markers failed because the prose wrapped.** "until 20 September"
  straddled a line break, so my regex missed a correction that was there. The
  checker was wrong, not the document. Whitespace is `\s+` throughout now.
- **`$115` in two rig documents.** Genuinely stale — but not *wrong*; it was
  the correct cost of the earlier parts list. That made me rename the whole
  section: not "superseded values" but **"values that must not be quoted as
  current"**, which covers both a figure that was mistaken and one that was
  right about something no longer being done.

**What it cannot do**, stated in the file: it cannot find a contradiction
nobody has noticed. It prevents recurrence, not discovery, and when a number
changes the person changing it has to add a row. Nothing enforces that, and
saying so is better than implying the problem is solved.

### 2. Is the procedure followable? There was no single ordered list

`04_BUILD`, `06_DATA_COLLECTION` and `07_ANALYSIS` are each good and each
covers one stage. **Nothing put them end to end**, so the answer to "what do I
do next?" required knowing which of twelve documents to open.

`12_RUNBOOK.md`: eleven stages, from "nothing bought yet" to "results in hand".
Every step numbered, with its command and what success looks like, and a
pointer to the document that explains why. Tick boxes throughout. It ends with
six commands worth remembering if nothing else sticks.

It is now the first thing `physical/README.md` offers.

### 3. Covered whatever the results are? Not quite — and I found it in my own work

Writing the runbook's outcome table meant writing out every result the phase
could produce. **It had six rows. `08_WHAT_COMES_AFTER.md` had five.**

The missing one: *the correlation collapses once the time trend is removed.*
That outcome was already named in `07_ANALYSIS.md` as a P-4 result and in
`09_PREREGISTRATION.md` as prediction PP-5 — but **there was no row anywhere
saying what to build if it happened.** A real gap in the "you are covered
whatever happens" claim, and it existed because three documents each listed the
outcomes for their own purpose and nobody had laid the lists side by side.

Added to 08, which now has six. And my own summary sentence was wrong twice
over: I wrote "three of six say no device" when the runbook had six rows of
which four say no device, while 08 correctly said "three of five" for five.
Both now say **four of six**, and I verified the two tables cover the same set
programmatically rather than by eye.

### The pattern, again

Every one of today's findings — the checker's false negatives, the banner that
does not reach page seven, the outcome missing from one table but present in
two others — is the same failure I have now hit four times this week: **a thing
that is correct in the place it was written and wrong in its relationship to
somewhere else.**

The cross-reference gate is the first tool here that looks at relationships
rather than at values. It is narrow, and it is more than existed yesterday.

---

## 21 September 2026 (final) — turned the runbook into a plan

`12_RUNBOOK.md` says what order to do things in. It does not say **when**, how
long anything takes, or what happens if a step slips — and without those it is
instructions, not a plan.

### `13_SCHEDULE.md` — the calendar

Worked the arithmetic out properly rather than guessing. Today is 21 September;
**71 days to the December plan, 161 to the fair.** Ordering parts this week and
working straight through finishes on **27 October**, which leaves **35 days of
slack**.

That slack figure is the number worth watching, and it changed how I would
advise. It absorbs roughly *one* major setback. The risk table costs each
failure in days — wrong camera cable +1 week, calibration not converging +3 to
7 days, the screen destroying the dither up to +2 weeks — and the worst
realistic stack-up is about four weeks, finishing late November. Inside the
deadline with no room to spare.

**So "order the parts this week" is not impatience, it is the whole margin.**

Three checkpoints, each with what to do if it is missed rather than just a
date: preregistration frozen by 12 October, recording done by 1 November,
December section drafted by 20 November. The third one says something I think
is right and worth having written down before it is needed: *a plan that
reports 60 fault-free hours and says so is stronger than one that implies a
completed campaign.*

The cut order is taken from `02_EXPERIMENTS.md` rather than invented now —
P-5 first, then P-6, then P-3's middle severity, **never P-2**.

**The campaign-length decision, costed.** The longer campaign is **+3 days of
calendar** and it is the difference between "probably below 0.75/hour, seven
times the budget" and a claim about the budget itself. Three days. Put that way
it stops being a real decision, which is the point of costing it.

### `14_BENCH_CARD.md` — one page to print

Everything needed standing at the box: the daily `health_check.py`, a table of
every command, the four rules, what to do when a hand-imposed fault is
mistimed, how to exclude a session, and a session-log template.

The log template is there because "write it down" has been an instruction in
this project for a month with no form to write it in, and the two lines that
matter — *mistakes* and *what I changed* — are the ones people skip when there
is no box asking for them.

### What I notice

The last few days have been a slow discovery that **specified is not the same
as runnable, and runnable is not the same as schedulable.** The design was
complete on the 20th. Since then: figures, a health check, an exclusions
mechanism, a troubleshooting guide, a shopping list, a runbook, a schedule, a
bench card — and two bugs that would have stopped the campaign dead.

None of it changed the science. All of it changed whether the science can
actually happen.

---

## 21 September 2026 (reassessment) — assumed nothing, tested the load-bearing claims

Instructed to reassess from the ground up and not to treat anything as correct
just because it already exists. Full audit in
`research/REASSESSMENT_2026-09-21.md`; this is what it changed and what it cost.

### The thing I most expected to break, held

The whole case for building hardware rests on "only 1.4 hours of genuinely
fault-free recording exists". My first move was to attack that, because it
looked like a **design choice** — faults were injected into ~1,850 episodes and
only 32 left clean, so surely more could have been held out.

It is not a choice. **A block of real recording can contribute at most one
fault-free episode**, because injecting into it makes it not fault-free. The
ceiling is set by how many blocks were recorded in 2016–17: 29 + 21 = 50 blocks,
about **3.4 hours total**, of which ~1.4 is held out. Reaching 30 hours would
need roughly **400 blocks**; no public intracortical dataset is close, and a
third participant adds hours, not hundreds.

So the apparatus is not a physical component bolted on for the sake of having
one. It supplies the one quantity the archived data structurally cannot. Worth
having tested rather than inherited.

### What did not hold

**The hypothesis was an existence claim.** *"A monitor can correlate strongly
and be unusable."* Of course it can — correlation is an association across a
range, deployability is one operating point under a budget. That is close to a
truism, and a reviewer with statistics would have said so in two minutes. The
project was not doing the weak thing; it was **describing** itself as doing the
weak thing, and it would have been judged on the description. Reframed to the
measurement claim it actually makes.

**P-6 was ranked last and is probably the best experiment here.** The
decision-rate question is about drifting many-channel sensors, not biology — so
a camera array is *an instance of the class*, not a proxy, and the "your box is
not a brain" objection, which is the main threat to everything else, **does not
apply to it at all.** It is also the only result that reaches past BCIs.
Promoted to co-primary and off the cut list.

**The project applied a standard to others it did not apply to itself.** It
criticises two-participant conclusions constantly, then planned one apparatus in
one room. Added P-7: four configurations, same difficulty, different exposure,
patch size and channel count. ~10 unattended hours, no new parts, four days of
slack. It narrows the objection rather than closing it, and says so.

**The comparison target was slightly a straw man.** MINDFUL's authors never
claimed a lead time. Criticising them for not reporting it is unfair and a
reviewer who knows the paper would notice. Retargeted to the field.

### A new result — found by getting it wrong first

`scripts/76` gives each decision rate its own interval, and the published
reading was "the intervals overlap, so nothing can be settled". **Overlap of
marginal intervals is not a test of a difference**, and both rates are scored on
the same episodes against the same fault-free set, so most of the uncertainty
cancels. Done paired (`scripts/78_decision_rate_paired.py`):

| | Change | Paired 95% CI | Established? |
|---|---|---|---|
| T11 | +11.5% | −0.3% to +27.6% | no |
| **T5** | **−18.2%** | **−42.3% to −4.9%** | **yes** |

**The archived data is not silent, and its one established result says deciding
less often makes detection worse** — the opposite of what PP-7 predicts. PP-7
now states that it predicts against the weight of available evidence, which is a
legitimate thing to do and a very different thing to report afterwards than
having predicted the obvious.

**My first attempt at this was wrong.** I selected negatives as "all
not-crossed episodes" and got T5 *rising* **+52%** — a clean, confident,
completely wrong number, produced by re-introducing the sub-threshold-ramp
mislabel this project had already found and corrected in
`AUTOCORR_BY_SEVERITY.md`. I caught it only because it disagreed with the
published figure, not because anything flagged it.

That is the second time this week I have nearly reported an artifact as a
finding — the first was the dry-run fault that was not a fault. Both times the
number looked publishable and the check that caught it was comparing against
something already known. **I have no general defence against this**, and
recording it is the only honest response.

### What I did not change

The ground-truth discipline, the five gates, the preregistration mechanism, the
negative result, the code, the schedule, the safety assessment. They survived
the audit unchanged, and the audit was looking for reasons they should not.

---

## 21 September 2026 (P-7 rehearsal) — the new arm had no analysis, and its first version lied twice

Rehearsed P-7 end to end on synthetic data before committing ten hours of
recording to it, the way the main pipeline was rehearsed. Two things came out.

### The arm was specified with nothing to analyse it

P-7 was added this morning with four configurations, two preregistered
predictions, and **no script that compares configurations**. Each configuration
could be analysed on its own, but the experiment's entire question is whether
the four *agree*, and nothing answered it.

`physical/code/analyze_apparatus.py` now does: per-configuration table of
margin, lead time, false-alarm rate and decision-rate change, then PP-9 (does
the direction hold?) and PP-10 (do the headline numbers move?).

Supporting changes: `dryrun.py` takes `--config` and `--session-offset` so four
configurations can be generated side by side, and writes **per-configuration
channel definitions** — the first version had all four overwrite one shared
`preferred_directions.npy`, which for configuration D (96 channels instead of
384) is not merely stale but the wrong length. `bench.py` now prefers the
configuration's own file, because comparing against another configuration's
channel definitions would look like a catastrophic apparatus fault.

### Its first version produced two falsely reassuring verdicts

Both found by running it, neither by reading it.

**1. It announced unanimous agreement from one observation.** Three of the four
synthetic configurations had a decision-rate change of exactly 0.0%. The code
filtered zeros out as "unknown sign", leaving one configuration, and then
reported *"Yes. All 1 configurations move the same way."*

A flat curve is not agreement — it is the absence of an effect. Now flat
configurations are counted as neither, and with fewer than two *directed*
configurations the verdict is **not testable**, with the honest note that
"the effect is absent" and "the campaign is too small to see it" are different
conclusions this experiment cannot separate.

**2. It discarded the most informative number it had.** The false-alarm spread
used `if r.get("false_alarms_per_hour")`, which is falsy for **0.0**.
Configuration B never alarmed; A, C and D alarmed 3, 6 and 6 times an hour. The
single largest difference the experiment could possibly find was silently
excluded, and the verdict came back *"the numbers hold across
configurations"* — the exact opposite of the truth. Fixed to `is not None`,
with an explicit path for "one configuration never alarms", where a ratio is
undefined and the budget itself becomes the yardstick.

**Both bugs failed in the reassuring direction.** A check that wrongly says
"fine" is worse than no check, because it is trusted. This is the third time
this week a rehearsal has caught something a reading would not have.

### On whether the build needs me

Asked, reasonably, whether the repository does not already have a guide for
everything. It does, and I checked rather than asserting: 460 lines of build
manual, 371 of troubleshooting with 28 named failure modes, a 390-line runbook,
a bench card, a shopping list, and every one of the five bench checks appears in
both the troubleshooting guide and the runbook.

So the honest answer is that the guides cover **everything that can be
anticipated**, and I was over-hedging when I implied otherwise. What they
cannot contain is the diagnosis for a failure nobody has seen yet — a margin
that lands at 52° and will not move, a screen that passes the dither check on
one setting and fails on another. That is a real but narrow gap, and it is not
a reason to delay anything.

---

## 24 September 2026 — the preregistration is frozen

**The instruction:** *"Freeze the pre registration with 101 sessions, get all
the work you need done today. You have all night."*

That closes the one decision the whole physical phase had been waiting on.
`physical/docs/09_PREREGISTRATION.md` is frozen at commit **`f4dda04`**, and
from here it changes only by appended amendment under its §9.

### What 101 costs, written down before any data exist

101 fault-free sessions is 8.4 hours of recording, of which the fit and
threshold-selection groups take their share, leaving about **four held-out test
hours**. The alternative — about 480 sessions over four unattended nights — is
what PP-1 needed to be falsifiable.

So the arm now has exactly two possible outcomes, and both are written into
PP-1 in advance:

| If the campaign | PP-1 is | and the report says |
|---|---|---|
| produces false alarms | **confirmed**, and quantified | the rate with its interval, paired with the lead time it bought |
| produces none | **untested**, not falsified | "0 in ~4 h bounds the rate at ~0.75/hour, 7× the budget; this campaign cannot tell a monitor at 0.75/hour from one at 0.001/hour" |

**The decision bets on PP-1 being right.** The prediction is that the monitor is
noisy — it runs at 3.41/hour on T11 and 0.225/hour on T5 — and 101 sessions
measure a noisy monitor perfectly well. The cost is only paid if the monitor
turns out to be quiet, and then the cost is the whole point of the arm. That is
a real bet and it is recorded here as one rather than as a scheduling detail.

### Three things were settled at freeze time, because leaving them open would have let the outcome be chosen later

1. **§1 now says the false-alarm comparison uses the 95% upper bound**, not the
   observed rate. `analyze_falsealarm.py` already decided it that way
   (`within_budget = hi <= budget`); the prose did not say so. With ~4 test
   hours the difference is decisive: a quiet monitor's observed rate is exactly
   0, and reading that 0 as "within budget" reports the shortness of the
   campaign as a property of the monitor. Two places that must agree, agreeing
   only by accident — the same shape as every other failure this project has
   logged.
2. **PP-1 carries the outcome table above.** Written before recording so a quiet
   monitor cannot later be reported as a monitor shown to be quiet.
3. **§0.2 no longer says the document is not yet the researcher's.** §10.1
   records the instruction verbatim, and what it settled explicitly (call 1)
   versus by default (calls 2, 5, 6, 7, which stand at their drafted values).
   Calls 3, 4 and 8 were never open — they are inherited so the two phases stay
   comparable. All ten are now closed.

### The freeze happened out of order, and that is better

The runbook puts the freeze at stage 6, after calibration. It happened first.
That is the stronger ordering: gate G-e — margin within 6° of 36.1° — was fixed
before anyone knows what margin this box will produce, so the gate cannot drift
toward whatever the apparatus happens to do. §7 already says what to report if
the box cannot meet it, and §7 was written before the box existed.

### A header saying "do not edit" is not a lock

The frozen file says it must not be edited. That protects nothing by itself,
and relying on it would be a pretence — especially since the §10 procedure
*requires* one post-freeze edit, to write the hash into the header it names.

So `scripts/79_preregistration_freeze.py` enforces it from outside the file:
the freeze commit must exist, must contain the file, and its copy must already
have said FROZEN; every commit touching the file since must appear in a new
§12.1 ledger; and the frozen numbers must still match the other documents and
the code. A non-substantive edit is fine. An *undisclosed* one is not.

**Two bugs in that gate, both caught by running it rather than reading it.**

- It compared thresholds as text, so the silence-gate bar failed: `0.10` in the
  code against `0.1` in the document. Same number, two spellings. A gate that
  cries wolf gets switched off, so it compares numerically now.
- **The ledger could not work as designed.** It was keyed on commit hashes, and
  a hash row can never name the commit that adds it: writing the row changes
  the file, which makes a new commit, which needs a new row, without end. Keyed
  on commit *subject lines* instead, which are known before the commit exists,
  so a commit discloses itself. The commit `Propagate the frozen 101-session
  decision through the repository` is its own ledger row.

The second is worth dwelling on. The first version passed its own test suite and
would have passed every day until the second edit, at which point it would have
demanded a row that was impossible to write. A design that cannot be satisfied
is not a strict gate; it is a gate that will be switched off the first time it
matters.

### Two stale numbers found while propagating the decision

Neither was the decision's fault; both were found because changing one number
meant reading every document that quoted it.

- **`02_EXPERIMENTS.md`'s recording-cost table did not include the row above the
  total.** It gave 217 sessions and ~18 hours, which is P-1 to P-5. P-7's own
  row — 120 sessions, ~10 hours — sat directly above the total and was not in
  it. Correct: **337 sessions, ~28 hours.**
- **Two documents still said "six experiments"** after P-7 made it seven.

This is the fourth instance of the pattern this project has now logged: *a
quantity correct where it was computed and wrong where it was used, with
nothing connecting the two.* It is recorded again rather than treated as
solved, because four instances in three weeks is a property of how the
repository is written, not a run of bad luck.

### The three saved days were already spent

The schedule was written on 21 September assuming four nights of fault-free
recording and finishing 31 October. Choosing one night pulls the finish in by
three days. Freezing on the 24th rather than the 21st pushes it back by three.
**Net change: none — still 31 October, still 31 days of slack.**

`13_SCHEDULE.md` says it that way rather than quietly showing 34 days. The
three days were real, they were spent on deciding, and that is a legitimate use
of them but not a free one.

### The gate list became a script

The README listed nine gate commands in prose. That list had already failed
once — `69_command_check.py` was missing from it for several days, which is
exactly how a gate stops being a gate. `tools/check_all.py` runs all eleven
checks in one command, keeps going after a failure instead of stopping at the
first, and prints what each failure would mean. The README's count of unit
tests was also wrong: 45, when there are 50.

### The rehearsal was rehearsing half the analysis

Ran the Stage 0.4 dry run end to end, as someone following the runbook would.
It produced **five** figures. The runbook's success line said six.

The chain was missing `analyze_decision_rate.py`. That is not a missing
picture: **P-6 was promoted to co-primary with P-2 on 21 September**, so the
rehearsal that exists to prove the analysis chain works was not touching half
of what the phase is now built around. The same four-command chain is quoted in
`physical/README.md`, `04_BUILD.md`, `10_TROUBLESHOOTING.md` and
`12_RUNBOOK.md`; all four were missing it, because the step was added to the
experiment and never to the rehearsal.

Fixed in all four, and re-run from a clean state: six figures, the last being
`decision_rate_dryrun.png`.

Worth noting how it was found. No gate caught it — `69_command_check.py`
verifies that documented commands *work*, and every one of those four commands
worked. Nothing checked that the chain was *complete*. The only way it surfaced
was running the thing a reader would run and counting what came out against
what the document promised. That is the third failure this week that reading
would not have found.

### An AI-involvement record, which is not the AI disclosure

`research/AI_INVOLVEMENT_RECORD.md` collects the facts: 181 of 187 commits
authored by the assistant, what the researcher decided (with dates and the
decisions made *against* the assistant's drafts), what the assistant did, and
a table of nine errors it made with how each was caught.

It deliberately contains **no disclosure prose**. The standing decision from 8
September stands — *"a disclosure that an AI wrote about itself is not a
disclosure"* — so the statement for the ISEF form is Gayathri's to write, and
this file is the evidence she writes it from. December open item 2 now points
at it.

While updating that table, item 1 was closed and a wrong figure inside it
corrected: it read "approximately 360" fault-free sessions, where the
repository's own cost table gives **480** for 30 held-out hours. The 360 had
appeared in two documents with no derivation behind it.

### The worst finding of the night was not a finding — I got it wrong

> **CORRECTION, written the same night, a few minutes after the entry below.
> The entry below is wrong and is kept unedited because this log records
> mistakes.** Read it, then read the correction that follows it.

*(original entry, retained as written)*

### The worst finding of the night: `main` is not the project

The runbook's very first command is `git clone`. A plain clone checks out
`main`. **`main` is the repository as it stood on 16 August 2026: four files,
no `physical/`, no `scripts/`.** All 182 commits of work live on branches.

So anyone following `12_RUNBOOK.md` from a fresh clone — which is precisely the
scenario the whole "can this be done from the repository alone?" question is
about — would get past step 0.1 and then have every single subsequent command
fail with *"No such file or directory"*. That reads like a broken computer, not
like a wrong branch, and nothing in 371 lines of troubleshooting mentions it.

This has been true the entire time. Every gate passed throughout, because every
gate ran in a working tree that was already on the right branch. The gates
check the repository against itself; none of them had ever asked *what a
stranger gets*.

**Two responses, and the difference matters.**

1. **Done tonight, a workaround:** every documented `git clone` in the four
   documents that contain one now has a `git checkout` after it, with an
   explanation of why. `69_command_check.py` gained a check that fails if any
   documented clone is not followed by a checkout — verified by deleting one
   and confirming the gate goes red, because a gate never seen to fail is not
   known to work.
2. **Not done, and not mine to do:** the actual fix is merging the work into
   `main`, so a plain clone simply works. That changes what the repository's
   front page shows to anyone who visits — including a judge — and it is
   Gayathri's call. It is in the summary for her.

The pattern is the same one this project keeps recording, in its largest form
yet: *correct where it was computed, wrong where it was used, with nothing
connecting the two.* Here the "computation" was the whole repository and the
"use" was a stranger's first command.

---

### The correction: `main` is fine, and I had not looked

**Everything in the entry above rests on a false statement of fact.**

`origin/main` is at `2f42f05`, dated **21 September 2026**, and contains **407
files including all of `physical/`**. A plain clone of this repository works. I
cloned it and ran the self-test to check: it passes.

What I actually inspected was `main` — the *local* ref, which had been sitting
at `1b4caef` from 16 August since this session started, because I never
fetched it. I read a stale pointer, called it "the repository", and wrote 300
words of alarm on top of it, including a commit message that states the
falsehood permanently.

**What is true, and it is much smaller:** `origin/main` is 6 commits behind the
working branch. It is missing the P-7 analysis and everything from tonight —
including the frozen preregistration. So a clone of `main` today gives a
repository whose `09_PREREGISTRATION.md` still says DRAFT. That is worth a note,
because data must not be recorded against an unfrozen preregistration, and the
runbook would send the reader to a step-6 decision that has already been made.
It is not worth a warning box claiming the project is not there.

Also true, and the thing I should have found first: **`main` already contains
merges of PRs #1, #3, #4, #5 and #6.** There is an established workflow here —
branch, pull request, merge — and the right next step is a pull request for
tonight's work, not a warning telling readers to route around the default
branch. That is listed for Gayathri rather than done, since opening a pull
request is hers to authorise.

The documents, the gate and its failure messages have all been rewritten to the
true situation. The `git checkout` lines stay only until the merge, and both
the runbook note and the gate's own docstring now say to delete them at that
point.

**Why this is worth the space.** An hour earlier I found a real bug — the
missing P-6 step in the rehearsal chain — *by running what a reader would run
instead of reading it.* Then I made this claim by reading a ref and not running
anything. The lesson I had just written down, I did not apply one section
later. The method only works when it is used.

It also says something about the gates: `79_preregistration_freeze.py` was
written tonight precisely because a document can look right while being out of
date, and I then made exactly that error by hand, against git itself. The
check that would have caught it is one command — `git fetch` — and no gate runs
it, because nothing in this repository has ever needed to compare itself
against its own remote.

### Rehearsing stage 10 found a report made of formulas sitting in the results folder

Ran runbook stage 10 the way a reader would, on a four-configuration dry run,
all the way through the P-7 comparison. The chain runs, and both of the
21 September `analyze_apparatus` fixes hold — it refused to call one
observation unanimous, and it kept the false-alarm rate of 0.0 instead of
dropping it as falsy.

Two real problems, neither of them in the code's arithmetic.

**1. The scripts told me to break the preregistration.** With the campaign
short, `make_session_table.py` prints *"That is about 350 more five-minute
healthy sessions, or 29 more hours"* — and `analyze_falsealarm.py` says the
same in its report. That sentence was written before the freeze. Read after
the freeze, by someone who has just seen a disappointing result, it is an
invitation to extend a preregistered campaign because of how it turned out,
which is the exact thing preregistration exists to stop.

The arithmetic stays, because it is the honest statement of how much evidence
exists. What follows it now says so explicitly: *this is how much evidence you
have, NOT an instruction to record more*, with a pointer to the §9 amendment
procedure and the requirement that an extension be written down **before** any
further analysis. Three other "record more" messages were checked and left
alone — they fire only when the campaign is *below* the frozen count, where
recording more is simply correct.

**2. A report built entirely from fakes was sitting in the real results
folder, with nothing in it saying so.** `physical/data/results/P7_APPARATUS_
VARIATION.md`, generated from `dryrun.py` formulas, byte-indistinguishable
from a real result. The documented cleanup — `rm -rf physical/data/dryrun` —
removes the fake *recordings* and not one thing they produced. A reader
opening that file next month has no way to tell.

Fixed in three parts:

- `make_session_table.py` now records **where the recordings came from** and
  whether the path is a dry-run one. Provenance was being thrown away at the
  first step, which is why nothing downstream could know.
- Every one of the six reports now carries a **⚠ THESE ARE NOT DATA** banner
  directly under its title when the table says synthetic. Verified in both
  directions: present on a dry-run table, absent on a table built from a
  directory not named `dryrun`. For P-7, *any* synthetic configuration taints
  the comparison, because the report's whole subject is whether the four
  configurations agree.
- `dryrun.py --cleanup` deletes the fakes **and** everything they produced,
  and the documented instruction in six places now points at it. It cannot
  delete a real result: a table goes only if its own metadata says
  `synthetic`, a report only if it carries the banner.

**Two bugs in that cleanup, both caught by running it.** It reported "and the
fake recordings" based on `exists()` checked *after* deleting them — always
False, so it happened to print the right words for the wrong reason and would
have printed them when there were no fakes at all. And it tried to find a
report's companion JSON by lowercasing the report's filename, which for
`P7_APPARATUS_VARIATION.md` guesses a file that does not exist — so
`apparatus_variation.json` survived the cleanup that was meant to remove it.
Both fixed by asking each file what it is instead of deriving it from what it
is called.

### A gate for the mistake I made earlier tonight

`scripts/80_remote_freshness.py` fetches, then fails if any local branch ref
is behind its remote. Running it immediately reported `main is 182 behind
origin/main` — precisely the condition that produced the wrong conclusion
earlier. It also reports, as information rather than failure, how far the
current branch is ahead of the default branch, which is the question "would a
fresh clone have this?"

With no network it **skips and says so**, because "I could not check" and "I
checked and it was fine" are different statements and only one is reassuring.

Its own first version printed git's four-line "ambiguous argument" error into
the middle of its output for a branch whose upstream had been deleted — which
is how a check teaches people to ignore it. It now reports that branch as
unmoored rather than stale, and says what to do about it.

The local `main` ref has been fast-forwarded, and `origin/main` merged into
the working branch, so the branch is 0 behind and 8 ahead — a clean merge when
the pull request is opened.

### Figures made from fakes now say so on their own face

The reports gained a NOT-DATA banner earlier tonight. The figures did not, and
a PNG travels further than a report — it is the thing that ends up pasted into
a slide, a plan or a poster, with no surrounding text to say where it came
from. Fixed at `_save()` in `figures.py`, which every one of the six figures
goes through, rather than in the six drawing functions where one would
eventually be added without it.

Verified by rendering and looking: a diagonal `NOT DATA / synthetic rehearsal`
watermark plus a one-line note in the top-left corner. The first version put
that note along the bottom, straight over the provenance footer every figure
already writes, leaving two overlapping lines of unreadable red and grey. Found
by looking at the output, not by reading the code.

### Storage sizing was still quoting a campaign that was not chosen

`11_SHOPPING_LIST.md` sized the USB drive for **11.4 GB**, the figure for a
30-hour fault-free arm. The frozen campaign is 337 sessions across every arm,
which at a measured 23.7 MB each is **8 GB**. Corrected, with the old figure
and its reason kept in the row so nobody re-derives it.

That is the third stale consequence of the 101 decision found by looking at a
document that quoted a number rather than by checking the number itself.

### What is now outstanding

The preregistration is closed, the documents agree with it, and every gate
passes. **Two things now stand between this project and its schedule:**

1. **The four critical parts, about $110.** Every dated row in
   `13_SCHEDULE.md` is downstream of them arriving; nothing on the list can
   start earlier by working harder.
2. **A pull request merging tonight's work into `main`.** `main` is at
   `2f42f05` (21 September) and is 6 commits behind: it does not yet have the
   frozen preregistration. The repository already works this way — PRs #1, #3,
   #4, #5 and #6 are merged into it — so this is the established next step and
   not a new decision. It is left undone because opening a pull request is
   Gayathri's to authorise.

Still true, and worth repeating because the freeze does not change it:
**nothing here has been tested against a single real recording.** Every check
that passes today passes against synthetic sessions from `dryrun.py`. That is
recorded in the frozen document itself, as §10.2.


---

## 10 November 2026 — consolidation, and a pinout that would have cost a rebuild

Asked to review every branch, commit, file and timestamp, resolve anything
outdated or conflicting, and consolidate into one current branch.

### The branch review found nothing to merge

All six remote branches are **ancestors of `61fd150`** — zero unique commits,
zero unique files. The duplicate-looking names (`physical-validation-phase`
beside `claude/physical-validation-phase`, and so on) are the same work under
two spellings, from the remote renaming branches on first push.

The file-level check was run as well as the commit-level one, because an
ancestor can still hold a file its descendant deleted. None did.

So consolidation here is naming the verified tip and fixing what is *inside*
it. Saying otherwise — describing merged branches and reconciled histories —
would have been theatre, and the audit in
`research/CONSOLIDATION_2026-11-10.md` says so in those words.

### The conflict was in the content, and it was physical

**Two stepper-motor pinouts in the tree at once.** `rig/motor.py` hardcodes
`PINS = [17, 27, 22, 23]`; `research/RIG_CODE.md` and `research/RIG_PROCEDURE.md`
agree. `physical/docs/04_BUILD.md` said GPIO 6/13/19/26. One outlier against
three, and the outlier was the build manual — the document a person follows
with wire in hand.

Resolved to the code. Wire the board by the old table and **the motor never
turns, and nothing reports an error**: the software would energise four pins
with nothing attached to them. It surfaces as "the camera did not rotate",
hours into a P-5 session.

The old table had a second hazard: one column headed "Raspberry Pi pin" holding
GPIO numbers, when GPIO 13 and physical pin 13 are different holes. Both
numbers are now on every row.

**No gate caught this.** All twelve passed with it sitting there. They check
numbers against their data, documents against documents, the preregistration
against its freeze — and not one looks at a GPIO number.
`scripts/81_hardware_pins.py` now does, and was verified by restoring the wrong
pinout and watching it go red.

Its own first version printed a heading with no result under it whenever an
earlier section failed, because section 3 tested the shared problem list. Found
the same way: by running it against a failure rather than reading it.

This is the same shape this project keeps recording — *correct where it was
written, wrong where it was used* — but every earlier instance cost a rerun.
**This is the first that costs a rebuild.** Which is the argument for the gate
existing now, before the parts arrive, rather than after.

### A gap, too

`run_session.py` logs room temperature via `rig/logtemp.py`, which defaults to
`--pin 4`. **No build document said how to wire the sensor at all.** Now
documented: DATA on GPIO 4, physical pin 7 — the value the code actually uses.

The power and ground pins are labelled **a recommendation, not a repository
specification**, because no file here states them. Inventing a number and
presenting it as verified is exactly the failure this consolidation exists to
remove, and the honest move is to mark the boundary rather than blur it.

### The mutation harness can leave a deliberately broken file behind

Found by its consequence. A gate run reported a broken command in
`research/RIG_PROCEDURE.md` — the subcommand-after-option bug from September —
in a file nobody had edited.

`tools/mutation_check.py` reintroduces that exact bug as one of its mutants,
and restores the file in a `finally` block. `finally` covers an exception, a
test failure, a Ctrl-C. **It does not cover the process being killed**, which
is what happened to a backgrounded gate run earlier the same evening. The
mutant was left sitting in the working tree, looking like ordinary prose, with
nothing marking it as a mutant — and it would have been committed if the next
gate run had not failed on it.

The harness now writes the file and its original contents to
`data/processed/.mutation_inflight.json` **before** mutating, and any run
starting up restores what a dead run left behind. Verified by simulating a
killed run — writing the mutant and the record, then starting the harness and
watching it announce the recovery.

A `finally` block is a promise about exceptions, not about processes. Worth
naming, because the file it leaves behind is readable English that no reviewer
would flag.

### The environment, not the repository

A fresh container failed six gates on `ModuleNotFoundError: numpy`. Cause:
`pip` on this image is Python 3.13, `python3` is 3.11, so
`pip install -r requirements.txt` fills an interpreter the scripts never use.
`python3 -m pip install ...` is the working form, plus upgrading Pillow, whose
system build matplotlib cannot import. All 12 gates green afterwards. Nothing
was wrong with the repository — worth writing down, because six simultaneous
failures look alarming and came from one missing package.

---

## 11 November 2026 — one document for the physical phase, and the figures that go with it

Asked for a single comprehensive document covering the physical validation
phase, built from the repository rather than from memory, and then asked for it
to live in the repository as an executive summary. It is now
`physical/EXECUTIVE_SUMMARY.md`, with its nine figures in `physical/figures/`.

### What it is, and what it is not

Twenty-two sections drawn from the 15 specification documents, 17 programs and
1 data-layout note under `physical/`. Every parameter in it was read from
program source rather than from prose — 50 fps, 24 × 16 patches and depth
0.00211 from `stimulus.py`; 36.1° and the ±6° tolerance from `bench.py`; the
30 s / 5 s window from `monitor.py`; GPIO 17/27/22/23 from `rig/motor.py`;
GPIO 4 from `rig/logtemp.py`. Reading the code rather than the documents is the
direct consequence of the 10 November pinout finding: prose in this repository
has been wrong about a number at least five times, and the code has not.

Section 0 states that nothing has been built and nothing has been measured, and
every procedural section carries one of four status labels: Implemented,
Specified, Not specified, Not executed. Sections 8 through 18 are all Not
executed. The document reports no experimental results because there are none.

It also carries, as section 20, the list of what the repository does **not**
say and an implementer would need: the DHT22 supply and ground pins, the camera
exposure starting value, the camera-to-display separation. Those are marked as
gaps, not filled with plausible numbers.

Section 21 says plainly that the October build window has passed and the 31
days of schedule slack are gone, because no parts have been ordered. The
schedule table shows the plan beside what actually happened, row by row. There
was a temptation to re-date the plan so it would read as on track. Re-dating a
plan after missing it is the paper equivalent of moving a threshold after
seeing the data.

### A gate caught an error in it within a minute

`scripts/69_command_check.py` rejected the verification command in section 9:
I had written `rig/motor.py` with no arguments after it. The program takes a
mutually exclusive required group, `--degrees` or `--steps`; invoked bare it
exits with a usage error and never moves the shaft. A reader following the
document literally would have concluded the motor was broken.

The same mistake cannot be quoted in full here, because this log is one of the
files the gate reads: writing the bad invocation out with its `python3` prefix
makes the gate harvest it from this entry and fail again, which is precisely
what happened on the first attempt at writing this paragraph. Naming the script
and describing what was missing records the error without planting it.

Corrected to `--degrees 2` and `--degrees -2`, with the requirement and the
return-to-zero rule stated. Worth recording because the gate was written in
September to check *existing* documents and has now caught a fresh mistake
inside a new one on its first run against it — which is the only real evidence
that a gate is doing work rather than passing by construction.

### The figures

Nine, drawn rather than photographed, because no apparatus exists to
photograph. Four are workflow diagrams (signal chain, end-to-end sequence,
calibration loop, onset sealing) and five are hardware diagrams (board layout,
ribbon cable orientation, header allocation, stepper wiring, sensor wiring).
Each is committed as both PNG and SVG so the source is editable.

The hardware diagrams were corrected several times by rendering and looking at
them rather than by reading the code that generated them: wire origins that did
not sit on true pin positions, a ground wire drawn from the even-numbered row
when pin 9 is odd, the CSI connector placed bottom-centre when it is inboard on
the left edge. Every one of those would have been invisible in the generating
script and misleading to someone holding a board.

They are set in Times New Roman, by request, with Liberation Serif as the
fallback, which is metric-compatible.

### Still outstanding, and none of it mine

Order the four critical parts. Open the pull request merging
`claude/consolidated-2026-11-10` into `main`. Write the AI disclosure, which
remains the researcher's to write for the reason recorded on 8 September: a
disclosure an AI wrote about itself is not a disclosure.

---

## 12 November 2026 — a poster that shows what is measured and what is not

Asked for a complete, editable trifold poster draft covering both halves of the
project, with neither presented as secondary, and with no physical result
invented. It is on a design canvas, and its source is in `poster/`.

### What was examined before anything was drawn

The two halves were audited separately.

**Computational.** Complete. `reports/CLAIMS_REGISTER.md` lists 18 established
claims, 10 limitations, 5 withdrawn, 1 unanswerable, 5 exploratory.
`scripts/31_verify_claims.py` recomputes 102 headline numbers and all match.
Usable stored evidence for charts: per-episode scores for both arrays, the
decision-rule curves, the decision-rate curve with its paired test, per-session
accuracy, the session-level series, and the monitorability certificates.

**Physical.** Specified, coded and frozen. Nothing built, nothing measured.
`physical/data/raw/` holds a placeholder. The six-figure pipeline in
`physical/code/figures.py` exists and runs on synthetic input only.

So the poster can show real charts for one half and only empty ones for the
other, and the design had to make that difference impossible to miss.

### How the difference is shown

One visual system, three states.

- **Measured**: solid blue marks, drawn from `data/processed/`.
- **Planned**: the same axes in orange hatch with a dashed edge and the words
  *awaiting measurement* on the chart itself. Nothing is drawn inside except
  quantities fixed before any recording: the zero line, the 0.1-per-hour
  budget, severity levels, decision rates, planned sample sizes.
- **Photo slot**: a grey dashed box, deliberately neither blue nor orange.

The centre of the board is a wall of six pairs. In each, the left chart is a
quantity as measured on archived neural recordings and the right chart is the
same quantity as the apparatus will measure it, empty. Lead time, false alarms
and silence, detection against false alarms, detection by fault type and
severity, monitor score against decoding performance, and how often the monitor
decides.

One curve does appear inside a planned chart: `3 ÷ hours`, the upper bound that
zero false alarms would give. It is arithmetic, it is labelled as arithmetic,
and it is there because it shows in advance that the frozen campaign's four
held-out hours bound the rate at 0.75 per hour and no lower.

### No number on a chart is typed

`poster/build_poster_data.py` recomputes what each computational chart plots
and refuses to write if a value disagrees with the repository's own headline
for it. 45 checks, all passing: the 143 of 586 detections and the −20 s
median reproduced with `scripts/21`'s own scoring function, the sixteen
fault-mode AUCs reproduced with `scripts/23`'s method, ρ = −0.720 and its
p-value, the benchmark funnel read out of `BENCHMARK_SUMMARY.md` rather than
copied.

This is the same defence the repository already uses everywhere else, applied
to the one document most likely to be read by someone who will not open the
data.

### A mistake in the repository, found by not trusting an example

Fig. 1 needed one real episode with onset, failure and warning marked. The
interactive demo offers ready-made "early" and "late" examples, and my first
version used them.

Scoring them with the benchmark's own function before drawing them showed that
**the demo's "early" episode, EP00170, is a false alarm under this project's
own rule.** The warning state machine enters WARN at window 31; the onset is
window 32. `scripts/21_score_report.py` says, in a comment, that a warning
raised before the fault started "is not prescience, it is a false alarm that
happens to sit in a positive episode". The demo labels it a fault caught early.

The cause is that `scripts/30_export_demo.py` chooses its examples with a bare
threshold applied only to windows after the onset, while the benchmark uses the
state machine with dwell and hysteresis over the whole series. Two rules, one
repository, and the demo is the public-facing one.

The same file carries a typed sentence: "Of the 132 detected faults on T11, 48%
are warned before performance drops and 52% after. Median lead: 0 s." The
benchmark's stored result is 143 detected with a median of −20 s. Recomputed:
25.2% early, 13.3% in the failure window, 61.5% late. The file contradicts
itself, since its own operating-point note says 143.

**Not fixed here.** Regenerating the demo needs the raw dataset for the
per-window decoding error, and repairing it is a separate piece of work from a
poster. It is recorded so it is not lost. This is the sixth instance of the
project's recurring failure, a value right where it was computed and wrong
where it was used, and the first found in something a visitor would be shown.

Fig. 1 instead uses an episode chosen by rule: the first test episode whose
lead time equals the median. That is EP00395, a gain-drift fault on day 692,
with the warning 20 s after the failure. A rule was used because picking by eye
would have picked a flattering one.

### Mistakes of my own while building it

- **Rounded 15.6× to "16×"** on a headline tile, while the claims register and
  the Phase 3 report say 15× and 15.6×. Caught by reading every tile back
  against the register, not by a gate, because no gate reads `poster/`.
- **Two panels overflowed** on the first build, by 576 and 487 pixels of a
  3456-pixel sheet. Fixed by cutting words and tightening figures. The type was
  not shrunk to make things fit.
- **Chart labels collided** in more than a dozen places: a budget label struck
  through by a border, a legend sitting on a curve, an annotation running off
  the plot, camera labels overprinting the filter in the apparatus drawing. All
  found by rendering and looking, none visible in the code.
- **A self-check in the builder was wrong.** It rejected the page for
  containing a doubled brace, which the page's own settings line contains by
  construction. The check now looks only at the markup it was meant to guard.

### Two instructions from the canvas tool that I did not follow

The canvas's own guidance says to write each file by hand and not to render or
re-check the result. I generated the panels by script and rendered them
locally before publishing.

Both departures are for one reason. A chart whose coordinates are typed can be
wrong without anything noticing, and this repository has recorded, more than
once, that rendering finds errors reading does not. The collisions listed above
are the evidence that it was the right call here. It is written down because a
choice to set aside an instruction should be visible, not quiet.

### Decisions on the poster that are not mine to make

Chosen so that a draft could exist, and listed in `poster/README.md`:

- the title, taken from the September plan;
- the category and fair name, left as visible placeholders;
- the board size, 48 × 36 inches;
- which six quantities form the wall, and in what order;
- the wording of the conclusions, including the computational one;
- typefaces: a serif for headings and a sans-serif for text, where the
  physical-phase document was set in Times New Roman at the researcher's
  request.

### What the poster does not do yet

It cannot fill its own physical charts. Each planned chart has a measured twin
in `poster/charts.py`, but the adapter from `physical/data/results/` to those
functions is not written, because its inputs do not exist and writing it
against synthetic output would leave fake numbers one command from a poster.

It has not been checked on paper. The smallest type, inside charts, is about
13 pt. That should be judged on a printed sheet before the board is printed.

No gate covers `poster/`. The data script checks its own numbers on every run,
which is the equivalent protection, but it is not in `tools/check_all.py`, and
a sentence on the poster that is not a number is checked by nothing.

---

## 12 November 2026 (redesign) — the poster rebuilt for a reader who knows nothing yet

The first poster came back with two rounds of feedback from the researcher, and
both were right.

**First:** the type was far too small, there was too much on the board, the
smallest type should be 24, there had to be room for pictures and the
breadboard diagrams, and the board should carry the standard sections, with
the abstract in the top-left corner.

**Second, at length:** the board read like a research paper. It should first
say what the project is, why it matters and how it works, with the centre
panel as the way in for someone with no background, and only then give the
method, data and analysis. It asked for the rationale to be established from
evidence, and it said plainly not to adopt the researcher's own "prevention
versus intervention" reasoning as the justification without checking it.

### What was wrong with the first design, and it was my doing

- **The smallest type was about 13 pt.** I checked that the panels fitted and
  that nothing overlapped. I did not check that a person could read them from
  where a person stands. Fitting is not the same as legible.
- **Thirteen figures.** Every one was defensible and together they were noise.
- **It opened with the method.** A judge had to already understand the project
  to find out what the project was.
- **It cited a reference I had not checked.** Swanson et al. (2026) went onto
  the board from the September bibliography. See below: I could not confirm it.

### What the literature search found

Run on 12 November 2026, to answer one question: what is the strongest honest
reason this project is worth doing?

| Claim | Source | Result |
|---|---|---|
| Decoders often need daily recalibration, and the device cannot be used freely during it | Wilson et al., *Nat. Biomed. Eng.* (2025) | found |
| Automatic correction exists, and some forms of it accumulate error | Wilson et al. (2025); Karpowicz et al., *Nat. Commun.* (2025) | found |
| An instability score was validated by correlation with performance, r = 0.93 and 0.72 | Pun et al., *Commun. Biol.* (2024) | found; matches the repository |
| 72 to 99% of hospital monitor alarms are false | Sendelbach & Funk (2013) | found as reported in a federal patient-safety report; paper not opened |
| Nuisance alarms are the leading reason smoke alarms are disconnected | NFPA, Ahrens (2015) | found |
| Nearly 5.4 million people in the United States live with paralysis | Armour et al. (2016) | found |
| A decoder-health monitor with a published lead time or false-alarm rate | targeted search | **none found** |

**Not confirmed, and therefore removed from the board:**

- **Swanson et al. (2026).** A search did not find the review. Its DOI resolves
  to the publisher, but the page could not be opened from this environment, so
  the title and authors remain unconfirmed. It is still in the September plan's
  bibliography and needs checking before December.
- **"Many users would not accept daily retraining."** Repeated in the
  literature and attributed to a survey that I could not confirm contains it.
  Not used.

### The rationale, after checking it

The researcher's framing was prevention versus intervention. Checked against
the evidence, the defensible claim is narrower, and I think stronger.

"Catching it early is better than fixing it late" is true only when the warning
is early and can be trusted. The alarm literature says an untrustworthy warning
is not a weaker version of a good one: people stop responding to it, or switch
it off. So a decoder-health monitor cannot be justified by the idea of
prevention. It can only be justified by two measured numbers, how early and how
often wrong, and for this kind of monitor no published value of either was
found.

That is what the board now argues. It also means the project's own result is
not an embarrassment to be explained away: the monitor fails the test, and the
test is the contribution.

This is a judgement about how to frame the work, so it is the researcher's to
accept or reject. It is written here so the reasoning can be checked.

### What changed on the board

- **A floor of 24 pt for everything**, including axis numbers and labels inside
  diagrams. Charts are drawn in source units and enlarged so their smallest
  label lands on the floor. `poster/render_check/measure.js` measures every
  piece of text after scaling and fails if any is under 32 px. It reports zero.
- **The centre panel is the way in.** A dark band tells the project in four
  steps (the decoder goes stale, add a warning light, test the warning, build
  the test) and then gives the result so far as three large numbers.
- **Standard sections**, abstract top-left.
- **Real material:** the repository's own wiring diagram, with its small labels
  stripped and large ones added; five lines of code copied from
  `scripts/21_score_report.py`, with the build refusing to run if those lines
  leave that file; one line of real verifier output; a real chart of a decoder
  left fixed for 142 days.
- **Placeholders** for three photographs and a screenshot, grey and labelled.
- **Three tiers stated outright** in the discussion: shown so far (archived
  recordings only), not shown yet (anything on the bench), not claimed (any
  clinical rate or benefit).

### What it cost

Reaching 24 pt on a 48 × 36 inch board meant cutting. Off the board and still
in the repository: the six empty chart templates, the gate dashboard, the
variables table, the seven-experiment table, the decision-rate chart, the
monitor's component diagram. The first design answered "is everything here?".
This one answers "can it be read?", and those pull in opposite directions.

### Mistakes while rebuilding

Found by rendering, as before: chart rows packed tighter than their own text, a
label printed on top of a data point, a callout number covering the word it
pointed at, and one panel 62 pixels too tall.

### Decisions that are the researcher's

The four-step story and its everyday comparisons. The abstract, which is a
draft and not the fair's official form. The framing above. The dark band, which
is the one large area of solid ink. All are listed in `poster/README.md`.

---

## 12 November 2026 (third draft) — the data moved to the centre

The researcher reviewed the redesign and asked for three things.

1. Put the first design back on the canvas as **Draft 1**, so the drafts can be
   compared.
2. The redesign, now **Draft 2**, gave the method too much room and pushed the
   data and analysis to one side. The data and analysis belong in the middle,
   and their discussion on the right.
3. The navy band and yellow highlighter did not fit the rest of the board. Make
   the new version **Draft 3**, on its own page.

### Draft 1 was restored, not redrawn

The first design had been overwritten in place when Draft 2 was published. It
was recovered from the commit that recorded it (`68f2f30`) and put on the page
the researcher had already made for it. The three PDFs supplied with the
request match it. Nothing about it was altered.

That it could be recovered at all is because every published version had been
committed. Had the canvas been the only copy, Draft 1 would have survived only
as those three PDFs.

### What was wrong with Draft 2, and it was my reading of the brief

The second brief asked for the centre panel to be the accessible way in, and
for the method to follow. I took "how it works" to mean the method deserved
the centre, and gave the centre to a bench drawing, a wiring diagram, a code
excerpt and a row of photo slots. The actual results ended up on a 12 inch
panel as two charts.

For a project whose contribution is a measurement, that put the least
important thing in the most important place. The researcher saw it at once.

The colour was a separate misjudgement. A dark band is an easy way to make a
panel eye-catching, and I reached for it. It made the centre look like a
different poster from its own side panels.

### Draft 3

- **Centre:** the title, a thin "project in one minute" row, then results,
  data and analysis: four headline numbers, and six real charts (detection by
  fault type, lead time, false alarms and silence, detection against false
  alarms, the score reached against the score needed, and the decision-rate
  curve).
- **Right:** discussion of those results, what is and is not shown, how the
  bench result will be judged, conclusion, next steps, then pictures, hardware
  and references.
- **Left:** abstract, introduction, why it matters, purpose, hypothesis, and
  the method reduced to one block: the two test beds compared, and a drawing
  of the bench.
- **Colour:** the first draft's. White, ink, blue for what was measured,
  orange for what is still to be measured. The build refuses to write a
  Draft 3 file containing the navy, the amber or the yellow.
- **The 24 pt floor is kept.** The size check reports zero pieces of text
  under 24 pt in Draft 3, and 625 in Draft 1.

One new chart was drawn for it: the session score each array reached (0.673
and 0.742) against the score needed to stay inside the false-alarm budget
(0.990). Those three numbers were already checked by the data script.

### A mistake caught before publishing

Shortening the "why it matters" text for Draft 3 removed the sentence about
smoke alarms and left reference [5] in the list with nothing citing it. Found
on reading the rendered panel against its own reference list, and restored.
A reference that nothing cites is a small thing, and it is exactly what a
judge who checks references finds.

### Decisions that are the researcher's

Which six charts hold the centre, and the sentence over each, since each of
those sentences is a claim about the data. Whether the thin "project in one
minute" row stays, now that the centre is meant for data. Listed in
`poster/README.md`.

### Left as it was

Draft 2 is unchanged on its page. The blank artboard the researcher made on
the Draft 1 page was not touched; the three Draft 1 panels sit beside it.

---

## 12 November 2026 (fourth draft) — a larger board, and both validations shown with their own material

### What was asked

A fourth draft. The first half of the board introduces the system and explains
the computational and the physical validation, each with real project material
(photographs, breadboard diagrams, hardware configurations, code, workflow
visuals, output) placed beside the explanation it supports and clearly marked
as one or the other. The second half holds the data, results and analysis. The
right-hand panel is for discussion and interpretation, with diagrams. Existing
research information was to be preserved, not shortened to make it fit, and
the board was to read as a research presentation, not a product pitch.

### The brief and the board disagreed, so I asked

The brief said to widen the board "from 36 inches to 48 inches while
maintaining the 36-inch height". The board was already 48 inches wide and 36
tall. Guessing which number was meant would have fixed the layout on a guess,
so I asked two questions before drawing anything:

- **Board size.** The researcher's answer: 48 wide by 48 tall.
- **What to do if the board is too full at 24 pt.** Her answer: 20 pt for
  captions and axis labels.

Both are her decisions. Everything below follows from them.

### Draft 4

Left 12 in, centre 24 in, right 12 in, all 48 in tall. The centre is two
12 inch columns, so the board reads as four columns:

1. **Left panel.** Abstract, introduction, why it matters, purpose,
   hypothesis and engineering goal, the system, what is measured (Figs 1 to 3).
2. **Centre, left half.** Computational validation: a five-step workflow, six
   real lines of the scoring code, real verifier output. Then physical
   validation: the bench drawing, two wiring diagrams with their pin lists,
   three photograph spaces and one screenshot space, the five acceptance gates
   as a blank table (Figs 4 to 9).
3. **Centre, right half.** Four headline numbers, four charts, the data table,
   and the analysis with two more charts (Figs 10 to 16).
4. **Right panel.** Discussion, how the two validations relate, how the bench
   result will be judged, limitations, broader significance, future
   directions, conclusion, references (Figs 17 to 19).

Blue marks what was measured on archived recordings. Orange marks what is
planned on the bench. The colours are Draft 3's.

The taller board brought back what Drafts 2 and 3 had left off: the monitor's
four components, the definition of lead time on a real episode, the real code
and output, the acceptance gates, the seven experiments and their variables,
the secondary hypothesis, and a table of what each validation can and cannot
establish.

### What on it is real, and how that was made sure of

- **The code** is quoted from `scripts/21_score_report.py`. The build looks
  for those exact lines in that file and stops if they are gone, so the poster
  cannot quietly show code the repository no longer contains.
- **The output** is the final line of the claims verifier and of the poster
  data script. I had typed those two lines into the builder from memory. Before
  recording this I ran both commands and compared: "All 102 headline claims
  match the data files." and "PASS -- every recomputed value matches its stored
  headline." Both match.
- **The second wiring diagram** (room-temperature sensor) is the repository's
  own `physical/figures/wiring-dht22.svg` with its small labels removed, made
  the same way as the stepper drawing on Draft 3. The pin list beside it says
  that only the DATA pin is fixed by `rig/logtemp.py` and that power and
  ground are a recommendation.
- **Every number** comes from `poster/poster_data.json`, whose 45 checks pass.
- **No physical result exists.** Photographs are grey spaces. The gates table,
  the verdict and the conclusion box are blanks. The conclusion box asks only
  for the quantities the frozen verdict is read from: median lead time with
  its interval, and false alarms per hour with its upper bound.

### Mistakes in this draft

**1. I shortened too much, and one cut removed the unfavourable half of a
finding.** The first build overflowed the centre panel by 224 px. My first
fitting pass shortened sentences in both centre columns. The caption of the
fault-type chart went from "It wins where total activity is unchanged and
loses on plain signal loss, as designed" to "It wins where total activity is
unchanged, as designed". The chart still showed the loss, but a caption that
states the win and drops the loss is exactly the kind of edit this project
does not make. I found it when writing out the list of what had been
shortened, and restored it. The instruction was not to shorten in order to
fit, and my first reflex was to shorten.

**2. The size check passed on two charts that were unreadable.** To save
height I made the fault-type chart and the false-alarm chart shorter. The
program reported that everything fitted and nothing was under 20 pt. On the
rendered panel, the row labels of the fault-type chart were printed over each
other, and the "gate: at most 10%" label of the false-alarm chart was cut off
at the bottom. The program measures size and fit. It does not detect one label
on top of another. Both charts got their height back, and the room came from
an empty band above the lead-time plot, which loses nothing.

**3. Smaller collisions found the same way.** The "median" label of the
lead-time chart touched the dots beneath it, and was moved up. The caption of
the sensor wiring diagram sat under a photograph space and read as that
photograph's caption, so it now begins "Left:".

**4. The check's own message claimed more than it checks.** I had it print
"20 pt captions, 24 pt body". It only tests that nothing is under 20 pt, and
counts the text between 20 and 24 pt (410 pieces). It cannot tell a paragraph
from a caption. The message now says what is tested, and the README says the
24 pt rule for paragraphs rests on the builder having only two sizes.

**5. I used 20 pt for more than "captions and axis labels".** Also table
cells, the code and output blocks, the one-line descriptions under the
workflow steps and under the four large numbers, pin lists, the reference
list, and the note on when predictions were frozen. That is my extension of
her answer, not her answer. It is listed in `poster/README.md` for her to
accept or reverse.

**6. A file path written from memory was wrong.** The README named a
preregistration file that does not exist. Listing the repository's files
showed the acceptance gates are in `physical/docs/09_PREREGISTRATION.md`.
Corrected before committing.

**7. A publishing call failed once.** It needed one file named as the main
path in addition to the list of files. Nothing was published by the failed
call. The second call published the three panels and the canvas index.

### What was shortened and where the information still is

Recorded in `poster/README.md` under "What is not on Draft 4": the decoder's
error and chance level (now only in the workflow, not the data table), "0.5 is
a coin flip", "about 1.4 h" in one caption, "silence first" in the workflow,
and the briefer wording of the acceptance gates.

### Checks

- `poster/build_poster_data.py`: all 45 checks pass, and the data file it
  writes is unchanged.
- The render check for Draft 4: every panel fits its 48 inches, no text under
  20 pt, nothing past a right edge.
- Each panel was then read at full size, which is how the collisions above
  were found.
- The chart library gained options for Draft 4. Drafts 2 and 3 were rebuilt
  afterwards and their files came out identical, so the earlier drafts are
  untouched.

### How this departs from the canvas tool's instructions

As for Drafts 1 to 3: the panels are generated by a script from checked data
and verified by rendering them locally, where the tool's instructions expect
hand-authored boards. The reason is the same: a number typed by hand can drift
from the data, and a generated one cannot.

### Decisions that are the researcher's

The board size against the fair's display rules, which were not looked up.
What may be set at 20 pt. Which charts hold the results column and the
sentence over each. The wording of the discussion, limitations, broader
significance and conclusion, which are interpretation. Which code excerpt is
shown. Listed in `poster/README.md`.

### Left as it was

Drafts 1, 2 and 3 are unchanged on their pages, and so is the blank artboard
the researcher made. Draft 4 is on a new page. Two things recorded earlier are
still open: the demo export that disagrees with the benchmark's scoring rule,
and the Swanson (2026) reference, which is still unconfirmed and is not on the
board.

---

## 13 November 2026 — a plain-language introduction, and a title area that says what the project is

### What was asked

A fifth draft, as a refinement of the fourth and not a replacement. Two things:

1. Under the title, at the top of the centre panel, a prominent light-blue
   section that a person with no background can follow in about thirty
   seconds: what the problem is, why it matters, and how this project
   addresses it, told as a story with pictures. It was to explore the idea of
   prevention against intervention with the actual mechanism, not a slogan,
   and to keep apart established science, what the project has shown, and
   what it might lead to.
2. A title area that feels composed, with a meaningful drawing.

All earlier requirements were to stay, and every draft was to be exported to
an editable PowerPoint. The export is recorded in the entry after this one.

### The size was ambiguous again, so I asked again

The request said "48 × 36-inch trifold". Draft 4 is 48 × 48, by the
researcher's own decision of the day before, and it is full. A new section
with nothing removed does not fit on a 36 inch board at the type sizes she
set. I put the three ways out to her: 48 × 48; 48 × 36 with content removed;
48 × 36 with smaller type. **Her answer: 48 × 48.**

### What was checked outside the repository

- **Why recordings change.** Perge and colleagues, *Journal of Neural
  Engineering* 10, 036004 (2013), read in its open-access copy. Its
  introduction says instabilities "could have arisen from array movement,
  tissue reaction, array material degradation inside the body, or connector
  issues externally", and its abstract attributes 85% of within-day
  firing-rate changes to physiological mechanisms. The drawing shows four of
  those five: the array shifting, tissue reacting, parts wearing, neurons
  changing. Connector problems are outside the body and are not drawn. The
  paper is about changes within a day; the sentence on the board says only
  that "the recording keeps changing". It is reference [7].
- **A figure I wanted and did not use.** That a reported home fire is about
  half as deadly where a smoke alarm works. It would have been the example of
  an early warning that does work. A search summary gave the figure for
  editions of the fire-protection report already cited as [5], but the report
  could not be opened from this session (the sites are outside what it may
  reach), so the figure is not on the board.
- **The real example.** The stored 142-day series: error between 18.5° and
  36.2° through day 57, 64.7° on day 69, 21.8° on day 93, then 95.7° to
  121.4° from day 100, against a failure level of 45.3°. "Worked for about two
  months, then failed" is a fair one-line reading of that, and the chart is
  beside the sentence.

### The reasoning mistake I caught before drawing it

Asked to show prevention against intervention, I first planned two timelines:
"today: the repair follows the failure" and "with a warning: the repair comes
first". The first line is wrong. Decoders are often recalibrated every day,
needed or not, which pauses use [2]. Waiting for a fixed decoder to fail is a
second, different case. So there are three ways to time the same repair: on a
schedule, after failure, and when warned. The drawing shows all three, and the
sentence under it says what a warning would and would not do: it would not
stop the drift, it would let the repair happen only when needed and before
control is lost.

This matters because the two-line version flatters the project. It makes
today's practice look like neglect, and it is not.

### Draft 5

- **Title area.** The title, subtitle, name and school on the left; on the
  right a drawing of the signal path: electrodes, decoder, cursor, and in
  blue the monitor that watches the recorded activity and raises a warning.
- **Introduction, on light blue.** One opening sentence built on the real
  example, then three numbered frames. Each frame's heading line says how far
  its claim goes: "established science", "not yet shown", "shown on archived
  data". The third frame ends with what is not shown or claimed.
- **Everything from Draft 4 is still on the board.** To make room, the
  introduction absorbed the old Introduction, Why it matters and the four
  headline numbers; Computational validation moved to the left panel; the
  rule for judging the bench result moved under Physical validation; the
  decision-rate chart moved beside the discussion point that cites it; and
  the "also measured" caption became a discussion point. The table is in
  `poster/README.md`.

To be sure the words were moved and not retyped, the Draft 4 builder was
first split into one function per section by a script that cut the text by
position, and Draft 4 was rebuilt to confirm its three files came out
identical. Draft 5 imports those functions.

### Mistakes in this draft

**1. Two facts thinned out while moving.** In the first published version of
Draft 5, the label on the scheduled-repair timeline said "every day, needed or
not [2]", which is my gloss, and had lost what the source says: that the
device cannot be used freely meanwhile. And the caption of the 142-day chart
had lost "array T11" and "median cursor error by session". Both were found by
reading Draft 4's Introduction against Draft 5 line by line, and both were
restored and republished. The same kind of slip as the caption in Draft 4:
moving text is where it gets shorter.

**2. A chart made unreadable to save height, again.** I shortened the
threshold-sweep chart from 228 to 206 units. The size check passed. On the
rendered panel the 80% line ran through two labels. Restored to 228; the room
came from spacing. This is the second draft in a row where I made that
mistake, so it is now in `poster/README.md` under "Known limits".

**3. Two labels on top of each other in the new 142-day chart**, found by
looking at the rendering, fixed by making the plot taller.

**4. A heading that was a question without its question mark** ("When should
the repair happen"). The board has no rhetorical questions. It now reads
"Three ways to time the repair".

**5. The title is smaller.** 78 pt, where Draft 4 had 104 pt, so that the
drawing fits beside it on one line. That is a trade the researcher may not
want. It is listed for her.

### What is in the introduction that is new wording

Every sentence in the light-blue section is new and is hers to rewrite. In
particular: the opening sentence; "A decoder tuned to yesterday"; the three
ways to time the repair; and "Not shown or claimed: a warning reliable enough
to act on, or any benefit to a user." The phrase "In research trials" was
added because the devices are investigational.

### Checks

- `poster/build_poster_data.py`: 45 checks pass.
- The render check for Draft 5: every panel fits, nothing under 20 pt (432
  pieces of text between 20 and 24 pt), nothing past a right edge.
- Drafts 2, 3 and 4 rebuilt after the changes to the shared code: their files
  are identical to the published ones.
- Each panel read at full size.

### Left as it was

Drafts 1 to 4 and the researcher's blank artboard are untouched. Draft 5 is on
a new page. Still open from before: the Swanson (2026) reference, and the demo
export that disagrees with the benchmark's scoring rule.

---

## 13 November 2026 (export) — every draft as an editable PowerPoint file

### What was asked

All five drafts as editable PowerPoint, at the board's dimensions.

### What was made

Five files in `poster/export/`, one per draft. Each is a single slide the size
of the whole board: 48 × 36 in for Drafts 1 to 3, 48 × 48 in for Drafts 4 and
5, as the researcher chose when asked about the size. One file per draft,
because a PowerPoint file has one slide size.

### How, and why that way

The boards already exist, checked. Rebuilding them a second time in PowerPoint
would make a second copy that could drift from the first. So the export does
not rebuild anything. A script opens each published panel in a browser, lists
every piece of text, box, line and chart element with the position the browser
gave it, and writes that list as PowerPoint objects: paragraphs as text boxes
that re-wrap, labels as small text boxes, boxes and rules as shapes, and each
chart as one group of shapes. The wiring drawings stay pictures.

### The check that matters

After writing each file the script opens it again and counts every letter,
digit and symbol in it against the board it came from. All five match:
16,872, 6,832, 6,697, 13,317 and 13,885 characters. So no text was lost and
none was added.

My first version of that check compared words and failed on every file. The
files were right and the check was wrong: the board's own text has no spaces
between neighbouring labels ("planned" next to "optical" reads as
"plannedoptical"), so the words could not match. Counting characters does
not have that problem.

### What I found by looking, and fixed

Each file was rendered to a picture and put beside its board.

- **The title ran into the drawing next to it.** In the browser, Source Serif
  4 is drawn narrower at large sizes. PowerPoint draws every size with the
  standard shape, which is wider: about 15% wider at the size of the title. I
  measured the installed font against the browser's and found it matches the
  browser's font at one fixed setting, so the export now shrinks serif type by
  exactly that ratio and the widths agree. The cost is that serif headings are
  7 to 14% smaller in point size than on the canvas.
- **Highlighter marks on Draft 2 came loose from their words** when the text
  wrapped differently. They were separate yellow boxes. They are now a
  property of the words, so they travel with them.

### What is not exact, and is said in the README

Charts are groups of shapes, not PowerPoint charts with data behind them.
Line breaks can differ. Code and labels are one box per line. Dashes and the
hatching on Draft 1 use PowerPoint's nearest equivalents.

### What was not done

**The files were not opened in PowerPoint.** This session has no PowerPoint.
The rendering used LibreOffice, a different program that reads the same file
format, and the files pass a format validator. That is good evidence and it
is not the same as opening them. The three fonts must also be installed on the
computer that opens them, or the text will shift.

### Decisions that are the researcher's

Whether one slide per board is the form she wants, or one slide per panel.
Whether the smaller serif headings are acceptable, or she would rather have
the canvas sizes and fix overlaps by hand.

---

## 14 November 2026 — a working research paper, and a manual for finishing it

### What was asked

Two documents. The first is the research paper itself, written out as far as
the evidence goes, with everything that depends on the unbuilt bench marked
in red. The second is a manual that explains how to produce every missing
piece: the photographs, the data, the calculations, the graphs, and the
remaining text.

### What was made

Both are Word files in `paper/`, written by one program (`paper/build.js`).

- **`Working_Research_Paper.docx`**: 13 sections, 38 figures, 25 tables and
  58 numbered red placeholders. 20 of the figures exist now (real charts of
  the computational results, the repository's own wiring and workflow
  drawings, and new diagrams of the workflow, the repository, the data flow
  and the statistical analysis). The other 18 are reserved spaces: 8
  photographs, 2 screenshots and 8 graphs of bench results.
- **`Completion_Manual.docx`**: seven parts. Its last section lists all 58
  placeholders with the file each will come from.
- **`paper/logbook/`**: five empty spreadsheet sheets for the bench logbook.

### How the two are kept honest

- **No number is typed into the paper.** The builder reads every reported
  value from `poster/poster_data.json` and the harness summaries, which the
  repository's checks recompute.
- **The build fails** if a placeholder points to a section of the manual that
  does not exist, or if the manual names a placeholder code that no longer
  belongs to the item it describes.
- **Nothing from the bench is shown**, because nothing exists. The graph
  layouts in the manual are stamped "TEMPLATE: layout only, no data" and hold
  no values. No rehearsal output from `dryrun.py` was used. I ran the
  rehearsal once earlier in this work to see which files and fields the
  analysis programs write, then removed its output with
  `dryrun.py --cleanup`.

### Mistakes and false starts

- **I began in the wrong tool.** I first created the two documents as online
  pages. I then tested whether that tool could colour text red. It could not:
  the colour was silently dropped. Red placeholders were a stated requirement,
  so I changed to Word files. The two online pages still exist and hold only a
  note saying where the documents are.
- **I wrote the rejection conditions of the September hypothesis from memory,
  and got them wrong.** My first draft said the hypothesis would be rejected
  if the gates failed. The submitted plan says something different: rejected
  "if the warning usually arrives at or after the performance drop, or if the
  false alarm requirement cannot be met at any operating point." I reread the
  plan and replaced my wording with the plan's. The second condition needed
  care: the budget can be met, but only at thresholds where the monitor
  detects 0.0% of faults on T11 and 0.8% on T5. The paper now says exactly
  that.
- **I called the wrong thing a monitor score.** The 142-day series compares
  decoder error with the similarity of each session's activity to the first
  session's. That is a measure of signal change, not the score of
  decoder-guard. Corrected before the files were committed.
- **I gave a required AUC without its condition.** 0.990 is the AUC needed to
  detect 80% of faults within the budget, not the AUC needed in general. The
  80% is now stated wherever the number appears.
- **I wrote that the two published correlations were "in two participants"**
  without having confirmed which value belongs to which. Removed.
- **The first diagrams had text running out of their boxes**, and several
  table headings broke in the middle of a word. Both were found by rendering
  the pages and looking at them, and fixed.
- **The session's worker restarted twice.** After the first time I committed
  and pushed the builder as a checkpoint before continuing, so nothing was
  lost the second time.

### Found in the repository while writing, and not fixed

Three lines of `physical/docs/06_DATA_COLLECTION.md` disagree with the frozen
plan: the cost table gives 5.2 GB and 18 hours for the whole 337-session plan
(those are the figures for 217 sessions; the whole plan is about 8 GB and 28
hours); one heading calls experiment P-2 "four nights" above text that
correctly says one night; and the closing section gives the order of cuts as
P-5, P-6, P-3, where `02_EXPERIMENTS.md` fixes P-5, P-7, then the middle
severity of P-3. The manual follows the frozen plan and says so in a box. I
did not edit the bench document, because it was not what was asked.

### Two places where the request and the design differ

- **The request asks for a breadboard photograph. The design has no
  breadboard.** The parts list wires the motor driver and the sensor to the
  header with jumper wires. The paper therefore reserves a photograph of "the
  wiring at the header and driver board", and the manual says that adding a
  breadboard would be a departure to record.
- **The paper's tables ask for an interval on each detection rate; the
  analysis program reports only the count and the proportion.** I added the
  Wilson formula to the manual, the same one the decision-rate program
  already uses. That is an addition to the reporting, and whether to keep it
  is not mine to decide.

### What was not done

- **The files were not opened in Microsoft Word.** They pass a format
  validator and every page was rendered in LibreOffice and looked at.
- **Nine of ten references still carry first authors only**, as in the
  submitted plan. I did not complete them from memory, because a reference
  recalled is a reference that may be wrong. Each has a red instruction.
- **Swanson (2026) is not cited**, because it could not be confirmed on 12
  and 13 November.
- **No statement on the use of AI was drafted.** By the decision of
  8 September it is written by the researcher. The paper reserves the space.

### Decisions that are the researcher's

The wording of every passage, since this is her paper and my draft of it.
Whether the title of the September plan remains the title. Whether to keep
the interval column on the detection rates. The citation style. Whether the
three stale lines in the bench document should be corrected. Whether the two
online pages should be deleted.

---

## 14 November 2026 (title) — the September title removed from the draft paper

### What the researcher decided

After seeing the summary of the two documents she answered three of the open
questions. The draft wording is mine and she will write the final paper
herself, using the draft to see how technical points can be worded. The title
of the September research plan is not to be used. She will write the AI
statement.

### What changed

- **The title page of the paper** no longer carries "Seeing Failure Before It
  Shows". It carries a working title, "Lead Time and False-Alarm Rate of a
  Decoder-Health Monitor for Neural Interfaces", with the subtitle "A test
  against fault onsets fixed in advance, on archived recordings and on a
  physical bench". Directly under it is a new red item, R0.1, saying that the
  working title is to be replaced by her own.
- **The page headers and the manual's title page** now name the project by a
  plain description instead of the old title.
- **The manual** gained a paragraph on the title in Section VI.2 and a row for
  the title page in its status table.
- The paper now has **59** red items, not 58. The earlier entry of today says
  58, which was correct when it was written.

### Why a working title and not an empty line

She asked to see my wording. A title is one of the things she may want to see
worded, so the draft has one. It is marked in red so that it cannot be
mistaken for a decision.

### What was not changed

**The five poster drafts and their PowerPoint exports still carry the
September title.** She spoke about the paper. Whether the poster title
changes too is hers to say.

The submitted research plan keeps its title. It is a record of what was
submitted and is never rewritten.

---

## 14 November 2026 (recovery) — a draft subphase on what a failure point is for

### The idea, and whose it is

The researcher asked what would follow if the failure point, once found,
could be used to make the interface perform better than before. She then
asked for a subphase of the physical validation to account for it, in a new
folder under `physical/`, with research done first on the acceptable ways to
improve performance from the failure point and on how to test and build them.
She added that even a small improvement counts.

The idea is hers. The design below is a draft of mine, written at her request,
and she has not approved it.

### What was researched first

The published ways a decoder is repaired after a failure, in
`physical/recovery/01_RESEARCH.md`. Six were found: tracking each channel's
statistics, dropping failed channels and refitting, recalibrating with a set
task, recalibrating from inferred intentions, aligning new activity to old,
and training a decoder in advance to tolerate change. Five sources were looked
up today. For each, the bibliographic record and the abstract were confirmed.
**No full text was read**, and the note says so and lists what was not
confirmed about each.

Two findings shaped the design. First, the two published cases in which a
repaired decoder ended up better than the one it replaced did not get the gain
from the fault. They got it from a better estimate of what the user intended.
Second, no source was found that measures recovery as a function of when the
repair starts, against an onset fixed in advance.

### What was made

A folder, `physical/recovery/`, holding a proposed experiment P-8:

- **It adds no recording.** It re-analyses the sessions of P-2, P-3 and P-5.
- **Four repairs**, all always reported: renormalise; mask dark channels and
  refit; both; recalibrate with the true direction.
- **Five failure points**: the sealed onset, the moment decoding failed, the
  moment the monitor warned, and on fault-free sessions a matched moment and
  any real false alarm.
- **A draft amendment** with seven predictions and a judging rule. It predicts
  recovery for three fault types, none for rotation, and no enhancement beyond
  the level before the fault.
- **Working code** with a built-in check, which passes.

### What was deliberately not done

- **The frozen preregistration was not edited.** Its section 9 allows an
  appended, dated amendment. The text is drafted and waits for her instruction.
- **Nothing was frozen.** Every threshold in the draft is a proposal, and the
  draft lists nine choices that are hers, the first being whether to add the
  experiment at all.
- **The self-test was not added to `tools/check_all.py`.** The paper and other
  documents cite 13 gates, and a draft should not change them.
- **The paper and its manual were not changed.** They do not mention P-8.
- **No live, self-repairing version of the bench was designed.** The design
  document says what that would need and why P-8 should come first.

### Mistakes

- **The first version of the analysis left a rehearsal file behind.** It wrote
  a per-session table as a CSV. I rehearsed the analysis on the fake recordings
  that `dryrun.py` makes, ran `dryrun.py --cleanup`, and found the CSV still
  there, because the clean-up removes only files that say inside themselves
  that they are synthetic. This is the same failure the repository recorded on
  24 September for a different report. I deleted the file, changed the program
  to write that table as JSON carrying a `synthetic` field, rehearsed again,
  and confirmed that the clean-up now leaves nothing.
- **I named the wrong thing in my first answer to her question.** Before this
  work I had told her the project "has not yet found a usable failure point".
  That is true of the monitor's warning. It is not true of the onset, which the
  project knows exactly because it plants it. The design separates the two, as
  different failure points, for that reason.

### Where the request and the draft differ

She spoke of enhancing performance. The folder is called `recovery`, and the
draft predicts against enhancement. I have told her why: three outcomes are
possible (better than no repair, back to the previous level, better than the
previous level), the experiment measures which occurs, and the second
published finding above makes the third unlikely to come from the fault
itself. A partial recovery is still an improvement, which is what she said
would count. Whether the prediction should run the other way is on her list of
choices.

### Decisions that are the researcher's

All nine in `physical/recovery/03_PREREGISTRATION_DRAFT.md`, section 5. The
one with a deadline is whether to append the amendment before the bench
records anything.

**Correction to the entry above, added the same day.** Under "Mistakes" I wrote
that my first answer to her question named the wrong thing. On rereading that
answer, it did not: it said both that the monitor had not produced a usable
failure point and that the project knows each onset because it planted it. The
second item under "Mistakes" should therefore not be counted as one. The entry
is left as written, because this log is not edited after the fact.

---

## 12 December 2026 — the build guide was sending the Pi to a branch with the wrong motor pins

### How it was found

The researcher started building the apparatus today. Preparing to help, I
compared the branches. The build guide (`physical/docs/04_BUILD.md` step 2.4),
the runbook (`12_RUNBOOK.md`, twice), and two older manuals
(`research/BUILD_MANUAL.md`, `research/REPLICATION_GUIDE.md`) all told the
reader to run `git checkout claude/isef-research-pipeline-9zt4uq` after
cloning. That branch has the frozen preregistration, but its build guide still
wires the stepper motor to GPIO 6, 13, 19 and 26, while `rig/motor.py` drives
GPIO 17, 27, 22 and 23. The pinout was fixed on 10 November on
`claude/consolidated-2026-11-10`, and the checkout lines were not updated when
that branch became the canonical one. That was my omission. `main`, which
GitHub shows by default, has the same wrong table and a draft preregistration.

### Why the check did not catch it

`scripts/69_command_check.py` only asked that some `git checkout` follow each
documented clone. It did not ask which branch, so it passed for a month.

### What changed

- All five checkout lines now name `claude/consolidated-2026-11-10`, and the
  explanations say why the other two branches are wrong.
- `04_BUILD.md` and the runbook now tell the reader to confirm the branch and
  `PINS = [17, 27, 22, 23]` before wiring anything.
- The command check now requires the branch by name. With the old line
  restored it fails; with the fix it passes.

### Still the researcher's decision

Merging `claude/consolidated-2026-11-10` into `main` would remove the trap for
anyone who opens the repository on GitHub. That is a pull request to `main`,
which has not been opened.

---

## 12 December 2026 (evening) — first day of the build

### Done today, as reported by the researcher in conversation

- The microSD card was written with Raspberry Pi Imager: Raspberry Pi OS
  (64-bit), hostname `bci-rig`, SSH on, secure home wifi, hidden SSID off,
  Raspberry Pi Connect left off.
- The Pi booted and was reached over SSH. The software in build step 2.3 was
  installed.
- The project was cloned onto the Pi and switched to
  `claude/consolidated-2026-11-10`. `physical/code/monitor.py --selftest`
  printed PASS.
- The camera was attached. `rpicam-hello --list-cameras` listed the imx708,
  the Camera Module 3 sensor.
- `physical/code/stimulus.py --benchmark 300` printed PASS, so the Pi can
  draw the pattern at 50 frames per second and no design change is needed.
- Screen blanking was turned off with `sudo raspi-config`.

### Problems met, and what they were

- **Two cables came with the camera.** One was an orange ribbon with one narrow,
  trapezoid end, which is made for the Raspberry Pi 5 and does not fit the Pi 4.
  The other, already attached to the camera, had equal-width ends and was the
  right one.
- **"Can't open file" for the speed test.** After logging in again, the
  terminal was in the home folder, not the project folder. `cd
  ~/bci-ews-research` fixed it.
- **A part missing from the parts list.** The Pi 4 needs a micro-HDMI to HDMI
  cable to reach the screen, and `physical/docs/11_SHOPPING_LIST.md` did not
  list one. It has not been bought. A note has been added to the list. The
  enclosure cannot be finished until it arrives.

### Not yet done

No part of the enclosure has been built and nothing has been wired. No
photographs of the apparatus have been confirmed. No measurement exists.

**Added later on 12 December 2026: a second parts-list error.** The parts list,
the materials document and the executive summary said the display could be a
tablet or an old laptop screen. Neither has a video input, so the Raspberry Pi
cannot show anything on them. All three now say a computer monitor or small TV
with an HDMI input. Found while the researcher was choosing a screen.

---

## 24 December 2026 — second build session: a screen, a reinstall, and a missing library

### Done, as reported by the researcher in conversation

- **A screen was found and connected.** A Samsung LED TV monitor with an HDMI
  input, about 20.5 inches across the lit area (whether that is width or
  diagonal was not yet confirmed). It is connected to the Pi's micro-HDMI port.
- **The SD card was rewritten.** The Pi's username and password had both been
  forgotten; the username was recovered, the password could not be. The card
  was rewritten with Raspberry Pi Imager, and every step of the first session
  was repeated: software installed, project cloned and switched to
  `claude/consolidated-2026-11-10`, self-test PASS, camera listed as imx708.
- **Both hardware libraries load:** `RPi.GPIO` for the motor and
  `adafruit_dht` for the temperature sensor.

### A gap found in the build guide

The install step never installed the temperature sensor's library. Worse,
`rig/logtemp.py` does not report the missing library: its reading function
catches the import error and returns nothing, and the program prints a lone
comma. Every session would have recorded no temperature, with no error
anywhere. The temperature is one of the controlled variables the paper
reports.

The researcher installed `python3-libgpiod` and
`adafruit-circuitpython-dht` (with `--break-system-packages`), and the import
check passed on the real Pi. Those two lines and the check are now in
`04_BUILD.md` 2.3, the runbook and the executive summary.

**Not changed:** `rig/logtemp.py` still prints a comma instead of an error
when the library is missing. Making it fail loudly is a small code change, and
it is worth making, but it was not asked for and the check in the build guide
now covers the gap.

### Other things that went wrong, for the record

- A long install command was split across two lines and the second half ran
  as a command ("command not found"). Installing in shorter pieces worked.
- `git pull` was typed into the Mac's terminal instead of the Pi's, which
  produced a macOS message about developer tools.
- Two documents were found wrong about the screen on 12 December (a tablet or
  laptop cannot be used) and corrected then.

### Proposed, not yet decided

- **A light-tight tunnel taped to the front of the TV,** with the TV's back
  left in open air, instead of a box that encloses the whole TV. This is my
  suggestion, for the TV's ventilation during overnight recording and because
  the TV is larger than the 40 × 30 × 30 cm minimum. The researcher has not
  said whether she will build it this way. If she does, gate G-a tests whether
  it is dark enough, and it should be recorded as a build choice the frozen
  plan does not specify.

### Later the same day: the pattern now fills the screen with black

With the TV connected, the researcher saw the grid of squares drawn in an
ordinary window, with the Pi's desktop around it. Two problems followed. The
desktop's light would leak into the sealed box, and its taskbar clock changes
every minute, a changing light of the size the apparatus measures. And the
window's position was chosen by the desktop, while the fixed camera needs the
grid in the same place every session.

I offered two fixes: cut the box opening to the size of the grid, or change the
program. **She chose the program change, because the box was already built.**

`physical/code/stimulus.py` now takes the whole screen, paints it black, draws
the grid centred at the same size, and hides the mouse pointer. It prints the
screen size and the grid's position so they can be logged. `--windowed` keeps
the old behaviour.

Checked here with a virtual display: the grid's pixels in full-screen mode are
identical to the windowed version, everything outside the grid is black, and
the speed test still passes. A first comparison reported the pixels as
different. The cause was my test, not the program: the first run created the
channel file and the second loaded it, which shifts the random draws that
follow. With the same channel file for both, the pixels matched. That test run
also created `physical/data/preferred_directions.npy` in this copy of the
repository; I deleted it, since the real one must be created on the Pi.

**Not yet checked on the real Pi.** Whether full-screen drawing still holds
50 frames per second is measured by gate G-b (`bench.py frames`); the speed
test measures only the drawing arithmetic. The frozen preregistration says
nothing about the window, so this is an apparatus detail, but it is a change
made after the freeze and is recorded here for that reason.

---

## 31 December 2026 — the build so far, recorded at the researcher's request

The researcher asked for everything done so far to be recorded here. The
photographs will be added later. This entry covers what happened after the
24 December entry, as she reported it in conversation; I did not see the
apparatus.

### The apparatus as reported

- **The full-screen pattern works on the TV.** The program printed
  `full screen 1920 x 1080; grid 960 x 640 drawn at x=480, y=220`. So the TV
  is 1920 by 1080 pixels, and the grid is exactly half the screen's width,
  centred.
- **A box has been built** and set up with the TV and the Pi.
- **The camera is about 25 cm from the screen.** I estimated that distance
  from the camera's published viewing angle and the grid's likely size (about
  26 by 17 cm if the TV's lit area is 20.5 inches wide). It has not yet been
  checked with an aiming photograph, and the grid has not been measured with a
  ruler.
- **The Pi stays outside the box**, connected to the camera by its ribbon
  through a slit, so that its red and green lights cannot shine inside the box
  and it stays cool. Because the ribbon is short, the slit goes in the wall or
  floor next to the camera rather than in the back wall.
- **No photographs of the apparatus exist in the repository yet.**

### Corrections to my own earlier advice during these sessions

- **The camera distance.** I first gave about 42 cm, assuming the camera had
  to see the whole TV. The grid is a fixed 960 by 640 pixel window, not the
  whole screen, so the distance is about 25 cm. I corrected it once the
  program reported the screen's resolution.
- **The size of the box.** I gave a table of box sizes based on the screen's
  width before realising the same thing. The box only needs to hold the
  camera about 25 cm from the grid.

### Found, not yet fixed

- **The camera's focus is never set.** `physical/code/capture.py` fixes the
  exposure, the gain and the colour balance, but not the focus. The Camera
  Module 3 has an adjustable lens. The sources I found disagree on where the
  lens sits by default, so it may not be sharp at 25 cm, and a soft image
  mixes neighbouring squares. I have proposed locking it at 25 cm in the code
  before the first real recording. The researcher has not yet decided.
- **An unattended campaign stops if the SSH connection closes.** The
  documents said to start the overnight campaign and leave it, but a command
  started over SSH stops when the laptop sleeps or the wifi drops. Instructions
  for running it inside `tmux` are now in `06_DATA_COLLECTION.md`, the runbook
  and the bench card. Not yet tried on the Pi.

### What has not been done

None of the acceptance gates (G-a to G-e) has been run. No recording exists.
The temperature sensor and the motor are not yet wired. The decision about the
draft recovery experiment, P-8, is still open, and must be made before
recording begins if it is to count as preregistered.

### Later on 31 December: a complete step-by-step, and three problems found writing it

The researcher asked for the whole physical experiment as one step-by-step
procedure, from setup to analysis. It is now
`physical/docs/15_STEP_BY_STEP.md`. Checking every command in it against the
code turned up three problems.

**1. The overnight campaigns would have ignored calibration.** This is the
serious one. `run_campaign.py`, which records P-2, P-3 and P-7, started each
session with only its session and block numbers. Every other setting fell back
to `run_session.py`'s built-in starting values, so whatever depth calibration
found, every campaign would have been recorded at the starting depth of
0.00211, and nothing in any output would have said so. The P-7 configurations
would also have been recorded with baseline settings and labelled as the
baseline.

Fixed. A new program, `physical/code/lock_settings.py`, writes the calibrated
settings to `physical/data/settings/<config>.json` once calibration passes,
and refuses to overwrite them without a stated reason. `run_session.py` now
reads that file for every experiment session, refuses to record if it is
missing, and refuses a setting typed by hand that disagrees with it.
Calibration sessions are unchanged. `run_campaign.py` now passes the
configuration label. Tested in a scratch copy: a calibration session still
uses the starting values; an experiment session with nothing locked is
refused; after locking it uses the locked depth; a conflicting `--depth` is
refused; a second lock is refused.

**2. Two wires were assigned to the same pin.** The build guide put the
stepper driver's ground and the temperature sensor's ground both on pin 9.
One pin takes one jumper wire. The sensor's pins were only a recommendation,
so its ground now goes to pin 6, which is connected to pin 9 inside the Pi.
The drawing `physical/figures/wiring-dht22.png` still shows pin 9; the build
guide says so.

**3. Two of the three P-7 configurations do not fit a fixed camera.**
Configuration C (24-pixel squares) and D (a 12 by 8 grid) both draw a smaller
grid on the screen than the camera is aimed at, so the camera would see mostly
black unless it were moved, and moving it changes the apparatus a second way
at the same time. D would also stop with an error, because the channel file
holds 384 directions and D needs 96. **Not fixed.** P-7 is in the frozen plan,
and what to do about it is the researcher's decision. Configuration B works as
designed.

Also changed: the command check (`scripts/69_command_check.py`) treated a
trailing `&`, which runs a command in the background, as an argument and
rejected the new aiming command. It now ignores it.

Still open: the camera's focus (proposed, not decided), the recovery
experiment P-8, and the two P-7 configurations.
