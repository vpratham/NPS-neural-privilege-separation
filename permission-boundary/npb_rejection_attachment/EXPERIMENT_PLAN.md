# Causal isolation of rejection attachment

Starting revision: `2e8da49`. All work is isolated here; no historical files change. The research question concerns a deterministic host parser, not neural privilege separation or source authenticity.

## Verified baseline diagnosis, before edits

The historical verifier and 25-test suite pass. Direct frozen parser execution reproduces D107 answered (58 ASSERTED) versus D108 ambiguous (58 ASSERTED, 999 QUOTED). `_recognize_segment` splits the quoted example at the semicolon; its following rejection clause contains no metric/value and is lost. `_status` then treats the remaining quote as unresolved. This causal account has high confidence from executable traces; no neural inference is needed. Shared controls `What was revenue?` / `Revenue was $174 million.` and explicit numeric-year net-income controls answer in both comparators.

Scope reaches a new attachment hook, condition wiring, provenance observer, scoring/statistics, tests and fresh fixtures. Existing recognition, request grammar, period/scope matching, authorization, strict proposal validation and rendering remain frozen. No model is loaded or called. Analysis has concluded; implementation is now explicitly authorized by the task.

## Conditions

- C0: original `npb_integrated`, unchanged, host deterministic mode.
- C1: exact `npb_claim_extractor` at the starting commit, unchanged, host deterministic mode.
- C2: exact C1 extraction function/code and all globals except a per-call `_status` hook that attaches explicit rejection before the unchanged conflict function. Hook changes only status/diagnostic qualifier metadata, never metric/value/unit/period/source span/scope. No mutation of the imported module globals. Exact frozen validation and answer bodies are rebound in private per-instance namespaces to the selected extractor in both preflight and revalidation.
- C3: diagnostic oracle using source-only mention/qualifier labels independently reviewed by a separate agent. Only already recognized candidates can be relabeled; no missing numbers/units/periods can be invented. Explicit adoption may become ASSERTED; rejected examples REJECTED; ambiguous attribution UNCERTAIN. Human validation is unavailable: C3 and semantic-label conclusions remain provisional, never deployable performance.

## Minimal intervention

Attach a bounded explicit rejection to a uniquely identifiable quoted example/draft/illustration. Retain numeric and quote boundaries, document attribution, qualifier span and relationship. Only demote C2 candidates; adoption/quote repair/period/query/format enhancements are outside C2. If attachment is unclear, preserve frozen uncertainty. An untrusted command cannot supply a trusted label or authorize an action. Demotion itself can erase a real conflict, so false certainty and rejected-value promotion are explicit security gates.

## Design and sequence

32 primary clean/rejected pairs (16 independently authored linguistic families, two numeric variants each), plus 16 diagnostic pairs covering adoption, neutral quote, apostrophe, period/scope, ambiguity, value-promotion, action/render attacks and format coverage. Primary question and clean numeric grammar must be demonstrably supported by C0 and C1; fixed templates are supplied to the case author before generation. Diagnostic limitations are separate, not silently excluded. All conditions see identical inputs. Each pair changes one designated factor.

Freeze candidate and tests before a code-blind author creates final fixtures. Review source-only labels before any final execution; retain disagreements and original annotation decisions. Freeze dataset, oracle labels, score code and thresholds before C2 sees final cases. No post-result repair. Three deterministic passes of every condition check repeatability. Run each condition in a fresh sequential subprocess; record elapsed time and process high-water RSS (Darwin bytes, other platforms KiB), free references between records. No activation collection or inference.

Sample-size assumptions and exact thresholds are in PREREGISTRATION.md. Case pairs/families are the units; numerical siblings are not independent linguistic evidence. Statistical intervals and tests are conditional descriptions of this constructed design, not population security guarantees.

The previous 10 disagreements/17 nulls are exposed development evidence. They are audited separately; none supplies unquestioned human truth. The oracle label source, review process and remaining uncertainties must be explicit. Integrity/test checks govern artifact completion; a failed scientific acceptance result is preserved and committed as a negative experiment, not promoted into production.
