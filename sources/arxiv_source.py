import feedparser
import urllib.parse

def fetch_arxiv(query, max_results=5):
    base_url = "http://export.arxiv.org/api/query?"
    # Encode query for URL
    query_encoded = urllib.parse.quote(query)
    search_query = f"search_query=all:{query_encoded}&start=0&max_results={max_results}"
    
    try:
        feed = feedparser.parse(base_url + search_query)
        papers_text = ""
        for entry in feed.entries:
            papers_text += f"Title: {entry.title}\nSummary: {entry.summary}\n\n"
        return papers_text.strip()
    except Exception as e:
        print("Arxiv fetch error:", e)
        return ""
