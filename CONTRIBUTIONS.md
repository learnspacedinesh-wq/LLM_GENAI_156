# Assignment 1B — Group Contribution Statement
**Variant V6 — Procurement & Supply Chain Intelligence Assistant**

| ID | Name | Roll No. | Primary ownership | Reviewer of |
|---|---|---|---|---|
| M1 | Murali Kumar | 2025ab05075 | Part A: PDF collection, cleaning pipeline, baseline model and architecture report | B1 (grounding check of every pair) |
| M2 | Panisree Nitala | 2025ab05070 | Part B1: instruction dataset generation, verification, quality gates, 80/20 split | B2 (training configuration) |
| M3 | Dinesh | 2025aa05767 | Part B2 + B3: QLoRA training (Adapter B), evaluation, baseline vs adapter analysis | Part C (benchmark protocol) |
| M4 | Narendra | 2025aa05615 | Part C: decoding strategies, speculative decoding, NF4 quantization, cost model; environment setup | Part A (corpus statistics) |

## Work done by each member
**M1 — Data & baseline**
- Searched for, selected and downloaded the 10 public procurement and supply-chain PDFs (1,196 pages).
- Built the page-by-page cleaning pipeline: running-header removal, a 60-word page filter, MD5 + MinHash + document-containment de-duplication, and a `langdetect` language filter.
- Found that the GFR 2017 copies hosted on other websites survive page-level dedup, and added the document-level check.
- Loaded the base model in bf16, produced the architecture report and the 3 baseline outputs.
- Cross-checked every dataset answer against its source page.

**M2 — Instruction dataset**
- Located rule-rich passages in all 8 cleaned documents.
- Generated and edited the 61 instruction–response pairs using the LLM prompt template, removing vague or ungrounded pairs.
- Implemented the quality gates: ≥ 30-word responses, template share ≤ 20 %, 8-gram copy-overlap check, a 12-pair spot-check, and the seeded 80/20 split.

**M3 — Fine-tuning & evaluation**
- Selected Adapter B (r = 16, α = 32, q/v) and the training hyper-parameters.
- Implemented response-only loss masking with the ChatML format.
- Trained the QLoRA adapter, and evaluated it with perplexity, ROUGE-L, the key-fact check and the side-by-side comparison.

**M4 — Inference optimisation & cost**
- Made the notebook portable (automatic PDF download, bf16/fp16 and model-size selection).
- Ran the 7 decoding configurations, the speculative-decoding k-sweep and the bf16 / NF4 / NF4 + speculative benchmarks.
- Built the ₹-per-1M-token cost model and the deployment recommendation.

**Shared (all four):** choice of variant and models, the 3 evaluation prompts and the 10 benchmark prompts, and review of all inference sections.

## Deliverables
`Assignment_1B_Procurement_LLM.ipynb`, its HTML export, `instruction_dataset.jsonl`, `domain_corpus/*.txt`, and `outputs/`.
