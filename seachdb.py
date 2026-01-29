import sqlite3
import os
import logging

# --- Logging setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

DB_FILE = os.path.join(os.path.dirname(__file__), "articles.db")
if not os.path.exists(DB_FILE):
    logging.error(f"Database file '{DB_FILE}' not found. Run makedb.py first.")
    exit(1)

conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()


def search_articles(keyword, limit=20):
    """
    Search article text for keyword and return page_id + title.
    Returns up to `limit` results.
    """
    cur.execute(
        """
		SELECT a.page_id, a.title
		FROM articles_raw a
		JOIN articles_fts f ON f.rowid = a.rowid
		WHERE f.content MATCH ?
		LIMIT ?
		""",
        (keyword, limit)
    )
    results = cur.fetchall()
    logging.info(f"Found {len(results)} articles matching '{keyword}'")
    return results


def find_towns():
    towns = []
    cur.execute(
        """
SELECT page_id, title
FROM articles_raw
WHERE title LIKE '% City' COLLATE NOCASE
   OR title LIKE '% Town' COLLATE NOCASE
   OR title LIKE '% Village' COLLATE NOCASE
   OR title LIKE '% Hamlet' COLLATE NOCASE;

		"""
    )

    towns += cur.fetchall()

    cur.execute(
        """
SELECT a.page_id, a.title
FROM articles_raw a
JOIN articles_fts f ON f.rowid = a.rowid
WHERE f.content MATCH 'town OR city OR village OR hamlet OR municipality OR settlement OR capital';


		"""
    )

    towns += cur.fetchall()

    return towns


def sample():

    cur.execute(
        """
	SELECT a.page_id, a.title, SUBSTR(a.text, 1, 200) AS snippet
	FROM articles_raw a
	JOIN articles_fts f ON f.rowid = a.rowid
	WHERE f.content MATCH 'town OR city OR village OR hamlet OR municipality OR settlement OR capital'
	LIMIT 3;

	"""
    )

    return cur.fetchall()


def search_articles(keyword, limit=10):
    conn = sqlite3.connect("articles.db")
    cursor = conn.cursor()
    
    # Wrap keyword in quotes for FTS5 phrase search
    fts_query = f'"{keyword}"'
    
    query = """
    SELECT a.page_id, a.title
    FROM articles_raw a
    JOIN articles_fts f ON f.rowid = a.rowid
    WHERE f.content MATCH ?
    LIMIT ?
    """
    cursor.execute(query, (fts_query, limit))
    results = cursor.fetchall()
    conn.close()
    
    # # Print results
    # if results:
    #     for pid, title in results:
    #         print(f"{pid}: {title}")
    # else:
    #     print("No results found.")
    
    return results



# --- Example usage ---
if __name__ == "__main__":
    import json

    # Open the JSON file
    with open("warhammer_locations.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    # Iterate over entries
    for entry in data:
        # Adjust depending on JSON structure
        # Example if each entry is a dict with 'name' and 'region':
        name = entry.get("name")
        if not name:
            continue
        result = search_articles(name)

        print(f"{name} - {len(result)}")

    # results = find_towns()
    # logging.info(f"Found {len(results)} articles ")

    # # keyword = "town"
    # # # articles = search_articles(keyword)
    # for page_id, title in results:
    #     print(f"{page_id}: {title}")
