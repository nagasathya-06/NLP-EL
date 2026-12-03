import bz2

path = "raw/tewiki-latest-pages-articles.xml.bz2"

with bz2.open(path, "rt", encoding="utf-8") as f:
    for i, line in enumerate(f):
        print(line.rstrip())
        if i >= 60:
            break