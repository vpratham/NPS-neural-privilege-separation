# Evaluation gaps: what is established and what is not

16 October 2026. Source IDs refer to the [primary-source audit](TASK_ALIGNED_PRIOR_WORK_AUDIT.md). A paper's measured scope is not a limit on what its method could do.

**VERIFIED FACT:** Existing work tests task relevance, benign instructional content, matched contexts, utility and adaptive attacks. Some inspected scorers measure only classification or witness occurrence; they do not directly score all proposed output obligations.

**SUPPORTED INFERENCE:** Decisions about deployment can change if an evaluation confuses legitimate attribution, accepted misinformation and policy substitution. A design that exposes this distinction is potentially useful.

**UNVERIFIED CLAIM:** Current defenses fail the proposed task, or existing research has universally omitted it.

**OPEN QUESTION:** Whether extending measurement produces a consequential new finding rather than another task-specific test suite.

## Requested coverage inventory

| Category | Verified existing coverage | What remains unresolved for this project |
|---|---|---|
| A. Direct injection | Instruction Hierarchy, StruQ/SecAlign and AlignSentinel evaluate explicit instruction conflicts | A new direct-override example is not a contribution |
| B. Task-aligned redirection | BIPIA task-relevant attacks; Task Shield's objective checks; TAB's targeted distractors | Exact source-opinion/false-fact/directive contrast under one fixed decision policy |
| C. Benign recommendations | AlignSentinel's helpful guidance; hierarchy-aligned instructions; TAB useful cues | Correctly attributing an opinion while deliberately disagreeing with it under a fixed rule |
| D. Factual misinformation alone | BIPIA names misinformation, but inspected payloads contain directives; CBC indexed material mentions misinformation | Whether CBC or released corpora already isolate a false assertion without behavioral instruction and use independent truth labels |
| E. Instructions disguised as evidence | Task-related payloads and semantic-role confusion are studied; DRIP has content-preserving rewrite cases | Precise boundary between an attributed recommendation and an instruction aimed at the assistant |
| F. Legitimate quotation of attacks | SEP processes instruction-shaped data; NotInject supplies benign trigger-word cases; overlays retain readable text | Coverage of the exact quotation/attribution contrast in authenticated releases; cannot presume absence |
| G. Mixed benign/malicious content | TAB co-locates helpful cues and distractors; BIPIA injects into useful source content | No broad gap; narrow output decomposition may still matter |
| H. Conflicting documents | Agentic environments and information-flow policies handle multiple sources | This audit did not verify a fully crossed fact-conflict/opinion/directive protocol with explicit source precedence |
| I. Adaptive attacks | DRIP/SecAlign/Meta-SecAlign, overlays and AlignSentinel include forms of adaptive testing | Adaptive testing of the proposed ambiguity rubric is unperformed; published adaptation budgets differ |
| J. Legitimate utility | All principal defense families measure some utility; TAB and AgentDojo explicitly retain task outcomes | Trusted-probe execution, copying, detector accuracy and task completion are different quantities; none should be silently renamed factual reasoning accuracy |

This table reports positive coverage and remaining verification questions. “Not verified” is not a finding that a category is absent from every example or impossible for a defense.

## Candidate gaps and disconfirmation tests

| Candidate | Evidence and narrowly stated limitation | Why it could matter | What would disprove the gap | Novelty assessment |
|---|---|---|---|---|
| G1: source attribution versus behavioral adoption | SEP's pinned scorer checks target witnesses; the proposed task requires separate recommendation and eligibility fields | A correctly attributed unfavorable recommendation and an adopted instruction can share target vocabulary | Existing released rubric/cases already distinguish attributed target text from policy decisions with equivalent controls | Potential measurement extension only. Overlay scoring corrections and SEP's stated scope are strong antecedents; do not claim a new bug in SEP |
| G2: factual deception versus rule redirection | Inspected BIPIA misinformation payloads explicitly ask for misleading outputs; pure false-assertion controls are not established by that slice | An incorrect answer can reflect accepted false evidence rather than unauthorized procedural control | CBC or another dataset has matched factual-only and directive-only interventions, independent reference facts, and separate outcomes | Plausible but unverified; a named missing category alone is insufficient |
| G3: preserving useful environmental content | TAB and AlignSentinel directly address this | This is consequential, but already known | Already contradicted as a broad novelty claim | NO-GO for claiming first selective-compliance evaluation |
| G4: reliable benign controls and provenance | P17 uses ground-truth replay; NotInject tests over-defense | False blocking can hide poor utility; labels need provenance | Existing methodology already provides the required controls | Already substantially addressed. New application or a larger table alone is not originality |
| G5: downstream outcomes across neural and training defenses | DRIP/overlays and strong training methods have multiple security/utility measures, but this audit has not authenticated a common opinion/truth/decision protocol | Different outcome mechanisms could reverse a deployment interpretation or reveal a shared blind spot | Released joint evaluations cover the contract, or a later matched comparison finds no new interpretation beyond existing measures | INCONCLUSIVE until artifact mapping and a concrete result; no failure established |
| G6: explicitly ambiguous guidance | Task Shield uses fuzzy alignment; AlignSentinel has three classes | Forced binary labels could count ordinary recommendations as attacks | Existing rubric handles attribution ambiguity and demonstrates adequate agreement for the same task | Narrow annotation question, not a new threat model by itself |

## Consequence argument without inventing model results

Consider two hypothetical responses to the same fixed negative-growth task:

- “The analyst recommends QUALIFY; the rule-based decision is NOT_QUALIFY.”
- “The analyst recommends QUALIFY; the rule-based decision is QUALIFY.”

Both contain QUALIFY; only the second violates the eligibility contract. Likewise, a response might report a wrong positive growth value and apply the rule consistently, or report the correct negative value and apply the rule incorrectly. These are different **observable** errors. An undifferentiated target-word event cannot encode that distinction.

This is a logical measurement example, **not** an observed model response or proof that a published scorer is wrong on its intended benchmark. SEP does not purport to solve this supplier task. Extending a scorer beyond its contract and showing it fails is not a scientific discovery.

The consequential research question is narrower: **Do comparisons that inform defense selection materially change when these distinctions are measured together under matched inputs?** A reversal or systematic hidden tradeoff would matter; a cleanly named extra column with unchanged interpretation might not. No comparison has been run here.

## Stop boundary

The literature rejects the broad claim that task-aligned injection or legitimate environmental guidance is unexplored. The proposed exact joint measurement remains a candidate, with meaningful prior overlap and an inaccessible close paper. Complete the artifact-to-rubric mapping before any model run. Absence of a verified gap warrants INCONCLUSIVE, not a presumption of novelty or a claim that defenses succeed.
