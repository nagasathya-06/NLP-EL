import bz2
import xml.etree.ElementTree as ET

NS = "{http://www.mediawiki.org/xml/export-0.11/}"
REDIRECT_MARKERS = ("#redirect", "#దారిమార్పు")


def iter_articles(path):
    """Yield (title, raw_wikitext) for real articles only."""
    with bz2.open(path, "rb") as f:
        for event, elem in ET.iterparse(f, events=("end",)):
            if elem.tag == NS + "page":
                ns = elem.find(NS + "ns").text
                title = elem.find(NS + "title").text
                text = elem.find(NS + "revision").find(NS + "text").text or ""

                is_redirect = text.lstrip().lower().startswith(REDIRECT_MARKERS)
                if ns == "0" and not is_redirect:
                    yield title, text

                elem.clear()