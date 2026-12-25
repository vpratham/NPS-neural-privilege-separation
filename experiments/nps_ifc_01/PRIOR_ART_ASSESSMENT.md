# Bounded prior-art assessment

Sources checked on 2026-12-23. This assessment identifies established concepts;
it makes no claim about IFC-01 execution results or priority of invention.

| Topic | Verified prior work | Consequence for interpreting CNEG |
|---|---|---|
| Information-flow control and noninterference | Sabelfeld and Myers, [Language-Based Information-Flow Security](https://www.cs.cornell.edu/andru/papers/jsac/sm-jsac03.pdf), 2003, surveys semantic security policies and program analyses enforcing them, including explicit and implicit flows. | Preventing a prohibited source from influencing an output is an established security objective. A topological dependency argument is an application of existing reasoning, not evidence of a new neural property. |
| Runtime dependency labels | LLVM's [DataFlowSanitizer design](https://clang.llvm.org/docs/DataFlowSanitizerDesign.html) describes labels attached to runtime data and propagation by label union. | Conservative source-label propagation through tensor operations belongs to the dynamic taint/provenance family. Tensor operands do not by themselves make this mechanism novel. |
| Capabilities | Cambridge's [CHERI FAQ](https://www.cl.cam.ac.uk/research/security/ctsrd/cheri/cheri-faq.html) describes capabilities as unforgeable authority carrying object references and permissions. | Source, destination, subject and operation scopes instantiate established capability principles. A Python registry does not inherit CHERI's hardware guarantees. |
| Controlled release | Sabelfeld and Sands, [Declassification: Dimensions and Principles](https://journals.sagepub.com/doi/abs/10.3233/JCS-2009-0352), 2009, distinguishes what, who, where and when information may be released. | A typed projection or authorized transfer does not establish semantic confidentiality or justify erasing dependency labels. IFC-01's exclusion of general declassification is a scope restriction. |
| CaMeL | [Defeating Prompt Injections by Design, v2](https://arxiv.org/abs/2503.18813v2), revised 2025-06-24, separates control/data flows from trusted queries and uses capability policies at tool calls. | Conventional isolated control/data processing and capability enforcement already appear in LLM system security. CNEG needs an incremental comparison against an equally capable conventional reference. |
| ASIDE | [Architectural Separation of Instructions and Data in Language Models, v4](https://arxiv.org/abs/2503.10566v4), revised 2026-02-09, applies an orthogonal transformation to data-token embeddings and evaluates instruction-tuned models. | ASIDE concerns learned instruction/data discrimination in a model. Deterministic tensor dependency enforcement is a different mechanism; these systems are not interchangeable baselines. |
| StruQ | [Defending Against Prompt Injection with Structured Queries, v2](https://arxiv.org/abs/2402.06363v2), revised 2024-09-25, combines a structured prompt/data frontend with specially trained language models. | Structured input separation and training to respect it are established. An IFC runtime without language-model training cannot claim to reproduce StruQ. |

The candidate contribution is therefore an execution-engineering result:
whether an explicit capability-constrained graph achieves a property or
efficiency advantage beyond an optimized conventional pipeline with the same
policies, mathematical operations, provenance, reuse, and revocation behavior.
Any advantage that disappears when the conventional baseline receives the
same ordinary optimization supports no incremental architectural claim.

No sources above establish that a Python/PyTorch implementation is formally
verified. Finite mutation tests can expose enforcement defects but cannot
prove universal noninterference, side-channel resistance, or correctness of
the underlying interpreter and tensor libraries. This is a bounded assessment,
not an exhaustive novelty search. The declassification source was verified
through its publisher abstract; the LLVM document is a current, unpinned
design page rather than a claim about a particular LLVM release.
