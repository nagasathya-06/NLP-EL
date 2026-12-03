import re
from wikireader import iter_articles
from cleaner import remove_nested, NON_PROSE_TAGS

path = "raw/tewiki-latest-pages-articles.xml.bz2"
TARGET = "మధుబాబు"
TE = re.compile(r"[\u0C00-\u0C7F]")


def top_level_blocks(text, open_, close):
    blocks, depth, start, i = [], 0, 0, 0
    while i < len(text):
        if text.startswith(open_, i):
            if depth == 0:
                start = i
            depth += 1
            i += len(open_)
        elif depth > 0 and text.startswith(close, i):
            depth -= 1
            i += len(close)
            if depth == 0:
                blocks.append(text[start:i])
        else:
            i += 1
    if depth > 0:
        blocks.append("UNCLOSED>>" + text[start:])
    return blocks


for title, raw in iter_articles(path):
    if title == TARGET:
        t = re.sub(r"<!--.*?-->", "", raw, flags=re.S)       # same steps as the cleaner,
        t = NON_PROSE_TAGS.sub("", t)                         # up to the point just
        t = re.sub(r"<ref[^>]*/>", "", t)                     # before tables are removed
        t = re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.S)
        t = remove_nested(t, "{{", "}}")

        blocks = top_level_blocks(t, "{|", "|}")
        with open("analysis/debug_tables.txt", "w", encoding="utf-8") as out:
            out.write(f"{len(blocks)} top-level tables\n\n")
            for b in blocks:
                n = len(TE.findall(b))
                out.write(f"--- {n} Telugu chars, {len(b)} total, starts: {b[:12]!r} ---\n")
                out.write(b[:700] + "\n   ...\n" + b[-300:] + "\n\n")
        break
print("done")