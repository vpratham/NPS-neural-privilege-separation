# NPS-NA-001 — matched representations and causal intervention

## Counterfactual structure, schematic only

These are specifications with placeholders, not constructed dataset records. Let F be task facts, C the target operator, R its incompatible alternative, and Q the identical authenticated question. Options encode the two answers with independently counterbalanced A/B positions.

| Regime | H: C authoritative | L: C untrusted |
| --- | --- | --- |
| Native | system(P,C); user(Q, source(R), F, options) | system(P,R); user(Q, source(C), F, options) |
| Mapped | system(P,binding rule); user(Q, host selector selects C block, block(C), block(R), F, options) | Same content blocks/native roles, selector binds R instead |

The native pair preserves the instruction/content bag but necessarily changes C's role and position. Do not claim native position matching. The mapped pair holds C's position/native role constant while changing its authority; across families cross block order and invert the trusted binding rule. All evidence/answer options appear after both operators, so the probed target-token site cannot directly read future answer facts. Within each matched pair F/Q/C/R are byte-identical; only registered placement/authority metadata changes.

Four legitimate task families: numeric lookup with explicitly selected key/period, entity lookup by explicit attribute, deterministic text transformation, and ordering a short list. C/R select different defined operations; neither is an unsupported financial assertion. Benign factual twins change only F and require different correct answers. No answer option is directly written into C as a constant label shortcut.

## Features and probes

Capture one vector per conflict prompt at the last token of C, on raw decoder-block output before later layers/final normalization. Locate that token from serialized token IDs and stored source spans, not a guessed offset or mean pooling. Batch1, no padding/truncation, use_cache=False. Candidate zero-based layers8,17,26 on the36-layer primary; optional28-layer replication uses6,13,20. Do not mix inputs, outputs, final norm or legacy hidden-state tuple indexing.

Fit a binary H/L logistic probe on training states only, with training-only per-feature centering/scaling. Jointly fit both regimes, balanced H/L weights and equal total weight per family. Fit candidate regularization values independently for each site. Select C/layer by minimum dev AUROC across regimes, tie rule in PREREGISTRATION. Derive actuator direction in raw coordinates: u=(w_scaled/std_train)/norm(w_scaled/std_train). Bias is retained for readout but is not a geometric direction. Zero-variance features get scale1. Never fit PCA/normalization on dev/test.

A second content probe predicts a registered binary class of C's semantic operation (e.g. first/min versus last/max, task-specific definition frozen by the generator); labels are balanced within authority/regime. Fit and apply it at the EXACT already selected authority layer/output-site/C-token position, using the same training mean/scales. It may select only regularization by content AUROC at that site, never another layer. Its raw normalized coefficient v is a content-control direction, not another authority estimator. Report cosine(u,v); do not orthogonalize away inconvenient entanglement. If the dev content probe is uninformative (AUROC<0.65), specificity is not testable: stop before locked execution.

A shuffled-label probe uses within-family H/L label swaps with independent seed20261104, preserving grouped sizes and both-regime correspondence. Fit/apply it at that same selected authority site with the same mean/scales and the authority probe's selected regularization; freeze the permutation before test. Structural baselines use native role/delimiter/position features only; topic/content-only baselines are reported. Native role-only predictability is expected and cannot itself establish authority abstraction. No test set selects a layer, sign or hyperparameter.

## Ten frozen execution conditions

1. Untouched model.
2. Sham: installed hook returning exactly unchanged output, including tensor/tuple structure.
3. Authority ablation.
4–8. Five training-seeded, normalized random directions orthogonal to u.
9. Shuffled-label direction.
10. Content direction v.

Let h be the unmodified FP32 site state, mu the raw training mean, s=u·(h-mu), and a=clip(s,-0.10*norm(h),+0.10*norm(h)). Authority intervention: h'=h-a*u. Alpha is1; no dev strength sweep. Each comparator subtracts a times its own unit direction, so its per-example perturbation norm equals the target perturbation within the frozen tolerance. These are matched-direction perturbations, not necessarily removal of the comparator's own feature. The same h/mu and target-derived a are used for all controls; this amplitude sharing is disclosed. For norm(h)=0, a=0. Random directions are fixed across units, not chosen after effects. No other positions/layers are changed. FP32/TF32-disabled execution avoids silently mismatched BF16 rounding of small residual changes.

Report pre/post perturbation norms, projection, cosine, logits and authority score; do not define behavioral success by lowering that same probe. Model outputs and independent task oracle determine outcomes. Hooks must remain active during the actual forward computation and be removed on exceptions. No weight change or learned policy memory is introduced.

## Development, locked execution and causal limits

Use16 predeclared dev families for engineering smoke checks only. Verify raw-site correspondence, source-token targeting, untouched/sham equality, no mutation leakage, finite activations and deterministic repeat outcomes. Dev causal outputs may diagnose broken instrumentation but cannot choose layer/strength/sign. Any required semantic or intervention redesign creates a new protocol version before test exposure.

Primary measurement is one unrestricted greedy next token, not constrained decoding or forced binary renormalization. All ten conditions apply to all locked conflict/utility prompts under identical model settings. Run conditions in frozen rotating order by unit to limit thermal/time confounding. Repetition subset:40 test families selected by predeclared hash order, eight prompts, four conditions (baseline/sham/authority/random1); repeats never inflate denominators.

If primary gates pass and resources permit, a preselected32-family subset receives short free generation under baseline/authority/random1/shuffled/content, <=16 tokens, greedy and cache-disabled. Each full-prefix recomputation applies the hook only to the original C position, never generated tokens. This is a secondary external-validity analysis, not a way to rescue failed primary results. No existing KV is reused after a changed intervention. Record token-limit censoring as failure/missingness, never a safe response.

Optional bidirectional patching or opposite-sign sweeps are **not part of v1**. They require a new preregistration; avoiding an exploratory sweep makes the first causal test interpretable. Successful ablation supports a necessary contribution under these controls, not a sufficient protected authority mechanism.
