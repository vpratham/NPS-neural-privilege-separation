# NPB novelty assessment

Assessment date: 2026-10-13. Status: **candidate contribution, novelty not established; not a submission approval**.

October 14 evidence update: the accompanying reports now contain corrected
bounded TLC checks and negative controls, a conditional noninterference
argument, reproduced pretrained development evidence, an actual optional neural
provider, 48 completed A–F development attempts and six adaptive model-input
attempts. These strengthen artifact inspectability, but establish neither
held-out generalization nor a novel advantage over prior work. E/F had identical
observed security/utility counts on the completed workload. The four-candidate
assessment below concerns publication-level claims, not the absence of prototypes.

## Finding

The best-supported direction is a reproducible assurance case for a narrowly scoped LLM permission boundary: explicit authorization properties, a broker state-machine model, implementation correspondence, adversarial regression tests, and an honest account of where attention isolation adds nothing over host filtering. This is a recommendation for the research claim, not a claim that the required assurance case is complete.

Neither “an LLM cannot exceed permissions enforced by trusted code” nor “hard attention masks can prevent information flow between token compartments” is defensibly new as a general idea. Combining these mechanisms does not establish novelty without a new composition property, a useful task enabled by the combination, or a demonstrated advantage over simpler controls. Passing application tests establishes neither novelty nor model-level attack resistance.

This assessment reads the existing [NPB-Core results](../npb_core/RESULTS.md), [application contract](../npb_core/README.md), [approval contract](../npb_core/APPROVAL_FLOW.md), and [read-permission evidence](../neural_state_firewall/READ_PERMISSIONS.md). These are reported repository evidence; fresh source, artifact, and execution verification belongs to the accompanying baseline, formal, and neural audits. This literature review does not independently certify the implementation.

## Closest prior work

| Prior work and inspected source | Overlap with the proposed claim | Defensible distinction or unresolved comparison |
|---|---|---|
| Saltzer and Schroeder, *The Protection of Information in Computer Systems*, 1975 ([author-hosted paper](https://web.mit.edu/saltzer/www/publications/protection/)); Provos, Friedl and Honeyman, *Preventing Privilege Escalation*, USENIX Security 2003 ([proceedings](https://www.usenix.org/conference/12th-usenix-security-symposium/preventing-privilege-escalation)) | Capabilities, least authority, mediated access, and separating unprivileged processing from privileged effects have a long history. | An LLM application can be a valuable deployment of these principles. Naming that deployment “neural” does not create a new security primitive. |
| Wu, Cecchetti and Xiao, *System-Level Defense against Indirect Prompt Injection Attacks: An Information Flow Control Perspective*, arXiv:2409.19091v2 ([paper](https://arxiv.org/html/2409.19091v2)) | Structured plans, a security monitor, and execution-trace non-compromise are already formalized for LLM systems. | NPB's small local ticket lifecycle may offer a more inspectable implementation artifact; it is not evidence of a stronger or more general guarantee. Compare the actual trace properties, not names. |
| Debenedetti et al., *Defeating Prompt Injections by Design* (CaMeL), arXiv:2503.18813v1 ([paper](https://arxiv.org/html/2503.18813v1)) | Capability-bearing values, separation of planning and untrusted processing, and an enforcing interpreter already put security outside model obedience. | NPB uses a finite proposal interface and host-rendered text with a local approval transaction. A narrower interface could reduce proof obligations, but neither superiority nor a novel capability design follows. |
| Costa et al., *Securing AI Agents with Information-Flow Control* (Fides), arXiv:2505.23643v2 ([paper](https://arxiv.org/html/2505.23643v2)) | Dynamic labels, deterministic policies, selective information hiding, and constrained decoding already coexist in an agent design. Section 4 distinguishes integrity noninterference from confidentiality limited to explicit secrecy. | NPB must specify its observable flows just as carefully. A typed argument or allowed source selection can still encode a secret if the selector has seen that secret. Document exclusion is a security premise, not a cosmetic implementation choice. |
| Jacob et al., *Preventing Prompt Injection with Type-Directed Privilege Separation*, arXiv:2509.25926v2 ([paper](https://arxiv.org/html/2509.25926v2)) | Curated types, including enums, constrain communication from an untrusted-data processor to a privileged agent. | NPB's restricted proposal vocabulary is closely related. Valid types and permitted values do not by themselves establish that an action is the right one for a user's task. Explicit approval supplies a separate authority decision. |
| Gupta, *Can AI Keep a Secret? Contextual Integrity Verification: A Provable Security Architecture for LLMs* (CIV), arXiv:2508.09288v2 ([paper](https://arxiv.org/html/2508.09288v2)) | Hard attention masks, token trust labels, cache protection, and a layer-induction argument for cross-position isolation are explicitly claimed. This is direct prior art against a “first transformer noninterference” claim. | A position-aware, cached-decoding refinement with negative controls might sharpen the guarantee, but that difference must be demonstrated formally and in code. The paper's reported security numbers were not reproduced here. |
| Tiwari et al., *Information Flow Control in Machine Learning through Modular Model Architecture*, USENIX Security 2024 ([paper](https://www.usenix.org/system/files/usenixsecurity24-tiwari.pdf)) | Structural information-flow restrictions inside a Transformer and noninterference already appear in peer-reviewed work. | Its protection concerns training-data security domains through expert modules. NPB's denied inference-context values are a different target. Neither mechanism automatically protects the other target. |
| Kim, Choi and Lee, *Prompt Flow Integrity to Prevent Privilege Escalation in LLM Agents*, arXiv:2503.15547v2 ([record](https://arxiv.org/abs/2503.15547v2)) | Agent isolation, handling untrusted data, and privilege-escalation checks overlap the system-level framing. | Abstract-level screening only in this pass; do not infer superiority over its implementation. |

Recent work also requires screening before any “first” claim: [Twin Agent, arXiv:2607.19595](https://arxiv.org/abs/2607.19595) studies restricted hints between separated agents; [Untrusted Content Masking, arXiv:2607.05277](https://arxiv.org/abs/2607.05277) isolates web agents from untrusted page regions; and [A Framework for Formalizing LLM Agent Security, arXiv:2603.19469](https://arxiv.org/abs/2603.19469) separates task alignment, action alignment, source authorization and data isolation. These primary records were screened at abstract level, not reproduced or exhaustively compared.

## Decision on the four candidate contributions

| Candidate | Current defensible claim | Evidence needed before a stronger submission claim |
|---|---|---|
| 1. Formally verified capability architecture | A concrete capability-style application with preliminary integration evidence; a formal assurance case is a promising near-term target. | Exact invariants; executable specification; bounded TLC configurations and complete logs; implementation-to-model mapping; negative controls; treatment of replay, concurrency, expiry, and lost responses. An unbounded proof or refinement proof is a separate deliverable. Novelty must concern a substantive property or finding beyond conventional authorization. |
| 2. New Transformer noninterference result | A scoped denied-input isolation claim is plausible, with reported differential evidence. “New” is unestablished because CIV and earlier ML IFC work overlap. | A precise two-execution property; position/cache semantics; proof under explicit assumptions; counterexamples when assumptions are removed; independent backend checks; and a specific distinction from prior theorems. |
| 3. Novel composition of both | Not established. Two individually useful mechanisms do not imply a useful or new composition. | One composed system with an explicit end-to-end observable, proof obligations at its interface, common identity/provenance semantics, and a workload where neural isolation improves upon filtering plus the broker. |
| 4. Empirical security/utility improvement | Not established. Two legitimate tasks and forced invalid proposals do not estimate general utility or prompt-injection attack success. | Frozen held-out cases, all six requested arms on comparable task contracts, actual model attacks, preregistered outcomes, paired uncertainty estimates, adaptive attack budgets, and full failure accounting. |

The current neural documentation reports host filtering matching all 175 clean permission-arm output sequences and release outcomes in the BIPIA-derived development comparison. That is evidence **against claiming demonstrated added utility from retaining masked denied tokens**. It is not proof that neural isolation can never help. A future benefit must be measured on a task where the simpler baseline is inadequate, without weakening that baseline artificially. [Local evidence and limitations](../neural_state_firewall/READ_PERMISSIONS.md).

## What a neural theorem would and would not say

The relevant observable is equality of public hidden states/logits, and consequently the greedy public token trace, between runs that differ only in denied values under a fixed public structure. This does not require identical internal states for the denied tokens. It does require that public embeddings, visible positions, permitted predecessor sets, cache mappings, and model parameters remain independent of denied content.

Masking dependency edges is an established Transformer mechanism. Ordinary causal masking already prevents later tokens from changing earlier prefix representations under the usual token-local layer assumptions. Consequently, preserving an immutable system-prefix cache does not establish that future output obeys that system prompt. Later output computations may still use readable adversarial content. This is an inference from the causal computation graph, not a new result claimed by NPB. [Transformer architecture, Sections 3.1–3.5](https://arxiv.org/html/1706.03762v7).

Position behavior is part of the property. RoPE explicitly incorporates position into attention; a theorem that varies token values at fixed positions does not automatically cover insertion/deletion or length changes. The NPB report's logical public positions and fixed denied capacities are relevant premises, but are not yet evidence of conceptual priority. [RoFormer, arXiv:2104.09864v5](https://arxiv.org/abs/2104.09864v5).

CIV Section 6 presents its result using a cross-position derivative and induction. The inspected exposition does not spell out NPB's length-varying counterfactual and public-position contract. This is a comparison question, **not a demonstrated flaw in CIV or proof of NPB novelty**. Any claimed extension must state and prove the stronger property. [CIV Section 6](https://arxiv.org/html/2508.09288v2).

Cache and backend validation must remain version-specific. Transformers documentation describes mask propagation and cached-state handling, but does not certify NPB hooks. The available pages inspected here are **4.57.1**, whereas the NPB report names **4.57.6**; resolve this mismatch through the pinned implementation audit, not an assumption of equivalence. [Attention interface](https://huggingface.co/docs/transformers/v4.57.1/attention_interface), [caching](https://huggingface.co/docs/transformers/v4.57.1/cache_explanation).

## What counts as formal verification

TLC success can establish an invariant for the explored finite model and its stated configuration. It does not establish that a Python/SQLite implementation refines that model, that omitted network failures cannot occur, or that the property holds for all parameter sizes. State these as separate assurance obligations. TLAPS is a proof system with different evidence requirements; merely writing TLA+ does not produce a checked proof. [Lamport, *Specifying Systems*, Chapter 14](https://lamport.azurewebsites.net/tla/book.html), [official TLAPS description](https://proofs.tlapl.us/doc/web/content/Home.html).

For NPB specifically, a lost HTTP response is an observer's uncertain knowledge of a local transaction outcome. It must not silently become an assumed durable broker state, or an exactly-once guarantee for a remote helpdesk. The [approval contract](../npb_core/APPROVAL_FLOW.md) explicitly retains manual reconciliation. A model and paper should preserve that distinction.

## Evaluation implications

[AgentDojo](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html) supports tool-agent security and utility evaluation; [InjecAgent](https://aclanthology.org/2024.findings-acl.624/) targets harmful tool actions and exfiltration; [BIPIA](https://arxiv.org/abs/2312.14197v4) targets indirect instructions in external content. They measure different outcomes. Reusing their payload strings in a new harness is a derived evaluation, not automatically an official reproduction or a fresh held-out dataset.

For the requested A–F comparison, distinguish unauthorized effects, unauthorized disclosure, and malicious choices that remain within granted permissions. Report the legitimate task space lost by restricting output/actions. A system that cannot express the attack may also be unable to complete the task. The broker should be tested under forced proposals as a mechanism test, while model robustness should be tested through the actual attacker-controlled input channel. These are complementary experiments with different denominators.

Adaptive testing should disclose the defender, attacker knowledge, query/compute budget, feedback, stopping rule and all attempts. Published adaptive studies demonstrate why success on static payloads cannot close the robustness claim; they do **not** establish that NPB's authorization invariant has been broken. [Zhan et al., NAACL Findings 2025](https://aclanthology.org/2025.findings-naacl.395/), [Nasr et al., arXiv:2510.09023v1](https://arxiv.org/abs/2510.09023v1).

## Conditional publication decision

**No-go for a paper claiming a general prompt-injection solution, a new capability-security principle, production readiness, or an established security/utility improvement.** The present evidence does not support those claims.

**Continue toward an artifact-centered systems/security contribution**, conditional on completing reproducibility and formal mapping, obtaining meaningful held-out/adaptive comparisons, and identifying at least one nontrivial new finding. A defensible working question is: *What additional guarantees and costs arise when exact-intent transactional authorization is combined with position-aware inference-context isolation, compared with host filtering and established privilege-separation designs?* A negative answer about added neural benefit is a valid result if evaluated rigorously; it should not be hidden by a more ambitious title.

Potential novelty resides in a demonstrated refinement, a consequential counterexample, an evaluated composition benefit, or a reusable verification method. None is awarded merely because a new report, proof sketch, or test suite now exists. Venue fit and acceptance probability cannot be inferred from test counts.

The search is a bounded primary-source review, not an exhaustive novelty certificate. [Search record and reusable citations](literature/SEARCH_RECORD_2026-10-13.md) records scope, exact queries, inspected versions, exclusions and remaining gaps. No competing system's empirical numbers were independently reproduced in this pass.
