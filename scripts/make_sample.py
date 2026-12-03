from wikireader import iter_articles

path = "raw/tewiki-latest-pages-articles.xml.bz2"

with open("analysis/sample_raw.txt", "w", encoding="utf-8") as out:
    for i, (title, text) in enumerate(iter_articles(path)):
        out.write(f"=== {title} ===\n{text}\n\n")
        if i >= 49:
            break

print("saved 50 articles")