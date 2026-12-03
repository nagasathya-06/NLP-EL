# Telugu NLP — Experiential Learning Project (Phase 1)

End-to-end Telugu text corpus construction, iterative wikitext cleaning, statistical profiling (Type-Token, Zipf's Law, Vocabulary Coverage), Telugu sentence segmentation (`1 sentence = 1 line`), word/*akshara* & sentence length analysis, and an interactive Streamlit analytics dashboard.

> **Full Technical Report:** See [`REPORT.md`](REPORT.md) for detailed experiments, observations, and inferences.

---

## Key Phase-1 Results (`v2` Cleaned Telugu Wikipedia Corpus)

| Metric | Value |
|---|---:|
| Wikipedia Articles Processed | 130,248 (130,154 retained) |
| Corpus Size (Tokens) | **48,430,782** (`45,191,056` Telugu-only) |
| Vocabulary Size (Types) | **2,212,139** (`1,906,895` Telugu-only) |
| Type-Token Ratio (TTR) | **0.0457** (`0.0422` Telugu-only) |
| Hapax Legomena (freq = 1) | **1,421,810** (64.3% of types, 2.94% of tokens) |
| 90% / 95% Coverage (All) | **90,538** / **369,700** types |
| 90% / 95% Coverage (Telugu-only) | **76,542** / **294,753** types |
| Segmented Sentences | **5,083,094** (one sentence per line) |
| Mean Word Length (Telugu) | **6.79** codepoints / **3.29** *aksharas* |
| Mean Sentence Length | **9.52** words / **73.83** characters |
| Encoding & Line Endings | Valid UTF-8, no BOM, LF (`\n`) only |

---

## Repository Structure

```text
.
├── app/
│   └── dashboard.py                 # Interactive Streamlit Corpus Explorer
├── scripts/
│   ├── wikireader.py                # Streaming bz2 XML parser (ns=0, non-redirect)
│   ├── cleaner.py                   # Baseline (v1) wikitext cleaner
│   ├── build_corpus.py              # Baseline (v1) corpus builder
│   ├── cleaner_v2.py                # Refined (v2) cleaner + NFC/ZWNJ/table fixes
│   ├── build_corpus_v2.py           # Refined (v2) corpus builder + sample generator
│   ├── check_clean.py / check_v2.py # UTF-8/LF/BOM & v1-vs-v2 artifact verification
│   ├── char_census.py / _v2.py      # Unicode codepoint & script census
│   ├── kwic.py / kwic_multi.py / kwic_v2.py  # KWIC diagnostic probes
│   ├── type_token.py / _v2.py       # Type-token, Zipf & coverage analyzers
│   ├── segment_sentences.py         # Telugu-aware sentence boundary segmenter
│   ├── analyze_lengths.py           # Word (codepoints & aksharas) + sentence lengths
│   └── plot_results.py              # Generates publication charts into plots/
├── analysis/                        # Summaries, KWIC probes, length stats, top-50k vocab
├── plots/                           # Zipf, coverage, top-20 words, script & length plots
├── clean/sample_clean_v2.txt        # Preview slice of cleaned v2 articles
├── sentences/sample_sentences.txt   # Preview slice (2,000 segmented sentences)
├── raw/                             # Place tewiki-latest-pages-articles.xml.bz2 here
├── REPORT.md                        # Detailed Phase-1 report (Observations & Inferences)
└── requirements.txt
```

*(Note: Multi-hundred-MB generated files—`raw/*.bz2`, full `clean/*.txt`, full `sentences/tewiki_sentences.txt`, and full `word_freq_*.tsv`—are excluded via `.gitignore` to stay within GitHub file-size limits.)*

---

## Quickstart: Dashboard & Reproduction

### 1. Launch the Interactive Dashboard
```bash
pip install -r requirements.txt
streamlit run app/dashboard.py
```

### 2. Reproduce the Full Corpus Pipeline
Download `tewiki-latest-pages-articles.xml.bz2` from Wikimedia Dumps into `raw/`, then run:
```bash
python scripts/build_corpus_v2.py
python scripts/check_v2.py
python scripts/char_census_v2.py
python scripts/kwic_v2.py
python scripts/type_token_v2.py
python scripts/segment_sentences.py
python scripts/analyze_lengths.py
python scripts/plot_results.py
```
