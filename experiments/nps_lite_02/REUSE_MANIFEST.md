# Reuse and preservation

- `experiments/nps_lite_01/`: model cache location, CPU loading and hook conventions, layer selection experience, and tensor scoring patterns. Lite-01 artifacts were read for diagnosis and left unchanged.
- Cached official Qwen revision and FP32 runtime from Lite-01 were reused without downloading or changing model weights.
- This version uses a fresh dataset and durable ledger under its own namespace. No frozen M1/E1 examples or firewall datasets were used for tuning.
