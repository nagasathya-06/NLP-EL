import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

os.makedirs("plots", exist_ok=True)

# Nirmala UI renders Telugu script cleanly on Windows; fallback to DejaVu Sans
plt.rcParams["font.sans-serif"] = ["Nirmala UI", "Noto Sans Telugu", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 150


def plot_zipf_and_coverage(tt_v2):
    all_curve = tt_v2["all_tokens"]["zipf_curve"]
    te_curve = tt_v2["telugu_only"]["zipf_curve"]

    ranks_all = np.array([p["rank"] for p in all_curve])
    freq_all = np.array([p["freq"] for p in all_curve])
    cov_all = np.array([p["cum_pct"] for p in all_curve])

    ranks_te = np.array([p["rank"] for p in te_curve])
    cov_te = np.array([p["cum_pct"] for p in te_curve])

    # 1. Zipf's Law log-log plot
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.loglog(ranks_all, freq_all, linewidth=2.2, color="#1f77b4", label="Observed (Cleaned v2 Corpus)")
    # Zipf ideal reference line anchored at rank 10
    idx10 = np.argmin(np.abs(ranks_all - 10))
    c_anchor = freq_all[idx10] * (ranks_all[idx10] ** 1.0)
    ideal_y = c_anchor / ranks_all
    ax.loglog(ranks_all, ideal_y, "--", linewidth=1.4, color="#d62728", alpha=0.8, label="Ideal Zipf slope (-1.0)")
    ax.set_title("Zipf's Law: Word Rank vs. Frequency (Telugu Wikipedia v2)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Word Frequency Rank (log scale)")
    ax.set_ylabel("Token Frequency (log scale)")
    ax.grid(True, which="both", linestyle=":", alpha=0.5)
    ax.legend()
    fig.tight_layout()
    fig.savefig("plots/01_zipf_rank_frequency.png")
    plt.close(fig)

    # 2. Cumulative Vocabulary Coverage Curve
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.semilogx(ranks_all, cov_all, linewidth=2.4, color="#2ca02c", label="All Tokens (v2)")
    ax.semilogx(ranks_te, cov_te, linewidth=2.0, linestyle="--", color="#ff7f0e", label="Telugu-only Tokens (v2)")

    cov_map = tt_v2["all_tokens"]["coverage"]
    for pct_str in ["50", "75", "90", "95"]:
        r = cov_map[pct_str]
        p = int(pct_str)
        ax.scatter([r], [p], color="#d62728", zorder=5, s=36)
        ax.annotate(
            f"{p}% ({r:,})",
            xy=(r, p),
            xytext=(r * 1.15, p - 5.5),
            fontsize=8.5,
            arrowprops=dict(arrowstyle="->", color="#666", lw=0.8),
        )

    ax.set_title("Vocabulary Coverage Curve: Types Required vs. Corpus Coverage", fontsize=13, fontweight="bold")
    ax.set_xlabel("Number of Top Word Types (log scale)")
    ax.set_ylabel("Cumulative Token Coverage (%)")
    ax.set_ylim(0, 103)
    ax.grid(True, which="both", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig("plots/02_vocabulary_coverage.png")
    plt.close(fig)


def plot_top_words_and_v1_v2(tt_v2):
    # 3. Top 20 Telugu Words
    top20 = tt_v2["top_100_telugu"][:20]
    words = [item["word"] for item in reversed(top20)]
    freqs = [item["freq"] for item in reversed(top20)]

    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    ax.barh(words, freqs, color="#3b82f6")
    ax.set_title("Top 20 Most Frequent Telugu Words (v2 Clean Corpus)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Token Frequency")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    for i, v in enumerate(freqs):
        ax.text(v + max(freqs) * 0.01, i, f"{v:,}", va="center", fontsize=8)
    ax.set_xlim(0, max(freqs) * 1.14)
    fig.tight_layout()
    fig.savefig("plots/03_top20_telugu_words.png")
    plt.close(fig)

    # 4. Script Composition Breakdown (All tokens v2)
    kinds = tt_v2["by_kind"]
    labels = list(kinds.keys())
    tok_pcts = [kinds[k]["token_pct"] for k in labels]
    type_counts = [kinds[k]["types"] for k in labels]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.5))
    colors = ["#2563eb", "#f59e0b", "#10b981", "#ef4444"]
    ax1.bar(labels, tok_pcts, color=colors)
    ax1.set_title("Token Share by Script Class (%)", fontweight="bold")
    ax1.set_ylabel("% of Tokens")
    ax1.tick_params(axis="x", rotation=18)
    for i, v in enumerate(tok_pcts):
        ax1.text(i, v + 1.2, f"{v:.1f}%", ha="center", fontsize=9)
    ax1.set_ylim(0, 108)

    ax2.bar(labels, [c / 1e3 for c in type_counts], color=colors)
    ax2.set_title("Unique Word Types by Script Class (Thousands)", fontweight="bold")
    ax2.set_ylabel("Types (Thousands)")
    ax2.tick_params(axis="x", rotation=18)
    for i, v in enumerate(type_counts):
        ax2.text(i, v / 1e3 + max(type_counts) / 1e3 * 0.02, f"{v:,}", ha="center", fontsize=8.5)
    ax2.set_ylim(0, max(type_counts) / 1e3 * 1.15)

    fig.suptitle("Corpus Composition by Token Script Category (v2)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig("plots/04_script_composition.png")
    plt.close(fig)


def plot_word_lengths(length_stats):
    df = pd.read_csv("analysis/word_length_dist.tsv", sep="\t")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8))

    sub_c = df[df["length"] <= 28]
    ax1.bar(sub_c["length"], sub_c["te_char_token_count"] / 1e6, color="#6366f1", alpha=0.85, label="Token-weighted")
    ax1.axvline(length_stats["telugu_char_length_tokens"]["mean"], color="#dc2626", linestyle="--", lw=1.6,
                label=f"Mean = {length_stats['telugu_char_length_tokens']['mean']:.2f}")
    ax1.axvline(length_stats["telugu_char_length_tokens"]["median"], color="#16a34a", linestyle="-.", lw=1.6,
                label=f"Median = {length_stats['telugu_char_length_tokens']['median']}")
    ax1.set_title("Telugu Word Length (Unicode Codepoints)", fontweight="bold")
    ax1.set_xlabel("Characters per Word")
    ax1.set_ylabel("Token Count (Millions)")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.legend(fontsize=8.5)

    sub_a = df[df["length"] <= 14]
    ax2.bar(sub_a["length"], sub_a["te_akshara_token_count"] / 1e6, color="#0ea5e9", alpha=0.85, label="Token-weighted")
    ax2.axvline(length_stats["telugu_akshara_length_tokens"]["mean"], color="#dc2626", linestyle="--", lw=1.6,
                label=f"Mean = {length_stats['telugu_akshara_length_tokens']['mean']:.2f}")
    ax2.axvline(length_stats["telugu_akshara_length_tokens"]["median"], color="#16a34a", linestyle="-.", lw=1.6,
                label=f"Median = {length_stats['telugu_akshara_length_tokens']['median']}")
    ax2.set_title("Telugu Word Length (Orthographic Aksharas)", fontweight="bold")
    ax2.set_xlabel("Aksharas (Syllables) per Word")
    ax2.set_ylabel("Token Count (Millions)")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(fontsize=8.5)

    fig.suptitle("Telugu Word Length Analysis: Codepoints vs. Aksharas", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig("plots/05_word_length_distribution.png")
    plt.close(fig)


def plot_sentence_lengths(length_stats):
    sw = pd.read_csv("analysis/sentence_length_dist.tsv", sep="\t")
    sc = pd.read_csv("analysis/sentence_char_length_dist.tsv", sep="\t")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8))

    sw_sub = sw[sw["words_per_sentence"] <= 60]
    ax1.bar(sw_sub["words_per_sentence"], sw_sub["sentence_count"] / 1e3, color="#10b981", alpha=0.85)
    ax1.axvline(length_stats["sentence_word_length"]["mean"], color="#dc2626", linestyle="--", lw=1.6,
                label=f"Mean = {length_stats['sentence_word_length']['mean']:.2f}")
    ax1.axvline(length_stats["sentence_word_length"]["median"], color="#1d4ed8", linestyle="-.", lw=1.6,
                label=f"Median = {length_stats['sentence_word_length']['median']}")
    ax1.set_title("Sentence Length Distribution (Words, <= 60)", fontweight="bold")
    ax1.set_xlabel("Words per Sentence")
    ax1.set_ylabel("Sentence Count (Thousands)")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.legend(fontsize=8.5)

    sc_sub = sc[sc["chars_per_sentence"] <= 400]
    ax2.plot(sc_sub["chars_per_sentence"], sc_sub["sentence_count"] / 1e3, color="#8b5cf6", lw=1.8)
    ax2.fill_between(sc_sub["chars_per_sentence"], sc_sub["sentence_count"] / 1e3, color="#8b5cf6", alpha=0.25)
    ax2.axvline(length_stats["sentence_char_length"]["mean"], color="#dc2626", linestyle="--", lw=1.6,
                label=f"Mean = {length_stats['sentence_char_length']['mean']:.1f}")
    ax2.axvline(length_stats["sentence_char_length"]["median"], color="#1d4ed8", linestyle="-.", lw=1.6,
                label=f"Median = {length_stats['sentence_char_length']['median']}")
    ax2.set_title("Sentence Length Distribution (Characters, <= 400)", fontweight="bold")
    ax2.set_xlabel("Characters per Sentence")
    ax2.set_ylabel("Sentence Count (Thousands)")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(fontsize=8.5)

    fig.suptitle("Sentence Length Analysis (Telugu Segmented Corpus)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig("plots/06_sentence_length_distribution.png")
    plt.close(fig)


def main():
    with open("analysis/type_token_v2_summary.json", encoding="utf-8") as f:
        tt_v2 = json.load(f)
    with open("analysis/length_stats.json", encoding="utf-8") as f:
        length_stats = json.load(f)

    plot_zipf_and_coverage(tt_v2)
    plot_top_words_and_v1_v2(tt_v2)
    plot_word_lengths(length_stats)
    plot_sentence_lengths(length_stats)
    print("Generated 6 plots in plots/")


if __name__ == "__main__":
    main()
