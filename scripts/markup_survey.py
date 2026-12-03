import re

text = open("analysis/sample_raw.txt", encoding="utf-8").read()

patterns = {
    "template open  {{":     r"\{\{",
    "link open      [[":     r"\[\[",
    "bold/italic    ''":     r"''",
    "ref tag        <ref":   r"<ref",
    "any HTML tag   <x>":    r"</?[a-zA-Z][^>]*>",
    "comment        <!--":   r"<!--",
    "heading        == x ==": r"^=+.*=+\s*$",
    "table start    {|":     r"\{\|",
    "bullet line    * ":     r"^\*",
    "numbered line  # ":     r"^#",
    "external link  [http":  r"\[https?://",
    "HTML entity    &x;":    r"&[a-zA-Z]+;",
}

print("Total characters:", len(text))
print()
for name, pat in patterns.items():
    n = len(re.findall(pat, text, flags=re.MULTILINE))
    print(f"{name:26} {n}")

telugu = len(re.findall(r"[\u0C00-\u0C7F]", text))
latin = len(re.findall(r"[A-Za-z]", text))
print()
print("Telugu code points:", telugu)
print("Latin letters:     ", latin)