import wikipedia

def fetch_wikipedia(query, max_chars=2000):
    """
    Fetch first matching Wikipedia page text.
    """
    try:
        page_title = wikipedia.search(query)[0]
        page = wikipedia.page(page_title)
        return page.content[:max_chars]
    except Exception as e:
        print("Wikipedia fetch error:", e)
        return None
