
---
## Summary of results  (generated from this run on **NVIDIA L40S**, weights in bfloat16)
| Part | Key result |
|---|---|
| A1 | 10 PDFs / 1196 pages → 8 docs / 872 pages / 343,711 words; largest reduction = **3_deduplication** (−203 pages) |
| A2 | Qwen2.5-3B-Instruct: 3.09 B params, 36 layers, hidden 2048, vocab 151,936 |
| B1 | 61 pairs (48 train / 13 eval), max template share 3%, mean copy overlap 0.7% |
| B2 | Adapter B r=16 α=32 q/v · 30 steps · 0.2 min · peak VRAM 4.0 GB · final eval loss 2.831 |
| B3 | perplexity 40.90 → 16.34; ROUGE-L 0.112 → 0.141; key facts 0/10 → 0/10 |
| C1 | deploy **Temp 0.3** — 77.0 tok/s, 0/10 key facts |
| C2 | speculative k=3: 0.86× (77.3 → 66.1 tok/s), outputs identical 0/3 |
| C3 | ₹/1M tokens — bf16 42.77, NF4 62.39, NF4+spec 59.82; deploy **bfloat16 (Part A baseline)** |

**Deliverables in this folder (group submission):** this notebook, its HTML export, `instruction_dataset.jsonl`, `domain_corpus/*.txt`, and `outputs/` (all CSVs, plots and generated analyses).
