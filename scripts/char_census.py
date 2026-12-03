import unicodedata
from collections import Counter

path = "clean/tewiki_clean.txt"

counts = Counter()
with open(path, "r", encoding="utf-8", newline="\n") as f:
    for line in f:
        counts.update(line)          # counts every character in the line

total = sum(counts.values())
print("Total characters:   ", total)
print("Distinct characters:", len(counts))


def group(ch):
    cat = unicodedata.category(ch)
    first = unicodedata.name(ch, "UNNAMED").split()[0]
    if ch in " \n":
        return "space/newline"
    if cat[0] in "LMN":                       # letters, marks, numbers
        return f"{first} ({cat})"             # e.g. TELUGU (Mc), LATIN (Ll), DIGIT (Nd)
    return f"category {cat}"                  # e.g. category Po = punctuation


by_group = Counter()
for ch, n in counts.items():
    by_group[group(ch)] += n

print("\nBy group:")
for g, n in by_group.most_common(15):
    print(f"  {g:24} {n:12}  {n / total:6.2%}")

print("\nTop 30 characters that are NOT Telugu, Latin, digit or space:")
shown = 0
for ch, n in counts.most_common():
    g = group(ch)
    if g.startswith(("TELUGU", "LATIN", "DIGIT", "space")):
        continue
    print(f"  U+{ord(ch):04X}  {unicodedata.name(ch, 'UNNAMED'):42} {n}")
    shown += 1
    if shown == 30:
        break

telugu = [(ch, n) for ch, n in counts.items() if 0x0C00 <= ord(ch) <= 0x0C7F]
print("\nDistinct Telugu-block characters used:", len(telugu))
print("Rarest 10:")
for ch, n in sorted(telugu, key=lambda x: x[1])[:10]:
    print(f"  U+{ord(ch):04X}  {unicodedata.name(ch, 'UNNAMED'):42} {n}")

with open("analysis/char_census.tsv", "w", encoding="utf-8", newline="\n") as out:
    out.write("codepoint\tname\tcategory\tcount\n")
    for ch, n in counts.most_common():
        out.write(f"U+{ord(ch):04X}\t{unicodedata.name(ch, 'UNNAMED')}\t{unicodedata.category(ch)}\t{n}\n")
print("\nfull table saved to analysis/char_census.tsv")