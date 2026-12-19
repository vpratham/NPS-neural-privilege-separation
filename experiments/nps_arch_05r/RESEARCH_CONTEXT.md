# Research context

[CaMeL](https://arxiv.org/abs/2503.18813) already separates trusted control
from untrusted data and applies capability checks to tool-mediated flows.
[ASIDE](https://arxiv.org/abs/2503.10566) already separates instruction and
data token representations through an architectural embedding transform.
[Heads of Security](https://arxiv.org/abs/2610.37657) studies learned
per-head attention gates for prompt-injection robustness. This experiment
does not reproduce any of those systems or compare against their reported
results. Attention gating itself is not claimed as novel.

The candidate NPS distinction is an application-controlled, task-specific
delegation bit that changes the gate for a particular external source. The
implemented gate is source-level; it does not parse allowed versus unrelated
instructions inside that source. Any contribution claim requires measured
incremental behavior beyond static routing and randomized controls on the
same Qwen model and prompt.
