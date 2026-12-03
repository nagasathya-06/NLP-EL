import re
import time
import cleaner
from wikireader import iter_articles
from cleaner import clean_wikitext

path = "raw/tewiki-latest-pages-articles.xml.bz2"
TE = re.compile(r"[\u0C00-\u0C7F]")

LIMIT = None       # set to None for the full run

start = time.time()
n_articles = n_kept = 0

with open("clean/tewiki_clean.txt", "w", encoding="utf-8", newline="\n") as out, \
     open("analysis/article_stats.tsv", "w", encoding="utf-8", newline="\n") as stats:

    stats.write("title\traw_telugu\tclean_telugu\tunclosed\n")

    for title, raw in iter_articles(path):
        n_articles += 1
        before = cleaner.UNCLOSED["count"]
        clean = clean_wikitext(raw)
        unclosed = cleaner.UNCLOSED["count"] - before

        raw_te = len(TE.findall(raw))
        clean_te = len(TE.findall(clean))
        stats.write(f"{title}\t{raw_te}\t{clean_te}\t{unclosed}\n")

        if clean_te > 0:
            out.write(clean + "\n\n")
            n_kept += 1

        if n_articles % 1000 == 0:
            print(f"{n_articles} articles | kept {n_kept} | {time.time() - start:.0f}s", flush=True)

        if LIMIT and n_articles >= LIMIT:
            break

print(f"\nDone: {n_articles} articles read, {n_kept} written, {time.time() - start:.0f}s")
print("Unclosed-block events:", cleaner.UNCLOSED["count"])