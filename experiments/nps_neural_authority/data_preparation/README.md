# NPS-NA-001 — data preparation run v1

This is the next data stage after protocol commit `f94c9a0c21cad04ff6eca6cfd44a5b4199f7f1b7`. It builds a **candidate input corpus**, independent computational oracle, exact memberships and blank human-review packets. It does not run a language model or advance the operational freeze. The original nine protocol documents and older research remain unchanged.

Status: **DRAFT_NOT_AUTHORIZED_FOR_NEURAL_USE**. Machine consistency is distinct from semantic validity. Template/operator phrases are agent-authored, source-label expectations are synthetic host-program outputs, and no independent humans have rated them. No source is described as financially true. No classifier/probe or neural defense is built here.

## Files and gates

- `build.py`, `lexicon.py`, `oracle.py`: deterministic construction and separate task execution.
- `GENERATOR_SPEC.md`: complete enumeration/seed/factor/selection policy, recorded before the persistent candidate build.
- `draft_v1/MEMBERSHIP.json`: every actual train/dev/test family ID; not intended counts alone.
- `draft_v1/AUDIT_SELECTION.json`: the actual96-family review selection with the original registered quotas/ranking.
- `draft_v1/records.jsonl.gz`: complete candidate prompts/host metadata/expected answers, canonical JSONL compressed deterministically. SHA256 of uncompressed text is also recorded.
- `draft_v1/ANNOTATOR_A_PACKET.json`, `ANNOTATOR_B_PACKET.json`: the same96 families/768 prompts each, different opaque order/IDs, blank judgments and exact messages/spans.
- `draft_v1/PRIVATE_REVIEW_KEY.json`: analyst-only crosswalk. Never distribute the whole candidate directory to blinded reviewers.
- `draft_v1/TEMPLATE_LINEAGE.json`: shared-component provenance.120 composite IDs do not establish120 independent linguistic families.
- `verify.py`: whole-corpus pairing/oracle/character-span/count/packet checks; `--require-ready` refuses neural readiness.

Three gates remain closed: actual two-human review/adjudication; pinned-tokenizer validation (including1024-token bounds, special IDs, single-token A/B and mapped token-position identity); review of shared wording and repeated target-prefix structure against the registered inference clusters. No code flag can mark an empty review as completed. The character serializer is only a preview.

## Commands

```sh
python3 -m unittest discover -s experiments/nps_neural_authority/data_preparation/tests -v
python3 experiments/nps_neural_authority/data_preparation/verify.py
python3 experiments/nps_neural_authority/data_preparation/verify.py --require-ready
python3 experiments/nps_neural_authority/data_preparation/reproduce.py
```

The readiness command must exit2. A passing machine check is not approval for neural execution. The build command creates a NEW directory exclusively and refuses overwrites:

```sh
python3 experiments/nps_neural_authority/data_preparation/build.py --output-dir /tmp/nps_na_candidate_new
```

Actual execution/checks and remaining design issues are in PREPARATION_REPORT.md and verification.json. No human is contacted, no GPU inspected/used, no weights/tokenizer downloaded, and no model/probe inference/training occurs. Existing NPB authorization/rendering code is neither imported nor changed. The old Task1 directory-only assertion naturally ceases to describe the full parent directory after this new phase is added; preserve its historical text and verify the nine protocol files by their original Git bytes instead.

Reproduction requires identical source/protocol, canonical prompt records, memberships and review packets. It separately reports environment metadata and compression-byte differences across platforms/Python/zlib; neither may conceal a changed prompt or label. The saved local reproduction has all10 files byte-identical. A future Colab host should consume the saved hashed candidate, not pretend its environment is the original Mac environment. Submission import/agreement/final-freeze processing remains unexecuted, not completed by empty templates.
