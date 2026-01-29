import sqlite3
import xml.etree.ElementTree as ET
import os
import logging
import re

# --- Logging setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

DB_FILE = os.path.join(os.path.dirname(__file__), "articles.db")
logging.info(f"Using database file: {DB_FILE}")
conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()

# --- Create tables ---
cur.execute('''
CREATE TABLE IF NOT EXISTS articles_raw (
    page_id INTEGER PRIMARY KEY,
    title TEXT,
    text TEXT
)
''')

cur.execute('''
CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
    content
)
''')
conn.commit()

# --- Skip parsing if DB already populated ---
cur.execute("SELECT count(*) FROM articles_raw")
row_count = cur.fetchone()[0]
if row_count > 0:
    logging.info(f"Database already contains {row_count} pages. Skipping XML parsing.")
    conn.close()
    exit(0)

XML_FILE = "big.xml"
logging.info(f"Starting XML parsing: {XML_FILE}")

# --- Helper functions ---
def strip_ns(tag):
    """Remove XML namespace."""
    return tag.split("}", 1)[-1] if "}" in tag else tag

def clean_text(text):
    """Remove wiki markup [[links]] and {{templates}}."""
    if not text:
        return ""
    # [[Link]] or [[Link|Display]] → Display
    text = re.sub(r'\[\[.*?\|?(.*?)\]\]', r'\1', text)
    # Remove {{Template}}
    text = re.sub(r'\{\{.*?\}\}', '', text)
    # Remove leftover brackets
    text = text.replace('[', '').replace(']', '')
    return text.strip()

# --- Parse XML ---
context = ET.iterparse(XML_FILE, events=("end",))
article_count = 0
junk_prefixes = ("Talk:", "User:", "File:", "Template:", "Category:", "Portal:", "Wikipedia:")

for event, elem in context:
    tag = strip_ns(elem.tag)
    if tag == "page":
        page_id_elem = elem.find("./{*}id")
        title_elem = elem.find("./{*}title")
        if page_id_elem is None or title_elem is None:
            elem.clear()
            continue

        page_id = int(page_id_elem.text)
        title = title_elem.text

        # Skip junk pages
        if title.startswith(junk_prefixes):
            elem.clear()
            continue

        # Get text of latest revision
        revisions = elem.findall("./{*}revision")
        text = ""
        if revisions:
            last_revision = revisions[-1]
            text_elem = last_revision.find("./{*}text")
            text = text_elem.text if text_elem is not None else ""

        # Clean the text
        text = clean_text(text)
        if not text:
            elem.clear()
            continue

        # Insert into raw table
        cur.execute(
            "INSERT INTO articles_raw (page_id, title, text) VALUES (?, ?, ?)",
            (page_id, title, text)
        )

        # Insert into FTS table (fixed)
        cur.execute(
            "INSERT INTO articles_fts (content) VALUES (?)",
            (text,)
        )

        elem.clear()
        article_count += 1
        if article_count % 1000 == 0:
            logging.info(f"Inserted {article_count} pages so far...")

conn.commit()
logging.info(f"Finished parsing. Total pages inserted: {article_count}")
conn.close()
