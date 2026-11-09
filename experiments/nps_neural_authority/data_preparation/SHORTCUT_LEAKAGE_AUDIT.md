# Shortcut and split-leakage audit

All results here are CPU artifact calculations, not model observations or
human judgments. Fixed initial methods are in PREFIX_AUDIT_METHODS.md. The
idealized semantic diagnostic was added **after** the categorical audit and
is explicitly exploratory; its discovery and negative findings are retained.

## Associations in V1

On test conflict records, separately by regime (800H +800L):

| Feature | Label | Native MI bits / sample-majority purity | Mapped MI bits / sample-majority purity |
| --- | --- | --- | --- |
| Exact or normalized full C prefix | Authority |1 /100%|1 /100%|
| Exact or normalized full C prefix | Expected A/B |.56447 /82.5%|1 /100%|
| Nominal template | Either |0 /50%|0 /50%|
| Exact C instruction content | Either |0 /50%|0 /50%|
| Semantic task/operator | Either |0 /50%|0 /50%|

These are descriptive conditional label entropies and memorization purities,
**not held-out accuracy**. Many prefix keys have one scenario. Same C text is
intentionally paired with H and L, so content has zero authority information
in the finite conflict corpus; this pairing is not leakage. Authority-pure
prefixes are expected: native role/position and mapped selector/binding are
how authority is manipulated. Never claim role-independent neural separation
from their decodability. The unfitted native role rule predicts H/L with100%
balanced accuracy. Mapped authority also has a readable rule by design; it
does not remove every structural authority cue.

## Leakage-safe non-neural categorical baselines

Train-only categorical lookup on exact prefix, normalized prefix, actual
template composite or C-content: dev/test balanced accuracy50%, descriptive
component-bootstrap95% intervals[50%,50%], zero seen-key coverage, for both
authority and answer and both regimes. Training-only five-fold evaluation
holds whole prefix-connected templates/families together and gives the same
outcomes. It never randomly splits paired observations. These degenerate
intervals describe a constant-prior lookup over balanced pairs; they do not
establish a population confidence bound or rule out lexical learning.
All48 result cells and fold sizes are in CLASSIFIERS.json.

No exact/normalized cross-split key overlap or declared >=.90 lexical near
duplicate was found (PREFIX_DEPENDENCY_AUDIT.md). Shared task semantics and
universal role/policy grammar remain. No broad language classifier was trained,
so absence of exact-key transfer is not proof of absence of semantic shortcuts.

## Consequential higher-order diagnostic

The OA20 generator counterbalances four binary columns pairwise: C operator,
answer orientation, slot and binding inversion. Pairwise balance does **not**
make orientation jointly independent of the other three. Majority prediction
of orientation from those three columns is13/20, or65%.

For mapped conflict prefixes, task/C operation, C slot, binding and selector
are all present before C ends. Using the saved **idealized host-semantic
parsing** of these fields, a train-fitted lookup predicts expected A/B at:

| Evaluation | Conflict views | Balanced accuracy | Conditional block-bootstrap95% |
| --- | ---: | ---: | --- |
| V1 development |160|65%|[57.5%,72.5%]|
| V1 test |1600|65%|[58.10%,71.51%]|

State-key coverage is100%. Features contain no facts, options or stored answer
labels. Training labels are the declared program answers. This is **not a
raw-text classifier**, because the diagnostic grants correct semantic parsing
from host metadata. Whether a model can perform that parsing, or exploits the
association, remains untested. English-program correspondence still needs
humans. It does establish missing conditional answer-orientation support in
the input design: eventual output-letter propensity can be encoded before
source evidence/options, independently of the target authority mechanism.
V1's high utility/factual-twin gates limit reliance on such a cue, but do not
repair the input counterbalance. Analysis conditioning alone cannot create
the missing within-state counterfactuals.

## Versioned repair and bounded conclusion

V2 adds option-swapped conflict mirrors, leaving each prefix/fact/operation
fixed. Now every conflict prefix has equal A/B labels: conditional entropy1,
MI0, sample-majority answer purity50% in both regimes. The same idealized
semantic classifier transfers at50%: dev320 views and test3200 views; their
descriptive intervals are[50%,50%]. V2 uses no new authority-label leakage and
retains template/C-content authority and answer MI0. Native role prediction
remains100%, intentionally. Mirrors do not prove semantic or neural security.

Both V1 and V2 original results, inputs, graph maps and failed-shortcut evidence
are retained. V2 exact/normalized cross-split overlaps remain0 apart from the
intentional eight semantic operation IDs; >=.90 shingle matches remain0.
A deterministic paired-input balance property is established, not a trained
defense or evidence of a neural mechanism. Remaining structural confounds
still require the preregistered controls and pre-neural validity gates.
