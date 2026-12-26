# Multi-AI Research Agent

An autonomous 4-stage multi-agent research pipeline built with LangChain, Groq, Tavily, and Streamlit. Given any research topic, the system searches the web, scrapes the most relevant source for deeper context, synthesizes a structured report, and critiques the final output.

## Architecture

1. **Search Agent** (`build_search_agent`): Uses `web_search` (Tavily) to gather recent, reliable information on the topic.
2. **Reader Agent** (`build_reader_agent`): Selects the most relevant URL from the search results and scrapes it using `scrape_url` for deeper content.
3. **Writer Agent** (`writer_chain`): Synthesizes the search results and scraped content into a structured Markdown report (Introduction, Key Findings, Conclusion, Sources).
4. **Critic Agent** (`critic_chain`): Evaluates the report with a `X/10` score, strengths, areas to improve, and a one-line verdict.

## Project Structure

- `app.py` — Streamlit web UI with live 4-stage progress tracking, report download, critic score breakdown, and run history.
- `pipeline.py` — CLI entry point (`run_research_agent`) for running the 4-stage pipeline in the terminal.
- `agents.py` — Agent and chain definitions (`build_search_agent`, `build_reader_agent`, `writer_chain`, `critic_chain`) powered by `ChatGroq`.
- `tools.py` — Custom web search and URL scraping tools.
- `pyproject.toml` / `requirements.txt` — Project dependencies.

## Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/CyberDevam/multi-agent-researcher.git
   cd Multi-Ai-Agent
   ```

2. **Install dependencies** (using `uv`)
   ```bash
   uv sync
   ```

3. **Configure environment variables**
   Create a `.env` file in the project root with your API keys:
   ```env
   GROQ_API_KEY=your_groq_api_key
   TAVILY_API_KEY=your_tavily_api_key
   ```

4. **Run the Streamlit UI**
   ```bash
   uv run streamlit run app.py
   ```

   Or run the CLI pipeline directly:
   ```bash
   uv run python pipeline.py
   ```

## Deploying on Render

1. Ensure `requirements.txt` is up to date:
   ```bash
   uv export --format requirements-txt --no-hashes > requirements.txt
   ```
2. Create a new **Web Service** on [Render](https://render.com) connected to your GitHub repository:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
3. Add your `.env` keys (`GROQ_API_KEY`, `TAVILY_API_KEY`, etc.) in the Render **Environment** tab.
