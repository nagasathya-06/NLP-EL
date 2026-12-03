import re
import html


UNCLOSED = {"count": 0}


def remove_nested(text, open_, close):
    """Delete every open_ ... close block, handling nesting by counting depth."""
    out = []
    depth = 0
    i = 0
    n = len(text)
    while i < n:
        if text.startswith(open_, i):
            depth += 1
            i += len(open_)
        elif depth > 0 and text.startswith(close, i):
            depth -= 1
            i += len(close)
        elif depth == 0:
            out.append(text[i])
            i += 1
        else:
            i += 1
    if depth > 0:                 # ended inside a block: everything after it was deleted
        UNCLOSED["count"] += 1
    return "".join(out)


FILE_OR_CAT = re.compile(
    r"\[\[(?:File|Image|Category|దస్త్రం|వర్గం|బొమ్మ):[^\[\]]*\]\]"
    r"|\[\[[^\[\]|]*\.(?:jpe?g|png|svg|gif|webp|tiff?)(?:\|[^\[\]]*)?\]\]",
    re.I,
)
SIMPLE_LINK = re.compile(r"\[\[([^\[\]|]+)(?:\|([^\[\]]*))?\]\]")

# tags whose contents are NOT prose: delete the whole element
NON_PROSE_TAGS = re.compile(
    r"<(gallery|mapframe|maplink|imagemap|math|chem|timeline|syntaxhighlight|source|score)\b"
    r"[^>]*?(?:/>|>.*?</\1\s*>)",
    re.S | re.I,
)


def _unwrap_link(m):
    return m.group(2) if m.group(2) else m.group(1)


def clean_wikitext(text):
    # 1. delete whole blocks
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)              # comments
    text = NON_PROSE_TAGS.sub("", text)                              # gallery, mapframe, ... (v2)
    text = re.sub(r"<ref[^>]*/>", "", text)                          # self-closing refs
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)      # refs
    text = remove_nested(text, "{{", "}}")                           # templates
    text = remove_nested(text, "{|", "|}")                           # tables

    # 2. links: repeat until nothing changes, so nested links resolve from inside out
    while True:
        before = text
        text = FILE_OR_CAT.sub("", text)
        text = SIMPLE_LINK.sub(_unwrap_link, text)
        if text == before:
            break
    text = text.replace("[[", "").replace("]]", "")                  # unclosed links (v2)

    # 3. external links and bare URLs
    text = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", text)
    text = re.sub(r"\[https?://[^\]\s]*\]", "", text)
    text = re.sub(r"https?://\S+", "", text)

    # 4. unwrap formatting
    text = re.sub(r"'{2,}", "", text)
    text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)
    text = html.unescape(text)

    # 5. line-level cleanup
    text = re.sub(r"^=+.*?=+\s*$", "", text, flags=re.M)
    text = re.sub(r"^[*#:;]+\s*", "", text, flags=re.M)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()