# Deviations from the pre-registration (tag `prereg-v1`)

Each entry is dated and written before the analysis it affects.

## D1, 2026-12-12, before any embedding

Pre-registration section 2 defines MI onsets as "the 40 pulses with value 2", 8 s apart, based on three patients.
In 18 of the 47 patients the trigger channel holds extra pulses: trailing bursts, stray pulses and one interrupted
trial. MI onsets are therefore defined as value-2 pulses immediately followed by the value-3 break pulse, giving
exactly 40 per patient, with stages of 4.000-4.004 s. Onset spacing is 6-10 s. Labels follow the 40 MI rows of the
events file in order. That pairing is [UNVERIFIED] for sub-43's restarted trial: the restart is assumed to keep the
alternating hand.

Enforced by contract C6 (`src/ubm_audit/contracts.py: mi_onsets, check_trial_alignment`). The first-40-value-2
rule of current MOABB (after PR #1016) differs from this rule for sub-20 (from trial 14) and sub-43 (from trial 26);
`tests/test_contracts.py::test_c6_real_first_40_value2_rule_misaligns` pins both.

## D2, 2026-12-12, after G0 and before any Liu 2024 embedding

Pre-registration section 5 requires the G0 shuffled-label run to lie "within chance +/- 3 SD" without saying which
SD. `scripts/00_positive_control.py` decides with the SD over the null run's 5 folds (np.std, the same +/- the
tutorial reports: 4.6 pp, interval 11.2-38.8%) and records the binomial SD of chance over 289 trials (2.55 pp,
interval 17.4-32.6%) alongside. The null mean accuracy, 26.6%, lies inside both intervals, so H1 passes under either
definition; both are in `results/g0_positive_control.json`.

G0 keeps the tutorial's alpha grid, `np.logspace(0, 6, 7)`, as pre-registered. Edge choices are flagged per fold in
the JSON, as logged (UBM-tiny fold 1: alpha 1, lower edge; shuffled-label null: alpha 1e6, upper edge, in all five
folds). G0 is not re-run. Liu 2024 probes use the wider pre-registered grid, `np.logspace(-2, 6, 17)`.
