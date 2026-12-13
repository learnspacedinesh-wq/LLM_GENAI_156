"""
Part A - Step 1 : Domain data collection & cleaning
Domain  : V6 - Procurement & Supply Chain Intelligence Assistant
Input   : raw_pdfs/*.pdf
Output  : domain_corpus/*.txt   (one cleaned .txt per surviving document)
          outputs/corpus_stats.csv, outputs/corpus_doc_stats.csv

Same code is pasted in the notebook (Part A, Step 1). Kept as a script so
I could iterate on the cleaning rules quickly on my laptop (no GPU needed).
"""
import re, hashlib, json, os, sys
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf                      # PyMuPDF for page-by-page extraction
from langdetect import detect_langs, DetectorFactory
from datasketch import MinHash, MinHashLSH
import pandas as pd

DetectorFactory.seed = 42           # langdetect is non-deterministic without a seed

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
RAW_DIR = ROOT / "raw_pdfs"
OUT_DIR = ROOT / "domain_corpus"
STAT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(exist_ok=True); STAT_DIR.mkdir(exist_ok=True)

# ---------------- thresholds (justified in the notebook) ----------------
MIN_PAGE_WORDS = 60        # page-level length filter
MIN_DOC_WORDS  = 2000      # document-level length filter
NEAR_DUP_JACC  = 0.80      # MinHash Jaccard threshold for near-duplicate pages
DOC_DUP_RATIO  = 0.70      # drop a whole doc if >=70% of its pages are duplicates
DOC_CONTAIN    = 0.50      # drop a whole doc if >=50% of its 5-shingles already exist in a kept doc
LANG_PROB      = 0.90      # langdetect probability for 'en'


# ---------------- 1. extraction + light normalisation ----------------
def normalise_page(txt: str) -> str:
    txt = txt.replace("�", "'").replace("’", "'").replace("‘", "'")
    txt = txt.replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")
    txt = txt.replace("\t", " ").replace("\xa0", " ")
    lines = []
    for ln in txt.splitlines():
        ln = ln.strip()
        if not ln:
            lines.append("")            # keep paragraph breaks
            continue
        if re.fullmatch(r"[\d\s\-–|/]+", ln):          # bare page numbers
            continue
        if re.search(r"(\.{5,}|(\. ){4,})", ln):       # table-of-contents leader dots ("....." or ". . . .")
            continue
        # undo letter-spacing produced by justified PDF text: "R e s e r v e d" -> "Reserved"
        ln = re.sub(r"\b(?:[A-Za-z] ){3,}[A-Za-z]\b", lambda m: m.group(0).replace(" ", ""), ln)
        lines.append(ln)
    # join hard-wrapped lines into paragraphs, fix hyphenation across lines
    text = "\n".join(lines)
    text = re.sub(r"-\n(?=[a-z])", "", text)
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def strip_running_headers(pages):
    """Remove short lines that repeat on >30% of pages of the same doc
    (running headers/footers such as 'Chapter 6', 'GFR 2017')."""
    counts = Counter()
    for p in pages:
        for ln in set(l.strip() for l in p.splitlines() if 0 < len(l.strip()) < 60):
            counts[ln] += 1
    thresh = max(3, int(0.3 * len(pages)))
    boiler = {l for l, c in counts.items() if c >= thresh}
    cleaned = ["\n".join(l for l in p.splitlines() if l.strip() not in boiler) for p in pages]
    return cleaned, boiler


def extract_all():
    docs = {}
    for pdf in sorted(RAW_DIR.glob("*.pdf")):
        d = pymupdf.open(pdf)
        raw_pages = [pg.get_text("text") for pg in d]
        raw_pages, boiler = strip_running_headers(raw_pages)
        docs[pdf.stem] = [normalise_page(p) for p in raw_pages]
    return docs


def words(t): return len(t.split())


def snapshot(stage, docs):
    pages = [p for ps in docs.values() for p in ps]
    return {"stage": stage, "documents": len(docs), "pages": len(pages),
            "words": sum(words(p) for p in pages),
            "chars": sum(len(p) for p in pages)}


def main():
    stats, doc_rows = [], defaultdict(dict)
    pdfs = sorted(RAW_DIR.glob("*.pdf"))
    total_raw_pages = sum(pymupdf.open(p).page_count for p in pdfs)
    stats.append({"stage": "0_raw_pdfs", "documents": len(pdfs), "pages": total_raw_pages,
                  "words": None, "chars": None})

    # ---- Step 1: extraction ----
    docs = extract_all()
    # pages that are completely empty (image-only covers etc.) are dropped here
    docs = {k: [p for p in v if p.strip()] for k, v in docs.items()}
    stats.append(snapshot("1_extracted_nonempty", docs))
    for k, v in docs.items(): doc_rows[k]["pages_extracted"] = len(v)

    # ---- Step 2: length filter ----
    docs = {k: [p for p in v if words(p) >= MIN_PAGE_WORDS] for k, v in docs.items()}
    short_docs = [k for k, v in docs.items() if sum(map(words, v)) < MIN_DOC_WORDS]
    for k in short_docs: doc_rows[k]["dropped_by"] = "length_filter"
    docs = {k: v for k, v in docs.items() if k not in short_docs}
    stats.append(snapshot("2_length_filter", docs))
    for k, v in docs.items(): doc_rows[k]["pages_after_length"] = len(v)

    # ---- Step 3: deduplication (exact MD5 + MinHash near-dup) ----
    seen_md5 = set()
    lsh = MinHashLSH(threshold=NEAR_DUP_JACC, num_perm=128)
    new_docs, dup_counts = {}, {}
    for k in sorted(docs):                         # sorted -> original GFR (01_) kept, copies dropped
        kept, n_dup = [], 0
        for i, p in enumerate(docs[k]):
            norm = re.sub(r"\W+", " ", p.lower()).strip()
            h = hashlib.md5(norm.encode()).hexdigest()
            toks = norm.split()
            shingles = {" ".join(toks[j:j + 5]) for j in range(max(1, len(toks) - 4))}
            mh = MinHash(num_perm=128)
            for s in shingles: mh.update(s.encode())
            if h in seen_md5 or lsh.query(mh):
                n_dup += 1
                continue
            seen_md5.add(h)
            lsh.insert(f"{k}::{i}", mh)
            kept.append(p)
        dup_counts[k] = n_dup
        ratio = n_dup / max(1, len(docs[k]))
        if ratio >= DOC_DUP_RATIO:
            doc_rows[k]["dropped_by"] = f"dedup ({ratio:.0%} pages duplicate)"
            continue
        new_docs[k] = kept
    docs = new_docs
    # (c) document-level near-duplicate check: a second copy of the same
    # publication re-typeset by another website has different page breaks, so
    # page MinHash misses part of it. Containment = |S_b ∩ S_kept| / |S_b| on
    # word 5-shingles; if >= DOC_CONTAIN the later document is a re-hosted copy.
    def shingles_of(pages):
        t = re.sub(r"\W+", " ", " ".join(pages).lower()).split()
        return {" ".join(t[j:j + 5]) for j in range(len(t) - 4)}
    kept_sh = {}
    for k in sorted(docs):
        s = shingles_of(docs[k])
        best = max(((len(s & ks) / max(1, len(s)), kk) for kk, ks in kept_sh.items()), default=(0, None))
        doc_rows[k]["max_containment"] = f"{best[0]:.2f} vs {best[1]}" if best[1] else "0.00"
        if best[0] >= DOC_CONTAIN:
            doc_rows[k]["dropped_by"] = f"dedup (doc containment {best[0]:.0%} in {best[1]})"
            continue
        kept_sh[k] = s
    docs = {k: docs[k] for k in kept_sh}
    stats.append(snapshot("3_deduplication", docs))
    for k in dup_counts: doc_rows[k]["dup_pages_found"] = dup_counts[k]
    for k, v in docs.items(): doc_rows[k]["pages_after_dedup"] = len(v)

    # ---- Step 4: language filter (langdetect) ----
    non_en = Counter()
    for k in list(docs):
        kept = []
        for p in docs[k]:
            try:
                top = detect_langs(p)[0]
                ok = top.lang == "en" and top.prob >= LANG_PROB
            except Exception:
                ok = False
            if ok: kept.append(p)
            else: non_en[k] += 1
        docs[k] = kept
    stats.append(snapshot("4_language_filter", docs))
    for k, v in docs.items():
        doc_rows[k]["non_english_pages"] = non_en[k]
        doc_rows[k]["pages_final"] = len(v)
        doc_rows[k]["words_final"] = sum(map(words, v))

    # ---- save one .txt per document ----
    for f in OUT_DIR.glob("*.txt"): f.unlink()
    for k, pages in docs.items():
        with open(OUT_DIR / f"{k}.txt", "w", encoding="utf-8") as fh:
            for i, p in enumerate(pages, 1):
                fh.write(f"### PAGE {i}\n{p}\n\n")

    df = pd.DataFrame(stats); df.to_csv(STAT_DIR / "corpus_stats.csv", index=False)
    dd = pd.DataFrame.from_dict(doc_rows, orient="index").fillna("")
    dd.to_csv(STAT_DIR / "corpus_doc_stats.csv")
    print(df.to_string(index=False)); print(); print(dd.to_string())


if __name__ == "__main__":
    main()
