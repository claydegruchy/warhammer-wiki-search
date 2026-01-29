import xml.etree.ElementTree as ET

XML_FILE = "big.xml"


def strip_ns(tag):
    """Remove namespace from tag."""
    return tag.split("}", 1)[-1] if "}" in tag else tag


def print_structure(elem, level=0, max_level=3):
    """Recursively print the structure of an element."""
    if level > max_level:
        return
    indent = "  " * level
    print(f"{indent}{strip_ns(elem.tag)}")
    for child in list(elem):
        print_structure(child, level+1, max_level)


context = ET.iterparse(XML_FILE, events=("end",))
for event, elem in context:
    tag = strip_ns(elem.tag)
    if tag == "page":  # wikidata uses <page> for each article
        print_structure(elem, max_level=3)
        break  # just show the first article
