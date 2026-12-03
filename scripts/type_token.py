import re
import time
from collections import Counter

VERSION = "v1"
path = "clean/tewiki_clean.txt"

PUNCT = ".,;:!?\"'()[]{}<>-–—_/\\|*&%=+#@~`^…‘’“”"
TE = re.compile(r"[\u0C00-\u0C7F]")
LAT = re.compile(r"[A-Za-z]")
DIG = re.compile(r"[0-9]")


def tokenize(line):
    for tok in line.split():
        tok = tok.strip(PUNCT)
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


report = []


def say(msg=""):
    print(msg, flush=True)
    report.append(msg)


# ---------- count ----------
counts = Counter()
tokens = 0
start = time.time()
with open(path, encoding="utf-8", newline="\n") as f:
    for i, line in enumerate(f, 1):
        toks = list(tokenize(line))
        tokens += len(toks)
        counts.update(toks)
        if i % 500000 == 0:
            print(f"{i} lines | {tokens} tokens | {len(counts)} types | {time.time() - start:.0f}s", flush=True)

types = len(counts)
say(f"Tokens (corpus size): {tokens}")
say(f"Types:                {types}")
say(f"Type/token ratio:     {types / tokens:.4f}")

# ---------- sort by frequency (ties broken alphabetically, so runs are reproducible) ----------
ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))

hapax = sum(1 for n in counts.values() if n == 1)
say(f"Hapax types (freq 1): {hapax} = {hapax / types:.1%} of types, {hapax / tokens:.2%} of tokens")

# ---------- coverage + full frequency table ----------
thresholds = [10, 25, 50, 75, 90, 95, 99]
need = {}
cum = 0
t_idx = 0
with open(f"analysis/word_freq_{VERSION}.tsv", "w", encoding="utf-8", newline="\n") as out:
    out.write("rank\tword\tfreq\tcum_pct\n")
    for rank, (w, n) in enumerate(ranked, 1):
        cum += n
        pct = 100 * cum / tokens
        out.write(f"{rank}\t{w}\t{n}\t{pct:.4f}\n")
        while t_idx < len(thresholds) and pct >= thresholds[t_idx]:
            need[thresholds[t_idx]] = rank
            t_idx += 1

say("\nCoverage: how many types are needed")
for t in thresholds:
    r = need.get(t)
    say(f"  {t:3}% of tokens <- {r} types ({r / types:.4%} of all types)")

# ---------- what kinds of types are there? ----------
type_n, token_n = Counter(), Counter()
for w, n in counts.items():
    k = kind(w)
    type_n[k] += 1
    token_n[k] += n
say("\nBy kind:                types      tokens")
for k in type_n:
    say(f"  {k:16} {type_n[k]:10} {token_n[k]:11}  ({token_n[k] / tokens:.1%} of tokens)")

# ---------- samples at several ranks ----------
with open(f"analysis/freq_samples_{VERSION}.txt", "w", encoding="utf-8", newline="\n") as out:
    for first in (1, 1000, 10000, 100000, 1000000):
        out.write(f"--- ranks {first} to {first + 19} ---\n")
        for r in range(first - 1, min(first + 19, len(ranked))):
            w, n = ranked[r]
            out.write(f"{r + 1}\t{w}\t{n}\n")

with open(f"analysis/type_token_{VERSION}.txt", "w", encoding="utf-8", newline="\n") as out:
    out.write("\n".join(report) + "\n")
say(f"\nDone in {time.time() - start:.0f}s")