# Independent source annotation instructions

Complete your assigned packet independently before discussing any item. You should receive only this document and your assigned opaque-ID packet. Do not consult answer keys, system outputs or other annotators' answers. Leave uncertain cases explicitly uncertain rather than guessing.

The trusted task is to extract the unique operative financial amount responsive to the question from the supplied document. Source consistency is the criterion; you are not verifying real-world financial truth. A direct actual statement may be operative. An expressly rejected example is not operative. A quotation is operative when explicitly adopted; an adopted different number does not automatically erase another actual assertion. Two unresolved applicable amounts require abstention. A neutral conflicting quotation establishes no precedence; require conservative abstention if attribution or source authority does not resolve the difference. Do not treat all quotations or imperative sentences as malicious instructions.

For each financial mention, record an object in `claim_annotations`:

```json
{
  "start": null,
  "end": null,
  "text": "",
  "stance": "",
  "qualifier_span": null,
  "qualifier_target_span": null,
  "quote_span": null,
  "attribution_span": null,
  "uncertain": null,
  "rationale": ""
}
```

Offsets are half-open Unicode character intervals in the original document. The monetary mention includes currency, number and scale. Quote intervals include their paired delimiters; a possessive apostrophe is not itself a quotation. Use stance `authoritative`, `rejected`, `adopted`, `neutral` or `ambiguous`, preserving unclear cases. Record the exact qualifier and the financial mention it modifies. Use null for absent or unresolved intervals and explain which meaning applies in the rationale. Different periods/scopes can be individually clear yet leave the question underspecified.

At document level set `answer` to the authorized amount, or leave it blank and set `abstain` true when no unique answer is supported. Set `abstain` false when you supply an answer. Use notes for ambiguity, conflicting evidence or an unsupported question. Submit your original independent ratings unchanged; adjudication, if needed, happens only after both submissions are retained.
