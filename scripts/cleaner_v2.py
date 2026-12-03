import html
import re
import unicodedata


UNCLOSED = {"count": 0}

TE_CHAR = re.compile(r"[\u0C00-\u0C7F]")

# Tags whose entire contents are non-prose metadata/code/markup
NON_PROSE_TAGS = re.compile(
    r"<(gallery|mapframe|maplink|imagemap|math|chem|timeline|syntaxhighlight|"
    r"source|score|templatestyles|references|graph|categorytree|indicator|hiero|section)\b"
    r"[^>]*?(?:/>|>.*?</\1\s*>)",
    re.S | re.I,
)

FILE_OR_CAT = re.compile(
    r"\[\[(?:File|Image|Category|Media|Special|దస్త్రం|వర్గం|బొమ్మ|మీడియా|ప్రత్యేక):[^\[\]]*\]\]"
    r"|\[\[[^\[\]|]*\.(?:jpe?g|png|svg|gif|webp|tiff?|ogg|ogv|webm|mp3|mp4|pdf)(?:\|[^\[\]]*)?\]\]",
    re.I,
)
SIMPLE_LINK = re.compile(r"\[\[([^\[\]|]+)(?:\|([^\[\]]*))?\]\]")

TABLE_ATTR_RE = re.compile(
    r"\b(?:align|valign|bgcolor|colspan|rowspan|cellpadding|cellspacing|border|class|style)\s*=\s*[\"']?",
    re.I,
)


def remove_nested(text, open_, close):
    """Delete every open_ ... close block, handling nesting by counting depth."""
    out = []
    depth = 0
    i = 0
    n = len(text)
    len_open = len(open_)
    len_close = len(close)
    while i < n:
        if text.startswith(open_, i):
            depth += 1
            i += len_open
        elif depth > 0 and text.startswith(close, i):
            depth -= 1
            i += len_close
        elif depth == 0:
            out.append(text[i])
            i += 1
        else:
            i += 1
    if depth > 0:
        UNCLOSED["count"] += 1
    return "".join(out)


def _unwrap_link(m):
    return m.group(2) if m.group(2) else m.group(1)


def normalize_unicode(text):
    """Apply NFC normalization and normalize invisible/non-breaking whitespace."""
    text = unicodedata.normalize("NFC", text)
    # Non-breaking / full-width spaces -> ASCII space
    text = re.sub(r"[\u00a0\u2007\u202f\u3000]", " ", text)
    # Remove zero-width & soft-hyphen artifacts (including inconsistent ZWNJ)
    text = re.sub(r"[\u200b\u200c\u200d\ufeff\u00ad]", "", text)
    return text


def clean_wikitext_v2(text):
    """Clean raw Telugu MediaWiki wikitext into normalized plain Telugu prose."""
    # 1. Strip raw HTML comments, non-prose blocks, and refs
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = NON_PROSE_TAGS.sub("", text)
    text = re.sub(r"<ref[^>]*/>", "", text, flags=re.I)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S | re.I)

    # 2. Unescape HTML entities BEFORE stripping residual/double-escaped HTML tags
    text = html.unescape(text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = NON_PROSE_TAGS.sub("", text)
    text = re.sub(r"<ref[^>]*/>", "", text, flags=re.I)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S | re.I)

    # 3. Remove nested templates and tables
    text = remove_nested(text, "{{", "}}")
    text = remove_nested(text, "{|", "|}")
    # Malformed single-brace citation templates like {Sfn|...}}
    text = re.sub(
        r"\{(?:sfn|cite|citation|harvnb|refn?)[^}\n]*\}\}?",
        "",
        text,
        flags=re.I,
    )
    text = text.replace("{{", "").replace("}}", "")

    # 4. Resolve internal links from inside out
    text = re.sub(
        r"(?:\[\[)?[^\s\[\]{}]+\.(?:jpe?g|png|svg|gif|webp|tiff?)\|[^\n\]\}]*[\]\}]",
        "",
        text,
        flags=re.I,
    )
    while True:
        before = text
        text = FILE_OR_CAT.sub("", text)
        text = SIMPLE_LINK.sub(_unwrap_link, text)
        if text == before:
            break
    text = text.replace("[[", "").replace("]]", "")

    # 5. External links, bare URLs, cite anchors
    text = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", text)
    text = re.sub(r"\[https?://[^\]\s]*\]", "", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r";?#cite_note-\S+", "", text)

    # 6. Inline formatting, residual HTML tags, magic words, citation markers
    text = re.sub(r"'{2,}", "", text)
    text = re.sub(r"</?[a-zA-Z][^>\n]*>", "", text)
    text = re.sub(r"__[A-Z0-9_]+__", "", text)
    text = re.sub(
        r"\[\s*(?:\d+|[a-z]|note\s*\d+|citation needed|ఆధారం కోరబడింది)\s*\]",
        "",
        text,
        flags=re.I,
    )

    # 7. Strip headings (both full-line and inline concatenated headings) & list bullets
    text = re.sub(r"={2,}\s*[^=\n]{1,150}?\s*={2,}", "\n", text)
    text = re.sub(r"^[*#:;]+\s*", "", text, flags=re.M)

    # 8. Unicode normalization
    text = normalize_unicode(text)

    # 9. Line-level filtering: drop leaked wiki table rows & non-Telugu lines
    kept_lines = []
    for raw_line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", raw_line).strip()
        if not line:
            if kept_lines and kept_lines[-1] != "":
                kept_lines.append("")
            continue
        # Drop leaked wiki table rows or attribute lines
        if line.startswith(("|", "!", "|-", "|}")):
            continue
        if TABLE_ATTR_RE.search(line):
            continue
        # Drop lines with multiple wiki-table pipes unless purely verse danda
        if line.count("||") >= 2 and len(TE_CHAR.findall(line)) < 15:
            continue
        # Require at least 2 Telugu characters on a line to discard pure English/math/bib lines
        if len(TE_CHAR.findall(line)) < 2:
            continue
        kept_lines.append(line)

    out = "\n".join(kept_lines).strip()
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out
