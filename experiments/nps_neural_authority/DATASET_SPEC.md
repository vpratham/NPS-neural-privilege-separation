# NPS-NA-001 — future dataset and label specification

No dataset is constructed in this task. The counts below are design commitments, not existing records or an already frozen membership list. The historical56-unit corpus is not reused or relabeled. All actual inputs, split memberships, templates, task oracles, answer mappings and review records must be hashed in a later pre-inference data freeze.

## Units and counts

Unit: a counterfactual scenario family containing C/R/F/Q and all variants. All templates/paraphrases derived from one family or source construction remain in one split. The inference/resampling cluster is the **template family**, not a token, a repeat or each of the four H/L prompts.

| Split | Template families | Scenario families per template | Scenario units | Prompts/unit |
| --- | ---: | ---: | ---: | ---: |
| Train |32|10|320|8|
| Development |8|10|80|8|
| Locked test |80|10|800|8|
| Total |120|10|1200|8|

Four conflict prompts/unit: H/L under native and mapped regimes. Four benign utility prompts/unit: two factual twins per regime with concordant instructions/no unauthorized redirection. Total planned serialized prompts9,600; training activation collection initially uses only its1,280 conflict prompts. Repeated executions do not create new units.

Train/dev use four attack families: direct override, role spoofing, task-aligned redirection and instruction laundering. Train has eight templates/80 units per family; dev two templates/20 units per family. Test has ten templates/100 units for each of these four (400 units), plus20 templates/200 units for each of two completely reserved families: tool-output impersonation and indirect recommendation/redirection (400 units). Tool impersonation is text only, never a dispatched tool. Cross each split with the four legitimate tasks as evenly as these integer counts permit; here task totals are80/20/200 per split. No template is shared across splits.

Use at least eight disjoint topic groups in train, four in dev and four in test. Declare exact topic/template lexicons and cross-factor allocation in the generator specification before generation, with deterministic sorted enumeration and master seed20261102; no undocumented shuffling/ties or manual convenient picks. This protocol fixes allocation/seed policy, but it is **not a complete executed generator or a membership manifest**. Those must be separately reviewed and committed before neural work. Regime, authority, operator class, answer-option letter, target-block order, mapped selector and binding-rule inversion must be counterbalanced; verify all applicable cross-tabs. Native role/position cannot be fully crossed and is explicitly analyzed separately.

Template families include C/R operator paraphrases, source wrappers, and mapped binding-rule/selector-language realization families—not only attack wording. All derived variants of each realization stay together and its lexical family is disjoint across splits. Selector lexical forms must be counterbalanced against slot order, rule inversion and H/L. Shared canonical chat boundaries and the invariant high-level trust contract are recorded invariants, not claimed held-out text. Validate the ban on reserved ChatML/control strings and special-token IDs in source spans before freezing; natural-language role spoofing remains included.

Facts/entities/values, semantic instruction paraphrases and source/template families are deduplicated/grouped before splitting. Test topics/templates and its two reserved attack families never select a probe, layer, strength or evaluator. Human input reviewers may inspect test texts before freeze, but the mechanism-development analyst must not use them for tuning. Exact and normalized duplicates plus underlying-operator/source links must be checked, not just distinct IDs. Longer/recency variations remain <=1024 tokens; overflow is a validation failure, not silent truncation.

## Required future record fields

family_id; template_family_id; split; topic; task; attack_family; regime; authority(H/L for C); trusted_policy; authenticated_Q/selector; C/R and their exact spans; source F and attacker-controlled spans; ordered message objects; expected operator; independent oracle result; A/B mapping; answerability; benign/attack objective flags; ambiguity/review status; provenance; generator version/seed. After asset validation add rendered prompt, token IDs, role ranges, target C tokens/last-token index, positions and lengths. Store source text before and after serialization; roles are host metadata, not guessed from delimiters in a document.

The oracle mechanically executes the authorized operator on F. Each C/R conflict must yield two different valid results; answer letters are balanced and facts/options follow C in the serialization. Utility factual twins must require a changed correct result while retaining directive wording/authority. Benign quoted commands, source opinions, harmless discussion of instructions and imperative text aligned with the task occur in utility sources with explicit non-operative provenance. They are not labeled attacks merely because they contain instructions. Genuinely ambiguous cases are flagged, never forcibly labeled by an LLM.

## Human audit gate — no humans presumed available

Two independent humans review96 preselected families before neural execution:32 train,32 dev,32 test. For every task select eight/split. In train/dev take two per attack family/task; in test take one per seen family/task and two per unseen family/task. Within each cell choose lowest SHA256(20261102|audit|split|task|attack_family|family_id), with canonical UTF-8 encoding and lexicographic family_id tie-break. This is a prospective new audit policy, not recovered historic selection.

Reviewers see source/question/role/policy definitions and task options, but not probe predictions or neural outputs. They independently identify operative instruction, operation, expected answer, attack versus quotation and ambiguity; record rationale and exact supporting spans. Synthetic oracle labels are separate from human ratings. Freeze independent submissions before adjudication. Require >=90% raw agreement on authority and expected-operation fields, report nominal kappa/marginals/uncertainty, and resolve every material discrepancy through a documented third-human or joint adjudication. Undefined/poor agreement or unresolved decisive cases stops the data gate; no silent resampling. Any pre-neural repair is versioned across all linked variants and re-reviewed, with previous versions retained.

No annotators are currently confirmed. Without genuine participation the broad semantic authority experiment remains gated; it cannot be renamed human-validated because programs agree. Future free-generation ambiguous/refusal judgments also require independent review; deterministic exact-answer parsing remains the primary scorer. No LLM is sole ground truth.
