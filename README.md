# what is this
This is a dump of the warhammer wiki in a db format

# why
fandom.com sucks to use


# how did you get this
warhammer wiki doesnt make it easy to export so i used wikiteam3's tools inside a dockerfile to scrape it all. find it in getwiki/


# schema
obviously this is ai slop gne


Database: articles.db

Tables:

1. articles_raw – stores the core article data

| Column    | Type    | Description                                    |
|-----------|---------|-----------------------------------------------|
| page_id   | INTEGER | Unique identifier of the article (from <id> in XML <page>). Primary key. |
| title     | TEXT    | Article title (from <title> in XML <page>).  |
| text      | TEXT    | Latest revision text (from <revision>/<text>). |

2. articles_fts – full-text search table (FTS5)

| Column  | Type | Description                       |
|---------|------|-----------------------------------|
| content | TEXT | Indexed text from 'text' for full-text searches. |

Relationships:

- Each row in articles_raw corresponds to one <page> element from the XML.
- articles_fts rows correspond 1:1 with articles_raw, used for full-text search.

Notes:

- Only the latest revision text is stored.
- Only page_id, title, and text are stored; all other metadata from revisions (contributors, timestamps, comments, etc.) is discarded.
- Use articles_fts for fast keyword searches; join with articles_raw to retrieve page_id and title.

Example query:

SELECT a.page_id, a.title
FROM articles_raw a
JOIN articles_fts f ON f.rowid = a.rowid
WHERE f.content MATCH 'town';

