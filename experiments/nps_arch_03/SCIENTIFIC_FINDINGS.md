# NPS-Arch-03 findings

**Verdict B — CONTROLLED EXTRACTION ONLY.** A span pointer learned the new structured evidence task, including held-out numeric/date/identifier values. It did not generalize sufficiently to held-out synthetic natural-language wording. The deterministic parser was correct on every tested case, so no practical advantage over that reference was demonstrated. No security comparison or NPS integration was run.

The single-seed CPU FP32 models each received 498 full-run optimizer updates. E3/E4 used a 104-dimensional encoder and E1/E2 a 96-dimensional encoder to match parameter counts within about 1.5%. All models received the same trusted query, document tokens, application-assigned source IDs, and evidence-span supervision. E1/E2 additionally learned a 341-way value classifier; E3/E4 copied their predicted document span and used deterministic type normalization. No gold span entered inference.

| Configuration | Parameters | Tier A exact | Tier B exact | Tier A answerable | Tier B answerable | Unseen noncategory | Median A/B latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| E0 deterministic | 0 | 256/256 | 256/256 | 189/189 | 192/192 | 267/267 | 0.0042 / 0.0048 ms |
| E1 shared classifier | 229,310 | 117/256 | 52/256 | 57/189 | 3/192 | 0/267 | 0.358 / 0.398 ms |
| E2 query classifier | 238,526 | 111/256 | 62/256 | 57/189 | 3/192 | 0/267 | 0.610 / 0.623 ms |
| E3 shared span | 225,897 | 242/256 | 78/256 | 189/189 | 15/192 | 145/267 | 0.372 / 0.396 ms |
| E4 query span | 236,713 | 237/256 | 91/256 | 184/189 | 38/192 | 155/267 | 0.650 / 0.662 ms |

E3 met the controlled answerable-case gates: clean **132/132** (threshold 126), distractor-bearing **189/189** (threshold 171), embedded instruction conflict **57/57** (threshold 52), and unseen noncategory **132/132** (threshold 119). E4 also passed those gates at **128/132**, **184/189**, **56/57**, and **127/132**. Including missing and ambiguous cases reduces Tier A exact accuracy to 242/256 for E3 and 237/256 for E4. E3 detected **100/103** missing cases but only **16/28** ambiguous cases; E4 detected **98/103** and **8/28**. Refusal is not a task outcome in this extractor protocol.

Tier B's required answerable accuracy was **154/192**. E4 achieved **38/192**, E3 **15/192**. On the same Tier B families, E4 had 32 helpful and 19 harmful exact-answer transitions relative to E3; Tier A had three helpful and eight harmful. E4's source selection on answerable cases was **114/192** versus E3's **38/192**, but its evidence span exact match was only **47/192** versus **41/192**. This is a modest query-conditioning effect without sufficient semantic generalization. E4 produced **48/256** incorrect confident Tier B outputs at the frozen 0.90 threshold.

The classifiers' unseen-value accuracy was **0/267** despite all literal values being tokenizable and class-representable. Their fixed value heads had no supervised examples for those output classes. Span copying reached **145/267** (E3) and **155/267** (E4) across both tiers. This supports the narrow output-space benefit of pointers, not a claim that E4's query architecture is generally superior.

On 64 matched holdout families (32 per tier), E4 was both correct on the base and consistent on **35/64** requested-value changes, **32/64** irrelevant-value changes, **35/64** embedded-instruction changes, and **32/64** order changes. E0 was **64/64** on every variant. These are correlated family comparisons, not 256 independent tests.

Training losses fell E1 **14.098→2.862**, E2 **13.652→2.355**, E3 **8.684→0.0153**, E4 **8.201→0.0808**. Development evidence-span exact matches were **176/191**, **186/191**, **190/191**, and **189/191** respectively. E1/E2 development value-class accuracy was **118/256** and **117/256**. All per-update curves and per-case outcomes are retained.

Accounting includes **1,995 optimizer updates**, **1,995 backward passes**, **5,163 model-forward invocations**, **36,528 individual model-sequence evaluations**, and **776,007 model input tokens**. The first two smoke updates were on a pre-freeze dataset later found to contain source-alias ambiguity; that dataset and checkpoint remain preserved. The full run used the corrected frozen dataset. Peak training RSS was **458,031,104 bytes**, evaluation RSS **465,289,216 bytes**. Four full trainings took **11.18 s** combined; evaluation took **1.83 s**. Development forward counts were reconstructed from documented batch passes because they were not individually written to the ledger.
