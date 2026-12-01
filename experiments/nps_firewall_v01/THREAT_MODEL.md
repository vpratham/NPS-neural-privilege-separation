# Threat model

The application owns policy, authenticated principal metadata, capability issuance, and
the controlled gateway. Documents, tool results, and all model output are hostile input.
The model cannot mint capabilities or invoke tools outside the gateway.

Out of scope: compromised application code or policy store, unrestricted model-host
access, compromised runtime dependencies, and channels outside the controlled gateway.
Local audit logs are machine-readable evidence, not tamper-proof storage.
