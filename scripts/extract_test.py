import bz2
import xml.etree.ElementTree as ET

path = "raw/tewiki-latest-pages-articles.xml.bz2"
NS = "{http://www.mediawiki.org/xml/export-0.11/}"

shown = 0
with bz2.open(path, "rb") as f:
    for event, elem in ET.iterparse(f, events=("end",)):
        if elem.tag == NS + "page":
            title = elem.find(NS + "title").text
            ns = elem.find(NS + "ns").text
            text = elem.find(NS + "revision").find(NS + "text").text or ""

            if ns == "0":
                print("TITLE:", title)
                print("LENGTH:", len(text))
                print(text[:400])
                print("-" * 40)
                shown += 1
                if shown >= 5:
                    break

            elem.clear()   # free memory for this page