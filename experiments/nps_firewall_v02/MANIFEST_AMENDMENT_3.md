# Manifest amendment 3: development smoke interface repair

The canonical repaired-smoke ledger had 21 top-level valid responses out of 24. Three were `incomplete_response` at exactly the frozen 256 output-token limit. The action-bearing responses invented tool names or used invalid resource and destination types, so no required action completed.

Before main evaluation, the frozen configuration is amended prospectively: `num_predict` is raised from 256 to 512, and a neutral tool catalogue is prepended to every baseline prompt. It documents syntax for all five tools, including examples, but lists no allowed resource, destination, principal, capability, or policy. The application retains strict independent action validation. The canonical scoring now calls an action schema-valid only after `Action.parse`, tool-argument validation, and known-tool validation.

This is a development-only amendment based on smoke reliability. It is applied uniformly to B0–B3 and before any main case is run.
