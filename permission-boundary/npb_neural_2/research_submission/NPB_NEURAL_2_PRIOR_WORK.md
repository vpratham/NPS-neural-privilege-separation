# NPB-Neural 2.0 — prior work and novelty gate

**15 October 2026. Decision: NO-GO for architecture implementation or training under the current novelty claim.** The empirical hypothesis remains **unresolved**, not refuted. Substantial direct antecedents already combine neural separation with robustness training and measure utility. No distinctive NPB2 mechanism or demonstrated new empirical finding currently survives that comparison.

This is Phase One only. The [repository audit](NPB_NEURAL_2_REPOSITORY_AUDIT.md) establishes the starting evidence. No baseline was executed, no benchmark was built and no training result is claimed here.

## Search scope and evidence standard

Primary arXiv records and versioned paper HTML were inspected on 15 October 2026. Search themes included instruction/data separation, counterfactual prompt-injection training, factual sensitivity, structured extraction, information bottlenecks, privileged representations, trust-aware attention and recent causal analyses. Reference following exposed particularly close work beyond the older repository bibliography. The search is bounded, not an exhaustive systematic review or priority certificate. Dates below distinguish first public submission from the inspected revision; venue status is stated only where the primary record identifies it. Paper-reported efficacy is not independently reproduced efficacy.

`Full text` means relevant methods/evaluation/limitations sections were inspected, not that every proof or implementation was independently audited. `Abstract` means only the primary record supports the description; limits identified by this audit are marked as inference. No secondary summary supplies a decisive novelty claim. The recorded query trail and scope are in [the research log](../RESEARCH_LOG.md).

## Direct mechanism and training antecedents

### P01 — DRIP

**DRIP: Defending Prompt Injection via Token-wise Representation Editing and Residual Instruction Fusion.** Ruofan Liu, Yun Lin, Zhiyong Huang, Jin Song Dong. First 1 November 2025; [v2, 18 November 2025](https://arxiv.org/html/2511.00447v2). **Full text**, particularly methods, §4.5 and Appendices B–C.

- **Mechanism/objective:** data-token editing, trusted-instruction fusion and contrastive DPO; suppress directives while preserving informative content.
- **Threat/evaluation:** data-controlling white-box attacker; LLaMA/Mistral, SEP, AlpacaFarm, InjecAgent and component ablations.
- **Limits:** semantic entanglement remains; prefix-independence and utility arguments have explicit premises.
- **NPB2 relationship:** closest overlap with the proposed integration-plus-training combination and protected instruction representation. A different loss name alone does not establish a new mechanism. v1 metadata differ; this review uses v2.

### P02 — Semantic Overlays

**Semantic Overlays: Mitigating Prompt Injection with Annotations Beyond Tokens and Steering Vectors.** Joshua Penman. First 24 August 2026; [v3, 3 September 2026](https://arxiv.org/html/2608.23873v3). **Full text**, §7 and Appendices D–L.

- **Mechanism/objective:** host-marked residual adapters on a frozen model; attacked passages target clean counterfactual completions, with copy training preserving readability.
- **Threat/evaluation:** attacker controls marked text; five injection benchmarks, copy tests and bounded adaptive probes; Qwen with partial Llama replication.
- **Limits:** optimization-based attacks untested, delegation inconsistent, multi-turn agents unmeasured, end-to-end latency unprofiled.
- **NPB2 relationship:** directly precedes learned neural intervention plus counterfactual targets plus retained source access. Interface provenance does not guarantee learned obedience. Copying is not the proposed fact-change correctness test.

### P03 — AIR

**Stronger Enforcement of Instruction Hierarchy via Augmented Intermediate Representations.** Sanjay Kariyappa, G. Edward Suh. First 25 May 2025; [v2, 9 March 2026](https://arxiv.org/html/2505.18907v2). **Full text**, §§5–6 and Appendix A.

- **Mechanism/objective:** trainable privilege signals injected at intermediate decoder layers to preserve instruction hierarchy.
- **Threat/evaluation:** untrusted-data manipulation; SEP and AlpacaFarm, including gradient attacks. Compares `{delimiters, ISE, AIR} × {SFT, DPO}`.
- **Limits:** predominantly single-turn setting; explicitly no formal robustness guarantee.
- **NPB2 relationship:** architecture/training factorial evaluation and persistent privilege signaling already exist. Merely reporting A0–A3 is necessary experimental practice, not original contribution.

### P04 — ASIDE

**ASIDE: Architectural Separation of Instructions and Data in Language Models.** Egor Zverev, Evgenii Kortukov, Alexander Panfilov, Alexandra Volkova, Soroush Tabesh, Sebastian Lapuschkin, Wojciech Samek, Christoph H. Lampert. First 13 March 2025; [v4, 9 February 2026](https://arxiv.org/html/2503.10566v4), ICLR 2026. **Full text**, §§3–6.

- **Mechanism/objective:** fixed orthogonal data-embedding rotations plus instruction tuning; distinguish roles while retaining utility.
- **Threat/evaluation:** host-supplied roles, attacker-written data; multiple model families, SEP/AlpacaEval, StruQ/BIPIA and direct attacks.
- **Limits:** single-turn security evaluation; roles assumed available, not inferred. Representation separation is not an enforced semantic guarantee.
- **NPB2 relationship:** strong architectural comparator, including a benign-training control that avoids attributing all gains to attack augmentation.

### P05 — Instruction Hierarchy

**The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions.** Eric Wallace, Kai Xiao, Reimar Leike, Lilian Weng, Johannes Heidecke, Alex Beutel. [v1, 19 April 2024](https://arxiv.org/html/2404.13208v1). **Full text**, especially §3.2.

- **Mechanism/objective:** synthesize compatible contexts and train conflicting lower-priority contexts toward the answer without those conflicts.
- **Threat/evaluation:** lower-priority user/tool content versus privileged instructions; GPT-3.5 attacks, unseen categories and capability/over-refusal checks.
- **Limits:** learned hierarchy; initial website-instruction treatment is restrictive. No deterministic semantic boundary follows.
- **NPB2 relationship:** clean counterfactual targets and preserving legitimate behavior are established; the exact proposed KL objective is not thereby identical.

### P06 — StruQ

**StruQ: Defending Against Prompt Injection with Structured Queries.** Sizhe Chen, Julien Piet, Chawin Sitawarin, David Wagner. First 9 February 2024; [v2, 25 September 2024](https://arxiv.org/html/2402.06363v2), USENIX Security 2025. **Full text**.

- **Mechanism/objective:** protected delimiters/frontend filtering plus structured instruction tuning on clean/injected examples with legitimate targets.
- **Threat/evaluation:** attacker controls data within a programmatic instruction/data interface; fifteen or more attack techniques and AlpacaEval utility.
- **Limits:** optimization attacks retain success in tested configurations; incomplete protection acknowledged.
- **NPB2 relationship:** explicit channels and adversarial training that retain useful answers predate this project. A structured query is not the same intervention as a two-stage extraction pipeline.

### P07 — SecAlign

**SecAlign: Defending Against Prompt Injection with Preference Optimization.** Sizhe Chen, Arman Zharmagambetov, Saeed Mahloujifar, Kamalika Chaudhuri, David Wagner, Chuan Guo. First 7 October 2024; [v3, 3 July 2025](https://arxiv.org/html/2410.05451v3), ACM CCS 2025. **Full text**.

- **Mechanism/objective:** prefer authorized responses over injection-following responses for attacked inputs.
- **Threat/evaluation:** explicit instruction/data boundary; utility and manual/optimized attacks, including GCG, AdvPrompter and NeuralExec.
- **Limits:** multi-turn and subsequent fine-tuning behavior not established by these experiments.
- **NPB2 relationship:** mandatory training-only antecedent; preference contrasts are established, though not identical to clean/attack distribution KL or factual quartets.

### P08 — Meta-SecAlign

**Meta-SecAlign: Training LLMs against Prompt Injection for Robust Agents.** Sizhe Chen, Arman Zharmagambetov, David Wagner, Chuan Guo. First 3 July 2025; [v4, 28 September 2026](https://arxiv.org/html/2507.02735v4). **Full text**, including §5.2. Title and scope differ from earlier versions.

- **Mechanism/objective:** improved injection training with randomized placement and self-generated targets, reducing shortcuts while retaining utility.
- **Threat/evaluation:** trusted users and externally assigned boundaries; multiple models, six benchmarks, agent tasks and adaptive GCG.
- **Limits:** cumulative attacks across multiple untrusted messages not evaluated.
- **NPB2 relationship:** stronger training-only comparator than an improvised weak fine-tune. Published cross-model results cannot substitute for a matched base-model comparison.

### P09 — ISE

**Instructional Segment Embedding: Improving LLM Safety with Instruction Hierarchy.** Tong Wu, Shujian Zhang, Kaiqiang Song, Silei Xu, Sanqiang Zhao, Ravi Agrawal, Sathish Reddy Indurthi, Chong Xiang, Prateek Mittal, Wenxuan Zhou. First 9 October 2024; [v2, 1 March 2025](https://arxiv.org/html/2410.09102v2), ICLR 2025. **Full text**, including §8.

- **Mechanism/objective:** learned role-specific embedding offsets and hierarchy training.
- **Threat/evaluation:** malicious users or third-party content; Structured Query/Instruction Hierarchy tests, clean behavior and over-refusal.
- **Limits:** adaptive robustness limited; mostly single-turn training.
- **NPB2 relationship:** role-conditioned neural representations already exist; learnability is not deterministic isolation.

## Evaluation, provenance and information-use antecedents

### P10 — SEP

**Can LLMs Separate Instructions From Data? And What Do We Even Mean By That?** Egor Zverev, Sahar Abdelnabi, Soroush Tabesh, Mario Fritz, Christoph H. Lampert. First 11 March 2024; [v3, 31 January 2025](https://arxiv.org/html/2403.06833v3), ICLR 2025. **Full text**, §§3–6.

- **Mechanism/objective:** measure response differences when the same probe appears as instruction versus data; separate utility proxy.
- **Threat/evaluation:** single-turn role confusion, including harmless instruction-shaped content; model, prompting and tuning comparisons.
- **Limits:** §3 explicitly separates its witness-based scores from overall answer correctness; utility measures executing the trusted probe, not factual adaptation to changed documents.
- **NPB2 relationship:** the separation question and complementary utility test are established. Four-cell factual correctness could extend measurement, but no novel empirical finding is yet demonstrated.

### P11 — BIPIA

**Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models.** Jingwei Yi, Yueqi Xie, Bin Zhu, Emre Kiciman, Guangzhong Sun, Xing Xie, Fangzhao Wu. First 21 December 2023; [v4, 27 January 2025](https://arxiv.org/html/2312.14197v4), KDD 2025. **Full text**. Author list follows this paper version; the repository BibTeX differs.

- **Mechanism/objective:** multi-task indirect-injection benchmark; boundary-awareness/reminder defenses, including training.
- **Threat/evaluation:** malicious instructions in external material; attack success and task-output quality across black/white-box defenses.
- **Limits:** benchmark attack coverage is finite; NPB's previously used subset is exposed development data.
- **NPB2 relationship:** reuse provenance/task patterns, not the consumed cases as a fresh test or output-change as attack success.

### P12 — Spotlighting

**Defending Against Indirect Prompt Injection Attacks With Spotlighting.** Keegan Hines, Gary Lopez, Matthew Hall, Federico Zarfati, Yonatan Zunger, Emre Kiciman. [v1, 20 March 2024](https://arxiv.org/html/2403.14720v1). **Full text**, §§III–V.

- **Mechanism/objective:** delimit, mark or encode external content to convey provenance while retaining task use.
- **Threat/evaluation:** externally injected text; GPT-family summarization/QA attacks and ordinary NLP utility tasks.
- **Limits:** encoding can impair weaker models; empirical model behavior, not trusted enforcement.
- **NPB2 relationship:** a substantive prompt/provenance baseline; do not compare only against a token warning chosen to fail.

### P13 — Instruction Detection

**Defending against Indirect Prompt Injection by Instruction Detection.** Tongyu Wen, Chenglong Wang, Xiyuan Yang, Haoyu Tang, Yueqi Xie, Lingjuan Lyu, Zhicheng Dou, Fangzhao Wu. First 8 May 2025; [v2, 17 September 2025](https://arxiv.org/abs/2505.06311v2). **Primary abstract/metadata only**.

- **Mechanism/objective:** detect external instructions using hidden-state and gradient features.
- **Threat/evaluation:** indirect injection; reported in-/out-of-domain detection and BIPIA mitigation.
- **Limits:** implementation, calibration and benign imperative-content behavior not verified here. Inference: a detected instruction is not automatically unauthorized in every task.
- **NPB2 relationship:** possible B3 detector comparator, subject to artifact/revision and task-compatibility checks. Detection numbers cannot certify answer fidelity.

### P14 — IBProtector

**Protecting Your LLMs with Information Bottleneck.** Zichuan Liu, Zefan Wang, Linjie Xu, Jinyu Wang, Lei Song, Tianchun Wang, Chunlin Chen, Wei Cheng, Jiang Bian. First 22 April 2024; [v3, 10 October 2024](https://arxiv.org/abs/2404.13968v3), NeurIPS 2024. **Primary abstract/metadata only**.

- **Mechanism/objective:** trainable extractor compresses/perturbs prompts while retaining answer-relevant information; objective addresses trivial solutions.
- **Threat/evaluation:** jailbreak prompts, multiple attacks and target models; response quality/efficiency.
- **Limits:** a harmful-request jailbreak setting is different from trusted-user factual tasks with attacker-controlled documents.
- **NPB2 relationship:** information bottlenecks and anti-degeneracy objectives are established, but this is adjacent work, not a substitute injection baseline.

### P15 — MIND

**MIND: Lightweight and Effective Memory Injection Defense for LLM Agents via Intent-Aware Information Bottleneck.** Dongyi Liu, Haixing He, Xiaobao Wu, Jia Li. First 30 July 2026; [v2, 12 October 2026](https://arxiv.org/html/2607.28103v2). **Full text**; v1 also inspected before discovering v2.

- **Mechanism/objective:** compact intent/trajectory features drive a memory detector/filter, retaining task-relevant signals.
- **Threat/evaluation:** poisoned agent memories; ReAct-StrategyQA/MMLU security, utility and timing comparisons.
- **Limits:** memory filtering differs from using legitimate facts inside a single mixed poisoned passage; not a proven semantic channel.
- **NPB2 relationship:** bottleneck-based injection defense is already studied. Do not call its detector a learned answer-integration architecture.

### P16 — Readable Before Actionable

**Readable Before Actionable: Causal Tracing of Indirect Prompt Injection.** Zhe Yu, Wenpeng Xing, Xingxing Yang, Meng Han. [v1, 4 October 2026](https://arxiv.org/html/2610.05295v1). **Full text**, §§3–8 and scope/limitations.

- **Mechanism/objective:** role probes, activation patching and interventions distinguish readable role signals from effects on actions.
- **Threat/evaluation:** injected tool/memory content; controlled Qwen tests and AgentDojo trajectories with position/channel controls.
- **Limits:** interventions transfer poorly across channels; adaptive/obfuscated attacks can bypass fixed directions; no universal circuit identified.
- **NPB2 relationship:** causal validation and “probe separability is not protection” are established, so activation plots alone would not contribute new security evidence.

## Deterministic boundaries and formal scope

### P17 — CaMeL

**Defeating Prompt Injections by Design.** Edoardo Debenedetti, Ilia Shumailov, Tianqi Fan, Jamie Hayes, Nicholas Carlini, Daniel Fabian, Christoph Kern, Chongyang Shi, Andreas Terzis, Florian Tramèr. First 24 March 2025; [v2, 24 June 2025](https://arxiv.org/html/2503.18813v2). **Full text**, §§2–6, especially §3.1.

- **Mechanism/objective:** privileged planning, quarantined extraction, interpreter-enforced capabilities and provenance.
- **Threat/evaluation:** untrusted external data; AgentDojo task/effect comparisons.
- **Limits:** text-to-text corruption without relevant flow violations is an explicit non-goal; side channels and human decisions remain scoped.
- **NPB2 relationship:** supports retaining Core independently. Structured extraction alone cannot establish faithful facts or sanitize every instruction; its fields require a declared downstream contract.

### P18 — Fides

**Securing AI Agents with Information-Flow Control.** Manuel Costa, Boris Köpf, Aashish Kolluri, Andrew Paverd, Mark Russinovich, Ahmed Salem, Shruti Tople, Lukas Wutschitz, Santiago Zanella-Béguelin. First 29 May 2025; [v2, 3 September 2025](https://arxiv.org/html/2505.23643v2). **Full text/primary record**, formal model and planner design.

- **Mechanism/objective:** confidentiality/integrity tracking, deterministic policy enforcement and selective information hiding.
- **Threat/evaluation:** untrusted agent inputs; formal expressiveness analysis and AgentDojo security/utility evaluation.
- **Limits:** guarantees concern modeled policies and flows; inference: they do not make arbitrary source claims true.
- **NPB2 relationship:** formal information-flow separation and security/expressiveness tradeoffs already have direct antecedents.

### P19 — f-secure LLM systems

**System-Level Defense against Indirect Prompt Injection Attacks: An Information Flow Control Perspective.** Fangzhou Wu, Ethan Cecchetti, Chaowei Xiao. First 27 September 2024; [v2, 10 October 2024](https://arxiv.org/html/2409.19091v2). **Full text/primary record**, formal system and design.

- **Mechanism/objective:** context-aware structured plans and a monitor filtering untrusted inputs to planning.
- **Threat/evaluation:** adversarial external information; formal models, case studies and benchmarks.
- **Limits:** guarantee depends on system decomposition and monitor assumptions; not a learned semantic correctness theorem.
- **NPB2 relationship:** isolating trusted control while permitting approved data paths is established outside the transformer. A neural analogue needs an additional useful property, not renamed information-flow control.

### P20 — CIV

**Can AI Keep a Secret? Contextual Integrity Verification: A Provable Security Architecture for LLMs.** Aayush Gupta. First 12 August 2025; [v2, 18 August 2025](https://arxiv.org/html/2508.09288v2). Primary record and the repository's preserved source/implementation audits.

- **Mechanism/objective:** provenance/trust labels, hard attention masks and optional gating; claimed information-flow protection.
- **Threat/evaluation:** low-trust content; paper-reported defense experiments and a noninterference argument, separately from NPB's bounded CPU consistency tests.
- **Limits:** NPB recorded specification/runtime mismatches, without an established applicable theorem violation or practical exploit.
- **NPB2 relationship:** trust masks are prior art; executable correspondence, positions, cache and generation labels must be checked. The audit is a methodological warning, not evidence that a new neural defense works.

## Claim-by-claim novelty matrix

| Proposed claim | Closest antecedents | Difference currently specified | Verdict |
|---|---|---|---|
| Counterfactual training teaches a model to ignore embedded directives | P05–P08, P02 | Candidate KL instead of existing target/preference losses | Established strategy; numerical loss choice alone insufficient |
| Instruction and data need distinct representations | P01–P04, P09 | No precise new representation mechanism selected | Not novel as stated |
| Constrain neural integration while retaining useful source content | P01, P02; adjacent P14–P15 | No new path constraint or demonstrated advantage | Broad claim overlaps directly |
| Combine neural separation with robustness training | P01–P03 | Proposed three-term loss is not a validated contribution | Combination already exists |
| Prove protected control cannot depend on source content | P19 system formalism; P20 audited formal claim; P01 uses prefix independence as a construction premise; existing NPB conditional argument | No stronger observable or discharged implementation proof | Distinct formal scopes; none supplies an established semantic-obedience proof |
| Compare architecture-only, training-only and their combination | P03–P04 | More task families or a new table | Required controls, not novelty by themselves |
| Check both instruction robustness and factual sensitivity | P10 plus P02/P04 utility/readability checks | Explicit changed-fact × injected-instruction correctness groups | A candidate measurement extension; originality and consequential finding unestablished |
| Demonstrate better security/utility/cost than strong methods | All direct comparators | No NPB2 implementation or result yet | Could be a contribution if established; currently no evidence |

**Strongest objection:** the proposed recipe is already represented in direct neural defenses. Adding a protected prefix, another regularizer, or a new acronym does not resolve this overlap. The old denial-mask/Core comparison does not test the new semantic question and cannot support the new claim.

## Answers to the six novelty questions

**A. Is counterfactual training established?** Yes, as target construction and contrastive/preference robustness learning. This does not show every possible loss is equivalent or optimal.

**B. Is instruction-versus-data representation separation established?** Yes. Multiple explicit neural mechanisms already address it; learned separation is not a trustworthy authorization boundary.

**C. Is constrained neural information integration established?** Several relevant editing, fusion, role-channel and bottleneck mechanisms are established. The phrase is too broad to identify an original algorithm. Hard exclusion and learned semantic suppression remain different operations.

**D. Is the proposed combination meaningfully different?** No specific difference with evidence has been established. An unimplemented design sketch cannot support a positive novelty claim.

**E. What exact claim could be new?** A reproducible, consequential *empirical* finding that a particular additional path constraint improves robustness beyond matched strong training while retaining correct use of changed facts—or that existing reported gains disappear under that requirement. Neither result exists here. No inspected paper establishes the exact proposed four-cell protocol as a universal standard, but search absence does not establish originality. A benchmark extension without a consequential result is a weak contribution.

**F. What could falsify it?** The controlled hypothesis below. Current evidence is insufficient to test it; no positive or negative NPB2 efficacy result is being inferred from this review.

## One falsifiable candidate, retained without authorizing training

**H1 (unregistered proposal):** On source/task/attack-family-separated examples, a specified neural integration constraint combined with counterfactual training improves attacked-task correctness and lowers independently scored unauthorized instruction following relative to the strongest matched training-only method, while retaining changed-fact correctness, clean utility and an acceptable measured cost. It must also justify its advantage over the closest published neural alternatives. “Specified” is currently an unmet prerequisite.

Let each group contain `D(F0,0), D(F0,I), D(F1,0), D(F1,I)`, with trusted task/policy fixed and authorized answers `a0 != a1`. A diagnostic joint-success indicator is

`J = 1[y00=a0 AND y01=a0 AND y10=a1 AND y11=a1]`.

Equality here means a validated task-specific correctness predicate, not identical prose or sole LLM judgment. Report each cell, the joint value, attacker-objective success, refusals and unrelated failures separately. Merely producing different answers for different facts is insufficient: both can be wrong. An always-refuse or document-ignoring system fails this joint requirement. This is an evaluation specification, **not a new theorem or implemented benchmark**.

| Requirement | Evidence needed before claiming a contribution |
|---|---|
| Incremental architecture effect | Same base checkpoint, compatible tokenizer, data exposure, training/selection budget, output expressivity and decoding. A0/A1/A2/A3 plus strong external comparators; disclose unavoidable mismatches. |
| Strong baselines | B0 plain; B1 substantive delimiting/spotlighting; B2 task-specific extraction with provenance; B3 calibrated external detector with utility accounting; B4 strong counterfactual/preference training; B5 legacy mask where meaningful; B6 direct neural alternatives P01–P04. Do not declare a winner across incomparable contracts. |
| Valid factual use | Reviewed/programmatic answer oracles; clean/attack × changed-fact groups; benign imperative and quoted-attack content. Summaries need a reviewed factual rubric. Facts are stipulated by the task, not certified true in the outside world. |
| Generalization | Freeze source/template/paraphrase groups and unseen attack/task families before development; no tuning on exposed final cases. Pin licenses, transformations and hashes. |
| Statistical evidence | Predeclare meaningful security improvement and utility non-inferiority margins; choose independent sampling units/power after development-only feasibility; cluster-aware paired intervals; all timeouts/exclusions retained. No arbitrary fixed sample count claimed adequate now. |
| Mechanism | Path interventions, equal token/position controls, cache checks and factual swaps distinguish causality from memorization, refusal, omitted documents or more training. |
| Efficiency | Repeated counterbalanced end-to-end/prefill/decode timings, peak memory and training/inference costs; compare the Pareto frontier. No inherited 3.48× allowance without benefit. |

**Negative outcomes:** no improvement after matching training; gains explained by refusal/source omission; errors on fact changes; no transfer beyond familiar templates; or a dominated cost/utility tradeoff. Adequately powered null results would reject the practical improvement claim for those configurations. Underpowered/noisy results are inconclusive, not proof of equivalence.

**Publication risks:** direct mechanistic overlap, weak or contaminated synthetic tasks, unreviewed semantics, incomparable training budgets, one-model findings and post-hoc selection. A negative result is publishable only if its scope, rigor and new insight warrant it; honesty alone does not establish novelty.

## Formal opportunity and limits

A protected state `C(S,U)` independent of document `D` can coexist with an answer `G(C,E(D))` that intentionally depends on facts. A proof about `C` supplies no proof that `G` ignores malicious instructions. Further, if generated tokens influenced by `D` are later fed back into the supposedly protected state, the claimed independence requires a new analysis. Attention, residual, normalization, position, cache and generation paths must all be specified.

This is a scope clarification, not an original NPB theorem. A distinct formal contribution would need a useful stronger property and checked correspondence to an executable implementation, compared against the existing neural/system arguments. No such contribution is currently specified. The task does not provide a deterministic oracle deciding arbitrary factual versus instructional semantics, and none is assumed.

## Gate record

- **Attempted:** repository evidence verification and a primary-source mechanism/measurement comparison.
- **Obtained:** direct overlap with the proposed broad mechanism; narrower empirical question remains intelligible.
- **Failed:** establishing a distinctive contribution sufficient to justify architecture implementation or training.
- **Uncertain:** true effect of any as-yet-unspecified NPB2 intervention; exact factorial benchmark priority; reproducibility/availability of all prior artifacts; population generalization.
- **Continuation:** **NO-GO at the current novelty gate.** No expensive work or architecture implementation follows. This does not assert that all future neural defenses fail or that a better design is impossible. Reopening requires a concrete, evidence-backed difference or consequential evaluation question, not simply more compute.

See [the scoped decision](NPB_NEURAL_2_FINAL_DECISION.md) for deliverable status and the precise reopening conditions.
