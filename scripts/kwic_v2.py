import random
import re

PATH = "clean/tewiki_clean_v2.txt"
LIMIT = 30
WIDTH = 60

PATTERNS = {
    "zwnj": re.compile("\u200c"),
    "sq_bracket": re.compile(r"\["),
    "pipe": re.compile(r"\|"),
    "underscore": re.compile(r"_"),
    "ampersand": re.compile(r"&"),
    "equals": re.compile(r"="),
}


def main():
    samples = {name: [] for name in PATTERNS}
    seen = {name: 0 for name in PATTERNS}

    with open(PATH, encoding="utf-8", newline="\n") as f:
        for lineno, line in enumerate(f, 1):
            for name, pat in PATTERNS.items():
                for m in pat.finditer(line):
                    seen[name] += 1
                    s = max(0, m.start() - WIDTH)
                    entry = f"line {lineno}: ...{line[s:m.end() + WIDTH].rstrip()}..."
                    bucket = samples[name]
                    if len(bucket) < LIMIT:
                        bucket.append(entry)
                    else:
                        j = random.randrange(seen[name])
                        if j < LIMIT:
                            bucket[j] = entry

    for name in PATTERNS:
        with open(f"analysis/kwic_v2_{name}.txt", "w", encoding="utf-8", newline="\n") as out:
            out.write("\n".join(samples[name]) + ("\n" if samples[name] else ""))
        print(f"{name:12} {seen[name]:9} hits")


if __name__ == "__main__":
    main()
