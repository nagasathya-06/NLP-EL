import unicodedata

words = ["తెలుగు", "క్ష", "ప్రేమ", "స్త్రీ"]

for w in words:
    print("\nWord:", w, "| len:", len(w))
    for ch in w:
        print(hex(ord(ch)), unicodedata.name(ch))