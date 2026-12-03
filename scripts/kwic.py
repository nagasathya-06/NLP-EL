import random
import re
import sys

pattern = re.compile(sys.argv[1])
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
width = 60

sample = []
seen = 0
with open("clean/tewiki_clean.txt", encoding="utf-8", newline="\n") as f:
    for lineno, line in enumerate(f, 1):
        for m in pattern.finditer(line):
            seen += 1
            s = max(0, m.start() - width)
            entry = f"line {lineno}: ...{line[s:m.end() + width].rstrip()}..."
            entry = entry.replace("\u200c", "<ZWNJ>").replace("\u00a0", "<NBSP>")
            if len(sample) < limit:
                sample.append(entry)
            else:
                j = random.randrange(seen)       # reservoir sampling
                if j < limit:
                    sample[j] = entry

with open("analysis/kwic.txt", "w", encoding="utf-8", newline="\n") as out:
    out.write("\n".join(sample) + "\n")
print(f"{seen} total hits, {len(sample)} sampled -> analysis/kwic.txt")