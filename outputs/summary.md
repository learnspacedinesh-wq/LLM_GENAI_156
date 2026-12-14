
---
## Summary of results  (generated from this run on **NVIDIA L40S**, weights in bfloat16)
| Part | Key result |
|---|---|
| A1 | 10 PDFs / 1196 pages → 8 docs / 872 pages / 343,711 words; largest reduction = **3_deduplication** (−203 pages) |
| A2 | Qwen2.5-3B-Instruct: 3.09 B params, 36 layers, hidden 2048, vocab 151,936 |
| B1 | 61 pairs (48 train / 13 eval), max template share 3%, mean copy overlap 0.7% |
| B2 | Adapter B r=16 α=32 q/v · 90 steps · 0.7 min · peak VRAM 4.0 GB · final eval loss 2.888 |
| B3 | perplexity 40.90 → 15.59; ROUGE-L 0.112 → 0.171; key facts 0/10 → 1/10 |
| C1 | deploy **Greedy** — 76.6 tok/s, 0/10 key facts |
| C2 | speculative k=3: 0.84× (76.7 → 64.1 tok/s), outputs identical 0/3 |
| C3 | ₹/1M tokens — bf16 46.41, NF4 64.79, NF4+spec 62.31; deploy **bfloat16 (Part A baseline)** |

**Deliverables in this folder (group submission):** this notebook, its HTML export, `instruction_dataset.jsonl`, `domain_corpus/*.txt`, and `outputs/` (all CSVs, plots and generated analyses).
