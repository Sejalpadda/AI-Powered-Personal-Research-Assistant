import streamlit as st
import pandas as pd
from utils.db_utils import get_connection, get_existing_results
from agent import run_agent
from utils.file_utils import save_to_txt, save_to_markdown, save_to_pdf


# ----------------- Helpers -----------------
def fetch_topics():
    conn = get_connection()
    df = pd.read_sql("SELECT id, topic_name, created_at FROM topics ORDER BY created_at DESC;", conn)
    conn.close()
    return df


def fetch_results(topic_name):
    conn = get_connection()
    query = """
        SELECT summary, created_at
        FROM research_results
        WHERE topic = %s
        ORDER BY created_at DESC;
    """
    df = pd.read_sql(query, conn, params=(topic_name,))
    conn.close()
    return df


def fetch_articles(topic_name):
    conn = get_connection()
    query = """
        SELECT a.title, a.url, a.content, a.date_added
        FROM articles a
        JOIN article_topics at ON a.id = at.article_id
        JOIN topics t ON t.id = at.topic_id
        WHERE t.topic_name = %s
        ORDER BY a.date_added DESC;
    """
    df = pd.read_sql(query, conn, params=(topic_name,))
    conn.close()
    return df


# ----------------- Streamlit UI -----------------
st.set_page_config(page_title="Personal Research Agent", layout="wide")

# Centralized title
st.markdown(
    "<h1 style='text-align: center; color: #4CAF50;'>🔹 Personal Research Agent Dashboard 🔹</h1>",
    unsafe_allow_html=True
)

# Sidebar - Topic History
st.sidebar.header("📚 History")
topics_df = fetch_topics()
if not topics_df.empty:
    topic_choice = st.sidebar.selectbox(
        "Select a topic",
        topics_df["topic_name"].unique()
    )
else:
    topic_choice = None

# Sidebar - DB Search
st.sidebar.header("🔎 DB Search")
search_term = st.sidebar.text_input("Search keyword in summaries")
if st.sidebar.button("Search"):
    conn = get_connection()
    query = """
        SELECT topic, summary, created_at
        FROM research_results
        WHERE summary ILIKE %s
        ORDER BY created_at DESC;
    """
    df = pd.read_sql(query, conn, params=(f"%{search_term}%",))
    conn.close()

    if not df.empty:
        st.sidebar.success(f"Found {len(df)} matching results")
        for _, row in df.iterrows():
            with st.sidebar.expander(f"{row['topic']} ({row['created_at']})"):
                st.text(row["summary"][:300] + "...")
    else:
        st.sidebar.warning("No matches found.")

# Main - Topic Search
st.markdown("### 🔍 Enter Research Topic:")
new_topic = st.text_input(
    "",
    placeholder="Type your topic here...",
    key="topic_input"
)

# Style input box bigger
st.markdown(
    """
    <style>
    div[data-baseweb="input"] > div {
        height: 50px;
        font-size: 18px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

reuse_db = st.radio("If topic exists in DB:", ["Reuse DB result", "Fetch new"], index=0)

# Custom button style
st.markdown(
    """
    <style>
    div.stButton > button:first-child {
        background-color: #007BFF;
        color: white;
        font-size: 18px;
        padding: 10px 24px;
        border-radius: 8px;
        width: 50%;
        display: block;
        margin: 0 auto;
    }
    div.stButton > button:first-child:hover {
        background-color: #0056b3;
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True
)

if st.button("🚀 Run Research"):
    if new_topic.strip():
        if reuse_db == "Fetch new":
            run_agent(new_topic.strip())
        else:
            existing = get_existing_results(new_topic.strip())
            if existing:
                st.success(f"Found {len(existing)} results in DB. Showing latest.")
            else:
                st.warning("No existing results, running new fetch...")
                run_agent(new_topic.strip())

# Main - Show Results
if topic_choice:
    st.subheader(f"📌 Latest Summary for: {topic_choice}")

    # Summaries
    results_df = fetch_results(topic_choice)
    if not results_df.empty:
        latest_summary = results_df.iloc[0]["summary"]

        # Split summary into sections
        for section in latest_summary.split("### "):
            section = section.strip()
            if not section:
                continue
            lines = section.splitlines()
            header = lines[0] if lines else ""
            body = "\n".join(lines[1:])

            st.markdown(
                f"<h4 style='color:#2C3E50; margin-top:15px;'>{header}</h4>",
                unsafe_allow_html=True
            )
            st.text(body)

        # Export options
        st.subheader("💾 Export Options")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Export TXT"):
                save_to_txt(latest_summary, topic_choice)
                st.success("Saved as TXT")
        with col2:
            if st.button("Export Markdown"):
                save_to_markdown(latest_summary, topic_choice)
                st.success("Saved as Markdown")
        with col3:
            if st.button("Export PDF"):
                save_to_pdf(latest_summary, topic_choice)
                st.success("Saved as PDF")
    else:
        st.info("No summaries available for this topic.")

    # Articles / Sources
    st.subheader("📄 Source Articles")
    articles_df = fetch_articles(topic_choice)
    if not articles_df.empty:
        for _, row in articles_df.iterrows():
            st.markdown(
                f"<h5 style='color:#444; margin-top:15px;'>{row['title']} ({row['date_added']})</h5>",
                unsafe_allow_html=True
            )
            if row["url"]:
                st.markdown(f"[🔗 Link]({row['url']})")
            st.text(row["content"][:1000] + "...")
    else:
        st.info("No articles stored for this topic.")
