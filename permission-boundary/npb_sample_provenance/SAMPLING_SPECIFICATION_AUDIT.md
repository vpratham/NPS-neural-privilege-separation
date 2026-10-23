# What the original specification actually fixes

The authentic full-packet generator at066f6d2 `eval/generate.py:241` groups every nominal record by exact `(question, document)`. `main():276` calls it on the full corpus with seeds10601/10602. The seeds shuffle the **entire** list and derive opaque identifiers. There is no56 slice, subsampling output, sample-size parameter or subsequent reduction in this generator.

The original preregistration at066f6d2 `PREREGISTRATION.md:7` distinguishes856 nominal records,428 paired controls/challenges, and deduplicated human question/document units. Coincidentally there are428 pairs and428 unique question/document sources, but those are different observational units. Four repeated simple-source units each represent108 nominal IDs; the remaining424 source units are singletons. Claim-level labels are a third distinct unit.

The best-supported interpretation of the **proposed**56 annotation units is deduplicated question/document sources, inherited from the human-packet protocol. However, FINAL_REPORT.md:44 itself never formally binds “unit” to an identity schema or exact selection manifest. That interpretation is a supported inference, not a recovered56 observational-unit declaration.

| Specification element | Historical evidence |
| --- | --- |
| Intended total | 56 proposed, explicit |
| Main allocation | 40 across five containers, four competing conditions and two wording families |
| Diagnostics | Eight possessive units; eight parenthetical/quoted no-competitor controls |
| Wording-family balance | Explicit proposal |
| Main distance/metric allocation | “rotate distance/metric deterministically”; rotation unspecified |
| Random sampling / manual selection | Neither specified for56 |
| Original candidate population | Full frozen corpus/packets available; exact56 eligibility/unit mapping not bound |
| Selection seed | None documented for56; packet/bootstrap seeds serve other purposes |
| Canonical order and tie-breaking | Not supplied for56 |
| Selected identifiers or output checksum | Not found |
| Historical selector execution log | Not found |

Each main container×competing-condition×wording-family cell has ten possible nominal challenge candidates before a specified rotation: two metrics×five distances. The proposal does not choose one. This observation demonstrates missing parameters without enumerating or selecting replacement memberships. Even if diagnostic eight-plus-eight groups were inferred uniquely, the40-main allocation remains underdetermined. A count/balance constraint is not a deterministic algorithm.
