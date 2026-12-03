# NLP Experiential Learning Project — Phase 1 Report
## Telugu Wikipedia Corpus Construction, Cleaning, Statistical Profiling & Sentence Segmentation

---

## 1. Language Selection & Corpus Acquisition

### 1.1 Language Choice: Telugu (`te`)
- **Language Family:** Dravidian (South-Central Dravidian), native to Andhra Pradesh and Telangana.
- **Script & Encoding:** Telugu abugida (Unicode block `U+0C00–U+0C7F`), written left-to-right, combining base consonants/vowels with dependent vowel signs (*matras*), virama (`U+0C4D`, *halant*), anusvara (`U+0C02`), and visarga (`U+0C03`).
- **Linguistic Motivation for NLP:** Telugu is heavily **agglutinative** and inflectional—grammatical relations (case markers, postpositions, tense, number, gender) attach directly onto root nouns and verbs (e.g., `గ్రామం` -> `గ్రామంలో`, `గ్రామంనుండి`, `గ్రామాలకు`). This makes vocabulary growth, Type-Token Ratio (TTR), coverage curves, and subword/syllable (*akshara*) analysis dramatically different from analytic languages like English.

### 1.2 Corpus Source & Format Verification
- **Raw Source:** Telugu Wikipedia articles dump (`tewiki-latest-pages-articles.xml.bz2`, ~269 MB compressed XML).
- **Extraction ([scripts/wikireader.py](scripts/wikireader.py)):** Stream-parsed with `bz2` + `xml.etree.ElementTree.iterparse`, retaining only main-namespace (`ns == 0`) non-redirect articles (`#redirect`, `#దారిమార్పు`).
  - **Articles scanned:** `130,248`
- **Format, Encoding & Line-Ending Verification ([scripts/check_clean.py](scripts/check_clean.py), [scripts/check_v2.py](scripts/check_v2.py)):**
  - Verified clean UTF-8 decoding with **0 decoding errors**.
  - Verified **no UTF-8 BOM** (`\xef\xbb\xbf` absent).
  - Verified **LF-only (`\n`) line endings** (`\r` carriage-return count = `0`).

---

## 2. Iterative Corpus Cleaning: Baseline (`v1`) vs. Refined (`v2`)

### 2.1 Experiment 1 — Baseline Wikitext Cleaner (`v1`) & Diagnostics
The baseline pipeline ([scripts/cleaner.py](scripts/cleaner.py), [scripts/build_corpus.py](scripts/build_corpus.py)) stripped HTML comments, non-prose XML tags (`<gallery>`, `<math>`, `<syntaxhighlight>`, etc.), `<ref>` blocks, nested `{{templates}}` and `{|tables|}`, `[[File:...]]`/`[[Category:...]]` links, external URLs, bold/italic quotes, and line-start headings/list markers.

To evaluate `v1` scientifically rather than assuming it worked, we ran:
1. **Character Census ([scripts/char_census.py](scripts/char_census.py) -> [analysis/char_census.tsv](analysis/char_census.tsv)):** Enumerated all `3,408` distinct Unicode codepoints across `385,235,102` characters.
2. **KWIC Probes ([scripts/kwic_multi.py](scripts/kwic_multi.py) -> `analysis/kwic_*.txt`):** Sampled context windows around suspicious symbols (`\u200c` ZWNJ, `[`, `|`, `_`, `&`, `=`).
3. **Type-Token Baseline ([scripts/type_token.py](scripts/type_token.py) -> [analysis/type_token_v1.txt](analysis/type_token_v1.txt)).**

### 2.2 Critical Observations from `v1` Diagnostics
1. **Double-escaped HTML tags survived:** In `cleaner.py`, `re.sub(r"</?[a-zA-Z][^>]*>", ...)` ran *before* `html.unescape(text)`. Escaped ContentTranslation placeholders (`&lt;section rel="cx:Placeholder"...&gt;`) were unescaped *after* tag stripping, leaking `336` `<section>` tags into `tewiki_clean.txt`.
2. **MediaWiki magic words leaked:** `137` directives (`__NOTOC__`, `__NOEDITSECTION__`) remained in clean paragraphs.
3. **Leaked wiki tables & inline headings:** Unclosed or malformed table lines (`| align="left"|`, `!style="background-color..."`, `bgcolor=`, `colspan=`) left `1,716` table-attribute lines, and `185` mid-line headings (`==ఉల్లేఖనలు====మరింత చదవడానికి==`) survived because `^=+.*?=+$` only matched full lines.
4. **Invisible Unicode & ZWNJ (`U+200C`) inflation:**
   - `116,967` Non-Breaking Spaces (`U+00A0`), `3,952` Zero-Width Spaces (`U+200B`), and `2,248` inline BOMs (`U+FEFF`) polluted tokens.
   - `U+200C` (ZWNJ) appeared **`909,814` times** (`838,031` tokens across `178,006` types). Inconsistent placement inside loanwords (`నెట్‌వర్క్` vs. `నెట్వర్క్`) and trailing ZWNJs (`రోషన్‌`, `టీ స్పూన్‌`) artificially inflated vocabulary size by **`54,652` duplicate word types**!
5. **Non-Telugu bibliographic lines & malformed `{Sfn|...}}` citations:** Purely English reference lines and single-brace template typos added Latin noise (`632,662` Latin-only tokens).

### 2.3 Experiment 2 — Refined Normalization & Cleaning (`v2`)
In [scripts/cleaner_v2.py](scripts/cleaner_v2.py) and [scripts/build_corpus_v2.py](scripts/build_corpus_v2.py), we implemented targeted fixes:
- Applied `html.unescape(text)` *before* a second pass of comment/`NON_PROSE_TAGS`/`<ref>`/HTML-tag stripping.
- Applied Unicode **NFC** normalization, mapped `U+00A0` / `U+2007` / `U+202F` / `U+3000` -> ASCII space, and stripped zero-width formatting noise (`U+200B`, `U+200C`, `U+200D`, `U+FEFF`, `U+00AD`).
- Stripped MediaWiki magic words (`__[A-Z0-9_]+__`), inline `[1]`/`[a]`/`[citation needed]` markers, `#cite_note-*` anchors, malformed `{Sfn|...}}` templates, and broken image links ending in `}]`.
- Removed inline `== Heading ==` markers anywhere in text, dropped leaked table lines (`|`, `!`, `align=`, `bgcolor=`, `style=`, etc.), and filtered out lines containing fewer than 2 Telugu characters.

### 2.4 Before vs. After Cleaning Results (`v1` vs. `v2`)

| Metric / Artifact | Baseline (`v1`) | Refined (`v2`) | Change / Impact |
|---|---:|---:|---:|
| Articles Written (of 130,248) | — | 130,154 | 99.93% articles retained |
| Clean File Size | 1,006.0 MB | 1,001.4 MB | -4.6 MB markup removed |
| Total Characters | 385,235,102 | 381,876,011 | -3,359,091 chars |
| Distinct Unicode Codepoints | 3,408 | 3,113 | -295 rare/noise codepoints |
| Telugu Script Share (chars) | 80.27% | **81.07%** | **+0.80 pp** (309.58M Telugu chars) |
| Latin Script Share (chars) | 0.92% | **0.46%** | **-50.0%** |
| Magic words (`__NOTOC__`, etc.) | 137 | **0** | -100% |
| ZWNJ (`U+200C`) | 909,814 | **0** | -100% |
| NBSP (`U+00A0`) | 116,967 | **0** | -100% |
| ZWSP / Inline BOM (`U+200B`/`U+FEFF`) | 6,218 | **0** | -100% |
| Leaked Wiki Headings (`== ... ==`) | 185 | **0** | -100% |
| Wiki Table Attributes (`align=`, etc.) | 1,716 | **0** | -100% |
| `<section>` Placeholders & `#cite_note` | 346 | **0** | -100% |
| Pipe characters (`\|`) | 17,907 | 7,147 | -60.1% (remaining are `డా\|\|`, `చూ\|\|`, verse) |

> **Inference:** Reordering HTML unescaping, adding Unicode normalization (especially ZWNJ unification), and filtering table/non-Telugu lines eliminated every major structural wiki leak while actually *increasing* clean Telugu character count (`309,214,432 -> 309,576,689`) by rescuing Telugu text previously trapped inside escaped or malformed markup.

---

## 3. Type-Token & Vocabulary Coverage Analysis

Running [scripts/type_token_v2.py](scripts/type_token_v2.py) with an expanded punctuation/symbol strip set produced [analysis/type_token_v2.txt](analysis/type_token_v2.txt):

### 3.1 Corpus Size, Vocabulary & TTR (`v1` vs. `v2`)

| Metric | `v1` (All Tokens) | `v2` (All Tokens) | `v2` (Telugu-Only Subset) |
|---|---:|---:|---:|
| **Tokens ($N$, Corpus Size)** | 48,747,457 | **48,430,782** | **45,191,056** |
| **Types ($V$, Vocabulary)** | 2,313,510 | **2,212,139** | **1,906,895** |
| **Type / Token Ratio (TTR)** | 0.0475 | **0.0457** | **0.0422** |
| **Hapax Legomena (freq = 1)** | 1,489,857 (64.4% types) | **1,421,810 (64.3% types)** | **1,195,638 (62.7% types)** |
| **Telugu-Only Token Share** | 92.6% | **93.3%** | 100.0% |
| **Latin-Only Token Share** | 1.3% (632,662) | **0.6% (312,474)** | — |
| **Digits-Only Token Share** | 5.0% (2,441,339) | **5.0% (2,409,440)** | — |

### 3.2 Coverage Analysis

| Target Token Coverage | `v1` Types Needed | `v2` Types Needed (All) | `v2` Telugu-Only Types Needed |
|---:|---:|---:|---:|
| **10%** | 13 (0.0006%) | **13** (0.0006%) | **12** (0.0006%) |
| **25%** | 103 (0.0045%) | **101** (0.0046%) | **95** (0.0050%) |
| **50%** | 845 (0.0365%) | **820** (0.0371%) | **724** (0.0380%) |
| **75%** | 10,479 (0.4529%) | **9,882** (0.4467%) | **8,842** (0.4637%) |
| **90%** | 100,766 (4.3555%) | **90,538** (4.0928%) | **76,542** (4.0140%) |
| **95%** | 410,000 (17.7220%) | **369,700** (16.7123%) | **294,753** (15.4572%) |
| **99%** | 1,826,036 (78.9292%) | **1,727,832** (78.1068%) | **1,454,985** (76.3013%) |

![Zipf Rank-Frequency Curve](plots/01_zipf_rank_frequency.png)
![Vocabulary Coverage Curve](plots/02_vocabulary_coverage.png)
![Top 20 Telugu Words](plots/03_top20_telugu_words.png)
![Script Composition](plots/04_script_composition.png)

### 3.3 Observations & Inferences on Type-Token & Coverage
1. **Morphological Richness Drives the Heavy Tail:** Reaching 95% coverage in Telugu requires **294,753 Telugu types** (and **369,700 overall types**), with **64.3% hapax legomena**. Unlike English—where ~5,000–15,000 word types typically cover 95% of general text—Telugu agglutinates case postpositions and tense/person markers directly onto stems, multiplying word forms.
   - *Phase 2 Implication:* Pure word-level models will suffer severe Out-Of-Vocabulary (OOV) sparsity. **Subword tokenization (BPE / SentencePiece) and character-ngram embeddings (FastText)** are essential in Phase 2.
2. **Corpus Domain Skew (Village Stubs):** Look at the top 15 words in `plots/03_top20_telugu_words.png`: `నుండి` (772,573), `ఉన్నాయి` (525,640), `ఉంది` (488,706), `గ్రామం` (451,665), `దూరంలో` (424,829), `ఈ` (398,937), `గ్రామంలో` (314,671), `కి.మీ` (280,942), `కేంద్రం` (253,529), `హెక్టార్లు` (204,544), `సమీప` (197,724), `సౌకర్యం` (179,581). Telugu Wikipedia contains tens of thousands of template-generated Andhra Pradesh & Telangana village census stubs, which slightly flattens the top of the Zipf curve (ranks 1–20) relative to the ideal `-1.0` slope.
3. **Cleaning `v2` Collapsed 101,371 Spurious Types:** Normalizing ZWNJ, stripping residual HTML/punctuation, and filtering English citation lines reduced total types by `101,371` (`2.31M -> 2.21M`) and lowered the 95% coverage threshold by **40,300 types** (`410,000 -> 369,700`).

---

## 4. Sentence Segmentation (`1 Sentence = 1 Line`)

### 4.1 Segmentation Rules ([scripts/segment_sentences.py](scripts/segment_sentences.py))
Naïve splitting on `.` breaks Telugu text on abbreviations, initials, decimals, and verse markers. Our segmenter protects non-boundary markers before splitting on terminal punctuation (`.`, `!`, `?`, `।`, `॥`, `||`) + optional closing quotes/brackets:
- **Telugu & English abbreviations:** `కి.మీ.`, `చ.కి.మీ.`, `సా.శ.`, `సా.శ.పూ.`, `క్రీ.పూ.`, `క్రీ.శ.`, `డా.`, `ప్రొ.`, `శ్రీ.`, `చూ.`, `నెం.`, `రూ.`, `సం.`, `Dr.`, `Mr.`, `Mrs.`, `Vol.`, `pp.`, `e.g.`, `i.e.`, etc. (strictly token-boundary anchored so normal words like `నటి.` are *never* mis-classified as abbreviations like `టి.`).
- **Traditional Telugu `||` abbreviations:** `డా||` (*Dr.*) and `చూ||` (*cf.*) are protected, while end-of-verse/sentence `||` splits cleanly.
- **Multi-dot acronyms & initials:** `ఎస్.టి.డి.`, `ఆర్.ఆర్.సి.బి.`, `U.S.A.`, and single-akshara initials like `పి. భానుమతి` or `పి.భానుమతి`.
- **Numbers & ellipses:** Decimal/version numbers (`32.5`, `4.1855`) and ellipses (`...`).

### 4.2 Output Summary
- **Input Paragraphs:** `2,321,714`
- **Segmented Sentences (`sentences/tewiki_sentences.txt`):** **`5,083,094` sentences** (one per line; first 2,000 saved in [sentences/sample_sentences.txt](sentences/sample_sentences.txt)).

---

## 5. Word Length & Sentence Length Analysis

Computed via [scripts/analyze_lengths.py](scripts/analyze_lengths.py) and saved in [analysis/length_stats.json](analysis/length_stats.json):

| Distribution | Count | Mean | Std Dev | Median | P95 | P99 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| **All Tokens — Char Length** | 48,430,782 | 6.63 | 3.02 | 6 | 12 | 15 | 293 |
| **All Types — Char Length** | 2,212,139 | 9.88 | 4.01 | 9 | 17 | 22 | 293 |
| **Telugu Tokens — Codepoints** | 44,283,256 | 6.79 | 2.85 | 6 | 12 | 15 | 150 |
| **Telugu Tokens — *Aksharas*** | 44,283,256 | **3.29** | 1.28 | **3** | **6** | 7 | 77 |
| **Telugu Types — *Aksharas*** | 1,700,692 | **4.58** | 1.61 | **4** | **7** | 9 | 77 |
| **Sentence Length (Words)** | 5,083,094 | **9.52** | 6.67 | **8** | **21** | 32 | 1,429 |
| **Sentence Length (Chars)** | 5,083,094 | **73.83** | 53.55 | **60** | **171** | 257 | 9,988 |

![Word Length Distribution](plots/05_word_length_distribution.png)
![Sentence Length Distribution](plots/06_sentence_length_distribution.png)

### Observations & Inferences on Lengths
1. **Codepoints vs. *Aksharas* (Syllables):** Telugu tokens average **6.79 Unicode codepoints** yet only **3.29 orthographic *aksharas*** (~2.06 codepoints per *akshara*) because consonant clusters (`C + virama + C`) and vowel *matras* encode multiple Unicode characters per visual syllable.
2. **Type Length > Token Length (`9.88` vs. `6.63` chars):** Frequent function words (`ఈ`, `ఒక`, `ఉంది`, `నుండి`) are short (2–4 *aksharas*), while rare agglutinated compounds/inflections occupy the long tail (4.58 *aksharas* average across types).
3. **Right-Skewed Sentence Lengths with Template Spikes:** Sentences average **9.52 words** (median **8**, P95 **21**). Notice the distinct spikes at 30–65 characters and 5–7 words in `plots/06_sentence_length_distribution.png`—another signature of formulaic village census sentences (`"ఈ గ్రామం ... కి.మీ. దూరంలో ఉంది."`).
4. **Remaining Known Edge Case:** Spot-checking `sample_sentences.txt` revealed rare leftover image-caption lines like `దస్త్రం:Amaravati stupa.` (where an unclosed/nested `[[దస్త్రం:...]]` missed `FILE_OR_CAT`). Filtering lines beginning with `దస్త్రం:` / `File:` is a trivial `v3` refinement before Phase 2 training if desired.

---

## 6. Interactive Dashboard & Reproducibility

- **Dashboard ([app/dashboard.py](app/dashboard.py)):** Built with Streamlit + Plotly to explore `v1 -> v2` cleaning improvements, interactive Zipf & coverage curves, top-50k rank explorer, word/sentence length distributions, sample sentence search, and a live `cleaner_v2 + segment_paragraph` tester.
- **Pipeline Scripts (`scripts/`):** All data generation, cleaning, analysis, segmentation, and plotting steps are deterministic and reproducible from the raw Wikipedia dump.
