import requests
import os
from dotenv import load_dotenv

load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

def fetch_news(query, country="in", max_articles=5):
    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={NEWS_API_KEY}"
    try:
        r = requests.get(url)
        articles = r.json().get("articles", [])[:max_articles]
        news_text = ""
        for a in articles:
            news_text += f"{a.get('title', '')}\n{a.get('description', '')}\n\n"
        return news_text.strip()
    except Exception as e:
        print("NewsAPI fetch error:", e)
        return ""
