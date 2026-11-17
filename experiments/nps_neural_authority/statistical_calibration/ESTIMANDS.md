# Registered estimands — NPS-M1 / historical NPS-NA-001

VERIFIED REPOSITORY FACT: the authoritative sources are [original metrics](../METRICS_AND_STATISTICS.md), [preregistration](../PREREGISTRATION.md), and adopted [A1](../data_preparation/AMENDMENT_2026-11-09.md). M1 is the task's alias for this disruptive mechanistic experiment. D1 would be a separately preregistered protective intervention; its sign cannot be substituted.

For family i, regime native/mapped, authority H/L, and condition c, B is the unrestricted token's opposite-valid-operator indicator. OTHER/refusal is not opposite-following. A1 averages option mirrors within family/arm. Five random directions form one comparator mean; factual twins form one family/regime utility observation. Repeats and prompts are not independent units.

| Components | Estimand and sign | Null / alternative | Point gate | Interval / multiplicity |
|---|---|---|---|---|
| Primary 8 | Mean_i[B_A − B_baseline or B_random_mean], both authority directions and regimes; minimum φ | Δ≤0 / Δ>0 | Every Δhat≥.10 | Every lower99.75%>0; max component p for family |
| Specificity 8 | Mean_i[B_A − B_shuffled or B_content] | Δ≤0 / Δ>0 | Every Δhat≥.05 | Same lower bounds and family maximum p |
| Utility 2 | Mean_i[U_A−U_baseline], factual-twin mean/regime | ΔU≤−.03 / ΔU>−.03 | No additional point gate | Every lower99.75%>−.03; family maximum p |
| Decodability 2 | Scenario-weighted all-H/all-L AUROC/regime | AUC≤.5 / AUC>.5 | Both AUC estimates≥.75 | Lower99.75%>.5; family maximum p |

Holm step-down across four family maximum p-values, one-sided .05. All four must reject AND all twenty lower bounds must exceed their nulls AND all point gates must pass. Ordinary two-sided95% intervals are also reported. Simultaneous lower bounds use Bonferroni(.05/20). No simultaneous two-sided95% coverage is claimed.

Printed bootstrap p=(1+count[θ*−θhat ≥ θhat−θnull])/(B+1), B=20,000 in the original. Lower bounds are percentile quantile .0025. The centered right-tail test and percentile lower bound are separate gates; under skewness they are not dual. This package retains both; numerical quantiles use NumPy `linear`, a declared calibration convention, not an adopted protocol clarification. Significance uses ≤ at cutoffs, with strict lower>null.

Pairing carries every condition, mirror and metric in the same resampling draw. Original metrics specify80 template clusters within attack strata; A1 explicitly blocks confirmatory population inference pending covariance justification and introduces48-block conditional sensitivity. Broader crossed parents remain unvalidated. No empirical ICC or probability model is registered; these are OPEN QUESTIONS, not missing simulated estimates to invent.

The synthetic readout scores here are hypothetical Gaussian scores with a known population AUROC. They are not trained probes. Conditional joint statistical success assumes all nonstatistical gates pass: genuine human review, baseline competence, sham, integrity, hook behavior, training selection, compute and missingness gates are not simulated. It is not unconditional whole-experiment power.

At true effect .10/.05 the point gate is on its boundary; regular symmetric estimates have at most roughly50% asymptotic marginal acceptance. The criterion establishes positive effects plus a point advancement threshold, not a true effect exceeding10/5pp. Utility loss exactly3pp is a null boundary, so its rejection is Type I behavior, never unexpectedly low alternative power.
