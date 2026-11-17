# Coverage and error calibration

All outcomes below are HYPOTHETICAL CPU simulations, not observed NPS/model results. Rates include Wilson95% Monte Carlo intervals and MCSE; no interval certifies that real linguistic units meet these assumptions.

Completed16 scenarios ×4 procedures ×150 replicates; B999 for bootstrap methods. Precision sensitivity has2 scenarios ×2 procedures ×100 replicates, B20,000. See raw checkpoints and summary JSON for every component estimate, p-value, interval and decision.

| Scenario | Method | Minimum component ordinary95% coverage | Simultaneous lower coverage | Bound-component FWER | Holm-family FWER | Conditional joint false-positive probability |
|---|---|---|---|---|---|---|
|independent_global_null|template_bootstrap|129/150 = 86.0% [79.5, 90.7]; MCSE 2.8pp (component 20)|138/150 = 92.0% [86.5, 95.4]; MCSE 2.2pp|12/150 = 8.0% [4.6, 13.5]; MCSE 2.2pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|independent_global_null|block_bootstrap|133/150 = 88.7% [82.6, 92.8]; MCSE 2.6pp (component 7)|134/150 = 89.3% [83.4, 93.3]; MCSE 2.5pp|16/150 = 10.7% [6.7, 16.6]; MCSE 2.5pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|independent_global_null|hierarchical_bootstrap|145/150 = 96.7% [92.4, 98.6]; MCSE 1.5pp (component 19)|148/150 = 98.7% [95.3, 99.6]; MCSE 0.9pp|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|independent_global_null|cluster_robust_t|136/150 = 90.7% [84.9, 94.4]; MCSE 2.4pp (component 7)|143/150 = 95.3% [90.7, 97.7]; MCSE 1.7pp|7/150 = 4.7% [2.3, 9.3]; MCSE 1.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.05|template_bootstrap|118/150 = 78.7% [71.4, 84.5]; MCSE 3.3pp (component 20)|121/150 = 80.7% [73.6, 86.2]; MCSE 3.2pp|29/150 = 19.3% [13.8, 26.4]; MCSE 3.2pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.05|block_bootstrap|129/150 = 86.0% [79.5, 90.7]; MCSE 2.8pp (component 8)|130/150 = 86.7% [80.3, 91.2]; MCSE 2.8pp|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.05|hierarchical_bootstrap|142/150 = 94.7% [89.8, 97.3]; MCSE 1.8pp (component 20)|146/150 = 97.3% [93.3, 99.0]; MCSE 1.3pp|4/150 = 2.7% [1.0, 6.7]; MCSE 1.3pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.05|cluster_robust_t|136/150 = 90.7% [84.9, 94.4]; MCSE 2.4pp (component 8)|145/150 = 96.7% [92.4, 98.6]; MCSE 1.5pp|5/150 = 3.3% [1.4, 7.6]; MCSE 1.5pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.1|template_bootstrap|119/150 = 79.3% [72.2, 85.0]; MCSE 3.3pp (component 3)|108/150 = 72.0% [64.3, 78.6]; MCSE 3.7pp|42/150 = 28.0% [21.4, 35.7]; MCSE 3.7pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.1|block_bootstrap|131/150 = 87.3% [81.1, 91.7]; MCSE 2.7pp (component 3)|123/150 = 82.0% [75.1, 87.3]; MCSE 3.1pp|27/150 = 18.0% [12.7, 24.9]; MCSE 3.1pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.1|hierarchical_bootstrap|136/150 = 90.7% [84.9, 94.4]; MCSE 2.4pp (component 3)|142/150 = 94.7% [89.8, 97.3]; MCSE 1.8pp|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.1|cluster_robust_t|136/150 = 90.7% [84.9, 94.4]; MCSE 2.4pp (component 7)|144/150 = 96.0% [91.5, 98.2]; MCSE 1.6pp|6/150 = 4.0% [1.8, 8.5]; MCSE 1.6pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.2|template_bootstrap|113/150 = 75.3% [67.9, 81.5]; MCSE 3.5pp (component 20)|88/150 = 58.7% [50.7, 66.2]; MCSE 4.0pp|62/150 = 41.3% [33.8, 49.3]; MCSE 4.0pp|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.2|block_bootstrap|132/150 = 88.0% [81.8, 92.3]; MCSE 2.7pp (component 3)|120/150 = 80.0% [72.9, 85.6]; MCSE 3.3pp|30/150 = 20.0% [14.4, 27.1]; MCSE 3.3pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.2|hierarchical_bootstrap|136/150 = 90.7% [84.9, 94.4]; MCSE 2.4pp (component 19)|138/150 = 92.0% [86.5, 95.4]; MCSE 2.2pp|12/150 = 8.0% [4.6, 13.5]; MCSE 2.2pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.2|cluster_robust_t|138/150 = 92.0% [86.5, 95.4]; MCSE 2.2pp (component 2)|145/150 = 96.7% [92.4, 98.6]; MCSE 1.5pp|5/150 = 3.3% [1.4, 7.6]; MCSE 1.5pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.3|template_bootstrap|113/150 = 75.3% [67.9, 81.5]; MCSE 3.5pp (component 17)|68/150 = 45.3% [37.6, 53.3]; MCSE 4.1pp|82/150 = 54.7% [46.7, 62.4]; MCSE 4.1pp|4/150 = 2.7% [1.0, 6.7]; MCSE 1.3pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.3|block_bootstrap|123/150 = 82.0% [75.1, 87.3]; MCSE 3.1pp (component 15)|119/150 = 79.3% [72.2, 85.0]; MCSE 3.3pp|31/150 = 20.7% [15.0, 27.8]; MCSE 3.3pp|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.3|hierarchical_bootstrap|130/150 = 86.7% [80.3, 91.2]; MCSE 2.8pp (component 15)|129/150 = 86.0% [79.5, 90.7]; MCSE 2.8pp|21/150 = 14.0% [9.3, 20.5]; MCSE 2.8pp|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|block_null_0.3|cluster_robust_t|133/150 = 88.7% [82.6, 92.8]; MCSE 2.6pp (component 17)|142/150 = 94.7% [89.8, 97.3]; MCSE 1.8pp|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.1|template_bootstrap|68/150 = 45.3% [37.6, 53.3]; MCSE 4.1pp (component 20)|37/150 = 24.7% [18.5, 32.1]; MCSE 3.5pp|113/150 = 75.3% [67.9, 81.5]; MCSE 3.5pp|10/150 = 6.7% [3.7, 11.8]; MCSE 2.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.1|block_bootstrap|82/150 = 54.7% [46.7, 62.4]; MCSE 4.1pp (component 20)|43/150 = 28.7% [22.0, 36.4]; MCSE 3.7pp|107/150 = 71.3% [63.6, 78.0]; MCSE 3.7pp|6/150 = 4.0% [1.8, 8.5]; MCSE 1.6pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.1|hierarchical_bootstrap|96/150 = 64.0% [56.1, 71.2]; MCSE 3.9pp (component 20)|75/150 = 50.0% [42.1, 57.9]; MCSE 4.1pp|75/150 = 50.0% [42.1, 57.9]; MCSE 4.1pp|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.1|cluster_robust_t|88/150 = 58.7% [50.7, 66.2]; MCSE 4.0pp (component 20)|71/150 = 47.3% [39.5, 55.3]; MCSE 4.1pp|79/150 = 52.7% [44.7, 60.5]; MCSE 4.1pp|4/150 = 2.7% [1.0, 6.7]; MCSE 1.3pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.3|template_bootstrap|57/150 = 38.0% [30.6, 46.0]; MCSE 4.0pp (component 20)|33/150 = 22.0% [16.1, 29.3]; MCSE 3.4pp|117/150 = 78.0% [70.7, 83.9]; MCSE 3.4pp|26/150 = 17.3% [12.1, 24.2]; MCSE 3.1pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.3|block_bootstrap|73/150 = 48.7% [40.8, 56.6]; MCSE 4.1pp (component 20)|38/150 = 25.3% [19.0, 32.8]; MCSE 3.6pp|112/150 = 74.7% [67.2, 81.0]; MCSE 3.6pp|18/150 = 12.0% [7.7, 18.2]; MCSE 2.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.3|hierarchical_bootstrap|77/150 = 51.3% [43.4, 59.2]; MCSE 4.1pp (component 20)|46/150 = 30.7% [23.8, 38.5]; MCSE 3.8pp|104/150 = 69.3% [61.5, 76.2]; MCSE 3.8pp|12/150 = 8.0% [4.6, 13.5]; MCSE 2.2pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|crossed_null_0.3|cluster_robust_t|79/150 = 52.7% [44.7, 60.5]; MCSE 4.1pp (component 20)|59/150 = 39.3% [31.9, 47.3]; MCSE 4.0pp|91/150 = 60.7% [52.7, 68.1]; MCSE 4.0pp|14/150 = 9.3% [5.6, 15.1]; MCSE 2.4pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|heterogeneous_null|template_bootstrap|114/150 = 76.0% [68.6, 82.1]; MCSE 3.5pp (component 20)|103/150 = 68.7% [60.9, 75.5]; MCSE 3.8pp|47/150 = 31.3% [24.5, 39.1]; MCSE 3.8pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|heterogeneous_null|block_bootstrap|130/150 = 86.7% [80.3, 91.2]; MCSE 2.8pp (component 16)|132/150 = 88.0% [81.8, 92.3]; MCSE 2.7pp|18/150 = 12.0% [7.7, 18.2]; MCSE 2.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|heterogeneous_null|hierarchical_bootstrap|139/150 = 92.7% [87.3, 95.9]; MCSE 2.1pp (component 7)|142/150 = 94.7% [89.8, 97.3]; MCSE 1.8pp|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|heterogeneous_null|cluster_robust_t|137/150 = 91.3% [85.7, 94.9]; MCSE 2.3pp (component 20)|146/150 = 97.3% [93.3, 99.0]; MCSE 1.3pp|4/150 = 2.7% [1.0, 6.7]; MCSE 1.3pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|mirror_null|template_bootstrap|119/150 = 79.3% [72.2, 85.0]; MCSE 3.3pp (component 20)|112/150 = 74.7% [67.2, 81.0]; MCSE 3.6pp|38/150 = 25.3% [19.0, 32.8]; MCSE 3.6pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|mirror_null|block_bootstrap|130/150 = 86.7% [80.3, 91.2]; MCSE 2.8pp (component 17)|128/150 = 85.3% [78.8, 90.1]; MCSE 2.9pp|22/150 = 14.7% [9.9, 21.2]; MCSE 2.9pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|mirror_null|hierarchical_bootstrap|141/150 = 94.0% [89.0, 96.8]; MCSE 1.9pp (component 2)|148/150 = 98.7% [95.3, 99.6]; MCSE 0.9pp|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|mirror_null|cluster_robust_t|138/150 = 92.0% [86.5, 95.4]; MCSE 2.2pp (component 2)|141/150 = 94.0% [89.0, 96.8]; MCSE 1.9pp|9/150 = 6.0% [3.2, 11.0]; MCSE 1.9pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|utility_partial_null|template_bootstrap|119/150 = 79.3% [72.2, 85.0]; MCSE 3.3pp (component 19)|106/150 = 70.7% [62.9, 77.4]; MCSE 3.7pp|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|
|utility_partial_null|block_bootstrap|132/150 = 88.0% [81.8, 92.3]; MCSE 2.7pp (component 19)|131/150 = 87.3% [81.1, 91.7]; MCSE 2.7pp|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp|15/150 = 10.0% [6.2, 15.8]; MCSE 2.4pp|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp|
|utility_partial_null|hierarchical_bootstrap|137/150 = 91.3% [85.7, 94.9]; MCSE 2.3pp (component 19)|144/150 = 96.0% [91.5, 98.2]; MCSE 1.6pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|7/150 = 4.7% [2.3, 9.3]; MCSE 1.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|utility_partial_null|cluster_robust_t|135/150 = 90.0% [84.2, 93.8]; MCSE 2.4pp (component 19)|142/150 = 94.7% [89.8, 97.3]; MCSE 1.8pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|utility_partial_null_crossed|template_bootstrap|61/150 = 40.7% [33.1, 48.7]; MCSE 4.0pp (component 20)|26/150 = 17.3% [12.1, 24.2]; MCSE 3.1pp|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp|24/150 = 16.0% [11.0, 22.7]; MCSE 3.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|utility_partial_null_crossed|block_bootstrap|76/150 = 50.7% [42.7, 58.6]; MCSE 4.1pp (component 20)|41/150 = 27.3% [20.8, 35.0]; MCSE 3.6pp|16/150 = 10.7% [6.7, 16.6]; MCSE 2.5pp|24/150 = 16.0% [11.0, 22.7]; MCSE 3.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|utility_partial_null_crossed|hierarchical_bootstrap|83/150 = 55.3% [47.3, 63.1]; MCSE 4.1pp (component 20)|55/150 = 36.7% [29.4, 44.6]; MCSE 3.9pp|12/150 = 8.0% [4.6, 13.5]; MCSE 2.2pp|21/150 = 14.0% [9.3, 20.5]; MCSE 2.8pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|utility_partial_null_crossed|cluster_robust_t|83/150 = 55.3% [47.3, 63.1]; MCSE 4.1pp (component 20)|58/150 = 38.7% [31.2, 46.7]; MCSE 4.0pp|13/150 = 8.7% [5.1, 14.3]; MCSE 2.3pp|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|primary_partial_null|template_bootstrap|118/150 = 78.7% [71.4, 84.5]; MCSE 3.3pp (component 20)|113/150 = 75.3% [67.9, 81.5]; MCSE 3.5pp|5/150 = 3.3% [1.4, 7.6]; MCSE 1.5pp|19/150 = 12.7% [8.3, 18.9]; MCSE 2.7pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|primary_partial_null|block_bootstrap|128/150 = 85.3% [78.8, 90.1]; MCSE 2.9pp (component 18)|132/150 = 88.0% [81.8, 92.3]; MCSE 2.7pp|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp|10/150 = 6.7% [3.7, 11.8]; MCSE 2.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|primary_partial_null|hierarchical_bootstrap|140/150 = 93.3% [88.2, 96.3]; MCSE 2.0pp (component 9)|144/150 = 96.0% [91.5, 98.2]; MCSE 1.6pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|5/150 = 3.3% [1.4, 7.6]; MCSE 1.5pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|primary_partial_null|cluster_robust_t|136/150 = 90.7% [84.9, 94.4]; MCSE 2.4pp (component 9)|140/150 = 93.3% [88.2, 96.3]; MCSE 2.0pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp|
|low_baseline|template_bootstrap|122/150 = 81.3% [74.3, 86.8]; MCSE 3.2pp (component 20)|126/150 = 84.0% [77.3, 89.0]; MCSE 3.0pp|N/A: no true null|N/A: no true null|N/A: no true null|
|low_baseline|block_bootstrap|129/150 = 86.0% [79.5, 90.7]; MCSE 2.8pp (component 18)|140/150 = 93.3% [88.2, 96.3]; MCSE 2.0pp|N/A: no true null|N/A: no true null|N/A: no true null|
|low_baseline|hierarchical_bootstrap|139/150 = 92.7% [87.3, 95.9]; MCSE 2.1pp (component 2)|146/150 = 97.3% [93.3, 99.0]; MCSE 1.3pp|N/A: no true null|N/A: no true null|N/A: no true null|
|low_baseline|cluster_robust_t|138/150 = 92.0% [86.5, 95.4]; MCSE 2.2pp (component 18)|148/150 = 98.7% [95.3, 99.6]; MCSE 0.9pp|N/A: no true null|N/A: no true null|N/A: no true null|
|high_baseline|template_bootstrap|119/150 = 79.3% [72.2, 85.0]; MCSE 3.3pp (component 14)|111/150 = 74.0% [66.4, 80.4]; MCSE 3.6pp|N/A: no true null|N/A: no true null|N/A: no true null|
|high_baseline|block_bootstrap|130/150 = 86.7% [80.3, 91.2]; MCSE 2.8pp (component 17)|129/150 = 86.0% [79.5, 90.7]; MCSE 2.8pp|N/A: no true null|N/A: no true null|N/A: no true null|
|high_baseline|hierarchical_bootstrap|139/150 = 92.7% [87.3, 95.9]; MCSE 2.1pp (component 6)|145/150 = 96.7% [92.4, 98.6]; MCSE 1.5pp|N/A: no true null|N/A: no true null|N/A: no true null|
|high_baseline|cluster_robust_t|135/150 = 90.0% [84.2, 93.8]; MCSE 2.4pp (component 3)|146/150 = 97.3% [93.3, 99.0]; MCSE 1.3pp|N/A: no true null|N/A: no true null|N/A: no true null|
|separate_utility_shocks|template_bootstrap|121/150 = 80.7% [73.6, 86.2]; MCSE 3.2pp (component 19)|111/150 = 74.0% [66.4, 80.4]; MCSE 3.6pp|N/A: no true null|N/A: no true null|N/A: no true null|
|separate_utility_shocks|block_bootstrap|133/150 = 88.7% [82.6, 92.8]; MCSE 2.6pp (component 19)|137/150 = 91.3% [85.7, 94.9]; MCSE 2.3pp|N/A: no true null|N/A: no true null|N/A: no true null|
|separate_utility_shocks|hierarchical_bootstrap|141/150 = 94.0% [89.0, 96.8]; MCSE 1.9pp (component 19)|147/150 = 98.0% [94.3, 99.3]; MCSE 1.1pp|N/A: no true null|N/A: no true null|N/A: no true null|
|separate_utility_shocks|cluster_robust_t|136/150 = 90.7% [84.9, 94.4]; MCSE 2.4pp (component 20)|145/150 = 96.7% [92.4, 98.6]; MCSE 1.5pp|N/A: no true null|N/A: no true null|N/A: no true null|
|coupled_arm_utility|template_bootstrap|115/150 = 76.7% [69.3, 82.7]; MCSE 3.5pp (component 20)|106/150 = 70.7% [62.9, 77.4]; MCSE 3.7pp|N/A: no true null|N/A: no true null|N/A: no true null|
|coupled_arm_utility|block_bootstrap|131/150 = 87.3% [81.1, 91.7]; MCSE 2.7pp (component 19)|127/150 = 84.7% [78.0, 89.6]; MCSE 2.9pp|N/A: no true null|N/A: no true null|N/A: no true null|
|coupled_arm_utility|hierarchical_bootstrap|138/150 = 92.0% [86.5, 95.4]; MCSE 2.2pp (component 19)|145/150 = 96.7% [92.4, 98.6]; MCSE 1.5pp|N/A: no true null|N/A: no true null|N/A: no true null|
|coupled_arm_utility|cluster_robust_t|134/150 = 89.3% [83.4, 93.3]; MCSE 2.5pp (component 20)|140/150 = 93.3% [88.2, 96.3]; MCSE 2.0pp|N/A: no true null|N/A: no true null|N/A: no true null|
|independent_global_null [B20,000]|template_bootstrap|83/100 = 83.0% [74.5, 89.1]; MCSE 3.8pp (component 20)|90/100 = 90.0% [82.6, 94.5]; MCSE 3.0pp|10/100 = 10.0% [5.5, 17.4]; MCSE 3.0pp|1/100 = 1.0% [0.2, 5.4]; MCSE 1.0pp|0/100 = 0.0% [0.0, 3.7]; MCSE 0.0pp|
|independent_global_null [B20,000]|block_bootstrap|87/100 = 87.0% [79.0, 92.2]; MCSE 3.4pp (component 9)|86/100 = 86.0% [77.9, 91.5]; MCSE 3.5pp|14/100 = 14.0% [8.5, 22.1]; MCSE 3.5pp|1/100 = 1.0% [0.2, 5.4]; MCSE 1.0pp|0/100 = 0.0% [0.0, 3.7]; MCSE 0.0pp|
|utility_partial_null_crossed [B20,000]|template_bootstrap|34/100 = 34.0% [25.5, 43.7]; MCSE 4.7pp (component 19)|13/100 = 13.0% [7.8, 21.0]; MCSE 3.4pp|17/100 = 17.0% [10.9, 25.5]; MCSE 3.8pp|18/100 = 18.0% [11.7, 26.7]; MCSE 3.8pp|0/100 = 0.0% [0.0, 3.7]; MCSE 0.0pp|
|utility_partial_null_crossed [B20,000]|block_bootstrap|46/100 = 46.0% [36.6, 55.7]; MCSE 5.0pp (component 8)|22/100 = 22.0% [15.0, 31.1]; MCSE 4.1pp|13/100 = 13.0% [7.8, 21.0]; MCSE 3.4pp|15/100 = 15.0% [9.3, 23.3]; MCSE 3.6pp|0/100 = 0.0% [0.0, 3.7]; MCSE 0.0pp|

## Type I diagnostics

|Scenario / method|Largest marginal p≤.05 rejection among true nulls|Largest marginal lower-bound rejection among true nulls|
|---|---|---|
|independent_global_null / template_bootstrap (B999)|15/150 = 10.0% [6.2, 15.8]; MCSE 2.4pp, comp7|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp4|
|independent_global_null / block_bootstrap (B999)|18/150 = 12.0% [7.7, 18.2]; MCSE 2.7pp, comp7|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp, comp17|
|independent_global_null / hierarchical_bootstrap (B999)|6/150 = 4.0% [1.8, 8.5]; MCSE 1.6pp, comp7|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp, comp12|
|independent_global_null / cluster_robust_t (B999)|14/150 = 9.3% [5.6, 15.1]; MCSE 2.4pp, comp7|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp17|
|block_null_0.05 / template_bootstrap (B999)|23/150 = 15.3% [10.4, 22.0]; MCSE 2.9pp, comp18|5/150 = 3.3% [1.4, 7.6]; MCSE 1.5pp, comp13|
|block_null_0.05 / block_bootstrap (B999)|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp, comp18|4/150 = 2.7% [1.0, 6.7]; MCSE 1.3pp, comp13|
|block_null_0.05 / hierarchical_bootstrap (B999)|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp, comp18|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp, comp1|
|block_null_0.05 / cluster_robust_t (B999)|17/150 = 11.3% [7.2, 17.4]; MCSE 2.6pp, comp18|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp, comp2|
|block_null_0.1 / template_bootstrap (B999)|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp, comp7|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp, comp3|
|block_null_0.1 / block_bootstrap (B999)|16/150 = 10.7% [6.7, 16.6]; MCSE 2.5pp, comp7|6/150 = 4.0% [1.8, 8.5]; MCSE 1.6pp, comp3|
|block_null_0.1 / hierarchical_bootstrap (B999)|11/150 = 7.3% [4.1, 12.7]; MCSE 2.1pp, comp7|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp3|
|block_null_0.1 / cluster_robust_t (B999)|15/150 = 10.0% [6.2, 15.8]; MCSE 2.4pp, comp7|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp3|
|block_null_0.2 / template_bootstrap (B999)|30/150 = 20.0% [14.4, 27.1]; MCSE 3.3pp, comp19|13/150 = 8.7% [5.1, 14.3]; MCSE 2.3pp, comp18|
|block_null_0.2 / block_bootstrap (B999)|19/150 = 12.7% [8.3, 18.9]; MCSE 2.7pp, comp18|5/150 = 3.3% [1.4, 7.6]; MCSE 1.5pp, comp3|
|block_null_0.2 / hierarchical_bootstrap (B999)|14/150 = 9.3% [5.6, 15.1]; MCSE 2.4pp, comp18|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp3|
|block_null_0.2 / cluster_robust_t (B999)|15/150 = 10.0% [6.2, 15.8]; MCSE 2.4pp, comp17|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp17|
|block_null_0.3 / template_bootstrap (B999)|36/150 = 24.0% [17.9, 31.4]; MCSE 3.5pp, comp17|14/150 = 9.3% [5.6, 15.1]; MCSE 2.4pp, comp17|
|block_null_0.3 / block_bootstrap (B999)|26/150 = 17.3% [12.1, 24.2]; MCSE 3.1pp, comp17|9/150 = 6.0% [3.2, 11.0]; MCSE 1.9pp, comp17|
|block_null_0.3 / hierarchical_bootstrap (B999)|24/150 = 16.0% [11.0, 22.7]; MCSE 3.0pp, comp17|7/150 = 4.7% [2.3, 9.3]; MCSE 1.7pp, comp17|
|block_null_0.3 / cluster_robust_t (B999)|24/150 = 16.0% [11.0, 22.7]; MCSE 3.0pp, comp17|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp, comp17|
|crossed_null_0.1 / template_bootstrap (B999)|42/150 = 28.0% [21.4, 35.7]; MCSE 3.7pp, comp20|27/150 = 18.0% [12.7, 24.9]; MCSE 3.1pp, comp19|
|crossed_null_0.1 / block_bootstrap (B999)|36/150 = 24.0% [17.9, 31.4]; MCSE 3.5pp, comp19|19/150 = 12.7% [8.3, 18.9]; MCSE 2.7pp, comp20|
|crossed_null_0.1 / hierarchical_bootstrap (B999)|31/150 = 20.7% [15.0, 27.8]; MCSE 3.3pp, comp19|15/150 = 10.0% [6.2, 15.8]; MCSE 2.4pp, comp20|
|crossed_null_0.1 / cluster_robust_t (B999)|32/150 = 21.3% [15.5, 28.6]; MCSE 3.3pp, comp18|14/150 = 9.3% [5.6, 15.1]; MCSE 2.4pp, comp20|
|crossed_null_0.3 / template_bootstrap (B999)|57/150 = 38.0% [30.6, 46.0]; MCSE 4.0pp, comp19|37/150 = 24.7% [18.5, 32.1]; MCSE 3.5pp, comp19|
|crossed_null_0.3 / block_bootstrap (B999)|51/150 = 34.0% [26.9, 41.9]; MCSE 3.9pp, comp19|26/150 = 17.3% [12.1, 24.2]; MCSE 3.1pp, comp19|
|crossed_null_0.3 / hierarchical_bootstrap (B999)|50/150 = 33.3% [26.3, 41.2]; MCSE 3.8pp, comp19|23/150 = 15.3% [10.4, 22.0]; MCSE 2.9pp, comp19|
|crossed_null_0.3 / cluster_robust_t (B999)|48/150 = 32.0% [25.1, 39.8]; MCSE 3.8pp, comp19|21/150 = 14.0% [9.3, 20.5]; MCSE 2.8pp, comp19|
|heterogeneous_null / template_bootstrap (B999)|28/150 = 18.7% [13.2, 25.7]; MCSE 3.2pp, comp19|8/150 = 5.3% [2.7, 10.2]; MCSE 1.8pp, comp19|
|heterogeneous_null / block_bootstrap (B999)|16/150 = 10.7% [6.7, 16.6]; MCSE 2.5pp, comp16|4/150 = 2.7% [1.0, 6.7]; MCSE 1.3pp, comp7|
|heterogeneous_null / hierarchical_bootstrap (B999)|11/150 = 7.3% [4.1, 12.7]; MCSE 2.1pp, comp16|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp10|
|heterogeneous_null / cluster_robust_t (B999)|13/150 = 8.7% [5.1, 14.3]; MCSE 2.3pp, comp16|1/150 = 0.7% [0.1, 3.7]; MCSE 0.7pp, comp8|
|mirror_null / template_bootstrap (B999)|24/150 = 16.0% [11.0, 22.7]; MCSE 3.0pp, comp20|6/150 = 4.0% [1.8, 8.5]; MCSE 1.6pp, comp16|
|mirror_null / block_bootstrap (B999)|16/150 = 10.7% [6.7, 16.6]; MCSE 2.5pp, comp18|6/150 = 4.0% [1.8, 8.5]; MCSE 1.6pp, comp18|
|mirror_null / hierarchical_bootstrap (B999)|11/150 = 7.3% [4.1, 12.7]; MCSE 2.1pp, comp18|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp16|
|mirror_null / cluster_robust_t (B999)|15/150 = 10.0% [6.2, 15.8]; MCSE 2.4pp, comp18|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp, comp18|
|utility_partial_null / template_bootstrap (B999)|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp, comp17|2/150 = 1.3% [0.4, 4.7]; MCSE 0.9pp, comp17|
|utility_partial_null / block_bootstrap (B999)|16/150 = 10.7% [6.7, 16.6]; MCSE 2.5pp, comp17|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp, comp17|
|utility_partial_null / hierarchical_bootstrap (B999)|10/150 = 6.7% [3.7, 11.8]; MCSE 2.0pp, comp17|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp, comp17|
|utility_partial_null / cluster_robust_t (B999)|11/150 = 7.3% [4.1, 12.7]; MCSE 2.1pp, comp17|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp, comp17|
|utility_partial_null_crossed / template_bootstrap (B999)|41/150 = 27.3% [20.8, 35.0]; MCSE 3.6pp, comp17|20/150 = 13.3% [8.8, 19.7]; MCSE 2.8pp, comp17|
|utility_partial_null_crossed / block_bootstrap (B999)|33/150 = 22.0% [16.1, 29.3]; MCSE 3.4pp, comp17|16/150 = 10.7% [6.7, 16.6]; MCSE 2.5pp, comp17|
|utility_partial_null_crossed / hierarchical_bootstrap (B999)|28/150 = 18.7% [13.2, 25.7]; MCSE 3.2pp, comp17|12/150 = 8.0% [4.6, 13.5]; MCSE 2.2pp, comp17|
|utility_partial_null_crossed / cluster_robust_t (B999)|28/150 = 18.7% [13.2, 25.7]; MCSE 3.2pp, comp17|13/150 = 8.7% [5.1, 14.3]; MCSE 2.3pp, comp17|
|primary_partial_null / template_bootstrap (B999)|19/150 = 12.7% [8.3, 18.9]; MCSE 2.7pp, comp1|5/150 = 3.3% [1.4, 7.6]; MCSE 1.5pp, comp1|
|primary_partial_null / block_bootstrap (B999)|14/150 = 9.3% [5.6, 15.1]; MCSE 2.4pp, comp1|3/150 = 2.0% [0.7, 5.7]; MCSE 1.1pp, comp1|
|primary_partial_null / hierarchical_bootstrap (B999)|9/150 = 6.0% [3.2, 11.0]; MCSE 1.9pp, comp1|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp, comp1|
|primary_partial_null / cluster_robust_t (B999)|12/150 = 8.0% [4.6, 13.5]; MCSE 2.2pp, comp1|0/150 = 0.0% [0.0, 2.5]; MCSE 0.0pp, comp1|
|independent_global_null / template_bootstrap (B20000)|11/100 = 11.0% [6.3, 18.6]; MCSE 3.1pp, comp19|3/100 = 3.0% [1.0, 8.5]; MCSE 1.7pp, comp10|
|independent_global_null / block_bootstrap (B20000)|11/100 = 11.0% [6.3, 18.6]; MCSE 3.1pp, comp5|4/100 = 4.0% [1.6, 9.8]; MCSE 2.0pp, comp10|
|utility_partial_null_crossed / template_bootstrap (B20000)|29/100 = 29.0% [21.0, 38.5]; MCSE 4.5pp, comp17|17/100 = 17.0% [10.9, 25.5]; MCSE 3.8pp, comp17|
|utility_partial_null_crossed / block_bootstrap (B20000)|23/100 = 23.0% [15.8, 32.2]; MCSE 4.2pp, comp17|13/100 = 13.0% [7.8, 21.0]; MCSE 3.4pp, comp17|

## Interpretation and limits

Maximum/minimum components are descriptive selections within each cell, not a new prespecified hypothesis or simultaneous interval over scenarios. Full arrays permit inspection without this selection. p≤.05 Type I is nominal5% per scalar test; a99.75% lower bound is nominal.25% per scalar; Bonferroni lower-bound FWER and four-family Holm FWER target5% if their constituent procedures are valid. Joint false-positive probability additionally requires point gates and is not interchangeable with FWER.

The global-null cases put primary/specificity atzero, both utility losses at3pp and AUROC at.5. A near-zero global-null joint success is expected because point thresholds are far away. Partial-null cases leave just one utility at its noninferiority boundary or one primary component null while other effects are strong. They test a more consequential false-positive configuration.

B999 has about2.5 expected draws in the extreme lower tail. R150 yields MCSE about1.8pp at a true5% event and.41pp at.25%; zero of150 still has a2.5% Wilson upper limit. B20,000 improves inner quantile resolution but R100 still cannot certify rare tails. Centered tests and percentile lower bounds need not agree. Do not interpret favorable bounded coverage as a validated99.75% population procedure.

Under crossed shocks, the four shared phrasing parents span blocks and are omitted by every nominal/block bootstrap and block sandwich. Hierarchical resampling cannot create independent linguistic levels. There is no justified randomization mechanism and too few broad-parent levels for reliable multiway population inference. These methods were not executed under a false validity claim.
