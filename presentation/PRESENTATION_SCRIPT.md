# Phase 1 Presentation & Live Demo Script
**Project:** Telugu Text Corpus Engineering, Cleaning & Statistical Profiling  
**Deck:** `presentation/Phase1_Telugu_NLP_Presentation.pptx` (13 Slides)  
**Estimated Duration:** 10–12 minutes (8 min slides + 3–4 min live dashboard demo)  
**Tip for Teams of 4:** Suggested speaker splits are marked (`[Speaker 1]`–`[Speaker 4]`). If presenting solo, simply read straight through!

---

## Slide 1 — Title Slide (~30 sec)
**[Speaker 1]**  
"Good morning/afternoon everyone. Today we are presenting **Phase 1** of our NLP Experiential Learning project: **Telugu Text Corpus Engineering, Cleaning, and Statistical Profiling**.  

Our goal in Phase 1 was not just to download a dataset and count words, but to treat corpus creation as a true **scientific engineering process**—extracting raw Telugu Wikipedia text, auditing errors systematically, iterating on our cleaning pipeline, segmenting paragraphs into clean sentences, and analyzing the linguistic properties of Telugu so we have a rock-solid foundation for Phase 2 models. By the end of Phase 1, we built a **48.43-million-token**, **5.08-million-sentence** clean Telugu corpus along with an interactive **Streamlit analytics dashboard**."

---

## Slide 2 — Language Choice & Phase-1 Objectives (~45 sec)
**[Speaker 1]**  
"For Step 1, we chose **Telugu**, a Dravidian language spoken across Andhra Pradesh and Telangana. Telugu is a fascinating challenge for NLP for three reasons:  
1. First, it is **agglutinative**—grammatical cases and postpositions attach directly onto root words. For example, a single noun like `గ్రామం` (*village*) inflects into `గ్రామంలో` (*in the village*), `గ్రామంనుండి` (*from the village*), and `గ్రామాలకు` (*to the villages*). This causes vocabulary size to explode compared to English.  
2. Second, Telugu uses an **abugida script** (`U+0C00` to `U+0C7F`), where consonants combine with dependent vowel signs (*matras*) and *virama* (`్`) to form multi-codepoint syllables called *aksharas*.  
3. Third, English-centric regexes break easily on Telugu zero-width characters and abbreviations like `కి.మీ.` or `డా||`.  

On the right, you can see our Phase-1 roadmap covering all 10 project instructions—from plain-text acquisition and UTF-8/LF verification, through iterative `v1` to `v2` cleaning, Type-Token and Coverage analysis, sentence segmentation, length distributions, and our final report and dashboard."

---

## Slide 3 — End-to-End Engineering Pipeline (~45 sec)
**[Speaker 1]**  
"Before writing code, we architected a **7-stage modular pipeline** inside `scripts/`.  
- Stage 1 streams the 269 MB compressed Telugu Wikipedia XML dump (`tewiki-latest-pages-articles.xml.bz2`).  
- Stage 2 runs our baseline `v1` wikitext cleaner (`cleaner.py`).  
- Stage 3 runs diagnostic probes—a full character census and Key-Word-In-Context (KWIC) checks—to catch silent leftovers.  
- Stage 4 applies those findings in our refined `v2` cleaner and Unicode normalizer (`cleaner_v2.py`).  
- Stage 5 computes `v2` Type-Token, Zipf, and Coverage metrics.  
- Stage 6 splits paragraphs into one sentence per line (`segment_sentences.py`).  
- Stage 7 profiles word, *akshara*, and sentence lengths, generates plots, and feeds precomputed JSON/TSV summaries into our Streamlit dashboard.  

Notice our key design principle: a 1 GB, 48-million-token corpus cannot be processed live on every web request, so heavy processing runs offline once, allowing the dashboard to load interactively in under a second."

---

## Slide 4 — Corpus Acquisition & Format Verification (Step 3) (~45 sec)
**[Speaker 2]**  
"Moving to Step 3—acquisition and format standardization. Using `wikireader.py`, we stream-parsed the raw `.xml.bz2` dump using Python's `bz2` and `ElementTree.iterparse`, clearing each XML element after reading so memory usage stays tiny. We kept only namespace `0` encyclopedia articles and excluded `#redirect` and Telugu `#దారిమార్పు` redirect pages.  

Out of **130,248** articles scanned, **130,154** (`99.93%`) were retained, producing a **1,001.4 MB** plain-text corpus.  

Next, using `check_clean.py` and `check_v2.py`, we verified the file at the binary byte level—equivalent to `file`, `iconv`, and `dos2unix`:  
- Every byte decodes cleanly as **UTF-8** with zero errors,  
- It contains **zero carriage returns (`\r` = 0)**, meaning pure Unix **LF (`\n`)** line endings, and  
- It has **no UTF-8 BOM** at the start of the file."

---

## Slide 5 — Scientific Error Analysis on Baseline v1 (Steps 6 & 7) (~1 min)
**[Speaker 2]**  
"Step 6 of our instructions emphasized *Experiment, Observation, and Inference*—not stopping at the first output. So after building our baseline `v1` corpus (`tewiki_clean.txt`), we wrote `char_census.py` to count every single Unicode codepoint across all 385 million characters, and `kwic_multi.py` to sample context around suspicious symbols like pipes, brackets, equals signs, and zero-width characters.  

That audit uncovered **five concrete bugs** in `v1`:  
1. **HTML-unescape pass-order bug:** In `cleaner.py`, the HTML tag regex ran *before* `html.unescape()`. Double-escaped ContentTranslation placeholders like `&lt;section rel='cx:Placeholder'&gt;` survived unescaping—leaking **336 `<section>` tags** into our clean text.  
2. **Leaked wiki tables and inline headings:** Unclosed table rows with `align=` or `bgcolor=` leaked **1,716** times, and **185** mid-line headings (`==ఉల్లేఖనలు====మరింత చదవడానికి==`) escaped our start-of-line regex.  
3. **MediaWiki magic words and citations:** **137** directives like `__NOTOC__` and `__NOEDITSECTION__`, plus `#cite_note` anchors and malformed single-brace `{Sfn|...}}` templates remained.  
4. **Invisible Unicode & ZWNJ (`U+200C`) inflation:** We found **116,967** non-breaking spaces and **909,814** Zero-Width Non-Joiners (`U+200C`). Testing ZWNJ normalization empirically across `word_freq_v1.tsv` revealed **178,006 word types** contained ZWNJ—and stripping it collapsed **54,652 duplicate word types** (such as `నెట్‌వర్క్` vs. `నెట్వర్క్` and trailing `రోషన్‌`)! Because ZWNJ is a rendering hint rather than a phoneme, normalizing it dramatically cleans vocabulary counts for Phase 2.  
5. **Non-Telugu bibliography lines:** Pure English citation lists contributed over **632,000** Latin-only tokens."

---

## Slide 6 — Iterative Re-Cleaning Impact: v1 vs. v2 (~45 sec)
**[Speaker 2]**  
"We encoded all five fixes into `cleaner_v2.py` and rebuilt all 130,248 articles from scratch. This table shows the exact before-and-after impact:  
- Magic words, ZWNJ, NBSP, inline headings, table attributes, `<section>` tags, and `#cite_note` anchors all dropped **100% to zero**.  
- Latin character share was cut exactly in half—from **0.92% down to 0.46%**.  
- Pipe characters fell by **60%**, and the remaining `7,147` pipes are legitimate Telugu abbreviations like `డా||` and `చూ||` or Sanskrit verse boundaries.  
- Most importantly, our total Telugu character count actually *increased* slightly from **309.21M to 309.58M**, proving we removed noise while rescuing real Telugu prose previously trapped inside escaped markup. Today, **93.3%** of all tokens in the corpus are pure Telugu-script words."

---

## Slide 7 — Type-Token Analysis & Domain Insights (Step 4) (~50 sec)
**[Speaker 3]**  
"Now let's look at **Type-Token Analysis** on the cleaned `v2` corpus (`type_token_v2.py`):  
- **Corpus Size ($N$):** **48,430,782** tokens overall, of which **45,191,056** are pure Telugu tokens.  
- **Vocabulary ($V$):** **2,212,139** unique types overall (**1,906,895** Telugu-only)—meaning `v2` cleaning eliminated **101,371 spurious word types** compared to `v1`!  
- **Type-Token Ratio (TTR):** **0.0457**, and **Hapax Legomena** (words occurring just once) make up **64.3%** of all types (`1.42 million` words). This high hapax ratio is a direct signature of Telugu's agglutinative suffixation.  

Looking at the Top-20 Telugu Words chart, we made a fascinating **domain inference**: alongside common words like `నుండి` (772k), `ఉన్నాయి` (525k), and `ఉంది` (488k), words like `గ్రామం` (*village*, 451k), `దూరంలో` (*at a distance of*, 424k), `కి.మీ` (280k), and `హెక్టార్లు` (*hectares*, 204k) dominate the top 15! Why? Because Telugu Wikipedia contains tens of thousands of template-generated Andhra Pradesh and Telangana village census stubs. That is a crucial finding for Phase 2—we will need to downsample or deduplicate these stubs before training a general-purpose Language Model."

---

## Slide 8 — Zipf's Law & Coverage Analysis (Step 5) (~45 sec)
**[Speaker 3]**  
"On the left, our log-log rank-frequency plot confirms **Zipf's Law** across 6 orders of magnitude—you can even see the slight plateau in ranks 1–20 caused by those repetitive village-stub phrases, followed by the classic straight power-law slope and heavy tail.  

On the right is our **Coverage Curve**. Just **724** Telugu word types cover **50%** of all Telugu tokens, **76,542** types cover **90%**, and **294,753** Telugu types (**369,700** overall types) are needed to reach **95% coverage**—down by **40,300** types compared to `v1`. Compare that to English, where roughly 5,000–15,000 word types cover 95% of general text! This proves empirically that pure word-level Phase-2 models will suffer severe out-of-vocabulary sparsity, so **subword tokenization (BPE/SentencePiece) and FastText character n-grams** are essential."

---

## Slide 9 — Telugu Sentence Segmentation (Step 8) (~50 sec)
**[Speaker 3]**  
"Step 8 required segmenting paragraphs into clean sentences, **one per line**, without breaking on non-boundary periods. In `segment_sentences.py`, we protect:  
- Telugu and English abbreviations like `కి.మీ.`, `సా.శ.పూ.`, `డా.`, and `ప్రొ.`,  
- Traditional Telugu double-pipe abbreviations `డా||` (*Dr.*) and `చూ||` (*cf.*), while still splitting on verse-ending `||` and dandas (`।`, `॥`),  
- Multi-dot acronyms like `ఎస్.టి.డి.` and single-akshara initials like `పి. భానుమతి`, and  
- Decimal numbers (`32.5`) and ellipses (`...`).  

One quick debugging highlight: during unit testing, a normal sentence ending in `నటి.` (*actress*) failed to split because our initial regex matched the abbreviation `టి.` at the end of `నటి.`! Anchoring abbreviations strictly to word-start boundaries fixed it immediately. Running over **2.32 million** paragraphs produced **5,083,094** clean sentences in `sentences/tewiki_sentences.txt`, ready for Phase-2 training."

---

## Slide 10 — Word Length & Akshara Analysis (Step 9a) (~40 sec)
**[Speaker 4]**  
"For Step 9, we analyzed word lengths in two ways inside `analyze_lengths.py`: raw **Unicode codepoints** and true **Telugu orthographic *aksharas* (syllables)**—because a single Telugu syllable like `గ్రా` uses 4 Unicode codepoints (`గ + ్ + ర + ా`).  

Across **44.28 million** pure Telugu tokens:  
- Mean token length is **6.79 codepoints** (median 6), which corresponds to just **3.29 *aksharas*** (median 3)—about **2.06 codepoints per syllable**.  
- Across unique word *types*, however, mean length jumps to **9.88 codepoints** (**4.58 *aksharas***), confirming that high-frequency function words are short while rare agglutinated words and compounds form the long tail."

---

## Slide 11 — Sentence Length Analysis (Step 9b) (~35 sec)
**[Speaker 4]**  
"Across all **5.08 million** segmented sentences:  
- Sentences average **9.52 words** (median **8**, 95th percentile **21** words), and **73.83 characters** (median **60**, 95th percentile **171** characters).  
- Look at the sharp spikes around **5–7 words** and **30–65 characters** on the histograms—again reflecting those formulaic village-stub sentences (`ఈ గ్రామం ... కి.మీ. దూరంలో ఉంది.`).  
- Practically, knowing that **95% of sentences are 21 words or fewer** tells us that a sequence length of **64–128 subword tokens** will comfortably cover over 99% of sentences in Phase-2 neural models."

---

## Slide 12 — Live Dashboard Demo Walkthrough (~3–4 min)
**[Speaker 4 — Switch screen to terminal / browser]**  
"Instead of leaving our work in static text files, we built an interactive **Streamlit + Plotly Corpus Explorer** (`app/dashboard.py`). Let's walk through it live."

### Exact Demo Steps & Narration:
1. **Launch (or pre-open in browser):**
   ```bash
   streamlit run app/dashboard.py
   ```
   - *Narration:* "At the top, you see our live KPI summary cards pulled from our precomputed `v2` JSONs: **48.43M tokens**, **2.21M types**, **81.07% Telugu script purity**, **5.08M sentences**, and **3.29 mean *aksharas* per word**."
2. **Click Tab 1 (`1. Cleaning Audit (v1 -> v2)`):**
   - *Narration:* "Here is the exact before-and-after cleaning audit table and script breakdown donut chart—showing `magic_words`, `zwnj`, `nbsp`, `table_attr`, and `section_tag` all dropping to **0**, and Telugu-only tokens reaching **93.3%**."
3. **Click Tab 2 (`2. Zipf & Coverage Explorer`):**
   - *Action:* Toggle between **All Cleaned Tokens** and **Telugu-Only Tokens**, then drag the **Rank Explorer slider** from `1` to `10,000`.  
   - *Narration:* "Here we can inspect the interactive log-log Zipf plot and coverage curve, and use the slider to browse any band of our Top-50,000 ranked Telugu vocabulary—seeing village-stub terms at Rank 1 vs. general vocabulary around Rank 10,000."
4. **Click Tab 3 (`3. Word & Sentence Lengths`):**
   - *Narration:* "Side-by-side interactive histograms comparing Unicode codepoints vs. Telugu *aksharas*, plus the sentence-length distribution and percentile table."
5. **Click Tab 4 (`4. Corpus & KWIC Search`):**
   - *Action:* Type `హైదరాబాద్` or `భాష` (or leave default `తెలుగు`) in the search box.  
   - *Narration:* "This searches both our Top-50k vocabulary table and our 2,000-sentence preview sample instantaneously—verifying clean segmentation in real examples."
6. **Click Tab 5 (`5. Live Pipeline Playground`):**
   - *Action:* Click **"Run Cleaner v2 + Sentence Segmenter"** on the pre-filled noisy wikitext snippet (which includes `'''bold'''`, `[[links]]`, `<ref>`, `32.5 కి.మీ.`, `డా|| రావు`, `== చరిత్ర ==`, and `__NOEDITSECTION__`).  
   - *Narration:* "Finally, this tab runs our actual `clean_wikitext_v2` and `segment_paragraph` functions live! You can see it strips all wikitext, magic words, and references, keeps `32.5 కి.మీ.` and `డా|| రావు` intact, and splits cleanly into exact Telugu sentences one per line."

---

## Slide 13 — Conclusions & Phase 2 Roadmap (~45 sec)
**[Speaker 4]**  
"To wrap up: Phase 1 delivered a rigorously audited, UTF-8/LF-clean, **48.43M-token / 5.08M-sentence** Telugu corpus, documented in `REPORT.md` and hosted cleanly on GitHub (`github.com/nagasathya-06/NLP-EL`).  

In **Phase 2**, every architectural choice directly follows our Phase-1 observations:  
1. **Word2Vec vs. FastText + SentencePiece BPE** to solve Telugu's 64.3% hapax sparsity,  
2. **Stub-downsampled N-gram & Neural Language Models** (LSTM / Mini-Transformer) benchmarked via perplexity,  
3. **Telugu Named Entity Recognition** (BiLSTM-CRF & IndicBERT/MuRIL), and  
4. Plugging an **Embedding Explorer, Next-Word Predictor, and Live NER Highlighter** right into Tab 6 of this same dashboard.  

Thank you! We are happy to take any questions."

---

## Expected Viva / Jury Q&A Cheat Sheet

1. **Q: Why did you remove ZWNJ (`U+200C`) instead of keeping it?**  
   *A:* In our `v1` empirical check on `word_freq_v1.tsv`, `178,006` word types contained `U+200C`—many due to inconsistent typing (`నెట్‌వర్క్` vs. `నెట్వర్క్`) or invisible trailing ZWNJs (`రోషన్‌`). Stripping ZWNJ collapsed **54,652 duplicate word types** without altering phonemic content, which prevents embedding and LM count fragmentation in Phase 2.
2. **Q: Why does Telugu need ~295k words for 95% coverage while English needs far fewer?**  
   *A:* Telugu is agglutinative—case markers, pluralizers, and postpositions attach directly to root nouns/verbs (`గ్రామం`, `గ్రామంలో`, `గ్రామానికి`), multiplying surface forms and creating a `64.3%` hapax legomena rate.
3. **Q: Why wasn't the 1 GB corpus pushed directly to GitHub?**  
   *A:* GitHub enforces a 100 MB per-file limit (`tewiki-latest-pages-articles.xml.bz2` is 269 MB; `tewiki_clean_v2.txt` and `tewiki_sentences.txt` are ~1 GB each). We committed all deterministic scripts, compact JSON/TSV summaries, Top-50k vocabulary, 2,000-line preview samples, plots, report, and dashboard (4.36 MB total) so anyone can reproduce the full 1 GB corpus cleanly.
4. **Q: How did you verify UTF-8 and LF line endings on Windows?**  
   *A:* Using `check_clean.py` and `check_v2.py` in binary mode: verified `data.count(b"\r") == 0`, `not data.startswith(b"\xef\xbb\xbf")`, and `data.decode("utf-8")` succeeded with zero errors across the entire ~1 GB file.
5. **Q: What remaining edge cases did you observe?**  
   *A:* Spot-checking `sample_sentences.txt` showed rare unclosed `దస్త్రం:` (`File:`) image-caption lines and heavy repetition from template-generated village census stubs—both documented in `REPORT.md` to guide `v3` filtering and Phase-2 LM sampling.
