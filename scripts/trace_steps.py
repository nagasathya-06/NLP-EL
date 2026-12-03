import re
import html
from wikireader import iter_articles
from cleaner import remove_nested, NON_PROSE_TAGS, FILE_OR_CAT, SIMPLE_LINK, _unwrap_link

path = "raw/tewiki-latest-pages-articles.xml.bz2"
TARGETS = {"మధుబాబు", "త్రేతాయుగం"}
TE = re.compile(r"[\u0C00-\u0C7F]")


def links(text):
    while True:
        before = text
        text = FILE_OR_CAT.sub("", text)
        text = SIMPLE_LINK.sub(_unwrap_link, text)
        if text == before:
            break
    return text.replace("[[", "").replace("]]", "")


def external(text):
    text = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", text)
    text = re.sub(r"\[https?://[^\]\s]*\]", "", text)
    return re.sub(r"https?://\S+", "", text)


def formatting(text):
    text = re.sub(r"'{2,}", "", text)
    text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)
    return html.unescape(text)


def lines(text):
    text = re.sub(r"^=+.*?=+\s*$", "", text, flags=re.M)
    return re.sub(r"^[*#:;]+\s*", "", text, flags=re.M)


steps = [
    ("comments",          lambda t: re.sub(r"<!--.*?-->", "", t, flags=re.S)),
    ("non-prose tags",    lambda t: NON_PROSE_TAGS.sub("", t)),
    ("self-closing refs", lambda t: re.sub(r"<ref[^>]*/>", "", t)),
    ("refs",              lambda t: re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.S)),
    ("templates",         lambda t: remove_nested(t, "{{", "}}")),
    ("tables",            lambda t: remove_nested(t, "{|", "|}")),
    ("links",             links),
    ("external links",    external),
    ("formatting/html",   formatting),
    ("headings/lists",    lines),
]

found = 0
for title, raw in iter_articles(path):
    if title in TARGETS:
        found += 1
        text = raw
        print(f"\n=== article #{found} | raw length {len(raw)} | Telugu {len(TE.findall(raw))} ===")
        for name, fn in steps:
            before = len(TE.findall(text))
            text = fn(text)
            after = len(TE.findall(text))
            print(f"{name:18} {before:6} -> {after:6}   lost {before - after}")
        if found == len(TARGETS):
            break