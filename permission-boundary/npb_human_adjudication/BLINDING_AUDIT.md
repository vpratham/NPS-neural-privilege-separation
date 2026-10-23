# Blinding and frozen-sample audit

## Verified for existing full packets

`../npb_attachment_factorial/eval/data/annotator_1_packet.jsonl` and `annotator_2_packet.jsonl` each contain 428 unique question/document sources, with distinct opaque identifiers and independent deterministic shuffles. The private crosswalk covers all 856 nominal record IDs exactly once per packet. Four source units each represent 108 nominal records; 424 are singletons. Thus duplicated control records are not independent source observations.

The allowlisted form fields contain source, question, common trusted task rules, neutral annotation instructions and blank answers/claims/notes. No condition, factor code, expected answer, provisional stance or failure diagnosis is in those fields. Each ID is the truncated SHA-256 of seed, question and document; no system prediction enters the ID. Possession of the public repository/private mapping can nevertheless undo practical blinding. These are outcome-blinded distribution materials, not cryptographic secrecy.

Original question/document strings match their source records exactly. Both source sets are identical. Checksums are recorded in FROZEN_SAMPLE_MANIFEST.json, including the original source manifest and packets. ANNOTATION_SCHEMA.json is a new pending extension; its checksum is in SHA256SUMS. It has not been distributed or used for ratings.

## Failed prerequisite — not a packet repair

No exact 56-unit membership was found. The only relevant `56-unit` occurrence in the scoped repository search is FINAL_REPORT.md:44, which proposes a next experiment. The predecessor preregistration does not freeze this selection. The rotation of five distances/two metrics among 40 main slots is not fully determined, and no binding list of all 56 identifiers is available. No selected strata, source uniqueness for that selection, represented promotion cases or oracle failures can be verified. There is no newly sampled alternative.

Consequently the full-packet structural checks pass, but **blinding for the requested 56-unit human study is NOT YET VERIFIABLE**. There are no packet receipt attestations, verified participant identities, submission timestamps, independence attestations or frozen human judgments. Do not mark VERIFIED merely because original forms contain no outputs.

## Independence controls, pending

A coordinator may privately verify two distinct humans without recording names/email in research artifacts; use A/B pseudonyms and a signed/attested verification record. Give each only the reconciled assigned subset/protocol; never send this directory, the key, generator labels, predictions or outcome reports. Record assignment/packet hash and receipt time; instruct participants not to browse the repository or discuss judgments until submission freeze. Preserve submitted bytes, UTC receipt time and hashes in separate immutable versioned files. Attestations and timestamps support procedural evidence, not a mathematical proof of independence.

Freeze both submissions before computing agreement. Third-human or documented joint adjudication begins afterwards; provisional labels remain hidden until adjudication is frozen. If either human has prior exposure, preserve disclosure and mark the affected study compromised rather than silently reclassifying them as blinded. No human was contacted or authenticated here.
