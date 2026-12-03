import json
import unicodedata
from collections import Counter

PATH = "clean/tewiki_clean_v2.txt"


def group(ch):
    cat = unicodedata.category(ch)
    first = unicodedata.name(ch, "UNNAMED").split()[0]
    if ch in " \n":
        return "space/newline"
    if cat[0] in "LMN":
        return f"{first} ({cat})"
    return f"category {cat}"


def main():
    counts = Counter()
    with open(PATH, "r", encoding="utf-8", newline="\n") as f:
        for line in f:
            counts.update(line)

    total = sum(counts.values())
    by_group = Counter()
    for ch, n in counts.items():
        by_group[group(ch)] += n

    with open("analysis/char_census_v2.tsv", "w", encoding="utf-8", newline="\n") as out:
        out.write("codepoint\tname\tcategory\tcount\n")
        for ch, n in counts.most_common():
            out.write(f"U+{ord(ch):04X}\t{unicodedata.name(ch, 'UNNAMED')}\t{unicodedata.category(ch)}\t{n}\n")

    telugu_chars = sum(n for ch, n in counts.items() if 0x0C00 <= ord(ch) <= 0x0C7F)
    latin_chars = sum(n for ch, n in counts.items() if ("A" <= ch <= "Z") or ("a" <= ch <= "z"))
    digit_chars = sum(n for ch, n in counts.items() if ch.isdigit())

    summary = {
        "total_chars": total,
        "distinct_chars": len(counts),
        "telugu_chars": telugu_chars,
        "telugu_pct": round(100.0 * telugu_chars / total, 2),
        "latin_chars": latin_chars,
        "latin_pct": round(100.0 * latin_chars / total, 2),
        "digit_chars": digit_chars,
        "digit_pct": round(100.0 * digit_chars / total, 2),
        "top_groups": [{"group": g, "count": n, "pct": round(100.0 * n / total, 2)} for g, n in by_group.most_common(15)],
    }
    with open("analysis/char_census_v2_summary.json", "w", encoding="utf-8", newline="\n") as out:
        json.dump(summary, out, indent=2)

    print(f"Total chars: {total:,} | Distinct: {len(counts)} | Telugu: {summary['telugu_pct']}%")


if __name__ == "__main__":
    main()
