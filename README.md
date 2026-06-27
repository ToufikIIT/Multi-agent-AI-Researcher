# ResearchMind

A multi-agent AI research pipeline that searches the web, reads source material, writes a structured report, and critiques its own output — all orchestrated through a Streamlit UI.

## Overview

ResearchMind runs four specialized agents in sequence:

| Step | Agent | Role |
|------|-------|------|
| 1 | **Search Agent** | Finds recent, reliable information using [Tavily](https://tavily.com) web search |
| 2 | **Reader Agent** | Picks the best URL from search results and scrapes full page content |
| 3 | **Writer Chain** | Drafts a structured research report (intro, findings, conclusion, sources) |
| 4 | **Critic Chain** | Reviews the report, lists strengths and improvements, and assigns a score out of 10 |

The system uses [LangChain](https://python.langchain.com) agents and chains powered by the [Mistral](https://mistral.ai) API.

## Architecture

```
User topic
    │
    ▼
┌─────────────┐     Tavily API
│ Search Agent│ ─────────────────► Web search results
└──────┬──────┘
       ▼
┌─────────────┐     HTTP + BeautifulSoup
│ Reader Agent│ ─────────────────► Scraped page content
└──────┬──────┘
       ▼
┌─────────────┐
│Writer Chain │ ─────────────────► Markdown research report
└──────┬──────┘
       ▼
┌─────────────┐
│Critic Chain │ ─────────────────► Score + feedback
└─────────────┘
```

## Prerequisites

- Python 3.10+
- A [Mistral API key](https://console.mistral.ai/)
- A [Tavily API key](https://tavily.com/)

## Setup

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd multi-agent-system
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv

   # Windows
   .venv\Scripts\activate

   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r Requirements.txt
   ```

4. **Configure environment variables**

   Create a `.env` file in the project root:

   ```env
   MISTRAL_API_KEY=your_mistral_api_key_here
   TAVILY_API_KEY=your_tavily_api_key_here
   ```

## Usage

### Streamlit UI (recommended)

Launch the web interface:

```bash
streamlit run app.py
```

Open the URL shown in your terminal (typically `http://localhost:8501`), enter a research topic, and click **Run Research Pipeline**. The sidebar explains each agent, and the pipeline panel updates step-by-step as agents complete their work.

When finished, you can:

- View intermediate search and scrape outputs
- Read the final report and critic feedback side by side
- Download the report as a `.md` file

### CLI

Run the pipeline directly from the terminal:

```bash
python pipeline.py
```

You will be prompted to enter a topic. Output is printed to the console as each step completes.

## Project structure

```
multi-agent-system/
├── app.py           # Streamlit UI
├── agents.py        # Agent and chain definitions (Mistral + LangChain)
├── tools.py         # web_search and scrape_url tools
├── pipeline.py      # CLI pipeline runner
├── Requirements.txt # Python dependencies
└── .env             # API keys (not committed)
```

## Configuration

The LLM is configured in `agents.py`. By default it uses Mistral's `mistral-small-latest` model. To switch to OpenAI, uncomment the `ChatOpenAI` line and update the model reference:

```python
# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
llm = ChatMistralAI(model="mistral-small-latest", ...)
```

You will also need `OPENAI_API_KEY` in your `.env` if using OpenAI.

## How the agents work

**Search Agent** — A LangChain ReAct agent with access to the `web_search` tool. It queries Tavily and returns titles, URLs, and snippets for the top five results.

**Reader Agent** — Receives truncated search output, selects the most relevant URL, and calls `scrape_url` to extract clean text (up to 3,000 characters) from the page.

**Writer Chain** — A prompt → LLM → string parser chain that combines search and scraped content into a formatted report with introduction, key findings, conclusion, and sources.

**Critic Chain** — Evaluates the report and responds with a score, strengths, areas to improve, and a one-line verdict.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `MISTRAL_API_KEY` not found | Add the key to your `.env` file and restart the app |
| Search returns no results | Verify your Tavily API key and quota |
| Scraping fails for a URL | Some sites block automated requests; the reader agent will note the failure |
| Pipeline stops mid-run | Check the error message in the UI; API rate limits or network timeouts are common causes |

## License

MIT — use and modify freely.
