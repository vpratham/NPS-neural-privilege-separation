# Preparation check failure retained

The first full new verifier exited1 with `Corpus catalog confused with membership`. The source catalog represented stratum tuples internally, whereas JSON reload produced lists. The saved and regenerated JSON bytes already matched in the complete search reproduction; the error was Python container equality in the new verifier, not a source identity or membership discrepancy.

The catalog now returns JSON-native lists at construction; an assertion in the existing corpus test checks round-trip equality. This changes neither emitted JSON bytes nor any original source/identifier. No data, selector, frozen system, taxonomy or acceptance rule was changed. The eight new provenance tests remain eight; all106 historical tests are separate.

The predecessor's --local-history inventory incompatibility is retained separately in checks.json. No failure is used to justify selecting a new sample.
