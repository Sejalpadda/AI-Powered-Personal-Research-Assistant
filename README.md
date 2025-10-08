# Personal-Research-Assistant
# 🧠 Personal Research Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-green.svg)](https://www.postgresql.org/)
[![Azure OpenAI](https://img.shields.io/badge/API-Azure%20OpenAI-orange.svg)](https://azure.microsoft.com/en-us/products/ai-services/openai-service)

> A fully automated research assistant that fetches, summarizes, and organizes information from multiple online sources — including Wikipedia, Arxiv, NewsAPI, PDFs, and YouTube — into clean, structured research reports. 📚🤖

<p align="center">
  <img src="reports/demo_cover.png" alt="Research Agent Demo" width="700">
</p>

---

## 🌟 Features

- 📰 **Multi-source Integration**
  - Wikipedia, Arxiv, NewsAPI, PDF documents, and YouTube transcripts.
- 🤖 **Smart Summarization**
  - Uses Azure OpenAI to generate structured and duplicate-free summaries.
- 🧹 **Text Cleaning**
  - Removes redundant lines, symbols, and duplicate content for clarity.
- 🗄️ **Database-backed Storage**
  - Stores all fetched data and summaries in PostgreSQL for fast retrieval.
- 🔄 **Topic Reuse System**
  - Detects existing topics in the database and reuses stored results or fetches new data.
- 📄 **Report Export**
  - Save research reports in `.txt`, `.md`, or `.pdf` formats with a single command.
- 📚 **Version History**
  - Maintains historical summaries for each topic for long-term tracking.

---

## 🚀 Getting Started

### Prerequisites

```bash
python -m pip install -r requirements.txt
```

**Required Packages**
- openai  
- python-dotenv  
- requests  
- feedparser  
- wikipedia  
- psycopg2-binary  
- pandas  
- fpdf2  
- yt-dlp  
- youtube-transcript-api  

---

### ⚙️ Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/<your-username>/AI-Powered-Personal-Research-Assistant.git
   cd AI-Powered-Personal-Research-Assistant
   ```

2. **Create a `.env` File**
   ```bash
   DB_NAME=personal_research
   DB_USER=postgres
   DB_PASSWORD=your_password
   AZURE_API_KEY=your_azure_openai_key
   AZURE_ENDPOINT=your_azure_endpoint
   AZURE_DEPLOYMENT=your_deployment_name
   NEWS_API_KEY=your_newsapi_key
   ```

3. **Initialize the Database**
   ```bash
   python main.py
   ```

---

## 🎯 Quick Start

1. **Run the Research Agent**
   ```bash
   python main.py
   ```

2. **Enter a Topic**
   ```
   Enter your research topic: Artificial Intelligence
   ```

3. **Choose Options**
   - Reuse existing DB summary (if available)
   - Or fetch fresh data from all sources

4. **Save the Summary**
   - Choose to export as `.txt`, `.md`, `.pdf`, or all formats.

---

## 💡 Example Workflow

```text
🔹 Personal Research Agent 🔹

Enter your research topic: Quantum Computing

Fetching information for: Quantum Computing...
✔ Wikipedia
✔ NewsAPI
✔ Arxiv
✔ PDFs
✔ YouTube

🔹 Summary Generated 🔹
- Wikipedia: Key concepts and definitions
- Arxiv: Latest research papers
- News: Current trends and breakthroughs
- YouTube: Lecture and talk transcripts

✅ Save report? [y/n]
> y
Choose format: (1) TXT (2) Markdown (3) PDF (4) All
> 4
📄 Report saved successfully in /reports/
```

---

## 📁 Project Structure

```
personal-research-agent/
├── agent.py                     # Main pipeline (fetch, summarize, store)
├── main.py                      # Entry point
├── requirements.txt
├── .env                         # Environment variables (ignored in Git)
│
├── sources/                     # Data source integrations
│   ├── wikipedia_source.py
│   ├── news_source.py
│   ├── arxiv_source.py
│   ├── pdf_source.py
│   └── youtube_source.py
│
├── utils/                       # Helper utilities
│   ├── db_utils.py              # PostgreSQL operations
│   ├── file_utils.py            # File saving and PDF export
│   └── text_utils.py            # Text cleaning
│
├── data/                        # Local PDFs for analysis
├── reports/                     # Generated reports
└── venv/                        # Virtual environment (ignored)
```

---

## 🧠 Database Schema Overview

| Table             | Description |
|------------------|--------------|
| `topics`         | Stores unique topic names with timestamps |
| `articles`       | Stores fetched articles and documents |
| `sources`        | Raw text data from each source |
| `research_results` | Summarized research results |
| `article_topics` | Link between topics and articles |

---

## 🧰 Tech Stack

- **Language:** Python 3.9+  
- **Database:** PostgreSQL  
- **AI Model:** Azure OpenAI (GPT-based)  
- **Libraries:** Requests, Feedparser, Wikipedia, Pandas, PyPDF2, FPDF  
- **Architecture:** Modular — sources, utils, agent  

---

## 📊 Example Outputs

**Markdown Export**
```markdown
### [WIKIPEDIA]
- Overview of the topic
- Historical background

### [ARXIV]
- Summary of 5 recent papers

### [NEWS]
- Recent media mentions and insights

### [YOUTUBE]
- Transcript of top relevant video
```

---

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull request.

1. Fork the repository  
2. Create a feature branch (`git checkout -b feature/awesome-feature`)  
3. Commit changes (`git commit -m "Added new source integration"`)  
4. Push (`git push origin feature/awesome-feature`)  
5. Open a Pull Request  

---

## 📝 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Wikipedia API](https://pypi.org/project/wikipedia/)
- [Arxiv API](https://arxiv.org/help/api)
- [NewsAPI](https://newsapi.org/)
- [Azure OpenAI Service](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
- [FPDF2](https://pypi.org/project/fpdf2/)
- All contributors and researchers whose work inspired this tool.
