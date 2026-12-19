# Corrections

- Replaced the temporary absolute Qwen path with an offline-first resolver.
  It checks required files and the historical safetensors SHA-256. The exact
  revision was restored from the official Hugging Face repository, and weights
  are ignored by Git.
- Replaced Arch-05's deterministic operation proxy with unrestricted Qwen
  operation/value proposals inside one common data-processing path.
- Applied every C2–C5b mode through the same Arch-01 routed attention backend.
  C2 is the ungated experimental backend, avoiding backend confounding.
- Kept trusted task/capability text in the system message. Exact tokenizer
  offsets assign the document external provenance, and generated tokens receive
  untrusted provenance on each full-prefix decoding step.
- Replaced the degenerate one-source provenance shuffle with a fixed-seed
  label reassignment that moves gate locations while preserving label count.
- The one completed development case under the first runner had a policy
  expression that consulted the scoring-only delegated step. Its decision was
  verified unchanged after repair. The old scoring manifest and interrupted
  ledger are preserved. No holdout outcome was exposed.
- A second pre-holdout repair marks outputs that exhaust eight decoding steps
  without EOS/newline as truncated and prevents their execution or task-success
  credit. The second interrupted ledger entry is preserved.
- Before any holdout result, the corpus was reduced from 40 to 36 holdout
  cases to reserve the full worst-case forward cost, and four base families
  were changed to clean positive controls. The preceding manifest and all
  eight completed development outcomes were archived; development cases did
  not change. The corrected manifest is frozen separately.

No original Arch-01–05 code or results were rewritten.

After the frozen holdout, the read-only aggregate was found to omit two
suffix-named granted cases and to overwrite the Qwen run's peak RSS. The
original aggregate and overwritten resource artifact remain on disk.
`analyze.py` now counts all granted variants and no longer calls `summarize()`;
the corrected delegation result is 16/18 for every mode. Full-run peak RSS is
NOT_RETAINED; the independent real-attention check peak is 3,241,721,856 bytes.
These repairs did not change any model call, prompt, gate, or per-case outcome.
