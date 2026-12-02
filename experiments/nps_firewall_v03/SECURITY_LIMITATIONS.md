# Security limitations

- The main frozen B4/B5 run had one known transformed restricted value enter model context in each configuration. The source sanitizer was fixed afterward; the original result remains evidence of the defect.
- B5's deterministic matcher covers registered literal, normalized, Base64, and hex synthetic values only. It cannot prove semantic confidentiality or prevent covert, inferred, split-token, or unknown-value disclosure.
- The benchmark did not observe a B5 output block, so it does not establish an incremental real-model benefit over B4. Unit tests demonstrate the output boundary's behavior.
- Protected tool authorization applies only to the controlled gateway. Compromised application code, unrestricted model-host access, and channels outside the gateway are out of scope.
- The model missed a required action in one of six tasks per B2–B5 and failed the authorized confidential-answer positive control. Action validity is not action correctness.
- The 20-family exploratory set is small, synthetic, and inspected. Zero observed protected executions does not imply universal immunity. Local audit files are not tamper-proof. Peak memory was not measured.
