import re
from wikireader import iter_articles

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
        blocks = top_level_blocks(raw, "{{", "}}")
        blocks.sort(key=lambda b: len(TE.findall(b)), reverse=True)
        with open("analysis/debug_loss.txt", "w", encoding="utf-8") as out:
            out.write(f"{len(blocks)} top-level templates\n\n")
            for b in blocks[:5]:
                out.write(f"--- {len(TE.findall(b))} Telugu chars ---\n{b[:600]}\n\n")
        break
print("done")