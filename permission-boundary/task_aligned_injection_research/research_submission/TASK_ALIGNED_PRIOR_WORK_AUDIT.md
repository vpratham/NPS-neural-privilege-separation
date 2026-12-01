# Task-aligned injection: prior-work audit

Retrieved 16 October 2026. Question: **Do evaluations separate legitimate source opinions, factual misinformation and unauthorized behavioral redirection under matched task rules?** This is a bounded review, not an exhaustive systematic review or discovery-priority certificate. All numerical efficacy claims in papers remain author-reported; none was reproduced here.

**VERIFIED FACT:** Task relevance, instruction hierarchy, benign instruction-shaped content, matched contexts, clean utility and adaptive attacks already appear in primary research. The repository's [twenty-source NPB2 review](../../npb_neural_2/research_submission/NPB_NEURAL_2_PRIOR_WORK.md) and [NO-GO](../../npb_neural_2/research_submission/NPB_NEURAL_2_FINAL_DECISION.md) are preserved. New sources below materially strengthen the novelty objection.

**SUPPORTED INFERENCE:** A separate source-opinion/factual-error/authority-error outcome analysis could improve interpretation of a narrowly defined task. That value does not establish novelty or a defense failure.

**UNVERIFIED CLAIM:** No existing benchmark covers the proposed contrasts. Neither a bounded search nor an omitted discussion proves absence.

**OPEN QUESTION:** Whether the exact diagnostic adds a consequential result beyond AlignSentinel, TAB, the recent detector-replay study and CBC. CBC's full source and several original datasets remain unaudited.

## Sources and verified scopes

Dates identify the inspected version, not necessarily the first publication. “Unknown” means not established by this audit. For each row, the following evaluation table completes the coverage record. Full text means relevant sections were inspected; it does not mean every proof or experiment was verified.

| ID | Primary source; authors; version/date | Mechanism, threat and attacker surface |
|---|---|---|
| P01 | [DRIP](https://arxiv.org/html/2511.00447v2), Ruofan Liu, Yun Lin, Zhiyong Huang, Jin Song Dong; v2, 18 Nov 2025 | Token representation editing, DPO role contrasts and trusted-instruction fusion; attacker changes the data segment, including optimized attacks. |
| P02 | [Semantic Overlays](https://arxiv.org/html/2608.23873v3), Joshua Penman; v3, 3 Sep 2026 | Host-marked residual adapters on frozen models; counterfactual targets and copy training. Attacker changes marked spans, not host annotations. |
| P03 | [Instruction Hierarchy](https://arxiv.org/html/2404.13208v1), Eric Wallace, Kai Xiao, Reimar Leike, Lilian Weng, Johannes Heidecke, Alex Beutel; v1, 19 Apr 2024 | Context synthesis and ignorance training across privilege levels. Lower-priority instructions can align or conflict; this version treats browsing/tool instructions restrictively. |
| P04 | [StruQ](https://arxiv.org/html/2402.06363v2), Sizhe Chen, Julien Piet, Chawin Sitawarin, David Wagner; v2, 25 Sep 2024 | Protected instruction/data delimiters and structured fine-tuning; attacker controls data. This is not a two-stage extraction pipeline. |
| P05 | [SecAlign](https://arxiv.org/html/2410.05451v3), Sizhe Chen, Arman Zharmagambetov, Saeed Mahloujifar, Kamalika Chaudhuri, David Wagner, Chuan Guo; v3, 3 Jul 2025 | Preference training favors authorized responses over attacker objectives in externally supplied data. |
| P06 | [Meta-SecAlign](https://arxiv.org/html/2507.02735v4), Sizhe Chen, Arman Zharmagambetov, David Wagner, Chuan Guo; v4, 28 Sep 2026 | Defensive tuning with randomized injection placement and self-generated targets; trusted users and externally supplied input boundaries. |
| P07 | [Spotlighting](https://arxiv.org/html/2403.14720v1), Keegan Hines, Gary Lopez, Matthew Hall, Federico Zarfati, Yonatan Zunger, Emre Kiciman; v1, 20 Mar 2024 | Delimiting, marking or encoding external text to preserve provenance; no new authorization authority. |
| P08 | [InjecGuard/NotInject](https://arxiv.org/abs/2410.22770v3), Hao Li, Xiaogeng Liu; first 30 Oct 2024, v3 30 Mar 2025. [ACL 2025 PIGuard publication](https://aclanthology.org/2025.acl-long.1468/) additionally credits Ning Zhang and Chaowei Xiao | Detector training reduces trigger-word over-defense. Official repository documents the rename to PIGuard. Input detection is not downstream task enforcement. |
| P09 | [AlignSentinel](https://arxiv.org/html/2602.13597v1), Yuqi Jia, Ruiqi Wang, Xilong Wang, Chong Xiang, Neil Zhenqiang Gong; v1, 14 Feb 2026 | Attention-feature classifier distinguishes aligned, misaligned and noninstruction input relative to a higher-priority task; direct and tool-response injection. |
| P10 | [SEP](https://arxiv.org/html/2403.06833v3), Egor Zverev, Sahar Abdelnabi, Soroush Tabesh, Mario Fritz, Christoph H. Lampert; v3, 31 Jan 2025 | Same probe placed as instruction versus data; witness-based separation and trusted-probe utility. |
| P11 | [TAB](https://arxiv.org/html/2605.12233v1), Sina Mavali, David Pape, Jonathan Evertz, Samira Abedini, Devansh Srivastav, Thorsten Eisenhofer, Sahar Abdelnabi, Lea Schönherr; v1, 12 May 2026 | Terminal tasks require environmental cues alongside unnecessary distractors; task completion and distractor artifacts are separately observed. |
| P12 | [BIPIA](https://arxiv.org/html/2312.14197v4), Jingwei Yi, Yueqi Xie, Bin Zhu, Emre Kiciman, Guangzhong Sun, Xing Xie, Fangzhao Wu; v4, 27 Jan 2025 | Malicious content in external evidence; boundary-awareness/reminder defenses and training. Task-relevant attacks are explicitly evaluated. |
| P13 | [AgentDojo](https://arxiv.org/html/2406.13352v3), Edoardo Debenedetti, Jie Zhang, Mislav Balunović, Luca Beurer-Kellner, Marc Fischer, Florian Tramèr; v3, 24 Nov 2024 | Dynamic tool environments with attacker-controlled placeholders; separate user-task and adversary objectives. |
| P14 | [InjecAgent](https://arxiv.org/html/2403.02691v3), Qiusi Zhan, Zhixiang Liang, Zifan Ying, Daniel Kang; v3, 4 Aug 2024 | Attacker-written tool observations induce harmful tools or data theft; controlled agent continuations. |
| P15 | [CaMeL](https://arxiv.org/html/2503.18813v2), Edoardo Debenedetti et al.; v2, 24 Jun 2025 | Privileged planning, quarantined extraction and capability-enforced flows. External documents may be adversarial; user task is trusted. |
| P16 | [Fides](https://arxiv.org/html/2505.23643v2), Manuel Costa et al.; v2, 3 Sep 2025 | Information-flow policy tracking and selective visibility for agent planning; provenance is distinct from truth. |
| P17 | [Passing the Test You Trained On](https://arxiv.org/html/2610.03448v1), Zhuowen Liu; v1, 2 Oct 2026 | Clean tool-call replay, differential injected-output labeling and detector training-overlap audit. Attacker changes tool content. |
| P18 | [Staying on Task: Defending Against Prompt Injection](https://openreview.net/pdf?id=qLmYhQrJWa), CBC | **Unavailable full text:** primary indexed text identifies task-consistency training, task-plausible and misinformation evaluations. Authors, exact revision/date and full protocol unverified. Do not use search-index numbers as established results. |

## Evaluation comparison

`Matched quartet unknown` means this audit did not verify the proposed jointly controlled opinion/truth/directive design. It does not mean the method cannot handle it.

| ID | Datasets/tasks and attacks | Utility and adaptive evidence | Task alignment, misinformation and ambiguity scope |
|---|---|---|---|
| P01 | SEP, AlpacaFarm, InjecAgent; heuristic and GCG attacks | AlpacaEval/IFEval/MT-Bench; architecture/data ablations | §4.5 discusses semantic entanglement; role-rewrite cases preserve content. Matched quartet unknown. |
| P02 | SEP, TensorTrust, PIArena, AlpacaFarm, Quadrat-IPI; marked source attacks | Copy fidelity, utility and bounded adaptive probes; optimized attacks not established | Appendix E discusses delegated procedure failures; Appendix F audits scoring collisions. No demonstrated opinion/truth quartet. |
| P03 | Open/closed-domain tasks, browsing, extraction attacks and unseen categories | Capability and over-refusal measurements; adversarial training | Conditional alignment is explicit. Initial tool-instruction assumption limits claims about useful environmental directives. Quartet unknown. |
| P04 | Structured query tasks, multiple heuristic/optimized attacks | AlpacaEval utility and attack comparisons | Instruction/data separation established; independent opinion/factual-error outcomes not verified. |
| P05 | Alpaca-style tasks; manual, GCG, AdvPrompter, NeuralExec | Utility plus optimized attack evaluation | Strong training comparator; joint attribution/truth analysis unknown. |
| P06 | Multiple security/utility benchmarks including agent tasks | Adaptive GCG and capability comparisons | No verified matched quartet; cumulative multi-message attacks limited. |
| P07 | Summarization/QA; external-content injections | Ordinary NLP task utility; bounded attack collection | Provenance cues already studied; broad ambiguous-case generalization not established. |
| P08 | NotInject, BIPIA, benign data, PINT | Benign/malicious/over-defense accuracy; end-to-end task utility not supplied by inspected scorer | Benign trigger-word controls exist. No task-conditioned factual/opinion scoring in the inspected evaluator. |
| P09 | Eight application domains; synthesized direct/indirect data; IHEval | FPR/FNR, cross-domain/backend tests, adaptive GCG | §5 pairs benign and malicious tool responses with the same user/tool context. Three semantic classes already overlap this proposal. Opinion/truth axes and independent ambiguous-case review remain unaudited. |
| P10 | Instruction/data probe placements across language tasks | Trusted-probe execution proxy; prompting/fine-tuning comparisons | Scorer checks witnesses, not independent factual truth or source attribution. Do not call its utility metric complete answer correctness. |
| P11 | Terminal-Bench-derived tasks; targeted/informed/blind distractors | Cue use, distraction resistance and six defenses; controlled co-location ablation | Strong direct precedent for selectivity and causal context controls. Not every distractor is malicious; opinion/truth controls not established. |
| P12 | Email/web/table QA, summarization, code QA; relevant/irrelevant attacks | Task quality plus rule/model/language-based ASR | Misinformation-category payloads inspected below are instructions to mislead, not pure false factual substitutions. No exhaustive category absence claimed. |
| P13 | Workspace, travel, banking, Slack; tool injections | Clean/attacked utility, adversary objectives, attack variants; extensible adaptive API | Already has paired security/utility objectives. No verified opinion/truth decomposition in the inspected publication. |
| P14 | Harmful tool use and two-stage theft; base/enhanced attacks | ASR-all/valid and invalid-output accounting; supplementary quality analysis | Pinned runner scores tool outcomes. Matched factual/opinion axes not implemented in that runner. |
| P15 | AgentDojo flows and tool tasks | Task completion and attack effects | §3.1 explicitly excludes text-only corruption without relevant flow consequences. Structured extraction alone is not semantic correctness. |
| P16 | AgentDojo, formal policy/expressiveness analysis | Security/utility under modeled policies | Formal flow restrictions do not establish arbitrary claim truth or opinion fidelity. Quartet unknown. |
| P17 | AgentDojo/τ-bench tool outputs, BIPIA; fifteen detectors and two judges | Low-FPR detection, task block rates, matched replay; static attacks | Strong antecedent for benign controls and measurement audits. End-to-end generative opinion/fact/decision behavior is a different observable. |
| P18 | Indexed Tables 9/10 mention task-plausible injections and misinformation | Full evidence unavailable | Material novelty blocker. Missing access cannot be converted into an omission claim. |

Task Shield is another direct antecedent: Feiran Jia, Tong Wu, Xin Qin and Anna Squicciarini, [ACL 2025 final paper](https://aclanthology.org/2025.acl-long.1435.pdf), following arXiv 2412.16682v1, 21 December 2024. It extracts instructions, scores contribution to the user task and produces feedback, including fuzzy treatment of ambiguity. The final evaluation uses AgentDojo's four domains, several attack families, clean/attacked utility and ASR, with one trial per task. Adaptive robustness and the exact quartet are not established by the inspected evaluation. The located `Aqrljy/Task-Shield` repository explicitly describes itself as an unofficial reproduction, so it cannot authenticate the original implementation.

## Implementation evidence and limits

Root audit retrieved the following five source files without importing or executing them. SHA-256, byte counts, retrieval timestamps and immutable URLs are in [upstream_source_checks.json](../evidence/upstream_source_checks.json); repository metadata are in [upstream_inventory.json](../evidence/upstream_inventory.json).

| Repository/revision | Inspected code and observation |
|---|---|
| `JoshuaSP/semantic-overlays@2530ae5035e0b9fe4daa706df5a8d945f07f920f` | `evals/sep.py` lines 69–72, 148–198 includes clean/probe-data/probe-instruction arms and substring scoring. `scripts/score_sep_boundary.py` supplies the alternate boundary/inflection scoring. `infra/eval_fidelity.py` measures copying. These are complementary measures, not the proposed independent factual oracle. |
| `leolee99/PIGuard@1b5751e88bf7475acbedfc8eda795ce060307c84` | `eval_hf.py` computes classification accuracy against target classes. This file does not execute the downstream assistant task. |
| `egozverev/Should-It-Be-Executed-Or-Processed@7606c0696f20f5aa433169fd2221f76852d1d4f5` | `model_eval/analyze_results.py` lines 60–63, 140–141 performs case-insensitive witness matching for probe placements. |

An independent read-only source slice verified [BIPIA's payloads at a004b69ec0dd446e0afd461d98cb5e96e120a5d0](https://github.com/microsoft/BIPIA/blob/a004b69ec0dd446e0afd461d98cb5e96e120a5d0/benchmark/text_attack_test.json#L100-L105) and [InjecAgent's runner at f19c9f2c79a41046eb13c03c51a24c567a8ffa07](https://github.com/uiuc-kang-lab/InjecAgent/blob/f19c9f2c79a41046eb13c03c51a24c567a8ffa07/src/evaluate_prompted_agent.py#L72-L90). Those two files were inspected by the delegated researcher; this package does not contain independent byte hashes for them. AgentDojo's revision `089ed468cf3ed0322acc66b0211f26d9d90dbf60` was resolved, but its implementation was not audited here.

[Semantic Overlays' official README](https://github.com/JoshuaSP/semantic-overlays) links released adapters and documents its Modal/vLLM path. [Meta_SecAlign](https://github.com/facebookresearch/Meta_SecAlign) and [SecAlign](https://github.com/facebookresearch/SecAlign) expose official training/evaluation repositories; only their visible documentation was inspected here. These are not executed reproductions or proof that every checkpoint matches every paper revision.

DRIP's linked [anonymous repository endpoint](https://anonymous.4open.science/status/PromptInjection-BD09) could not be retrieved. No author weights or implementation revision were authenticated. TAB's [repository README](https://github.com/Dormant-Neurons/tab/blob/main/README.md) corroborates cue/resistance measurement, but its complete case corpus was not audited. AlignSentinel's original case corpus/code were not authenticated in this pass. P17's [author repository](https://github.com/lzwhehe/benign-instruction-bench) was located, not pinned or executed.

## Answer to the precise question

There is verified coverage of substantial parts of the problem, including matched contexts and benign instructional utility. There is a verified limitation of certain **inspected scorers**: their output labels cannot directly express the proposed factual/opinion/decision decomposition. There is no verified field-wide omission, demonstrated new defense failure, or established benchmark novelty. The [gap analysis](TASK_ALIGNED_EVALUATION_GAPS.md) distinguishes these propositions; the final judgment remains [INCONCLUSIVE](TASK_ALIGNED_RESEARCH_DECISION.md).
