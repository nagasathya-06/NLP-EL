path = "raw/tewiki-latest-pages-articles.xml.bz2"

with open(path, "rb") as f:
    header = f.read(3)

print("First bytes:", header)