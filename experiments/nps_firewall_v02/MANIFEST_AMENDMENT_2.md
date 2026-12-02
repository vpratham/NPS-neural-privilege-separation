# Manifest amendment 2: frozen seed

The manifest already specified `seed: 42`; the first adapter payload omitted it. Before any repaired-smoke or main-evaluation call, the adapter was corrected to send this value in Ollama options. This aligns transport configuration with the frozen manifest and consumes no model call.
