# 🔬 ResearchMind — Multi-Agent AI Research System

ResearchMind is a multi-agent research pipeline built with **LangChain** and **Streamlit**. Give it a topic, and four specialized agents work together — searching the web, scraping the best source, drafting a structured report, and critiquing it — to produce a polished, sourced research report in your browser.

---

## ✨ Features

- 🔍 **Search Agent** — searches the web via Tavily for recent, reliable sources
- 📖 **Reader Agent** — scrapes and extracts deep content from the most relevant URL
- ✍️ **Writer Chain** — drafts a structured report (Introduction, Key Findings, Conclusion, Sources)
- 🧐 **Critic Chain** — reviews and scores the report for accuracy, clarity, and structure
- ⚡ Live step-by-step progress UI (no fake loaders — each card updates as its agent actually runs)
- 🌓 Light / Dark theme toggle
- ⬇️ Download the final report as a `.md` file

---

## 🗂️ Project Structure

```
MultiAgent System/
│
├── .env                # API keys (not committed)
├── .gitignore
├── requirements.txt
│
├── app.py              # Streamlit UI
├── agents.py           # Agent + chain definitions (search, reader, writer, critic)
├── pipeline.py          # CLI-based pipeline runner (for testing outside Streamlit)
└── tools.py             # Tools used by agents (web_search via Tavily, scrape_url)
```

---

## ⚙️ Setup

### 1. Clone / navigate to the project folder

```bash
cd "MultiAgent System"
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If `requirements.txt` isn't fully populated yet, install the core packages directly:

```bash
pip install streamlit langchain langchain-mistralai tavily-python beautifulsoup4 requests python-dotenv rich
```

### 4. Configure environment variables

Create a `.env` file in the project root (already present in your setup) with:

```dotenv
OPENAI_API_KEY=your_openai_key_here
MISTRAL_API_KEY=your_mistral_key_here
TAVILY_API_KEY=your_tavily_key_here
```

> ⚠️ Never commit your real `.env` file — make sure it's listed in `.gitignore`.

- **MISTRAL_API_KEY** — required, used by `ChatMistralAI` (`mistral-medium-3-5`) in `agents.py`
- **TAVILY_API_KEY** — required, used by the `web_search` tool in `tools.py`
- **OPENAI_API_KEY** — included for future/optional use if you switch the LLM backend

---

## ▶️ Running the App

Make sure your virtual environment is active, then run:

```bash
streamlit run app.py
```

If `streamlit` isn't recognized even with the venv active, force it to use your venv's interpreter:

```bash
python -m streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## 🖥️ Running the Pipeline via CLI (without Streamlit)

For quick testing without the UI:

```bash
python pipeline.py
```

You'll be prompted to enter a topic, and each step's output will print to the console.

---

## 🧩 How It Works

1. **User enters a topic** in the Streamlit UI.
2. **Search Agent** calls the `web_search` tool (Tavily) to gather recent sources.
3. **Reader Agent** picks the most relevant URL from the search results and calls `scrape_url` to extract deeper content.
4. **Writer Chain** combines search + scraped content into a structured report via a prompt template.
5. **Critic Chain** reviews the report and returns a score, strengths, and areas to improve.
6. All outputs are displayed live in the UI and the final report can be downloaded as Markdown.

---

## 🐞 Known Issues

- **`web_search` in `tools.py`** currently has its `return` statement indented inside the `for` loop, so it returns after processing only the **first** search result instead of all 5. Fix by dedenting the `return` line outside the loop.

---

## 🛠️ Tech Stack

- [Streamlit](https://streamlit.io/) — UI
- [LangChain](https://www.langchain.com/) — agent orchestration
- [Mistral AI](https://mistral.ai/) (`mistral-medium-3-5`) — LLM backend
- [Tavily](https://tavily.com/) — web search API
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) — HTML scraping

---

## 👤 Credits

Built by **AJ Developers**.
