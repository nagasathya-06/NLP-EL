import re
from collections import Counter
from wikireader import iter_articles
from cleaner import clean_wikitext

path = "raw/tewiki-latest-pages-articles.xml.bz2"
TE = re.compile(r"[\u0C00-\u0C7F]")

# ---------- A. over-deletion ----------
rows = []
for i, (title, raw) in enumerate(iter_articles(path)):
    clean = clean_wikitext(raw)
    before = len(TE.findall(raw))
    after = len(TE.findall(clean))
    if before > 0:
        rows.append((after / before, before, after, title))
    if i >= 49:
        break

rows.sort()
print("A. Articles that kept the LEAST Telugu:")
for ratio, b, a, t in rows[:8]:
    print(f"   {ratio:4.0%} kept | {b:6} -> {a:6} | {t}")

# ---------- B. leftovers in clean text ----------
text = open("clean/sample_clean.txt", encoding="utf-8").read()
text = re.sub(r"^=== .* ===$", "", text, flags=re.M)
suspects = {
    "pipe |":        r"\|",
    "brackets":      r"\[\[|\]\]",
    "braces":        r"[{}]",
    "image file":    r"\.(?:jpg|jpeg|png|svg|gif)\b",
    "thumb / px":    r"\bthumb\b|\d+px",
    "angle < >":     r"[<>]",
    "equals =":      r"=",
}
print("\nB. Leftovers (count + 3 examples with context):")
for name, pat in suspects.items():
    hits = list(re.finditer(pat, text, re.I))
    print(f"\n{name}: {len(hits)}")
    for m in hits[:3]:
        s = max(0, m.start() - 40)
        print("    ...", text[s:m.end() + 40].replace("\n", " "))

# ---------- C. remaining Latin words ----------
latin_words = Counter(re.findall(r"[A-Za-z]+", text))
print("\nC. Most common Latin words left:")
print(latin_words.most_common(15))