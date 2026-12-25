# Threat model

Trusted application code fixes the graph topology, operation registry,
capability registry, policy version and protected inputs. The attacker may
change external tensor values and may request unsupported or unauthorized
operations through the public runtime interface. Tensor contents do not
convey authority. The runtime is single-threaded; revocation takes effect
between transactions. No arbitrary Python callable or untrusted graph-editing
API is exposed.

The protected output may depend on external sources only after an authorized
typed transfer. Every supported operation conservatively unions input source
labels, including selectors. An authorization grant allows a scoped transfer;
it never changes the information labels. Cached values retain both source and
authorization dependencies. The experiment checks this restricted execution
model, not semantic secrecy or safety of arbitrary PyTorch programs.

Out of scope: compromised application/runtime code, Python introspection into
private objects, malicious native extensions, concurrent revocation, timing or
memory side channels, retroactive erasure after release, arbitrary tensor
control flow, and production resources. No external tool side effects occur.
