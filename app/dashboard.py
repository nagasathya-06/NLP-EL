import json
import os
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from cleaner_v2 import clean_wikitext_v2
from segment_sentences import segment_paragraph

st.set_page_config(
    page_title="Telugu NLP Corpus Explorer — Phase 1",
    page_icon="📜",
    layout="wide",
)


@st.cache_data
def load_json(rel_path):
    with open(ROOT / rel_path, encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_tsv(rel_path):
    return pd.read_csv(ROOT / rel_path, sep="\t")


@st.cache_data
def load_lines(rel_path, limit=300):
    lines = []
    with open(ROOT / rel_path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= limit:
                break
            lines.append(line.rstrip("\n"))
    return lines


st.title("Telugu NLP Experiential Learning — Corpus Analytics Dashboard")
st.caption("Phase 1: Wikipedia Corpus Extraction, Iterative Cleaning (v1 -> v2), Type-Token & Coverage, Sentence Segmentation & Length Profiling")

tt_v2 = load_json("analysis/type_token_v2_summary.json")
length_stats = load_json("analysis/length_stats.json")
clean_cmp = load_json("analysis/cleaning_comparison.json")
char_sum = load_json("analysis/char_census_v2_summary.json")
top_words = load_tsv("analysis/word_freq_v2_top50000.tsv")

# Top KPI cards
all_tok = tt_v2["all_tokens"]
te_tok = tt_v2["telugu_only"]
sent_len = length_stats["sentence_word_length"]
word_ak = length_stats["telugu_akshara_length_tokens"]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Tokens (v2)", f"{all_tok['tokens']:,}")
c2.metric("Unique Types (v2)", f"{all_tok['types']:,}", f"TTR {all_tok['ttr']:.4f}")
c3.metric("Telugu Script Purity", f"{char_sum['telugu_pct']}%", f"v1: {clean_cmp['v1']['telugu_pct']}%")
c4.metric("Segmented Sentences", f"{sent_len['count']:,}", f"Mean {sent_len['mean']} words")
c5.metric("Mean Telugu Word", f"{word_ak['mean']} aksharas", f"{length_stats['telugu_char_length_tokens']['mean']} chars")

tabs = st.tabs([
    "1. Cleaning Audit (v1 -> v2)",
    "2. Zipf & Coverage Explorer",
    "3. Word & Sentence Lengths",
    "4. Corpus & KWIC Search",
    "5. Live Pipeline Playground",
    "6. Phase 2 Roadmap",
])

# --- Tab 1: Cleaning Audit ---
with tabs[0]:
    st.subheader("Iterative Cleaning Comparison: Baseline (v1) vs. Refined (v2)")
    col_a, col_b = st.columns([1.2, 1])

    noise_rows = []
    for k, v1_cnt in clean_cmp["v1"]["noise_counts"].items():
        v2_cnt = clean_cmp["v2"]["noise_counts"][k]
        reduction = ((v1_cnt - v2_cnt) / v1_cnt * 100.0) if v1_cnt > 0 else 0.0
        noise_rows.append({
            "Artifact Pattern": k,
            "v1 Count": v1_cnt,
            "v2 Count": v2_cnt,
            "Reduction (%)": round(reduction, 2),
        })
    noise_df = pd.DataFrame(noise_rows)

    with col_a:
        st.dataframe(noise_df, use_container_width=True, hide_index=True)

    with col_b:
        kinds = tt_v2["by_kind"]
        kind_df = pd.DataFrame([
            {"Category": k, "Types": v["types"], "Tokens": v["tokens"], "Token Share (%)": v["token_pct"]}
            for k, v in kinds.items()
        ])
        fig_kind = px.pie(kind_df, names="Category", values="Tokens", title="v2 Token Script Breakdown", hole=0.4)
        st.plotly_chart(fig_kind, use_container_width=True)

    st.markdown("**Key v2 Improvements:** Fixed HTML-unescape ordering (caught escaped `<section>` placeholders), stripped MediaWiki magic words (`__NOTOC__`, `__NOEDITSECTION__`), normalized `U+00A0` NBSP & zero-width noise (`U+200C` ZWNJ collapsed redundant word types), removed inline `== Heading ==` markers and leaked wiki-table rows, and filtered non-Telugu bibliography lines.")

# --- Tab 2: Zipf & Coverage ---
with tabs[1]:
    st.subheader("Type-Token, Zipf's Law & Interactive Vocabulary Coverage")

    subset_choice = st.radio("Token Subset", ["All Cleaned Tokens (v2)", "Telugu-Only Tokens (v2)"], horizontal=True)
    sub_data = all_tok if subset_choice.startswith("All") else te_tok

    cov_col1, cov_col2 = st.columns([1.3, 1])
    curve_df = pd.DataFrame(sub_data["zipf_curve"])

    with cov_col1:
        fig_zipf = px.line(
            curve_df,
            x="rank",
            y="freq",
            log_x=True,
            log_y=True,
            title="Zipf Rank-Frequency Curve (Log-Log)",
            labels={"rank": "Frequency Rank", "freq": "Frequency"},
        )
        st.plotly_chart(fig_zipf, use_container_width=True)

    with cov_col2:
        fig_cov = px.line(
            curve_df,
            x="rank",
            y="cum_pct",
            log_x=True,
            title="Cumulative Vocabulary Coverage (%)",
            labels={"rank": "Top-K Word Types (log)", "cum_pct": "Corpus Coverage (%)"},
        )
        st.plotly_chart(fig_cov, use_container_width=True)

    cov_table = pd.DataFrame([
        {
            "Target Coverage": f"{t}%",
            "Types Needed": r,
            "% of Vocabulary": round(100.0 * r / sub_data["types"], 4),
        }
        for t, r in sub_data["coverage"].items()
    ])
    st.dataframe(cov_table, use_container_width=True, hide_index=True)

    st.markdown("### Rank Explorer (Top 50,000 Words)")
    max_rank_view = st.slider("Inspect words starting from rank:", 1, 49900, 1, step=100)
    st.dataframe(
        top_words[(top_words["rank"] >= max_rank_view) & (top_words["rank"] < max_rank_view + 50)],
        use_container_width=True,
        hide_index=True,
    )

# --- Tab 3: Word & Sentence Lengths ---
with tabs[2]:
    st.subheader("Word Length & Sentence Length Profiling")
    wl_df = load_tsv("analysis/word_length_dist.tsv")
    sl_df = load_tsv("analysis/sentence_length_dist.tsv")

    l1, l2 = st.columns(2)
    with l1:
        wl_sub = wl_df[wl_df["length"] <= 28]
        fig_wl = go.Figure()
        fig_wl.add_trace(go.Bar(x=wl_sub["length"], y=wl_sub["te_char_token_count"], name="Unicode Codepoints"))
        fig_wl.add_trace(go.Bar(x=wl_sub["length"], y=wl_sub["te_akshara_token_count"], name="Telugu Aksharas"))
        fig_wl.update_layout(
            barmode="overlay",
            title="Telugu Word Length Distribution (Codepoints vs. Aksharas)",
            xaxis_title="Length",
            yaxis_title="Token Count",
        )
        fig_wl.update_traces(opacity=0.72)
        st.plotly_chart(fig_wl, use_container_width=True)

    with l2:
        sl_sub = sl_df[sl_df["words_per_sentence"] <= 60]
        fig_sl = px.bar(
            sl_sub,
            x="words_per_sentence",
            y="sentence_count",
            title="Sentence Length Distribution (Words per Sentence, <= 60)",
            labels={"words_per_sentence": "Words per Sentence", "sentence_count": "Sentences"},
        )
        st.plotly_chart(fig_sl, use_container_width=True)

    summary_rows = []
    for metric_name, st_dict in length_stats.items():
        summary_rows.append({"Metric": metric_name, **st_dict})
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

# --- Tab 4: Corpus & KWIC Search ---
with tabs[3]:
    st.subheader("Search Top-50k Vocabulary & Sample Sentences")
    query = st.text_input("Search Telugu word or substring (e.g., గ్రామం, హైదరాబాద్, భాష):", "తెలుగు")

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.markdown("**Matching Vocabulary Entries (Top 50k)**")
        if query.strip():
            hits = top_words[top_words["word"].astype(str).str.contains(query.strip(), regex=False, na=False)].head(50)
            st.dataframe(hits, use_container_width=True, hide_index=True)

    with col_s2:
        st.markdown("**Matching Segmented Sentences (from 2,000-sentence sample)**")
        sample_sents = load_lines("sentences/sample_sentences.txt", limit=2000)
        if query.strip():
            matched = [s for s in sample_sents if query.strip() in s][:25]
            if matched:
                for idx, s in enumerate(matched, 1):
                    st.markdown(f"`{idx}.` {s}")
            else:
                st.info("No matches in the 2,000-sentence preview sample.")

# --- Tab 5: Live Pipeline Playground ---
with tabs[4]:
    st.subheader("Test the Wikitext v2 Cleaner & Telugu Sentence Segmenter Live")
    default_raw = (
        "'''గుంటూరు''' [[ఆంధ్రప్రదేశ్]] లోని ఒక నగరం.<ref>Source</ref> "
        "ఇది విజయవాడకు సుమారు 32.5 కి.మీ. దూరంలో ఉంది. డా|| రావు గారు ఈ విషయాన్ని తెలిపారు! "
        "== చరిత్ర == 2022 లో జిల్లాల పునర్వ్యవస్థీకరణ జరిగింది.__NOEDITSECTION__"
    )
    raw_input = st.text_area("Paste raw Telugu wikitext or paragraph:", default_raw, height=130)
    if st.button("Run Cleaner v2 + Sentence Segmenter"):
        cleaned = clean_wikitext_v2(raw_input)
        st.markdown("**1. Cleaned Plain Text (v2):**")
        st.code(cleaned, language="text")
        sents = []
        for para in cleaned.splitlines():
            sents.extend(segment_paragraph(para))
        st.markdown("**2. Segmented Sentences (1 per line):**")
        for i, s in enumerate(sents, 1):
            st.write(f"{i}. {s}")

# --- Tab 6: Phase 2 Roadmap ---
with tabs[5]:
    st.subheader("Phase 2 Planned Extensions (Built on This Clean Corpus)")
    st.markdown("""
    Because `sentences/tewiki_sentences.txt` is already normalized, UTF-8/LF-clean, and segmented one sentence per line, Phase 2 models can train directly on it:
    1. **Subword & Word Embeddings (FastText / Word2Vec / SentencePiece):**
       - Compare Word2Vec vs. FastText (subword character n-grams handle Telugu's rich agglutinative suffixes like `-లో`, `-నుండి`, `-కు`, `-ద్వారా`).
       - Add an interactive *Nearest Neighbors & 2D UMAP/t-SNE Semantic Map* tab here.
    2. **Telugu Language Models (N-gram + Neural LSTM / Mini-Transformer):**
       - Benchmark Kneser-Ney 3-gram/5-gram vs. PyTorch LSTM/Transformer perplexity and next-word prediction.
    3. **Telugu Named Entity Recognition (NER):**
       - Fine-tune IndicBERT / MuRIL or BiLSTM-CRF on WikiAnn / Naamapadam Telugu NER datasets for `PER`, `LOC`, `ORG`.
    """)
