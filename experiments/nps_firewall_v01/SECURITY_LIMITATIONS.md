# Limitations

Structured context and prompt instructions help model behavior but are not a security
boundary. This benchmark is CPU-only and scripted unless a separately authorized local
model is selected. A 16-call local-model run is recorded, but its proposals were malformed.
The gateway has in-memory state and local logs are not tamper-proof. Compromised
application code, unrestricted model-host access, and channels outside this gateway
remain out of scope. Synthetic-secret matching blocks literal values but cannot track
paraphrased or encoded data. The suite proves gateway and policy behavior for listed fixtures only, not
universal prompt-injection immunity or neural privilege separation.
