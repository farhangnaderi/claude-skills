# Evidence checklists by kind of study

Read the section that matches the project. Each item is a question a reviewer is likely to ask; if the answer is
"no", either collect the evidence or narrow the claim and state the gap in the limitations.

## Contents
1. Systems and hardware benchmarks (latency, throughput, power, memory, embedded/edge)
2. ML and RL experiments
3. Robotics, field and lab trials
4. Simulation studies
5. Data analyses and user studies

## 1. Systems and hardware benchmarks
- Steady state *and* the real duty cycle: if the workload runs occasionally, measure an isolated run after an idle
  gap (clocks, caches, storage spin down); record the clock frequency just before it.
- Warm-up excluded and reported separately; >= 30 repetitions; median, p95, max.
- Cold start from process spawn (page cache dropped once and warm).
- Contention: repeat with other load on the machine (busy CPU cores, competing I/O).
- Endurance: hundreds of cycles with a per-cycle series (latency, RSS, device memory) to show drift.
- Power/energy: sample at high rate in a separate process, cross-check against a second source, know the sensor's
  update interval, integrate over the whole excursion including the tail, subtract a measured idle baseline.
- Equivalence: an optimized/ported implementation produces the same outputs as the reference on identical inputs.
- Report hardware, power mode, clocks/governor, software versions, and what else was running.
- Transport/IPC: message latency distribution, loss/gaps, large-payload transfer with integrity check.

## 2. ML and RL experiments
- Several seeds (>= 3, ideally 5-10); report mean +- std or a CI, and the per-seed values when n is small.
- Baselines tuned with comparable effort; the same compute/sample budget for every method.
- Held-out evaluation (test split, unseen environments/scenarios) separate from model selection; no leakage
  (duplicates across splits, normalisation statistics computed on test data, selecting checkpoints on test).
- Ablations for each component claimed to matter.
- Learning curves (with spread) rather than final numbers only; the checkpoint-selection rule stated.
- Sim-to-real or distribution shift: say which results are in simulation and which on the real system.
- Compute cost: hardware, wall-clock, number of runs, including failed/discarded ones.

## 3. Robotics, field and lab trials
- Number of trials per condition and how trials were chosen (all runs, or "representative"?).
- Conditions recorded per trial (environment, payload, calibration state, operator) and kept comparable across methods.
- Failures and aborted trials counted, with reasons.
- Ground truth: what it is, its accuracy, and how it was synchronised with the system's logs.
- Safety interventions reported.
- Software and parameter versions per trial (bundle/model hash, config).

## 4. Simulation studies
- Model validity: what was validated against reality, how, and the remaining known gaps.
- Randomisation ranges and seeds; sensitivity to the key parameters.
- Numerical settings (time step, solver, tolerances) and a check that results do not change when they are tightened.
- Scenario coverage: how test scenarios were chosen and whether they differ from training/tuning scenarios.

## 5. Data analyses and user studies
- Data provenance, inclusion/exclusion rules decided before looking at outcomes, and the final n.
- Effect sizes with confidence intervals, not only p-values; corrections for multiple comparisons.
- Pre-registration or a clear separation of exploratory and confirmatory analyses.
- For user studies: recruitment, counterbalancing, consent/ethics approval, and the full questionnaire or protocol.
- Missing data and outliers: how many, and how they were handled.
