import json
import re
import time
from collections import Counter

VERSION = "v2"
INPUT_PATH = "clean/tewiki_clean_v2.txt"

# Expanded punctuation & symbol strip set (keeps internal hyphens/dots when part of acronyms/numbers)
STRIP_CHARS = (
    ".,;:!?\"'()[]{}<>-–—_/\\|*&%=+#@~`^…‘’“”"
    "•→←↑↓°₹$£€†‡§¶।॥«»′″−×÷"
)

TE = re.compile(r"[\u0C00-\u0C7F]")
LAT = re.compile(r"[A-Za-z]")
DIG = re.compile(r"[0-9\u0C66-\u0C6F]")


def tokenize(line):
    for tok in line.split():
        tok = tok.strip(STRIP_CHARS)
        if tok:
            yield tok


def kind(w):
    te, la, di = bool(TE.search(w)), bool(LAT.search(w)), bool(DIG.search(w))
    if te and not la and not di:
        return "telugu only"
    if la and not te and not di:
        return "latin only"
    if di and not te and not la:
        return "digits only"
    return "mixed / other"


def compute_coverage(ranked, total_tokens, thresholds):
    need = {}
    curve = []
    cum = 0
    t_idx = 0
    sample_ranks = {
        1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000,
        10000, 20000, 50000, 100000, 200000, 400000, 500000,
        1000000, 1500000, len(ranked),
    }
    for rank, (w, n) in enumerate(ranked, 1):
        cum += n
        pct = 100.0 * cum / total_tokens
        while t_idx < len(thresholds) and pct >= thresholds[t_idx]:
            need[thresholds[t_idx]] = rank
            t_idx += 1
        if rank in sample_ranks or (rank <= 5000 and rank % 250 == 0) or rank % 50000 == 0:
            curve.append({"rank": rank, "cum_pct": round(pct, 4), "freq": n})
    return need, curve


def main():
    start = time.time()
    counts = Counter()
    tokens = 0

    with open(INPUT_PATH, encoding="utf-8", newline="\n") as f:
        for i, line in enumerate(f, 1):
            toks = list(tokenize(line))
            tokens += len(toks)
            counts.update(toks)
            if i % 500000 == 0:
                print(
                    f"{i} lines | {tokens:,} tokens | {len(counts):,} types | {time.time() - start:.0f}s",
                    flush=True,
                )

    types = len(counts)
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    hapax = sum(1 for n in counts.values() if n == 1)
    thresholds = [10, 25, 50, 75, 90, 95, 99]

    report = []

    def say(msg=""):
        print(msg, flush=True)
        report.append(msg)

    say(f"Tokens (corpus size): {tokens}")
    say(f"Types:                {types}")
    say(f"Type/token ratio:     {types / tokens:.4f}")
    say(f"Hapax types (freq 1): {hapax} = {hapax / types:.1%} of types, {hapax / tokens:.2%} of tokens")

    # Full ranked frequency table + top-50k lightweight table
    need = {}
    cum = 0
    t_idx = 0
    sample_ranks = {
        1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000,
        10000, 20000, 50000, 100000, 200000, 400000, 500000,
        1000000, 1500000, types,
    }
    zipf_curve = []

    with open(f"analysis/word_freq_{VERSION}.tsv", "w", encoding="utf-8", newline="\n") as out, \
         open(f"analysis/word_freq_{VERSION}_top50000.tsv", "w", encoding="utf-8", newline="\n") as top_out:
        out.write("rank\tword\tfreq\tcum_pct\n")
        top_out.write("rank\tword\tfreq\tcum_pct\n")
        for rank, (w, n) in enumerate(ranked, 1):
            cum += n
            pct = 100.0 * cum / tokens
            row = f"{rank}\t{w}\t{n}\t{pct:.4f}\n"
            out.write(row)
            if rank <= 50000:
                top_out.write(row)
            while t_idx < len(thresholds) and pct >= thresholds[t_idx]:
                need[thresholds[t_idx]] = rank
                t_idx += 1
            if rank in sample_ranks or (rank <= 5000 and rank % 250 == 0) or rank % 50000 == 0:
                zipf_curve.append({"rank": rank, "freq": n, "cum_pct": round(pct, 4)})

    say("\nCoverage: how many types are needed (all tokens)")
    for t in thresholds:
        r = need.get(t)
        say(f"  {t:3}% of tokens <- {r} types ({r / types:.4%} of all types)")

    type_n, token_n = Counter(), Counter()
    for w, n in counts.items():
        k = kind(w)
        type_n[k] += 1
        token_n[k] += n

    say("\nBy kind:                types      tokens")
    for k in ("telugu only", "latin only", "digits only", "mixed / other"):
        say(f"  {k:16} {type_n[k]:10} {token_n[k]:11}  ({token_n[k] / tokens:.1%} of tokens)")

    # Pure Telugu lexical sub-analysis
    te_ranked = [(w, n) for w, n in ranked if kind(w) == "telugu only"]
    te_tokens = sum(n for _, n in te_ranked)
    te_types = len(te_ranked)
    te_hapax = sum(1 for _, n in te_ranked if n == 1)
    te_need, te_curve = compute_coverage(te_ranked, te_tokens, thresholds)

    say(f"\n--- Telugu-only lexical subset ---")
    say(f"Telugu tokens:        {te_tokens}")
    say(f"Telugu types:         {te_types}")
    say(f"Telugu TTR:           {te_types / te_tokens:.4f}")
    say(f"Telugu hapax types:   {te_hapax} = {te_hapax / te_types:.1%} of Telugu types")
    for t in thresholds:
        r = te_need.get(t)
        say(f"  {t:3}% of Telugu tokens <- {r} types ({r / te_types:.4%} of Telugu types)")

    with open(f"analysis/freq_samples_{VERSION}.txt", "w", encoding="utf-8", newline="\n") as out:
        for first in (1, 1000, 10000, 100000, 1000000):
            out.write(f"--- ranks {first} to {first + 19} ---\n")
            for r in range(first - 1, min(first + 19, len(ranked))):
                w, n = ranked[r]
                out.write(f"{r + 1}\t{w}\t{n}\n")

    with open(f"analysis/type_token_{VERSION}.txt", "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join(report) + "\n")

    summary = {
        "version": VERSION,
        "all_tokens": {
            "tokens": tokens,
            "types": types,
            "ttr": round(types / tokens, 6),
            "hapax_types": hapax,
            "hapax_type_pct": round(100.0 * hapax / types, 2),
            "hapax_token_pct": round(100.0 * hapax / tokens, 2),
            "coverage": {str(t): need[t] for t in thresholds},
            "zipf_curve": zipf_curve,
        },
        "telugu_only": {
            "tokens": te_tokens,
            "types": te_types,
            "ttr": round(te_types / te_tokens, 6),
            "hapax_types": te_hapax,
            "hapax_type_pct": round(100.0 * te_hapax / te_types, 2),
            "coverage": {str(t): te_need[t] for t in thresholds},
            "zipf_curve": te_curve,
        },
        "by_kind": {
            k: {
                "types": type_n[k],
                "tokens": token_n[k],
                "token_pct": round(100.0 * token_n[k] / tokens, 2),
            }
            for k in ("telugu only", "latin only", "digits only", "mixed / other")
        },
        "top_100": [{"rank": i + 1, "word": w, "freq": n} for i, (w, n) in enumerate(ranked[:100])],
        "top_100_telugu": [{"rank": i + 1, "word": w, "freq": n} for i, (w, n) in enumerate(te_ranked[:100])],
    }
    with open(f"analysis/type_token_{VERSION}_summary.json", "w", encoding="utf-8", newline="\n") as out:
        json.dump(summary, out, ensure_ascii=False, indent=2)

    print(f"\nDone in {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
