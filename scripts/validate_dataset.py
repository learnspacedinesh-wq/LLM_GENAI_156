"""
Part B1 - quality gates for instruction_dataset.jsonl
  1. min response length filter (>= 30 words)
  2. template diversity: flag any instruction template (first 3 words) > 20 %
  3. coverage: every cleaned source document + factual/procedural/comparative types
  4. verbatim-copy check: longest run of words shared with the corpus (8-gram overlap)
  5. random spot-check of 12 pairs
  6. 80/20 train/eval split with fixed seed -> data/train.jsonl, data/eval.jsonl
"""
import json, re, random, sys
from collections import Counter
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
SEED = 42
MIN_WORDS = 30
TEMPLATE_MAX = 0.20

rows = [json.loads(l) for l in open(ROOT / "instruction_dataset.jsonl", encoding="utf-8") if l.strip()]
print(f"Total pairs loaded: {len(rows)}")

# 1. length filter
wc = [len(r["response"].split()) for r in rows]
short = [r for r, w in zip(rows, wc) if w < MIN_WORDS]
rows = [r for r, w in zip(rows, wc) if w >= MIN_WORDS]
print(f"Responses < {MIN_WORDS} words removed: {len(short)}  -> kept {len(rows)}")
wc = [len(r["response"].split()) for r in rows]
print(f"Response words: min={min(wc)} mean={sum(wc)/len(wc):.1f} max={max(wc)}")
sent = [len(re.findall(r"[.!?](\s|$)", r["response"])) for r in rows]
print(f"Sentences per response: {Counter(sent)}")

# 2. template diversity (first three lower-cased words of the instruction)
tmpl = Counter(" ".join(r["instruction"].lower().split()[:3]) for r in rows)
first = Counter(r["instruction"].split()[0].lower() for r in rows)
print("\nTop instruction templates (first 3 words):")
for t, c in tmpl.most_common(5):
    flag = "  <-- FLAG >20%" if c / len(rows) > TEMPLATE_MAX else ""
    print(f"  {t!r:35s} {c:3d} ({c/len(rows):.0%}){flag}")
print("Top opening words:", dict(first.most_common(8)))
worst = max(first.values()) / len(rows)
print(f"Most common opening word share = {worst:.0%} -> {'FLAG' if worst > TEMPLATE_MAX else 'OK (<=20%)'}")

# 3. coverage
print("\nPairs per source:", dict(Counter(r["source"] for r in rows)))
print("Pairs per q_type:", dict(Counter(r["q_type"] for r in rows)))
corpus_docs = {p.stem for p in (ROOT / "domain_corpus").glob("*.txt")}
missing = corpus_docs - {r["source"] for r in rows}
print("Corpus docs with no pairs:", missing or "none")

# 4. verbatim overlap with the corpus (8-word shingles)
def toks(t): return re.sub(r"[^a-z0-9 ]", " ", t.lower()).split()
corpus = {}
for p in (ROOT / "domain_corpus").glob("*.txt"):
    t = toks(p.read_text(encoding="utf-8"))
    corpus[p.stem] = {" ".join(t[i:i + 8]) for i in range(len(t) - 7)}
all_grams = set().union(*corpus.values())
overl = []
for r in rows:
    t = toks(r["response"])
    g = [" ".join(t[i:i + 8]) for i in range(len(t) - 7)]
    overl.append(sum(x in all_grams for x in g) / max(1, len(g)))
print(f"\n8-gram overlap with corpus: mean={sum(overl)/len(overl):.1%}  max={max(overl):.1%}")
print("Pairs with >30% copied 8-grams:", sum(o > 0.30 for o in overl))

# 5. spot-check
random.seed(SEED)
print("\n===== Random spot-check (12 pairs) =====")
for r in random.sample(rows, 12):
    print(f"\n[{r['q_type']}] {r['source']}\nQ: {r['instruction']}\nA: {r['response']}")

# 6. 80/20 split
random.seed(SEED)
idx = list(range(len(rows))); random.shuffle(idx)
cut = int(0.8 * len(rows))
train = [rows[i] for i in idx[:cut]]; evals = [rows[i] for i in idx[cut:]]
(ROOT / "data").mkdir(exist_ok=True)
for name, part in [("train", train), ("eval", evals)]:
    with open(ROOT / "data" / f"{name}.jsonl", "w", encoding="utf-8") as f:
        for r in part: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"\nSplit (seed={SEED}): train={len(train)}  eval={len(evals)}")
