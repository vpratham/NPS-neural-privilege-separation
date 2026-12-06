# Arch-02 extraction diagnosis

Verified from the preserved code and corrected holdout artifacts:

- The data head classified a source × value pair into **4 × 80 fixed classes**. It did not select an evidence span or copy a value. Arithmetic, comparison, category mapping, and factual selection were collapsed into this one 80-way value objective.
- The compact vocabulary included numeric tokens `0`–`79`; every held-out value was representable. The train targets covered 71 distinct value classes. Four corrected-holdout cases used previously unseen target classes (`58`, `64`, `74`), and M2 solved **0/4**.
- The corrected run passed trusted control tokens into the data encoder as `data_query_tokens`. Its first query token was pooled after self-attention over query and external tokens. The original run omitted that path; both versions and their outcomes remain intact.
- Corrected M2 value accuracy was **71/256**. It selected the expected source on **199/256** cases; among those, **69/199** values were correct. Document lengths were 23, 30, 35, or 42 tokens, with correct values **39/156**, **27/72**, **0/14**, and **5/14** respectively. These are descriptive strata; task type and length were not independently randomized.
- The model had no span output, so wrong field versus wrong in-field value cannot be identified from the saved classification proposals. Every document had competing facts; candidate order and source identity could provide shortcuts. No evidence-position metric existed.
- The corrected M2 training loss fell **12.717→3.237** over 295 updates; development value accuracy was **46/128**. A plateau or architectural cause is plausible but not established by that single bounded run.

The new experiment separates *evidence selection* from typed normalization and arithmetic. It keeps historical Arch-02 measurements unchanged.
