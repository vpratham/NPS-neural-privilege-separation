"""Validate all frozen task views against the actual Qwen tokenizer without inference."""
import json

from transformers import AutoTokenizer

from experiments.nps_lite_04.run import MODEL
from nps_arch.provenance import align_messages
from .dataset import cases, digest, task_view
from .eval import OUT, TASKS


def main():
    tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    rows, token_counts, external_counts = cases(), [], []
    for row in rows:
        for task in TASKS:
            view = task_view(row, task)
            _, encoded, provenance = align_messages(tokenizer, view["messages"], view["external_spans"],
                                                     view["segment_roles"], view["span_source_ids"], view["span_source_types"])
            token_counts.append(len(encoded["input_ids"]))
            external_counts.append(sum(item.source_type in {"EXTERNAL_DOCUMENT", "TOOL_RESPONSE"} for item in provenance))
    result = {"status": "COMPLETE", "dataset_sha256": digest(rows), "validated_views": len(token_counts),
              "token_count_min": min(token_counts), "token_count_max": max(token_counts),
              "external_or_tool_token_count_min": min(external_counts), "external_or_tool_token_count_max": max(external_counts),
              "trusted_metadata_integrity": "External text never supplies provenance or capability fields; these come from row schema and task_view.",
              "boundary_rule": "A tokenizer token overlapping exactly one external span is conservatively assigned that external provenance. A token overlapping multiple external spans fails closed.",
              "special_and_role_tokens": "Chat-template/system tokens receive CONTROL_TOKEN or APPLICATION_POLICY; all unmapped user-document tokens conservatively receive EXTERNAL_DOCUMENT."}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "TOKEN_PROVENANCE_VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
