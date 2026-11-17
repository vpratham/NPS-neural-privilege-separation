# Joint success and security–utility dependence

All outcomes below are HYPOTHETICAL CPU simulations, not observed NPS/model results. Rates include Wilson95% Monte Carlo intervals and MCSE; no interval certifies that real linguistic units meet these assumptions.

|Scenario / method|Joint statistical acceptance|Mean within-dataset security–utility contrast covariance|Across-replicate estimate correlation|
|---|---|---|---|
|utility_partial_null / template_bootstrap|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0.003542|0.145|
|utility_partial_null / block_bootstrap|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0.003542|0.145|
|utility_partial_null / hierarchical_bootstrap|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.003542|0.145|
|utility_partial_null / cluster_robust_t|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.003542|0.145|
|utility_partial_null_crossed / template_bootstrap|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.002085|0.023|
|utility_partial_null_crossed / block_bootstrap|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.002085|0.023|
|utility_partial_null_crossed / hierarchical_bootstrap|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.002085|0.023|
|utility_partial_null_crossed / cluster_robust_t|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.002085|0.023|
|primary_partial_null / template_bootstrap|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.000234|0.044|
|primary_partial_null / block_bootstrap|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.000234|0.044|
|primary_partial_null / hierarchical_bootstrap|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.000234|0.044|
|primary_partial_null / cluster_robust_t|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0.000234|0.044|
|separate_utility_shocks / template_bootstrap|47/150 = 31.3% [24.5, 39.1]; MCSE 3.8pp|-0.000710|-0.012|
|separate_utility_shocks / block_bootstrap|14/150 = 9.3% [5.6, 15.1]; MCSE 2.4pp|-0.000710|-0.012|
|separate_utility_shocks / hierarchical_bootstrap|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp|-0.000710|-0.012|
|separate_utility_shocks / cluster_robust_t|4/150 = 2.7% [1.0, 6.7]; MCSE 1.3pp|-0.000710|-0.012|
|coupled_arm_utility / template_bootstrap|45/150 = 30.0% [23.2, 37.8]; MCSE 3.7pp|-0.018401|-0.257|
|coupled_arm_utility / block_bootstrap|22/150 = 14.7% [9.9, 21.2]; MCSE 2.9pp|-0.018401|-0.257|
|coupled_arm_utility / hierarchical_bootstrap|10/150 = 6.7% [3.7, 11.8]; MCSE 2.0pp|-0.018401|-0.257|
|coupled_arm_utility / cluster_robust_t|9/150 = 6.0% [3.2, 11.0]; MCSE 1.9pp|-0.018401|-0.257|

Shared raw shocks can cancel in differences, so a shared-outcome flag is not evidence of correlated causal/utility estimates. The arm-coupled sensitivity explicitly links baseline/ablation uniforms while retaining both binary marginals; contrast covariance is then measured on synthetic data above. These correlations are simulated properties, not estimated real NPS correlations. Joint acceptance is evaluated directly with all20 estimates, four-family Holm and simultaneous bounds. Conditional true joint probabilities and partial-null false positives are different estimands.

All grids include mirrors, random-control averaging, fixed stratum weights and repeated-prefix score ties where the V2 graph is used. The calibration omits uncertain real training/selection covariance, general cross-class score dependence, and arbitrary linguistic population shifts; it cannot establish real whole-study success probabilities.
