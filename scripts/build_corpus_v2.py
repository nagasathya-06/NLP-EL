import re
import time
import cleaner_v2
from wikireader import iter_articles
from cleaner_v2 import clean_wikitext_v2

RAW_PATH = "raw/tewiki-latest-pages-articles.xml.bz2"
OUT_CORPUS = "clean/tewiki_clean_v2.txt"
OUT_SAMPLE = "clean/sample_clean_v2.txt"
OUT_STATS = "analysis/article_stats_v2.tsv"

TE = re.compile(r"[\u0C00-\u0C7F]")
LIMIT = None


def main():
    start = time.time()
    n_articles = n_kept = 0
    total_raw_te = total_clean_te = 0
    sample_lines_written = 0

    with open(OUT_CORPUS, "w", encoding="utf-8", newline="\n") as out, \
         open(OUT_SAMPLE, "w", encoding="utf-8", newline="\n") as samp, \
         open(OUT_STATS, "w", encoding="utf-8", newline="\n") as stats:

        stats.write("title\traw_telugu\tclean_telugu\tunclosed\n")

        for title, raw in iter_articles(RAW_PATH):
            n_articles += 1
            before = cleaner_v2.UNCLOSED["count"]
            clean = clean_wikitext_v2(raw)
            unclosed = cleaner_v2.UNCLOSED["count"] - before

            raw_te = len(TE.findall(raw))
            clean_te = len(TE.findall(clean))
            total_raw_te += raw_te
            total_clean_te += clean_te
            stats.write(f"{title}\t{raw_te}\t{clean_te}\t{unclosed}\n")

            if clean_te > 0 and clean:
                out.write(clean + "\n\n")
                n_kept += 1
                if sample_lines_written < 2000:
                    block = f"=== {title} ===\n{clean}\n\n"
                    samp.write(block)
                    sample_lines_written += block.count("\n")

            if n_articles % 5000 == 0:
                print(
                    f"{n_articles} articles | kept {n_kept} | {time.time() - start:.0f}s",
                    flush=True,
                )

            if LIMIT and n_articles >= LIMIT:
                break

    elapsed = time.time() - start
    print(f"\nDone: {n_articles} articles read, {n_kept} written, {elapsed:.1f}s")
    print(f"Total Telugu chars: raw={total_raw_te:,} -> clean_v2={total_clean_te:,}")
    print("Unclosed-block events:", cleaner_v2.UNCLOSED["count"])


if __name__ == "__main__":
    main()
