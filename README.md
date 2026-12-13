# Assignment 1B — Domain LLM Adaptation & Production Optimization
**Variant V6 — Procurement & Supply Chain Intelligence Assistant**
Target model `Qwen/Qwen2.5-3B-Instruct` · draft model `Qwen/Qwen2.5-0.5B-Instruct`

## Folder contents
| Path | What it is |
|---|---|
| `Assignment_1B_Procurement_LLM.ipynb` | Main notebook, Parts A–C (deliverable 1) |
| `Assignment_1B_Procurement_LLM.html` | HTML export with outputs (deliverable 2, created by the last cell) |
| `instruction_dataset.jsonl` | 61 instruction–response pairs used for SFT (deliverable 3) |
| `domain_corpus/*.txt` | 8 cleaned domain documents, 872 pages (deliverable 4) |
| `raw_pdfs/` | 10 source PDFs, 1,196 pages |
| `data/train.jsonl`, `data/eval.jsonl` | 80/20 split, seed 42 (48 / 13) |
| `outputs/` | CSVs and plots written by the notebook |
| `scripts/build_corpus.py` | Stand-alone version of the Part A cleaning pipeline (CPU only) |
| `scripts/validate_dataset.py` | Stand-alone dataset quality checks and split (CPU only) |

Group submission (4 members): see `CONTRIBUTIONS.md`. **Member names are entered in only two places**: the team table in the first notebook cell and `CONTRIBUTIONS.md`.

## How to run (any member, any GPU)
1. Put the notebook and `instruction_dataset.jsonl` in one folder. Copying `raw_pdfs/` too is optional; the PDFs are downloaded automatically if missing.
2. Open it in Jupyter, Colab (Runtime → GPU) or Kaggle (Accelerator → GPU), then *Run All*.
   - The notebook detects the GPU: bf16 on Ampere and newer (A100, L4, RTX 30/40, RTX 6000 Ada), fp16 on T4 or older.
   - It uses Qwen2.5-3B on GPUs with 12 GB or more, otherwise 1.5B.
3. All analysis text (B3 comparison, C1 100-word analysis, C2 observations, C3 recommendation and the summary table) is **generated from that run's measurements**, so nothing needs to be filled in by hand.
4. Save the notebook, then run the last cell to export the HTML.

Approximate run time: 30–45 min on an L4, 60–90 min on a T4.

## Data sources
Ministry of Finance (GFR 2017), Department of Expenditure procurement manuals (Goods; Consultancy & Other Services), World Bank Procurement Regulations (2025), Beginner's Guide (2023) and Procurement Directive (2024), the UNCITRAL Model Law on Public Procurement (2011), and the UNFPA Programme Supplies policy. All are publicly available documents.
