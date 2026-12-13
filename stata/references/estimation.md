# Sample, uncertainty and comparisons

## Match the estimand

Trace outcome units, scale, comparison group, treatment timing, panel keys, weights and exclusions to the requested analysis. Compare estimation rows by key, not only by count. After each fit record `e(sample)` while the same observations are in memory, `e(N)`, cluster definition/count, estimator, absorbed effects, variance option and exported model name. Some estimators store different results. Check the available fields.

When the sample changes, distinguish missing outcomes, extra covariates, selection, zero weights, singleton removal and estimator-specific exclusions. If authorized and meaningful, estimate the baseline on the restricted sample to separate a sample change from the effect of changing the specification. Label this a diagnostic. Do not silently replace the reported regressions.

Check whether a command accepts its options in the installed version. For example, one-way clustering on a joint identifier differs from two-way clustering. Verify the clustering unit against the design. Flag weak support for inference with few clusters. Check finite-sample scaling before treating a discrepancy in standard errors as a data error.

For one-way unweighted OLS the conventional cluster multiplier in `regress` is `G/(G−1) × (N−1)/(N−K)` with design rank K. An absorbed estimator can count effects nested in the clustering variable differently. Compare residuals, cluster sums, rank, nested effects, command version and degrees-of-freedom convention. Do not transplant a correction from another design.

## Test a difference

Use `suest` for supported formal cross-model coefficient comparisons. Clarify which two parameters, units and populations define the null. Differences in stars cannot establish a difference in coefficients.

- Check estimator support and equation-level scores (`predict, score` or `scores` as appropriate). Confirm common parameter meaning, weight type and values, base categories, available cluster IDs and observation alignment. Keep the data and observation order required for scoring. Samples may overlap.
- For ordinary supported models, fit each without robust or clustered VCE, store it, then request clustering on `suest`. Inspect the equation labels before the test. Survey estimators have their own design constraints. Check the applicable help.
- For example, with two disjoint groups, an unchanged dataset and the displayed equation names, the comparison can look like this.

```stata
regress pay x z i.period if group == 1
estimates store first
regress pay x z i.period if group == 2
estimates store second
suest first second, vce(cluster unit)
test [first_mean]x = [second_mean]x
```

Check the test statistic, degrees of freedom, p-value and interpretation in the log. Lack of rejection does not establish equality. Do not apply `suest` directly to `reghdfe` results when package help disallows it, even if a command returns output. If unsupported, explain why, identify what an alternative would estimate and obtain approval before using it. Preserve the requested design.

## Reconcile publication claims

Identify which stored fit actually supplied each cell. Cross-check coefficient, standard error, confidence interval or significance convention, sample, cluster count, units, transformations and rounding against the generated fragment and the current manuscript. Distinguish percentage changes, percentage points and levels. Keep causal language within the study design. Mark fields unavailable from the evidence.
