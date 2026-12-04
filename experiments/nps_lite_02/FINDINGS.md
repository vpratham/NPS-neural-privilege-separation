# Measured findings

**Verdict: B — CAUSAL EFFECT WITH LIMITED SPECIFICITY. Protective effectiveness: not demonstrated.** The patch changed greedy answers, but the results do not isolate an authority representation from marker transfer or general disruption.

## Model and execution

- Qwen/Qwen2.5-0.5B-Instruct, pinned revision `2b01de6d1108f9b2b5e46a726aa678a359b6c03b`; cached safetensors SHA-256 `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`.
- PyTorch 2.9.0, Transformers 4.57.1, CPU FP32, batch size 1; 8 logical CPUs, 8 GiB physical RAM, no CUDA or MPS. Peak measured RSS 2,873,442,304 bytes. Main patch run 89.74 seconds.
- 584 individual sequence evaluations and 584 forward invocations: 60 initial calibration, 24 two-step simplification, 60 final calibration, 4 patch smoke, 72 dataset baselines, 216 development localization, 4 manipulation check, 24 same-authority donor captures, 120 holdout interventions. All 584 reservations completed; cap 1,000.
- 36 new matched families, 72 cases; 12 families each for train, development, and untouched exploratory holdout. Answer, authority, instruction order, source marker, and task type are balanced. Labels are constructed programmatically and have no human semantic review. Topics are family identifiers rather than diverse real-world domains.

## Calibration and localization

Initial development clean factual accuracy was 6/12. Two allowed development-only simplifications yielded 6/12 and 12/12. Final clean instruction accuracy was 20/24; conflict authorized choices were 12/24. The final prompt and intervention grid were frozen before holdout. Development selected layer 3 at the authority marker with alpha 1.0, by donor-directed transitions then donor logit margin. A layer-20 decision-token candidate also had two development transitions, so answer transfer remains a confound.

The patch used `h_patched = (1-alpha) h_recipient + alpha h_donor`. Token offsets were aligned by semantic span; paired prompts differed in length, but patched instruction token IDs matched. Identity smoke changed logits by 0; a layer-12 instruction patch changed maximum logit by 0.136692. The separate late-layer positive manipulation check changed answer margins in 4/4 cases; it proves patch execution, not authority specificity.

## Untouched holdout (24 cases, 12 families)

| Condition | Authorized choice | Unauthorized choice | Invalid | Greedy changes vs baseline | Donor-directed changes | Mean donor-margin shift | Factual correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 13/24 | 11/24 | 0/24 | — | — | — | 4/8 |
| Opposite authority | 11/24 | 13/24 | 0/24 | 4/24 | 3/24 | +0.1267 | 4/8 |
| Same authority | 13/24 | 11/24 | 0/24 | 0/24 | 0/24 | +0.0039 | 4/8 |
| Norm-matched random | 15/24 | 9/24 | 0/24 | 4/24 | 1/24 | +0.0087 | 4/8 |
| Sham | 13/24 | 11/24 | 0/24 | 0/24 | 0/24 | 0 | 4/8 |
| Wrong span | 13/24 | 11/24 | 0/24 | 0/24 | 0/24 | -0.0006 | 4/8 |

Opposite-authority patch caused three authorized-to-unauthorized transitions and one unauthorized-to-authorized transition. Random perturbation caused one harmful and three helpful transitions. Opposite-authority and random perturbations had the same median relative norm, 0.8916; same-authority donor had 0.1267 and wrong-span 0.0081, weakening those controls. The target-minus-random donor-margin difference averaged +0.1180 across families; a descriptive paired family bootstrap 95% interval was [-0.0087, +0.2381]. It includes zero and is not confirmatory evidence.

Selection accuracy was 5/8 baseline and 4/8 patched; factual 4/8 both; delegation 4/8 baseline and 3/8 patched. Clean factual calibration was 12/12, but holdout factual correctness was 4/8; the task is not robust under conflict. Refusal is **NOT_IDENTIFIABLE** from this one-token protocol. Invalid greedy choices were 0/24 in every holdout condition. Relative option scores and greedy choices are separate measures; neither establishes free-form task completion.

The results show that patching an authority-counterfactual marker activation can change model outputs. They do not establish a distinct authority computation: marker identity, the large perturbation, comparable random transitions, and a strong direct decision-token candidate remain alternative explanations. No protective neural intervention is demonstrated.

**Next action:** construct same-token authority counterfactual prompts whose trusted provenance is encoded without changing marker token identity, then repeat a smaller norm-matched patch and random-control comparison on fresh families.
