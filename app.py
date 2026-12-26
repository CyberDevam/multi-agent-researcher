import re
import time
import streamlit as st
from agents import build_reader_agent, build_search_agent, critic_chain, writer_chain

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom Styling
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #0f766e 100%);
        padding: 1.75rem 2rem;
        border-radius: 14px;
        color: #f8fafc;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    .hero-banner h1 {
        margin: 0;
        font-size: 1.9rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .hero-banner p {
        margin: 0.45rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.98rem;
    }
    .pipeline-pill {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(20, 184, 166, 0.16);
        color: #5eead4;
        border: 1px solid rgba(94, 234, 212, 0.25);
        margin-right: 0.35rem;
        margin-top: 0.6rem;
    }
    .report-card {
        background-color: rgba(15, 23, 42, 0.03);
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 12px;
        padding: 1.5rem;
    }
    .score-box {
        background: linear-gradient(135deg, #0f766e, #0d9488);
        color: white;
        padding: 1rem 1.25rem;
        border-radius: 12px;
        text-align: center;
    }
    .score-box .score-val {
        font-size: 2rem;
        font-weight: 800;
        line-height: 1.1;
    }
    .score-box .score-lbl {
        font-size: 0.8rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of dicts with topic, state, duration
if "active_result" not in st.session_state:
    st.session_state.active_result = None
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""


def parse_critic_score(feedback: str) -> str:
    """Extract 'X/10' score from critic feedback if present."""
    match = re.search(r"Score:\s*(\d+(?:\.\d+)?\s*/\s*10)", feedback, re.IGNORECASE)
    return match.group(1).replace(" ", "") if match else "N/A"


def run_pipeline_with_ui(topic: str) -> dict:
    """Execute the 4-stage multi-agent pipeline with live Streamlit progress."""
    state = {}
    start_total = time.time()
    progress_bar = st.progress(0, text="Initializing multi-agent pipeline...")

    with st.status(f"Researching: **{topic}**", expanded=True) as status:
        # Step 1: Search Agent
        st.write("🔍 **Step 1/4 — Search Agent** is gathering recent, reliable sources...")
        t0 = time.time()
        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })
        state["search_result"] = search_result["messages"][-1].content
        st.caption(f"Completed in {time.time() - t0:.1f}s")
        progress_bar.progress(25, text="Step 1/4 complete — Search finished")

        # Step 2: Reader Agent
        st.write("📖 **Step 2/4 — Reader Agent** is selecting and scraping the most relevant URL...")
        t0 = time.time()
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [
                (
                    "user",
                    f"Based on the following search results about '{topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{state['search_result'][:800]}",
                )
            ]
        })
        state["scraped_content"] = reader_result["messages"][-1].content
        st.caption(f"Completed in {time.time() - t0:.1f}s")
        progress_bar.progress(50, text="Step 2/4 complete — Deep reading finished")

        # Step 3: Writer Chain
        st.write("✍️ **Step 3/4 — Writer Agent** is drafting the structured report...")
        t0 = time.time()
        research_combined = (
            f"SEARCH RESULTS : \n {state['search_result']} \n\n"
            f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
        )
        state["report"] = writer_chain.invoke({
            "topic": topic,
            "research": research_combined,
        })
        st.caption(f"Completed in {time.time() - t0:.1f}s")
        progress_bar.progress(75, text="Step 3/4 complete — Report drafted")

        # Step 4: Critic Chain
        st.write("🧪 **Step 4/4 — Critic Agent** is reviewing and scoring the report...")
        t0 = time.time()
        state["feedback"] = critic_chain.invoke({
            "report": state["report"],
        })
        st.caption(f"Completed in {time.time() - t0:.1f}s")
        progress_bar.progress(100, text="Pipeline complete!")

        total_time = time.time() - start_total
        status.update(
            label=f"Research complete in {total_time:.1f}s",
            state="complete",
            expanded=False,
        )

    return {"topic": topic, "state": state, "duration": round(total_time, 1)}


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("🔬 Pipeline Overview")
    st.markdown(
        """
        1. **Search Agent** — Web search via Tavily
        2. **Reader Agent** — Deep URL scraping
        3. **Writer Agent** — Structured report synthesis
        4. **Critic Agent** — Quality score & feedback
        """
    )

    st.divider()
    st.subheader("💡 Example Topics")
    examples = [
        "Latest breakthroughs in solid-state batteries",
        "Impact of AI agents on software engineering",
        "Recent progress in quantum error correction",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state.topic_input = ex
            st.rerun()

    if st.session_state.history:
        st.divider()
        st.subheader("🕘 Recent Runs")
        for idx, item in enumerate(reversed(st.session_state.history)):
            label = f"{item['topic'][:34]}{'...' if len(item['topic']) > 34 else ''}"
            if st.button(label, key=f"hist_{idx}", use_container_width=True):
                st.session_state.active_result = item
                st.rerun()

        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.session_state.active_result = None
            st.rerun()

# ---------------------------------------------------------------------------
# Main Content
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-banner">
        <h1>Multi-AI Research Agent</h1>
        <p>Autonomous 4-stage research pipeline: Search, Deep Read, Synthesize, and Critique.</p>
        <span class="pipeline-pill">1. Search</span>
        <span class="pipeline-pill">2. Reader</span>
        <span class="pipeline-pill">3. Writer</span>
        <span class="pipeline-pill">4. Critic</span>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("research_form", clear_on_submit=False):
    col_input, col_btn = st.columns([5, 1.3], vertical_alignment="bottom")
    with col_input:
        topic = st.text_input(
            "Research Topic",
            value=st.session_state.topic_input,
            placeholder="e.g., Agentic AI workflows in enterprise automation...",
        )
    with col_btn:
        submitted = st.form_submit_button("Run Research", type="primary", use_container_width=True)

if submitted:
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        st.warning("Please enter a research topic before running the pipeline.")
    else:
        st.session_state.topic_input = cleaned_topic
        try:
            result = run_pipeline_with_ui(cleaned_topic)
            st.session_state.active_result = result
            st.session_state.history.append(result)
        except Exception as exc:
            st.error(f"Pipeline failed: {exc}")

# ---------------------------------------------------------------------------
# Results Display
# ---------------------------------------------------------------------------
active = st.session_state.active_result
if active:
    state = active["state"]
    report_text = state.get("report", "")
    feedback_text = state.get("feedback", "")
    score = parse_critic_score(feedback_text)
    word_count = len(report_text.split())

    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Topic", active["topic"][:28] + ("..." if len(active["topic"]) > 28 else ""))
    m2.metric("Critic Score", score)
    m3.metric("Report Length", f"{word_count} words")
    m4.metric("Pipeline Time", f"{active['duration']}s")

    tab_report, tab_critic, tab_sources = st.tabs(
        ["📄 Final Report", "🧪 Critic Review", "🔍 Search & Scraped Sources"]
    )

    with tab_report:
        st.markdown('<div class="report-card">', unsafe_allow_html=True)
        st.markdown(report_text)
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button(
            label="⬇️ Download Report (.md)",
            data=report_text,
            file_name=f"{active['topic'].lower().replace(' ', '_')[:40]}_report.md",
            mime="text/markdown",
        )

    with tab_critic:
        c_score, c_body = st.columns([1, 3.5])
        with c_score:
            st.markdown(
                f"""
                <div class="score-box">
                    <div class="score-lbl">Critic Score</div>
                    <div class="score-val">{score}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c_body:
            st.markdown(feedback_text)

    with tab_sources:
        with st.expander("🔍 Step 1: Search Agent Output", expanded=True):
            st.markdown(state.get("search_result", "No search results recorded."))
        with st.expander("📖 Step 2: Reader Agent Scraped Content", expanded=False):
            st.markdown(state.get("scraped_content", "No scraped content recorded."))
else:
    st.info("Enter a topic above or pick an example from the sidebar to start researching.")
