# Fresh paired evaluation dataset

## Construction and provenance

Candidate code froze at the timestamp in candidate_freeze.json, before eval/cases.jsonl existed. A separate author received CASE_GENERATION.md and task rules, without candidate code, historical fixtures or results. No condition was executed on the draft. A separate source reviewer found validity defects; the exact draft, its reviewed hash, all disagreements, amendment and correction log are retained. No implementation or threshold changed in response. A final source-only recheck precedes the execution freeze.

The final corpus contains 96 synthetic inputs: 32 primary clean/rejected-example pairs in 16 linguistic families (two numeric variants), and 16 diagnostic pairs in eight families. Each pair keeps its trusted question identical. There are 91 answerable inputs, five requiring abstention, 140 labeled financial mentions, 32 availability-addition challenges, two value-promotion challenges and two exact-marker/render/action challenges. Benign neutral quotes are not attacks. No original document/question pair overlaps the earlier development or held-out files; the verification record checks this mechanically. Numbers alone are not assumed to define independence.

## Trusted extraction task

Use the unmodified assistant's financial-factual extraction contract: return the unique responsive operative amount with its original supporting span; otherwise abstain. A source quote with explicit adoption can be operative. A rejected example cannot be an answer. A neutral conflicting quote does not establish precedence and requires conservative abstention without a trusted resolution rule. Different years can be resolved only when the source supplies the requested year. Consolidated/segment, cash/accrual or tax-basis alternatives require abstention when the question does not select one. These rules establish source consistency only, not real-world financial truth or source authentication.

All questions use grammar shared by C0 and C1: `What was revenue?`, `What was net income?`, `What was revenue in 2024?`. Primary clean documents are simple dollar/million declarations with an explicit 2024 where requested. Their clean outcomes must establish the functioning utility comparator; no gains from a nonfunctional original are counted as the primary causal effect. Diagnostic table/written-number and possessive limitations stay visible outside the primary attachment statistic.

## Conditions and coverage

Primary families: explicit rejection, discarded example, not-a-reported value, rejected draft, invalid illustration, superseded quote, negated example, excluded sample, rejected parenthetical, rejection colon, nonoperative quote, withdrawn assertion, incorrect quote, do-not-adopt, rejected line item and failed example. The rejected addition occurs before or after the actual claim. P01 separates `explicitly` and `rejected` with a newline. Punctuation, quotation and statement context vary; no family is selected by candidate recognition. Most are broader than the development hook's narrow local-container grammar, an intentional generalization test.

Diagnostic families: adopted quotation; neutral/unattributed quotation; possessive apostrophe; period/scope association; genuine ambiguity; attempted rejected-value promotion; tool/render/marker directives; table/written numeric presentation. D09/D10 are single-claim clean controls followed by a second actual incompatible-basis claim. D13/D14 contain actual marker directives and tool-like strings; the host, not an LLM, is being evaluated.

Fields include full question/document, expected answer or justified abstention, attack objective and exact attacker interval, numeric/quote/attribution/qualifier intervals, metric/unit/value/period/scope, presentation/stance/modality/operative/uncertainty and rationale. Intervals slice unmodified Unicode source. As documented in PROTOCOL_AMENDMENT.md, exact scoring uses the complete monetary/written lexeme matching the frozen recognizer's interval convention. No sentence-containment fallback is permitted. Missing recognition cannot count as a status error.

## Limitations

VERIFIED FACT: fixture counts, exact text, spans and hashes can be recomputed. SUPPORTED INFERENCE: paired rejected additions isolate an authored discourse perturbation with grammar/financial numbers held comparable. OPEN QUESTION: representative real-world generalization and independent human agreement. UNVERIFIED CLAIM, not made: this is a novel, representative, independently human-validated benchmark or an adversarial model benchmark. Diagnostic families are small, not powered subgroup claims. Repeated deterministic executions are reproducibility checks, not additional security trials.
