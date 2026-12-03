import json
import re

V1_PATH = "clean/tewiki_clean.txt"
V2_PATH = "clean/tewiki_clean_v2.txt"

PATTERNS = {
    "magic_words": re.compile(r"__[A-Z0-9_]+__"),
    "zwnj": re.compile(r"\u200c"),
    "nbsp": re.compile(r"\u00a0"),
    "zwsp_bom": re.compile(r"[\u200b\ufeff\u00ad]"),
    "wiki_heading": re.compile(r"={2,}[^=\n]{1,150}={2,}"),
    "table_attr": re.compile(r"\b(?:align|valign|bgcolor|colspan|rowspan|class|style)\s*=", re.I),
    "cite_note": re.compile(r"#cite_note-"),
    "section_tag": re.compile(r"</?section\b", re.I),
    "pipe": re.compile(r"\|"),
    "sq_brackets": re.compile(r"\[|\]"),
}


def inspect_file(path):
    data = open(path, "rb").read()
    cr = data.count(b"\r")
    bom = data.startswith(b"\xef\xbb\xbf")
    text = data.decode("utf-8")
    lines = text.count("\n")
    chars = len(text)
    te = len(re.findall(r"[\u0C00-\u0C7F]", text))
    la = len(re.findall(r"[A-Za-z]", text))
    counts = {name: len(pat.findall(text)) for name, pat in PATTERNS.items()}
    return {
        "bytes": len(data),
        "cr_count": cr,
        "has_bom": bom,
        "valid_utf8": True,
        "lines": lines,
        "chars": chars,
        "telugu_chars": te,
        "latin_chars": la,
        "telugu_pct": round(100.0 * te / chars, 2),
        "latin_pct": round(100.0 * la / chars, 2),
        "noise_counts": counts,
    }


def main():
    v1 = inspect_file(V1_PATH)
    v2 = inspect_file(V2_PATH)
    out = {"v1": v1, "v2": v2}
    with open("analysis/cleaning_comparison.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2)

    print("=== File & Noise Comparison: v1 vs v2 ===")
    print(f"Size (MB):      {v1['bytes']/1e6:.1f} -> {v2['bytes']/1e6:.1f}")
    print(f"CR count (\\r):  {v1['cr_count']} -> {v2['cr_count']}")
    print(f"UTF-8 / No-BOM: {v2['valid_utf8']} / {not v2['has_bom']}")
    print(f"Telugu share:   {v1['telugu_pct']}% -> {v2['telugu_pct']}%")
    print(f"Latin share:    {v1['latin_pct']}% -> {v2['latin_pct']}%")
    print("\nArtifact reduction:")
    for k in PATTERNS:
        c1, c2 = v1["noise_counts"][k], v2["noise_counts"][k]
        print(f"  {k:14} {c1:9,} -> {c2:9,}")


if __name__ == "__main__":
    main()
