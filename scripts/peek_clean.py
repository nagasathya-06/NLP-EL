with open("clean/tewiki_clean.txt", encoding="utf-8") as f, \
     open("analysis/clean_head.txt", "w", encoding="utf-8", newline="\n") as out:
    for i, line in enumerate(f):
        out.write(line)
        if i >= 200:
            break