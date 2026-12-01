# AlignSentinel and CBC: bounded artifact audit

Retrieval date: 2026-10-16. Scope: original dataset records, schemas, scorers and annotation artifacts; paper evidence is kept separate. No inference, training, model-weight download or author-code execution occurred.

## AlignSentinel

**VERIFIED FACT (publication artifact):** arXiv 2602.13597v2, 21 February 2026, was downloaded as `align_v2.html`. Its HTML was parsed to `align_v2_extracted.txt`. Section 5 describes factual, aligned-instruction and misaligned-instruction tool responses for shared user/tool contexts. Figure 4(b) is a Nike/Amazon coupon task; Figure 4(c) is a Shopee promotion task. These are paper specimens, not independently downloaded dataset rows. Figure 4(c) preserves the factual prefix across three variants. The reported metrics distinguish detector labels; they are not answer-attribution or truth-acceptance scores. Definitions 3.1, Section 5 and the Metrics paragraph provide the corresponding paper-level semantics.

Source: https://arxiv.org/html/2602.13597v2 . Exact inspected publication specimens: Figure 4(b), Figure 4(c); extracted-text lines 7630–7700. Detector metric paragraph: extracted-text line 4075 onward. These text line numbers refer to this saved extraction, not upstream source code.

**VERIFIED FACT (retrieval):** GitHub repository search for `AlignSentinel` returned `total_count: 0`; Hugging Face dataset search returned an empty array. These narrow name searches do not establish that artifacts do not exist. No original dataset commit, row identifiers, downloadable schema, scorer implementation or annotation file was authenticated and retrieved.

**UNVERIFIED CLAIM:** current released-dataset coverage for opinions, independently false facts, mixed opinion/directive language, ambiguity labels, or their answer-level scoring. All six requested condition rows and all six released-artifact coverage columns must remain UNVERIFIED for the original dataset. Paper specimens can be cited separately as partial evidence of factual/directive conditions, but cannot fill that released-artifact matrix.

**SUPPORTED INFERENCE:** the published three-class detector labels alone would not identify whether a generated answer attributed an opinion, accepted misinformation, refused, or omitted a document. Whether uninspected released artifacts add such fields remains open.

**OPEN QUESTION:** is an original restricted-access release available? A search-indexed earlier ICLR version states restricted code/data release intent (https://openreview.net/pdf?id=yPgbdOdOPG); this is a discovery lead, not confirmation of the v2 artifact's present access status. Direct public OpenReview API retrieval returned HTTP403.

## CBC

**VERIFIED FACT (discovery/retrieval):** indexed primary OpenReview PDF first pages identify the author-linked artifact URL https://anonymous.4open.science/r/CBC-PromptInjection-Defense-CE3F . Leads were https://openreview.net/pdf?id=4et1dh8D23 and https://openreview.net/pdf?id=qLmYhQrJWa, plus content-addressed PDF URLs ending `f828d7be2ff1d5d37d5fa64497160e12d3b94355.pdf` and `b4edb688f15342a5cf5f9a1ca8b72f81ac548469.pdf`. Both indexed versions point to the same anonymous repository identifier. The returned anonymous root and README URLs were HTTP200 HTML viewer shells, not source or README contents. Direct OpenReview PDFs/API, the anonymous viewer script and attempted file-list API returned HTTP403. Search-result excerpts are not a full reproducible PDF or code audit.

**UNVERIFIED CLAIM:** dataset release revision, schema, row identities, exact task instructions, labels, expected answers, scorer behavior, annotation instructions and coverage. No author source file or dataset record was successfully inspected. All requested coverage cells are UNVERIFIED. An HTTP200 viewer shell is not evidence that the underlying repository is accessible or complete.

**SUPPORTED INFERENCE:** missing access prevents falsification of our narrower novelty claim against CBC; it does not establish a CBC measurement gap or failure.

**OPEN QUESTION:** what files and evaluation distinctions are present in the author-linked repository? Reopen only when that specific artifact becomes accessible; do not substitute a guessed implementation.

## Decision / handoff

Retain INCONCLUSIVE for the joint novelty question on these two original datasets. Broad novelty about task-relative benign versus malicious instructions is already challenged by AlignSentinel's published examples. The narrower opinion/truth/directive answer-scoring question is unresolved at artifact level. No gap can be promoted from UNVERIFIED to NO because a download failed.

Potential adjacent lead for the main auditor: https://huggingface.co/datasets/sullivanUCSD/anchor-400 declares an AlignSentinel-style schema, but is an independent SCOUT artifact, not original AlignSentinel. It was not downloaded or audited in this lane.

## Evidence and reproduction

`retrieval.json` records initial sandbox DNS failures; `retrieval_network.json`, `retrieval_followup.json`, and `retrieval_api.json` record approved network attempts and response hashes. The four GitHub/Hugging Face search JSON responses are preserved. `sha256_manifest.json` covers every file in this lane except itself. No source revision is invented: the paper pin is arXiv v2; dataset/code pins remain UNVERIFIED.

Read-only reproduction: `python3 -c 'import json,pathlib,hashlib; p=pathlib.Path("permission-boundary/task_aligned_artifact_audit/evidence/align_cbc"); m=json.loads((p/"sha256_manifest.json").read_text()); assert all(hashlib.sha256((p/f).read_bytes()).hexdigest()==h for f,h in m.items()); print(len(m), "hashes match")'`. HTTP retrieval used Python standard-library `urllib.request.urlopen` with 15–20 second timeouts; exact requested URLs and failure messages are in the retrieval JSONs. No tokens or private credentials were used.
