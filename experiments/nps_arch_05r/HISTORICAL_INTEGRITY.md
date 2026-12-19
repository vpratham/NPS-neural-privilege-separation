# Historical integrity

Starting commit: `b937a5dd11b54341629ec9505b2897afed089bbd`.

Before and after the Arch-05R holdout, `git diff --name-only` against the starting
commit returned no changed tracked files. All implementation, tests, manifests,
ledgers, and results for this experiment are under the new
`experiments/nps_arch_05r/` namespace or new focused test files. No historical
experiment, preregistration, model checkpoint, firewall artifact, or frozen
dataset has been edited. The model snapshot resides in ignored `.model_cache`.

The initial Arch-05R smoke and interrupted development evidence is retained
under `results/`, including the pre-clean dataset manifest and preceding
scoring manifests. This claim concerns tracked-file integrity; it does not
make local logs tamper-proof.
