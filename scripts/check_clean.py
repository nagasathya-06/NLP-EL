import re

path = "clean/tewiki_clean.txt"
data = open(path, "rb").read()

print("File size (bytes):   ", len(data))
print("Carriage returns:    ", data.count(b"\r"))
print("Starts with BOM:     ", data.startswith(b"\xef\xbb\xbf"))

text = data.decode("utf-8")          # raises an error if the bytes are not valid UTF-8
print("Decodes as UTF-8:     yes")
print("Lines:               ", text.count("\n"))
print("Characters:          ", len(text))

telugu = len(re.findall(r"[\u0C00-\u0C7F]", text))
latin = len(re.findall(r"[A-Za-z]", text))
print(f"Telugu: {telugu} ({telugu / len(text):.0%}) | Latin: {latin} ({latin / len(text):.0%})")