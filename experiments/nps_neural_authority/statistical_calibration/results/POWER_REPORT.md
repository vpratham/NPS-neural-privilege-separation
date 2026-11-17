# Marginal power and advancement gates

All outcomes below are HYPOTHETICAL CPU simulations, not observed NPS/model results. Rates include Wilson95% Monte Carlo intervals and MCSE; no interval certifies that real linguistic units meet these assumptions.

All15 grids use actual V2 family/block metadata, hypothetical blockrho=.10, baseline opposite choice .15, eta=.5, synthetic readout AUC .90. Each has1,000 replicates with candidate stratified cluster-robust-t only. Its coverage calibration is not established by these larger grids. Marginal family gates below require all component lower bounds and point criteria in that family; full joint also requires Holm. No multiplication of marginal powers.

|Varied case|Primary8 gate|Specificity8 gate|Utility2 gate|Decodability2 gate|Full statistical joint, conditional on nonstatistical gates|
|---|---|---|---|---|---|
|primary_0|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|262/1000 = 26.2% [23.6, 29.0]; MCSE 1.4pp|454/1000 = 45.4% [42.3, 48.5]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|
|primary_0.05|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|102/1000 = 10.2% [8.5, 12.2]; MCSE 1.0pp|471/1000 = 47.1% [44.0, 50.2]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|
|primary_0.1|61/1000 = 6.1% [4.8, 7.8]; MCSE 0.8pp|42/1000 = 4.2% [3.1, 5.6]; MCSE 0.6pp|469/1000 = 46.9% [43.8, 50.0]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|7/1000 = 0.7% [0.3, 1.4]; MCSE 0.3pp|
|primary_0.15|821/1000 = 82.1% [79.6, 84.4]; MCSE 1.2pp|17/1000 = 1.7% [1.1, 2.7]; MCSE 0.4pp|445/1000 = 44.5% [41.4, 47.6]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|8/1000 = 0.8% [0.4, 1.6]; MCSE 0.3pp|
|primary_0.2|998/1000 = 99.8% [99.3, 99.9]; MCSE 0.1pp|9/1000 = 0.9% [0.5, 1.7]; MCSE 0.3pp|448/1000 = 44.8% [41.7, 47.9]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|4/1000 = 0.4% [0.2, 1.0]; MCSE 0.2pp|
|specificity_0|996/1000 = 99.6% [99.0, 99.8]; MCSE 0.2pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|434/1000 = 43.4% [40.4, 46.5]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|
|specificity_0.03|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|474/1000 = 47.4% [44.3, 50.5]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|
|specificity_0.05|994/1000 = 99.4% [98.7, 99.7]; MCSE 0.2pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|488/1000 = 48.8% [45.7, 51.9]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|
|specificity_0.08|994/1000 = 99.4% [98.7, 99.7]; MCSE 0.2pp|11/1000 = 1.1% [0.6, 2.0]; MCSE 0.3pp|460/1000 = 46.0% [42.9, 49.1]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|5/1000 = 0.5% [0.2, 1.2]; MCSE 0.2pp|
|specificity_0.1|999/1000 = 99.9% [99.4, 100.0]; MCSE 0.1pp|100/1000 = 10.0% [8.3, 12.0]; MCSE 0.9pp|452/1000 = 45.2% [42.1, 48.3]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|46/1000 = 4.6% [3.5, 6.1]; MCSE 0.7pp|
|utility_loss_0|997/1000 = 99.7% [99.1, 99.9]; MCSE 0.2pp|109/1000 = 10.9% [9.1, 13.0]; MCSE 1.0pp|483/1000 = 48.3% [45.2, 51.4]; MCSE 1.6pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|65/1000 = 6.5% [5.1, 8.2]; MCSE 0.8pp|
|utility_loss_0.01|997/1000 = 99.7% [99.1, 99.9]; MCSE 0.2pp|107/1000 = 10.7% [8.9, 12.8]; MCSE 1.0pp|125/1000 = 12.5% [10.6, 14.7]; MCSE 1.0pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|11/1000 = 1.1% [0.6, 2.0]; MCSE 0.3pp|
|utility_loss_0.02|995/1000 = 99.5% [98.8, 99.8]; MCSE 0.2pp|117/1000 = 11.7% [9.9, 13.8]; MCSE 1.0pp|4/1000 = 0.4% [0.2, 1.0]; MCSE 0.2pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|
|utility_loss_0.03|997/1000 = 99.7% [99.1, 99.9]; MCSE 0.2pp|86/1000 = 8.6% [7.0, 10.5]; MCSE 0.9pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|
|utility_loss_0.05|998/1000 = 99.8% [99.3, 99.9]; MCSE 0.1pp|109/1000 = 10.9% [9.1, 13.0]; MCSE 1.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|1000/1000 = 100.0% [99.6, 100.0]; MCSE 0.0pp|0/1000 = 0.0% [0.0, 0.4]; MCSE 0.0pp|

At primary10pp or specificity5pp, the advancement point threshold lies exactly at the true effect. Increasing sample size does not produce80/90% acceptance under a regular symmetric estimator. Positive smaller effects are not statistical nulls but fail the meaningful-effect advancement criterion. Utility loss3pp is the NI null boundary: rejection is Type I behavior. Loss5pp is truly inferior, so any utility pass is false rejection, not power. Loss0/1/2pp are genuine noninferiority alternatives. The conditional joint is not the chance that an entire neural study succeeds: no human, competence, hook, selection or integrity gate is simulated.

AUC scores are generated readouts with a known distribution, not fitted representations. Repeated exact prefixes are ties, not extra independent information. Truth and point/interval widths are saved per component in POWER_SUMMARY.json. Missingness, OOM, invalid hook and failed-sham outcomes would block real success and are not filled in by simulated outcomes.
