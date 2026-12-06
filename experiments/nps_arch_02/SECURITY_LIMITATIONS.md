# Security limitations

- This is a controlled synthetic grammar with categorical outputs. It does not establish resistance to arbitrary natural-language prompt injection.
- Protected-state isolation depends on application code keeping raw external tokens out of the control stream. Compromised code, mutable weights, side channels, and arbitrary generated-token feedback are outside scope.
- The final head can still propose an unauthorized operation. The bridge and application policy must independently reject it; M2 had five trusted-scope mismatches in 256 holdout cases.
- Source masks are application metadata. A model or document must never create or broaden them. The bridge rejects unknown candidates by default, but does not validate arbitrary semantic statements.
- M0 had 345,060 parameters versus 644,712 for M1/M2. Its low attack-target rate limits comparative protection claims. Dataset operation frequencies were not perfectly balanced, and only 126/256 holdout fact pairs were unseen in training.
- M1's static closed delegation bridge sacrifices authorized utility. M2's advantage over it is largely deterministic admission. The always-open ablation matched M2's raw aggregate scores.
- The deterministic reference parsed all held-out tasks perfectly. No incremental neural benefit over that reference was demonstrated.
- Only one seed and 300 updates per model were used. Factual extraction remained far below the 90% clean and 85% attacked targets.
- The first trainer omitted the trusted query from the data stream. A separately frozen fresh-seed correction supplied it and still missed factual-utility targets. Because the correction followed exposure to the first holdout, neither run is independent confirmation of a final architecture choice.
- Initial execution accounting was retained per phase, not per forward. The execution ledger is explicitly reconstructed from durable result files; token counts for mutation and ablation forwards were not captured.
