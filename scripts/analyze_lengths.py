import json
import re
import time
import unicodedata
from collections import Counter
import numpy as np

CLEAN_CORPUS = "clean/tewiki_clean_v2.txt"
SENTENCE_CORPUS = "sentences/tewiki_sentences.txt"

STRIP_CHARS = (
    ".,;:!?\"'()[]{}<>-–—_/\\|*&%=+#@~`^…‘’“”"
    "•→←↑↓°₹$£€†‡§¶।॥«»′″−×÷"
)
TE_ONLY_RE = re.compile(r"^[\u0C00-\u0C7F]+$")
TE_CHAR = re.compile(r"[\u0C00-\u0C7F]")
VIRAMA = "\u0C4D"


def count_telugu_aksharas(word):
    """
    Approximate orthographic syllable (akshara) count in Telugu:
    a consonant + virama + consonant forms a single conjunct akshara,
    and dependent vowel signs / anusvara / visarga attach to the base akshara.
    """
    aksharas = 0
    prev_virama = False
    for ch in word:
        cp = ord(ch)
        if not (0x0C00 <= cp <= 0x0C7F):
            prev_virama = False
            continue
        cat = unicodedata.category(ch)
        if ch == VIRAMA:
            prev_virama = True
            continue
        # Independent vowels (0C05-0C14) or consonants (0C15-0C39)
        if (0x0C05 <= cp <= 0x0C14) or (0x0C15 <= cp <= 0x0C39):
            if not prev_virama:
                aksharas += 1
            prev_virama = False
        elif cat in ("Mn", "Mc"):
            # Matras, anusvara, visarga attach to current akshara
            prev_virama = False
        else:
            aksharas += 1
            prev_virama = False
    return max(aksharas, 1) if word else 0


def summarize_counter(counter):
    total = sum(counter.values())
    if total == 0:
        return {}
    vals = np.array(sorted(counter.keys()), dtype=np.int64)
    weights = np.array([counter[int(k)] for k in vals], dtype=np.int64)
    cum = np.cumsum(weights)

    mean = float(np.sum(vals * weights) / total)
    var = float(np.sum(((vals - mean) ** 2) * weights) / total)
    std = float(np.sqrt(var))

    def pct(p):
        target = (p / 100.0) * total
        idx = int(np.searchsorted(cum, target, side="left"))
        return int(vals[min(idx, len(vals) - 1)])

    return {
        "count": int(total),
        "mean": round(mean, 3),
        "std": round(std, 3),
        "min": int(vals[0]),
        "p5": pct(5),
        "p25": pct(25),
        "median": pct(50),
        "p75": pct(75),
        "p90": pct(90),
        "p95": pct(95),
        "p99": pct(99),
        "max": int(vals[-1]),
    }


def main():
    t0 = time.time()

    # 1. Word length distributions (token-weighted and type-weighted)
    word_char_tok = Counter()
    word_char_type = Counter()
    te_akshara_tok = Counter()
    te_akshara_type = Counter()
    te_char_tok = Counter()
    te_char_type = Counter()

    with open("analysis/word_freq_v2.tsv", encoding="utf-8") as f:
        next(f)
        for line in f:
            _, w, freq_s, _ = line.rstrip("\n").split("\t")
            freq = int(freq_s)
            clen = len(w)
            word_char_type[clen] += 1
            word_char_tok[clen] += freq
            if TE_ONLY_RE.match(w):
                te_char_type[clen] += 1
                te_char_tok[clen] += freq
                ak = count_telugu_aksharas(w)
                te_akshara_type[ak] += 1
                te_akshara_tok[ak] += freq

    # 2. Sentence length distributions (words per sentence, chars per sentence)
    sent_words = Counter()
    sent_chars = Counter()
    with open(SENTENCE_CORPUS, encoding="utf-8", newline="\n") as f:
        for i, line in enumerate(f, 1):
            s = line.strip()
            if not s:
                continue
            toks = [t.strip(STRIP_CHARS) for t in s.split()]
            toks = [t for t in toks if t]
            w_len = len(toks)
            c_len = len(s)
            if w_len > 0:
                sent_words[w_len] += 1
                sent_chars[c_len] += 1
            if i % 1000000 == 0:
                print(f"Analyzed {i:,} sentences | {time.time() - t0:.0f}s", flush=True)

    # Save TSV histograms
    with open("analysis/word_length_dist.tsv", "w", encoding="utf-8", newline="\n") as out:
        out.write("length\tall_token_count\tall_type_count\tte_char_token_count\tte_akshara_token_count\tte_akshara_type_count\n")
        max_l = max(max(word_char_tok.keys(), default=1), max(te_akshara_tok.keys(), default=1))
        for l in range(1, min(max_l, 80) + 1):
            out.write(
                f"{l}\t{word_char_tok[l]}\t{word_char_type[l]}\t"
                f"{te_char_tok[l]}\t{te_akshara_tok[l]}\t{te_akshara_type[l]}\n"
            )

    with open("analysis/sentence_length_dist.tsv", "w", encoding="utf-8", newline="\n") as out:
        out.write("words_per_sentence\tsentence_count\n")
        for l in sorted(sent_words.keys()):
            out.write(f"{l}\t{sent_words[l]}\n")

    with open("analysis/sentence_char_length_dist.tsv", "w", encoding="utf-8", newline="\n") as out:
        out.write("chars_per_sentence\tsentence_count\n")
        for l in sorted(sent_chars.keys()):
            out.write(f"{l}\t{sent_chars[l]}\n")

    stats = {
        "word_char_length_tokens": summarize_counter(word_char_tok),
        "word_char_length_types": summarize_counter(word_char_type),
        "telugu_char_length_tokens": summarize_counter(te_char_tok),
        "telugu_akshara_length_tokens": summarize_counter(te_akshara_tok),
        "telugu_akshara_length_types": summarize_counter(te_akshara_type),
        "sentence_word_length": summarize_counter(sent_words),
        "sentence_char_length": summarize_counter(sent_chars),
    }

    with open("analysis/length_stats.json", "w", encoding="utf-8", newline="\n") as out:
        json.dump(stats, out, indent=2)

    print("Length analysis summary:")
    for k, v in stats.items():
        print(f"  {k}: count={v['count']:,}, mean={v['mean']}, median={v['median']}, p95={v['p95']}, max={v['max']}")
    print(f"Done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
