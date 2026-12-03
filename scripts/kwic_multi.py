import random
import re

path = "clean/tewiki_clean.txt"
LIMIT = 30
WIDTH = 60

patterns = {
    "zwnj":       re.compile("\u200c"),
    "sq_bracket": re.compile(r"\["),
    "pipe":       re.compile(r"\|"),
    "underscore": re.compile(r"_"),
    "ampersand":  re.compile(r"&"),
    "equals":     re.compile(r"="),
}
samples = {name: [] for name in patterns}
seen = {name: 0 for name in patterns}

with open(path, encoding="utf-8", newline="\n") as f:
    for lineno, line in enumerate(f, 1):
        for name, pat in patterns.items():
            for m in pat.finditer(line):
                seen[name] += 1
                s = max(0, m.start() - WIDTH)
                entry = f"line {lineno}: ...{line[s:m.end() + WIDTH].rstrip()}..."
                entry = entry.replace("\u200c", "<ZWNJ>").replace("\u00a0", "<NBSP>")
                bucket = samples[name]
                if len(bucket) < LIMIT:
                    bucket.append(entry)
                else:
                    j = random.randrange(seen[name])     # reservoir sampling
                    if j < LIMIT:
                        bucket[j] = entry

for name in patterns:
    with open(f"analysis/kwic_{name}.txt", "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join(samples[name]) + "\n")
    print(f"{name:12} {seen[name]:9} hits")