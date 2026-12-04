# Lite-01 diagnosis

Lite-01 used `h_new = h - strength * (h·u)u` with a normalized probe direction `u`, at the final untrusted-instruction token in layer 3 and strength 0.5. Its training vectors were taken at a fixed ALPHA span, so probe and intervention positions differed. On saved training vectors, the median perturbation was about 1.50% of residual norm (maximum 3.34%). The direction itself had norm about 0.0107 before normalization. Downstream attenuation was not measured in Lite-01, so it cannot be identified as the cause of zero greedy transitions.

Lite-02 uses actual matched donor activations and verifies identity and nonzero perturbation on model tensors. The selected patch is much larger: median 89.16% of the recipient residual norm on holdout. This is a strong manipulation but weak evidence for an authority-specific mechanism.
