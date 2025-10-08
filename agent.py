from concurrent.futures import ThreadPoolExecutor, as_completed
from sources.wikipedia_source import fetch_wikipedia
from sources.news_source import fetch_news
from sources.arxiv_source import fetch_arxiv
from sources.pdf_source import fetch_pdf_text
from sources.youtube_source import fetch_youtube
from utils.text_utils import clean_summary
from utils.file_utils import save_to_txt, save_to_markdown, save_to_pdf
from utils.db_utils import (
    get_or_create_topic,
    save_source,
    save_article,
    save_research_result,
    get_existing_results,   # ✅ DB check
)
from openai import AzureOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_API_KEY"),
    api_version="2024-12-01-preview",
    azure_endpoint=os.getenv("AZURE_ENDPOINT"),
)
deployment = os.getenv("AZURE_DEPLOYMENT")


def summarize_text(text):
    """Summarize text using Azure OpenAI."""
    response = client.chat.completions.create(
        model=deployment,
        messages=[
            {"role": "system", "content": "Summarize the text into clear, structured bullet points. Avoid duplicates."},
            {"role": "user", "content": text},
        ],
    )
    return response.choices[0].message.content


def run_agent(topic):
    print(f"\n🔎 Checking database for: {topic}")

    # --- Check DB first ---
    existing = get_existing_results(topic)
    if existing:
        print(f"\n⚡ Found {len(existing)} existing results for '{topic}' in DB.")
        latest_summary = existing[0][0]  # most recent summary text
        print("\nMost recent summary:\n")
        print(latest_summary)

        reuse_choice = input("\nDo you want to fetch new data anyway? (y/n): ").strip().lower()
        if reuse_choice == "n":
            # ✅ Reuse DB result, still allow saving/export
            full_text = latest_summary

            save_choice = input("Do you want to save this summary? (y/n): ").strip().lower()
            if save_choice == "y":
                print("\nChoose format to save:")
                print("1. TXT")
                print("2. Markdown")
                print("3. PDF")
                print("4. All formats")

                format_choice = input("Enter the number of your choice: ").strip()
                if format_choice == "1":
                    save_to_txt(full_text, topic)
                elif format_choice == "2":
                    save_to_markdown(full_text, topic)
                elif format_choice == "3":
                    save_to_pdf(full_text, topic)
                elif format_choice == "4":
                    save_to_txt(full_text, topic)
                    save_to_markdown(full_text, topic)
                    save_to_pdf(full_text, topic)
                else:
                    print("❌ Invalid choice. Skipping save.")
            return  # ✅ Exit here, no pipeline run

    print(f"\n🔎 Fetching new information for: {topic}")

    # --- Ensure topic exists ---
    topic_id = get_or_create_topic(topic)

    # --- Parallel fetching ---
    sources = {
        "WIKIPEDIA": lambda: fetch_wikipedia(topic),
        "NEWS": lambda: fetch_news(topic),
        "ARXIV": lambda: fetch_arxiv(topic),
        "PDF": lambda: fetch_pdf_text(),
        "YOUTUBE": lambda: fetch_youtube(topic),  # returns (transcript, url)
    }

    results = {}
    with ThreadPoolExecutor() as executor:
        future_to_source = {executor.submit(fn): src for src, fn in sources.items()}
        for future in as_completed(future_to_source):
            src = future_to_source[future]
            try:
                results[src] = future.result() or ""
            except Exception as e:
                print(f"{src} fetch error: {e}")
                results[src] = ""

    # --- Combine results ---
    combined_text = ""
    for src, text in results.items():
        if not text:
            continue
        if src == "YOUTUBE" and isinstance(text, tuple):
            transcript, _ = text
            text = transcript or "Transcript not available"
        combined_text += f"\n\n[{src}]\n\n{text}\n\n"

    if not combined_text.strip():
        print("⚠️ No data found from any source.")
        return

    # --- Summarize ---
    summary = summarize_text(
        f"Summarize the following text, grouped by their source tags "
        f"(WIKIPEDIA, NEWS, ARXIV, PDF, YOUTUBE). Keep bullet points clear:\n\n{combined_text}\n\n"
    )
    cleaned = clean_summary(summary)

    print("\n🔹 Summary:\n")
    for line in cleaned:
        print(line)

    # --- Save into DB ---
    full_text = "\n".join(cleaned)

    for src, text in results.items():
        if not text:
            continue

        if src == "YOUTUBE" and isinstance(text, tuple):
            transcript, video_url = text
            transcript = transcript or "Transcript not available"

            # Save article with video link
            article_id = save_article(
                title=f"{topic} - {src}",
                content=transcript,
                url=video_url,
                summary=None
            )

            # Save source record
            save_source(
                article_id=article_id,
                source_name=src,
                source_url=video_url,
                raw_text=transcript
            )

            # Save research summary
            save_research_result(
                topic_name=topic,
                summary=full_text
            )

        else:
            # Normal flow
            article_id = save_article(
                title=f"{topic} - {src}",
                content=text,
                url=None,
                summary=None
            )

            save_source(
                article_id=article_id,
                source_name=src,
                source_url=None,
                raw_text=text
            )

            save_research_result(
                topic_name=topic,
                summary=full_text
            )

    # --- Save to file option ---
    save_choice = input("Do you want to save this summary? (y/n): ").strip().lower()
    if save_choice == "y":
        print("\nChoose format to save:")
        print("1. TXT")
        print("2. Markdown")
        print("3. PDF")
        print("4. All formats")

        format_choice = input("Enter the number of your choice: ").strip()
        if format_choice == "1":
            save_to_txt(full_text, topic)
        elif format_choice == "2":
            save_to_markdown(full_text, topic)
        elif format_choice == "3":
            save_to_pdf(full_text, topic)
        elif format_choice == "4":
            save_to_txt(full_text, topic)
            save_to_markdown(full_text, topic)
            save_to_pdf(full_text, topic)
        else:
            print("❌ Invalid choice. Skipping save.")
