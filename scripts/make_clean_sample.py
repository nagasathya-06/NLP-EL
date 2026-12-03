import re
from wikireader import iter_articles
from cleaner import clean_wikitext

path = "raw/tewiki-latest-pages-articles.xml.bz2"

with open("clean/sample_clean.txt", "w", encoding="utf-8") as out:
    for i, (title, text) in enumerate(iter_articles(path)):
        out.write(f"=== {title} ===\n{clean_wikitext(text)}\n\n")
        if i >= 49:
            break

text = open("clean/sample_clean.txt", encoding="utf-8").read()
telugu = len(re.findall(r"[\u0C00-\u0C7F]", text))
latin = len(re.findall(r"[A-Za-z]", text))
print("Total characters:", len(text))
print("Telugu:", telugu, "| Latin:", latin)