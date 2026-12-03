import re
import time

INPUT_PATH = "clean/tewiki_clean_v2.txt"
OUTPUT_PATH = "sentences/tewiki_sentences.txt"
SAMPLE_PATH = "sentences/sample_sentences.txt"

DOT_TOKEN = "<DOT>"
PIPE_TOKEN = "<PIPE>"

TE_CHAR = re.compile(r"[\u0C00-\u0C7F]")

# Known Telugu & English abbreviations ending with '.' (must start at token boundary)
ABBREV_RE = re.compile(
    r"(?:(?<=^)|(?<=[\s(\"'‘“]))(?:"
    r"కి\.మీ|చ\.కి\.మీ|సా\.శ\.పూ|సా\.శ|క్రీ\.పూ|క్రీ\.శ|డా|ప్రొ|శ్రీ|చూ|నెం|రూ|సం|"
    r"జి|మ|ఎమ్|పి|వి|ఆర్|కె|ఎస్|టి|బి|సి|డి|హెచ్|"
    r"Dr|Mr|Mrs|Ms|Prof|St|Jr|Sr|No|Vol|pp|ed|eds|etc|vs|viz|e\.g|i\.e|a\.m|p\.m|"
    r"U\.S|U\.K|Ph\.D|B\.Tech|M\.Tech|B\.Sc|M\.Sc|B\.A|M\.A"
    r")\.",
    re.I,
)

# Dotted multi-part acronyms such as ఎస్.టి.డి., ఆర్.ఆర్.సి.బి., U.S.A.
ACRONYM_DOT_RE = re.compile(
    r"(?:(?<=^)|(?<=[\s(\"'‘“]))(?:(?:[A-Za-z]{1,2}|[\u0C05-\u0C4D]{1,4})\.){2,}"
)

# Single-letter / single-akshara initials followed by space + letter (e.g. పి. భానుమతి, K. S. Rao)
INITIAL_RE = re.compile(
    r"(?:(?<=^)|(?<=[\s(\"'‘“]))([A-Za-z]|[\u0C05-\u0C39][\u0C3E-\u0C4C]?)\.(?=\s*[^\s\d])"
)

# Traditional Telugu abbreviation markers with || (e.g., డా||, చూ||)
TE_PIPE_ABBREV_RE = re.compile(r"(?:(?<=^)|(?<=[\s(\"'‘“]))(డా|చూ)\|\|")

# Decimal / version numbers (3.14, 1.2.3) and ellipses (... / ……)
DECIMAL_RE = re.compile(r"(?<=\d)\.(?=\d)")
ELLIPSIS_RE = re.compile(r"\.{2,}")

# Sentence boundary splitter: terminal punctuation (+ optional closing quote/paren) followed by whitespace
SPLIT_RE = re.compile(r"([.!?।॥]+(?:[\"”’')\]])?|\|\|)\s+")


def segment_paragraph(para):
    """Segment one paragraph into a list of clean sentences."""
    if not para or not TE_CHAR.search(para):
        return []

    s = para.strip()
    # Protect non-boundary dots/pipes
    s = TE_PIPE_ABBREV_RE.sub(lambda m: m.group(1) + PIPE_TOKEN, s)
    s = ELLIPSIS_RE.sub(lambda m: DOT_TOKEN * len(m.group(0)), s)
    s = DECIMAL_RE.sub(DOT_TOKEN, s)
    s = ACRONYM_DOT_RE.sub(lambda m: m.group(0).replace(".", DOT_TOKEN), s)
    s = ABBREV_RE.sub(lambda m: m.group(0).replace(".", DOT_TOKEN), s)
    s = INITIAL_RE.sub(lambda m: m.group(1) + DOT_TOKEN, s)

    # Split at genuine boundaries while keeping terminal punctuation attached
    parts = SPLIT_RE.split(s)
    sentences = []
    i = 0
    while i < len(parts):
        chunk = parts[i]
        punct = parts[i + 1] if i + 1 < len(parts) else ""
        sent = (chunk + punct).replace(DOT_TOKEN, ".").replace(PIPE_TOKEN, "||").strip()
        if sent and len(TE_CHAR.findall(sent)) >= 2:
            sentences.append(sent)
        i += 2
    return sentences


def main():
    start = time.time()
    n_paras = 0
    n_sents = 0
    sample_written = 0

    with open(INPUT_PATH, encoding="utf-8", newline="\n") as fin, \
         open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as fout, \
         open(SAMPLE_PATH, "w", encoding="utf-8", newline="\n") as fsamp:

        for line in fin:
            line = line.strip()
            if not line:
                continue
            n_paras += 1
            for sent in segment_paragraph(line):
                fout.write(sent + "\n")
                n_sents += 1
                if sample_written < 2000:
                    fsamp.write(sent + "\n")
                    sample_written += 1

            if n_paras % 500000 == 0:
                print(
                    f"{n_paras:,} paragraphs -> {n_sents:,} sentences | {time.time() - start:.0f}s",
                    flush=True,
                )

    print(f"\nDone in {time.time() - start:.1f}s: {n_paras:,} paragraphs -> {n_sents:,} sentences")


if __name__ == "__main__":
    main()
