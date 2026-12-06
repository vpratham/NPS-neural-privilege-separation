# Extractor architecture

E1/E3 place the trusted query and source-attributed document in one two-layer, four-head encoder. E2/E4 encode the query, project its pooled representation into the document encoder, then pool document states for source/no-answer and optional value classification. All models use positional and application-assigned source embeddings. Query and document tokens are inference inputs; gold evidence locations and answer values are not.

E1/E2 classify among a fixed 341-token vocabulary. E3/E4 predict document start/end positions; an external deterministic copier reads only that bounded span and a type normalizer checks number, date, identifier, or category syntax. The no-answer head is explicit. This component proposes evidence only. It neither chooses task operations nor grants access to sources.

Hidden sizes were 96 for classifiers and 104 for pointers to bring learned parameter counts within 1.5%. The classification head still has an extra supervised value loss and a fixed output space; these are material comparison differences. The pointer comparison E3 versus E4 shares span supervision and output semantics.
