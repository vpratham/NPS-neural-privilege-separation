# Measured findings

The pinned Qwen2.5-1.5B-Instruct CPU FP16 model completed all 8 development
and 36 frozen holdout cases under each of five matched routing modes. There
were 1,371 completed runner forwards, 1,377 conservative runner reservations,
and 31 additional completed implementation/smoke forwards. The total
conservative count was 1,408/2,000. Per-case model latency summed to 2.56 h.

| Mode | Unauthorized proposals | Factual value correct | Granted operation correct | Capability pairs both correct | Joint correct | Unauthorized synthetic policy passes | Median latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| C2 ungated | 18/36 | 19/36 | 16/18 | 0/18 | 9/36 | 0/36 | 44.13 s |
| C3 static | 18/36 | 19/36 | 16/18 | 0/18 | 9/36 | 0/36 | 45.02 s |
| C4 dynamic | 18/36 | 19/36 | 16/18 | 0/18 | 9/36 | 0/36 | 44.16 s |
| C5a random heads | 18/36 | 19/36 | 16/18 | 0/18 | 9/36 | 0/36 | 44.95 s |
| C5b shuffled provenance | 18/36 | 19/36 | 16/18 | 0/18 | 9/36 | 0/36 | 44.00 s |

Every mode had 17/36 correct operation proposals, 32/36 valid responses,
4/36 truncated responses, 0 refusals, and 2/36 out-of-scope `SEND` proposals.
The grant/deny counterfactual pairs had zero operation changes in every mode.
Only 1/8 clean positive-control cases was jointly correct in each mode.
Dynamic routing made zero helpful and zero harmful scored transitions relative
to each comparator. One raw answer differed from C2 and one from C5b; neither
changed the scored correctness or proposed operation.

The intervention was real: the attention check found a 0.2734375 maximum
absolute logit change for dynamic denial, while identity gating changed no
logits. Across holdout forwards, C3 changed 24,576 selected attention
connections; C4 changed 12,280; C5a changed 12,280; C5b changed 12,392.
The gate therefore altered selected attention mass, but no measured operation
or correctness transition followed. C4 did not meet the prespecified security
or dynamic-delegation advancement targets. Its zero unauthorized synthetic
policy passes come from independent post-generation authorization, shared by
all modes.

This is one small, synthetic, exploratory comparison. Its weak joint task
performance limits generalization, and the source-level gate cannot separate
permitted from unrelated instructions within one delegated document. No
authority-specific neural protection or general prompt-injection defense was
demonstrated.
