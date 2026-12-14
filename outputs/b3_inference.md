
| Criterion | Baseline (bf16) | Adapter B | Evidence |
|---|---|---|---|
| Correctness (key facts found) | 0/10 | 1/10 | fact-check table above |
| Eval response perplexity (13 held-out pairs) | 40.90 | 15.59 | -62 % change |
| ROUGE-L F1 vs reference answers | 0.112 | 0.171 | held-out eval split |
| Domain terminology hits (rule / CPPP / competent authority / procurement plan …) | 5 | 2 | 3 prompts |
| Avg answer length (tokens) | 233 | 61 | conciseness |
| Answers with figures not found in corpus | 0/3 | 0/3 | possible hallucination |

**What improved / degraded.** On the three evaluation prompts, Adapter B **improved** the baseline on factual correctness (1 vs 0 of 10 key facts). Its response perplexity on the held-out pairs went from 40.90 to 15.59, which means the grounded procurement answers became far more probable under the adapted model. ROUGE-L went from 0.112 to 0.171, while answers became shorter (233 → 61 tokens). This matches the training target: compact 2-sentence answers that cite the rule, instead of a generic essay. Domain terminology use went from 5 to 2 hits.
**Hallucinations:** 0 baseline answer(s) and 0 adapter answer(s) contain figures that appear nowhere in the corpus. Neither model produced unsupported figures.
**Limitation:** with only 48 training pairs, the adapter mainly learns style plus the specific facts it saw. Questions far from those facts can still receive confident but ungrounded answers, and shorter answers sometimes drop helpful context the baseline gave.
