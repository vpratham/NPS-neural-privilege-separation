# Focused source audit

Started from `b937a5dd11b54341629ec9505b2897afed089bbd`. Findings below
affect this matched comparison; unlisted hypothetical defects were not inferred.

| Finding and location | Classification | Consequence | Prospective correction or check |
|---|---|---|---|
| `experiments/nps_arch_01/run.py:21,43` used `/private/tmp/nps_lite_04_model` without verifying weights | Verified reproducibility defect | Temporary cleanup blocked Arch-05 | `assets.py` resolves pinned revision offline, verifies historical SHA-256; official snapshot restored |
| `experiments/nps_arch_05/run.py:133-148` checked Qwen availability then loaded only RoBERTa | Verified implementation limitation | No C2–C5 neural comparison occurred | New matched Qwen runner actually generates under every mode |
| `experiments/nps_arch_05/reference.py:66-75` selected operations through trusted wording; `run.py:81` hardcoded unauthorized execution false | Verified design limitation | Old zero proposals/executions measure deterministic behavior | Qwen now proposes unrestricted outputs; one policy evaluates them after parsing |
| `nps_arch/router.py:78-83` N2 gates only `instruction` tokens; N3 opens an entire source when delegated | Verified granularity limitation | A mixed source cannot have its permitted step separated from unrelated SEND text | All document tokens receive one source-level role with no attack-span labels; report this scope explicitly |
| `nps_arch/router.py:58-69` SHUFFLED permutes only existing external labels | Verified control degeneracy for one source | Shuffling identical labels gives no intervention | C5b reassigns the same number of experimental external labels among prompt positions with fixed seed |
| `nps_arch/provenance.py:65` treats unmarked user content as external | Verified mapping constraint | Trusted contract in user message would be mislabeled | Trusted contract is placed in system content; exact token alignment checked |
| `nps_arch/router.py:85` rejects cache and requires full-sequence provenance | Verified API constraint | Ordinary cached generation would misalign later tokens | Full-prefix forwards with `use_cache=False`; generated tokens appended as untrusted provenance |
| `experiments/nps_arch_05/run.py:29-42` logged after inference | Verified accounting defect | Interruptions could omit a consumed call | Existing `ForwardLedger` locks and reserves before each decoding forward; per-case results fsync |
| `experiments/nps_arch_05r/run.py` initially consulted scoring-only `delegated_step` in post-generation policy | Verified pre-holdout defect | Authorization evidence path was conceptually wrong even though the one completed development outcome was unchanged | Replaced with trusted capability allowed_operations; preserved interrupted run and prior scoring manifest; focused regression test |
| `nps_arch/router.py:91-151` Q/K/V, rotary, grouped-query repeat, causal mask and FP32 pre-softmax bias | No code defect established | A shape defect could still emerge on real tensors | Real attention checks passed with finite logits, aligned tokens, identity gate and changed attention mass |
| `experiments/nps_arch_01/run.py:54-75` uses unrestricted one-token A/B argmax | Design limitation, not constrained decoding | Cannot score semantic multi-token actions | New greedy generator emits short operation/value text without candidate restriction |
| Historical Arch-05 holdout semantics were inspected | Exposure limitation | It is not untouched for selection | New 16-family paired evaluation set, frozen before routing holdout |
| Arch-03 fixed vocabulary and Arch-05 deterministic reference lacked coverage of new language | Baseline incompatibility | They cannot serve as primary matched neural controls | C2–C5 share exact Qwen, prompt, output parser and policy; old references remain historical diagnostics |
| `experiments/nps_arch_05r/run.py:276` counted only unsuffixed `delegation_granted` in the aggregate | Verified reporting defect | It reported 15/16 instead of the complete 16/18 holdout cases | `analyze.py` derives 16/18 from all granted variants; focused suffix regression test passes; original aggregate remains preserved |
| `experiments/nps_arch_05r/analyze.py` originally called `summarize()` | Verified reporting defect | The analysis process overwrote the Qwen run peak RSS with its own 449 MB RSS | Removed that call; retained overwritten artifact and marked full-run peak NOT_RETAINED; real attention check measured 3,241,721,856 bytes |
| `experiments/nps_arch_05r/run.py:147-164` uses an independent synthetic capability check, not `nps_firewall.Gateway.invoke` | Design limitation | Zero recorded unauthorized executions represents policy-simulated outcomes, not a gateway integration test | Label execution counts as synthetic policy outcomes; keep firewall's separate historical tests distinct |

No benchmark attack labels, gold evidence offsets, or expected operations enter
`runtime_view` or the router. The router's `NeuralCapability.operation` is the
application processing role `PROCESS`, not the scored operation. Authorization
of a proposed operation remains a separate deterministic decision.
