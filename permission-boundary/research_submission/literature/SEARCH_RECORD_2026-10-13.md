# Literature search record — 2026-10-13

## Method and limits

Purpose: test four NPB contribution candidates against primary literature, with particular attention to capabilities, information-flow control, typed privilege separation, attention isolation, and evaluation methodology. Technology adoption and repository implementation choices are outside this research record.

Discovery used web search followed by direct publisher/arXiv/author/official-document retrieval. The existing repository bibliography was a discovery aid, not accepted as verified evidence. Full text was inspected selectively for the nearest works, with section locators below. Abstract-only entries are explicitly marked. No commercial citation index, exhaustive forward/backward citation graph, or external implementation reproduction was performed. Search-engine timestamps and summaries were not treated as publication dates. Search hit absence does not establish novelty.

No external code excerpts or moving-branch code claims are used. No copyrighted full papers are redistributed. The record retains bibliographic identifiers and paraphrased relevance; URLs can be revisited independently. Preprint means the inspected source is a preprint; it does not assert that no later venue publication exists.

## Exact discovery queries issued

1. `CaMeL Defeating Prompt Injections Design arxiv 2503.18813`
2. `transformer attention mask noninterference prompt injection privilege separation position encoding`
3. `LLM prompt injection information flow control security monitor tool authorization formal verification`
4. `"transformer" "noninterference" attention security`
5. `"prompt injection" "attention" "mask" "privilege"`
6. `"AgentDojo" arxiv benchmark "InjecAgent" "BIPIA"`
7. `"transformer" "noninterference" attention security arxiv`
8. `"prompt injection" "attention mask" paper`
9. `"prompt injection" "privilege separation" attention`
10. `Saltzer Schroeder protection information computer systems 1975 complete mediation least privilege MIT`
11. `Goguen Meseguer Security Policies Security Models 1982 noninterference paper`
12. `TLA TLC finite model checking not proof official documentation`
13. `site.arxiv.org "The Attacker Moves Second" "Adaptive Attacks"`
14. `site.arxiv.org "attention" "non-interference" "injection"`
15. `site.arxiv.org "prompt" "cache" "separation" security`
16. `site.usenix.org "Prompt Flow Integrity"`
17. `site.arxiv.org "attention masking" "prompt injection"`
18. `site.arxiv.org "noninterference" "transformers"`
19. `site.arxiv.org "non-interference" "LLM" security`
20. `site.usenix.org "Preventing Privilege Escalation" Provos`

Adaptive retrieval followed primary links and searched within texts for `Theorem`, `position`, `cache`, `RoPE`, `types`, `noninterference` and `non-interference`. A missing string is not evidence that a paper lacks the underlying concept. For example, no `RoPE` string was found in the rendered CIV v2 text; no claim about an uninspected implementation follows.

## Verified source register

All links below were retrieved on 2026-10-13. DOI/arXiv identifiers refer to the named work, not an implementation version.

| ID | Bibliographic identity and stable link | Inspected scope / evidentiary role |
|---|---|---|
| S01 | Jerome H. Saltzer and Michael D. Schroeder. *The Protection of Information in Computer Systems*. Proceedings of the IEEE 63(9), 1278–1308, 1975. [Author-hosted paper](https://web.mit.edu/saltzer/www/publications/protection/) | Author-hosted text and [publication list](https://web.mit.edu/saltzer/www/publications/); classical capabilities and protection terminology. |
| S02 | Niels Provos, Markus Friedl and Peter Honeyman. *Preventing Privilege Escalation*. USENIX Security 2003. [Publisher record](https://www.usenix.org/conference/12th-usenix-security-symposium/preventing-privilege-escalation) | Publisher abstract/BibTeX; classical privilege separation. |
| S03 | J. A. Goguen and J. Meseguer. *Security Policies and Security Models*. IEEE S&P 1982, 11–20. DOI: [10.1109/SP.1982.10014](https://doi.org/10.1109/SP.1982.10014). [Original-paper copy](https://www.cs.purdue.edu/homes/ninghui/readings/AccessControl/goguen_meseguer_82.pdf) | Original paper introduction/policy framing. One institutional metadata record displayed a later digitization date; the original conference is 1982. |
| S04 | Fangzhou Wu, Ethan Cecchetti and Chaowei Xiao. *System-Level Defense against Indirect Prompt Injection Attacks: An Information Flow Control Perspective*. [arXiv:2409.19091v2](https://arxiv.org/html/2409.19091v2), revised 2024-10-10 | Sections 6 and 9: trace non-compromise and model-level non-goals. v1 was initially opened; v2 was subsequently retrieved. |
| S05 | Edoardo Debenedetti et al. *Defeating Prompt Injections by Design*. [arXiv:2503.18813v1](https://arxiv.org/html/2503.18813v1), 2025-03-24 | Design, threat model, capabilities and limitations. “CaMeL” is the system name. Reported results are authors' claims, not replicated NPB results. |
| S06 | Manuel Costa et al. *Securing AI Agents with Information-Flow Control*. [arXiv:2505.23643v2](https://arxiv.org/html/2505.23643v2), revised 2025-09-03 | Sections 4.4–5: integrity noninterference, explicit secrecy, selective hiding and constrained inspection. “Fides” is the planner. |
| S07 | Dennis Jacob, Emad Alghamdi, Zhanhao Hu, Basel Alomair and David Wagner. *Preventing Prompt Injection with Type-Directed Privilege Separation*. [arXiv:2509.25926v2](https://arxiv.org/html/2509.25926v2), revised 2026-05-08 | Introduction, threat model and curated-type design; closest typed-interface overlap. |
| S08 | Aayush Gupta. *Can AI Keep a Secret? Contextual Integrity Verification: A Provable Security Architecture for LLMs*. [arXiv:2508.09288v2](https://arxiv.org/html/2508.09288v2), revised 2025-08-18 | Sections 4–6: hard masks, cache trust, theorem and assumptions. Primary preprint; empirical claims not independently checked. |
| S09 | Trishita Tiwari et al. *Information Flow Control in Machine Learning through Modular Model Architecture*. USENIX Security 2024. [Publisher PDF](https://www.usenix.org/system/files/usenixsecurity24-tiwari.pdf) | Abstract/introduction: training-domain isolation via expert modules. Relevant predecessor, not the same inference-context threat model. |
| S10 | Juhee Kim, Woohyuk Choi and Byoungyoung Lee. *Prompt Flow Integrity to Prevent Privilege Escalation in LLM Agents*. [arXiv:2503.15547v2](https://arxiv.org/abs/2503.15547v2), revised 2025-04-21 | Primary abstract and metadata only; implementation comparison pending. |
| S11 | Ashish Vaswani et al. *Attention Is All You Need*. [arXiv:1706.03762v7](https://arxiv.org/html/1706.03762v7), original 2017, inspected revision 2023-08-02 | Sections 3.1–3.5: causal mask, position-wise layers, positional inputs. Architectural premise, not an NPB certificate. |
| S12 | Jianlin Su et al. *RoFormer: Enhanced Transformer with Rotary Position Embedding*. [arXiv:2104.09864v5](https://arxiv.org/abs/2104.09864v5), revised 2023-11-08 | Primary abstract/metadata; position dependence in attention. Full NPB-specific positional proof remains a separate task. |
| S13 | Edoardo Debenedetti et al. *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*. NeurIPS 37, Datasets and Benchmarks, 2024. DOI: 10.52202/079017-2636. [Publisher record](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html) | Primary abstract/metadata; tool-agent evaluation and adaptive environment. |
| S14 | Qiusi Zhan, Zhixiang Liang, Zifan Ying and Daniel Kang. *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents*. Findings of ACL 2024, 10471–10506. DOI: 10.18653/v1/2024.findings-acl.624. [Publisher record](https://aclanthology.org/2024.findings-acl.624/) | Primary abstract/metadata; tool-action and exfiltration test scope. |
| S15 | Jingwei Yi et al. *Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models*. [arXiv:2312.14197v4](https://arxiv.org/abs/2312.14197v4), 2025-01-27; KDD 2025, DOI: 10.1145/3690624.3709179 | Primary abstract and linked venue/DOI; BIPIA's external-content attack scope. |
| S16 | Qiusi Zhan, Richard Fang, Henil Shalin Panchal and Daniel Kang. *Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents*. Findings of NAACL 2025, 7116–7132. DOI: 10.18653/v1/2025.findings-naacl.395. [Publisher record](https://aclanthology.org/2025.findings-naacl.395/) | Primary publisher record; reason to test defense-aware attackers. |
| S17 | Milad Nasr et al. *The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against Llm Jailbreaks and Prompt Injections*. [arXiv:2510.09023v1](https://arxiv.org/abs/2510.09023v1), 2025-10-10 | Primary abstract/metadata. No inference that all defenses, or NPB, were broken. |
| S18 | Sizhe Chen, Julien Piet, Chawin Sitawarin and David Wagner. *StruQ: Defending Against Prompt Injection with Structured Queries*. USENIX Security 2025. [Publisher record](https://www.usenix.org/conference/usenixsecurity25/presentation/chen-sizhe) | Primary publisher screening; structured-query/model-training comparator, distinct from a host authorizer. |
| S19 | Zhanhao Hu et al. *Twin Agent: Context Residual Compression for Privilege Separated Agents*. [arXiv:2607.19595](https://arxiv.org/abs/2607.19595), submitted 2026-07-21 | Primary abstract screening only; restricted communication between separated agents. |
| S20 | Kristina Nikolić et al. *Untrusted Content Masking for Web Agents with Security Guarantees*. [arXiv:2607.05277](https://arxiv.org/abs/2607.05277), submitted 2026-07-06 | Primary abstract screening only; web-content redaction and sandboxed interaction. |
| S21 | *A Framework for Formalizing LLM Agent Security*. [arXiv:2603.19469](https://arxiv.org/abs/2603.19469) | Primary abstract screening only; distinguishes four security properties. Full comparison pending. |
| D01 | Leslie Lamport. *Specifying Systems: The TLA+ Language and Tools for Hardware and Software Engineers*, 2002. [Author's book page](https://lamport.azurewebsites.net/tla/book.html) | Official book listing, including Chapter 14 (TLC); the legacy `/tla/tlc.html` returned an obsolete-URL page and was not used as substantive evidence. |
| D02 | [Official TLA+ Proof System site](https://proofs.tlapl.us/doc/web/content/Home.html) | Tool documentation; distinguishes checked proofs from ordinary model-checker runs. |
| D03 | Hugging Face Transformers [4.57.1 attention interface](https://huggingface.co/docs/transformers/v4.57.1/attention_interface) and [4.57.1 caching](https://huggingface.co/docs/transformers/v4.57.1/cache_explanation) | Official versioned documentation; mismatch with NPB's reported 4.57.6 requires source-level validation. |

## Exclusions and gaps

- Blogs, Reddit, paper aggregators, commercial gateway claims and unreviewed GitHub descriptions helped discover leads but are not used to establish scientific novelty or quantitative performance.
- Fábrega et al., *Mitigating Injection Attacks against E2EE Applications via View-Based Partitioning*, USENIX Security 2025 ([publisher paper](https://www.usenix.org/system/files/usenixsecurity25-fabrega-partitioning.pdf)), was inspected and excluded from direct prompt-injection comparison: it concerns encrypted application backups and compression channels. It may be relevant methodological background; “injection” alone does not imply the same problem.
- No broad claim was based on the failed search for a specific attention/position phrase. Priority for the exact NPB theorem remains unresolved.
- CaMeL/Fides/type-directed/CIV artifacts were not reproduced or audited at pinned commits here. Comparisons concern inspected papers, not verified properties of every released implementation.
- Remaining: latest-version/venue checks immediately before submission; focused citation tracing from the four nearest papers; full-text review of the 2026 screened leads; measured apples-to-apples baselines; and a theorem/assumption table checked by the implementation and formal-verification lanes.

## Handoff conclusion

The generic architectural ideas have substantial prior art. A concrete formal refinement, discovered failure mode, controlled negative result, or measured composition advantage could still support a contribution. The evidence currently establishes a research direction, not novelty or publication readiness.
