import re

text = open("analysis/sample_raw.txt", encoding="utf-8").read()
needle = "thumbnail|right|250px"

with open("analysis/context.txt", "w", encoding="utf-8") as out:
    for m in re.finditer(re.escape(needle), text):
        s = max(0, m.start() - 200)
        out.write(text[s:m.end() + 150].replace("\n", "\\n") + "\n" + "-" * 40 + "\n")
print("written")