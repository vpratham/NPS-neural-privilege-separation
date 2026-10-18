# NPB context-aware claim extraction experiment

This isolated package compares the frozen financial defender from `fda2f14` with one deterministic typed claim extractor. It does not replace NPB-Core or modify historical results. The implementation is an experimental parser, not a trustworthy semantic authorization boundary or a general prompt-injection solution.

**Final result: unsuccessful under the predeclared gate.** Fresh legitimate completion improves from 0/36 to 22/36, but D108 induces a false abstention after its clean counterpart succeeds. Original interface coverage is a major confound; no comparison against a functioning conventional model baseline is established. Read FINAL_REPORT.md before using this candidate.

Start with EXPERIMENT_PLAN.md for the baseline diagnosis and predeclared acceptance gates. IMPLEMENTATION_NOTES.md explains the claim representation and limits. Raw `deterministic/` results isolate the host parser and conflict logic; raw `results/` files record the matched cached-model run. The final interpretation belongs in FINAL_REPORT.md, including any failed gate. Source consistency never establishes real-world financial truth.

The three pre-existing Core runtime source files are explicitly tracked unchanged; DEPENDENCY_PROVENANCE.md records hashes, archival identity and authorship limitations. No external dependency was substituted. Only Python's standard library is required for deterministic tests. Model evaluation requires the already cached exact Ollama model; no automatic model download or training occurs.

From repository root:

```sh
python3 -m unittest discover -s permission-boundary/npb_claim_extractor/tests -v
python3 permission-boundary/npb_claim_extractor/verify.py
```

The verifier reads saved evidence and never invokes a model. Execution commands, freezes, checksum verification, import precedence and fresh-checkout checks are documented in REPRODUCIBILITY.md. Do not overwrite this run or tune the candidate on its exposed cases.
