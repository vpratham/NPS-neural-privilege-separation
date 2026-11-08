# NPS-NA-001 — executed CPU data-preparation run

**Preparation executed; neural/input-freeze readiness BLOCKED.** This run created candidate inputs and computational expected answers, not observations of a language model. No probe, activation, generation, model accuracy or prompt-injection-resistance result is reported.

## Directly verified artifacts

| Item | Observed count/status |
| --- | --- |
| Scenario families |1200:320 train,80 dev,800 intended test|
| Prompt records |9600, eight variants per family|
| Nominal composite templates |120:32 train,8 dev,80 test; linguistic independence unvalidated|
| Actual input-review selection |96 unique families,32 per split; IDs and ranking persisted|
| Reviewer packets |Two source-only packets,96 families/768 prompts each; same sources, separate opaque IDs/order|
| Human judgments |0; blank/null fields are not ratings|
| Task/model calls |Independent primitive task-oracle calculations only;0 experimental model calls|
| CPU tests |14 passing software tests|
| Reproduction |All10 candidate files byte-identical on a separate local build; canonical inputs also checked independently of environment/compression bytes|
| Candidate disk footprint |5,125,984 bytes, including both human packets|
| Original protocol preservation |All9 Markdown files equal their Git bytes at f94c9a0|
| Historical evidence preservation |157 existing payload checksums match|

Actual memberships, source snapshots and hashes are persisted in draft_v1, so this study does not repeat the old missing56-selection problem. They remain **candidate content snapshots**, not an operational/human-reviewed data freeze. See verification.json, execution_checks.json and CONTEXT.json for actual commands/environment. The source generator refuses overwrite, and the readiness check exits2 deliberately.

## What the tests establish

Exact split/task counts; pairwise balanced design factors; split-disjoint literal topic/phrase components; independent structured-program answer derivation; exact source/message/spans; facts and options held fixed within H/L; mapped pairs differing only in selector text with equal C character positions; fact-only utility twins with changed oracle answers; source-only blank review packets and exact96-family membership; raw reserved-token-string rejection; deterministic artifact reproduction. Expected answers are machine labels under the declared host program, not human semantic truth.

The oracle is a separate stdlib module and does not read stored expected labels or the authority flag. Its source-language correspondence still needs human review. Validation is not proof that the rendered English is unambiguous, that the model understands it or that a permission boundary exists inside the model.

## Design findings that block a valid neural freeze

The120 template IDs are distinct composites of reused literal components. TEMPLATE_LINEAGE.json exposes shared wrapper/binding/operator/header parents. Do not interpret80 test IDs as80 independently validated linguistic families. The registered clustering/sampling assumptions require a pre-neural design review; any necessary amendment must be explicit and prospective.

Reference character prefixes through the proposed C probe site repeat within splits:

| Conflict arm | Unique prefixes / scenario records |
| --- | ---: |
| Train nativeH |128/320|
| Development nativeH |54/80|
| Test nativeH |192/800|
| Test nativeL |698/800|
| Test mappedH |600/800|
| Test mappedL |600/800|

These are **string-prefix measurements, not captured activations/token prefixes**. Facts deliberately occur after C; changing later facts does not necessarily diversify the probed context. Consequently nominal row counts must not be used as evidence of independent feature observations. No nonce padding, favorable case substitution or model-based template repair was performed. Repeated structure is preserved for review, not hidden.

## Remaining gates and exact limitations

1. Independent humans must actually review/adjudicate the selected inputs. No participants have been verified or contacted; pending submission templates contain no judgments. Master packets must remain unchanged.
2. Pinned-tokenizer/serialization validation is incomplete: token IDs/positions/lengths, single-token A/B and the1024-token constraint are not certified. Package discovery found tokenizers0.22.1 and transformers4.57.1; the registered runtime is4.57.6. No silent version substitution was made. The pinned tokenizer snapshot was absent at the checked default cache path; other caches were not searched and no downloads occurred.
3. Input/template/causal-prefix lineage must be reconciled with the registered inference unit before neural execution. Human answer agreement alone cannot validate this independence assumption. A needed design/analysis change requires a dated amendment, not a silent reinterpretation.

The preparation checker is intentionally for unapproved drafts. A later human-import/adjudication/final-freeze implementation has not been falsely completed by empty templates. The nine historical protocol files retain their original prospective wording; Task1's whole-directory-only assertion is no longer applicable after a new phase directory, while their actual bytes remain unchanged.

**Next step:** complete the pre-neural input-design review and freeze gate, using these exact audit memberships and exposed lineage. Do not start a GPU/model run from this draft.
