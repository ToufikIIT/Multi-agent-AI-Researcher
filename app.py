import html
import re
import time

import streamlit as st

from agents import build_reader_agent, build_search_agent, critic_chain, writer_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: #e8e4dc;
}

.stApp {
    background: #0a0a0f;
    background-image:
        radial-gradient(ellipse 80% 50% at 20% -10%, rgba(255,140,50,0.12) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 110%, rgba(255,80,30,0.08) 0%, transparent 55%),
        linear-gradient(rgba(255,255,255,0.015) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.015) 1px, transparent 1px);
    background-size: auto, auto, 48px 48px, 48px 48px;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2.5rem 4rem; max-width: 1280px; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(12,12,18,0.95) !important;
    border-right: 1px solid rgba(255,140,50,0.12);
}
section[data-testid="stSidebar"] .block-container { padding-top: 2rem; }
.sidebar-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #f0ebe0;
    margin-bottom: 0.25rem;
}
.sidebar-sub {
    font-size: 0.82rem;
    color: #807870;
    line-height: 1.55;
    margin-bottom: 1.25rem;
}
.agent-pill {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding: 0.55rem 0.75rem;
    margin-bottom: 0.45rem;
    border-radius: 10px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    font-size: 0.82rem;
    color: #b8b0a6;
}
.agent-pill span.icon { font-size: 1rem; }

/* Hero */
.hero {
    text-align: center;
    padding: 2.5rem 0 2rem;
}
.hero-eyebrow {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: #ff8c32;
    margin-bottom: 0.85rem;
}
.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.4rem, 5vw, 4.2rem);
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: -0.03em;
    color: #f0ebe0;
    margin: 0 0 0.85rem;
}
.hero h1 span { color: #ff8c32; }
.hero-sub {
    font-size: 1rem;
    font-weight: 300;
    color: #a09890;
    max-width: 560px;
    margin: 0 auto;
    line-height: 1.65;
}

.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,140,50,0.3), transparent);
    margin: 1.75rem 0;
}

/* Input card */
.input-card-wrap {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,140,50,0.15);
    border-radius: 16px;
    padding: 1.75rem 2rem 1.5rem;
    margin-bottom: 1rem;
    backdrop-filter: blur(8px);
}
.input-card-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #ff8c32;
    font-weight: 500;
    margin-bottom: 0.65rem;
}

.stTextInput > div > div > input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,140,50,0.25) !important;
    border-radius: 10px !important;
    color: #f0ebe0 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: #ff8c32 !important;
    box-shadow: 0 0 0 3px rgba(255,140,50,0.12) !important;
}
.stTextInput > label { display: none !important; }

/* Primary button */
div[data-testid="stButton"]:has(button[kind="primary"]) > button,
.stButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #ff8c32 0%, #ff5a1a 100%) !important;
    color: #0a0a0f !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.92rem !important;
    letter-spacing: 0.04em !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.65rem 1.5rem !important;
    box-shadow: 0 4px 20px rgba(255,140,50,0.3) !important;
    transition: transform 0.15s, box-shadow 0.15s !important;
}
div[data-testid="stButton"]:has(button[kind="primary"]) > button:hover,
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 28px rgba(255,140,50,0.4) !important;
}

/* Secondary / chip buttons */
div[data-testid="stButton"]:has(button[kind="secondary"]) > button,
.stButton > button[kind="secondary"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #a09890 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.78rem !important;
    border-radius: 999px !important;
    padding: 0.35rem 0.85rem !important;
    min-height: 0 !important;
    box-shadow: none !important;
    transition: border-color 0.15s, color 0.15s, background 0.15s !important;
}
div[data-testid="stButton"]:has(button[kind="secondary"]) > button:hover,
.stButton > button[kind="secondary"]:hover {
    border-color: rgba(255,140,50,0.35) !important;
    color: #f0ebe0 !important;
    background: rgba(255,140,50,0.08) !important;
    transform: none !important;
}

.chips-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: #605850;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 0.5rem 0 0.35rem;
}

/* Progress bar */
.progress-wrap {
    margin: 0.5rem 0 1.25rem;
}
.progress-track {
    height: 4px;
    background: rgba(255,255,255,0.06);
    border-radius: 99px;
    overflow: hidden;
}
.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #ff8c32, #ff5a1a);
    border-radius: 99px;
    transition: width 0.4s ease;
}
.progress-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: #807870;
    letter-spacing: 0.08em;
    margin-top: 0.45rem;
}

/* Step cards */
.step-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.1rem 1.35rem;
    margin-bottom: 0.75rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s, background 0.3s;
}
.step-card.active {
    border-color: rgba(255,140,50,0.45);
    background: rgba(255,140,50,0.05);
    animation: pulse-border 1.8s ease-in-out infinite;
}
.step-card.done {
    border-color: rgba(80,200,120,0.35);
    background: rgba(80,200,120,0.04);
}
@keyframes pulse-border {
    0%, 100% { box-shadow: 0 0 0 0 rgba(255,140,50,0); }
    50% { box-shadow: 0 0 0 3px rgba(255,140,50,0.08); }
}
.step-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: rgba(255,255,255,0.05);
    transition: background 0.3s;
}
.step-card.active::before { background: #ff8c32; }
.step-card.done::before { background: #50c878; }

.step-header {
    display: flex;
    align-items: center;
    gap: 0.65rem;
}
.step-icon { font-size: 1.05rem; line-height: 1; }
.step-num {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    color: #ff8c32;
    opacity: 0.75;
}
.step-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.9rem;
    font-weight: 700;
    color: #f0ebe0;
    flex: 1;
}
.step-status {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.08em;
}
.status-waiting { color: #555; }
.status-running { color: #ff8c32; }
.status-done { color: #50c878; }
.step-desc {
    font-size: 0.78rem;
    color: #706860;
    margin-top: 0.35rem;
    padding-left: 1.75rem;
}

.section-heading {
    font-family: 'Syne', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: #f0ebe0;
    margin: 0 0 0.85rem;
}

/* Metric cards */
.metric-row { display: flex; gap: 0.75rem; margin-bottom: 1.25rem; flex-wrap: wrap; }
.metric-card {
    flex: 1;
    min-width: 120px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 1rem 1.15rem;
    text-align: center;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.5rem;
    font-weight: 800;
    color: #ff8c32;
    line-height: 1.1;
}
.metric-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #706860;
    margin-top: 0.35rem;
}

/* Result panels */
.result-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
}
.result-panel-title {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #ff8c32;
    margin-bottom: 0.85rem;
    padding-bottom: 0.55rem;
    border-bottom: 1px solid rgba(255,140,50,0.15);
}
.result-content {
    font-size: 0.88rem;
    line-height: 1.75;
    color: #cdc8bf;
    white-space: pre-wrap;
    max-height: 320px;
    overflow-y: auto;
}

.report-panel, .feedback-panel {
    background: rgba(255,255,255,0.025);
    border-radius: 16px;
    padding: 1.75rem 2rem;
    height: 100%;
}
.report-panel {
    border: 1px solid rgba(255,140,50,0.22);
}
.feedback-panel {
    border: 1px solid rgba(80,200,120,0.22);
}
.panel-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 1rem;
    padding-bottom: 0.65rem;
}
.panel-label.orange {
    color: #ff8c32;
    border-bottom: 1px solid rgba(255,140,50,0.15);
}
.panel-label.green {
    color: #50c878;
    border-bottom: 1px solid rgba(80,200,120,0.15);
}

.score-badge {
    display: inline-block;
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: #50c878;
    background: rgba(80,200,120,0.1);
    border: 1px solid rgba(80,200,120,0.25);
    border-radius: 12px;
    padding: 0.35rem 1rem;
    margin-bottom: 1rem;
}

.empty-state {
    text-align: center;
    padding: 3rem 1.5rem;
    color: #605850;
    border: 1px dashed rgba(255,255,255,0.08);
    border-radius: 14px;
    margin-top: 0.5rem;
}
.empty-state-icon { font-size: 2rem; margin-bottom: 0.75rem; opacity: 0.5; }
.empty-state p {
    font-size: 0.9rem;
    line-height: 1.6;
    max-width: 360px;
    margin: 0 auto;
}

.stSpinner > div { color: #ff8c32 !important; }

.stDownloadButton > button {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,140,50,0.3) !important;
    color: #ff8c32 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.06em !important;
    border-radius: 8px !important;
}
.stDownloadButton > button:hover {
    background: rgba(255,140,50,0.1) !important;
    border-color: #ff8c32 !important;
}

.notice {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: #504840;
    text-align: center;
    margin-top: 2.5rem;
    letter-spacing: 0.08em;
}

@media (max-width: 768px) {
    .block-container { padding: 1rem 1rem 3rem; }
    .hero { padding: 1.5rem 0 1rem; }
    .input-card-wrap { padding: 1.25rem; }
}
</style>
""",
    unsafe_allow_html=True,
)

STEPS = [
    ("search", "01", "🔍", "Search Agent", "Gathers recent web information via Tavily"),
    ("reader", "02", "📄", "Reader Agent", "Scrapes the most relevant source in depth"),
    ("writer", "03", "✍️", "Writer Chain", "Drafts a structured research report"),
    ("critic", "04", "🧐", "Critic Chain", "Reviews quality and assigns a score"),
]

EXAMPLES = [
    "LLM agents in 2026",
    "CRISPR gene editing advances",
    "Fusion energy progress",
    "Quantum computing breakthroughs",
]


def step_state(step_key: str, results: dict, running: bool) -> str:
    if step_key in results:
        return "done"
    if not running:
        return "waiting"
    for key, *_ in STEPS:
        if key not in results:
            return "running" if key == step_key else "waiting"
    return "waiting"


def render_step_card(num: str, icon: str, title: str, state: str, desc: str = "") -> None:
    status_map = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done": ("✓ DONE", "status-done"),
    }
    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done"}.get(state, "")
    st.markdown(
        f"""
        <div class="step-card {card_cls}">
            <div class="step-header">
                <span class="step-icon">{icon}</span>
                <span class="step-num">{num}</span>
                <span class="step-title">{title}</span>
                <span class="step-status {cls}">{label}</span>
            </div>
            {"<div class='step-desc'>" + html.escape(desc) + "</div>" if desc else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def to_text(content) -> str:
    """Normalize LangChain message content (str or list of blocks) to plain text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                text = block.get("text") or block.get("content")
                parts.append(to_text(text) if text is not None else str(block))
            else:
                parts.append(str(block))
        return "\n".join(p for p in parts if p)
    return str(content)


def extract_score(feedback: str) -> str | None:
    match = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", to_text(feedback), re.IGNORECASE)
    return match.group(1) if match else None


def progress_pct(results: dict, running: bool, done: bool) -> int:
    if done:
        return 100
    completed = len(results)
    if running and completed < len(STEPS):
        return int((completed + 0.5) / len(STEPS) * 100)
    return int(completed / len(STEPS) * 100)


# ── Session state ─────────────────────────────────────────────────────────────
defaults = {
    "results": {},
    "running": False,
    "done": False,
    "current_step": 0,
    "topic_input": "",
    "selected_example": None,
    "reset_all": False,
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# Apply pending UI actions before widgets are instantiated
if st.session_state.reset_all:
    st.session_state.results = {}
    st.session_state.running = False
    st.session_state.done = False
    st.session_state.current_step = 0
    st.session_state.topic_input = ""
    st.session_state.reset_all = False

if st.session_state.selected_example:
    st.session_state.topic_input = st.session_state.selected_example
    st.session_state.selected_example = None


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">How it works</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-sub">Four specialized agents run in sequence — each building on the last — to produce a researched, written, and peer-reviewed report.</div>',
        unsafe_allow_html=True,
    )
    for _, num, icon, title, desc in STEPS:
        st.markdown(
            f"""
            <div class="agent-pill">
                <span class="icon">{icon}</span>
                <div><strong style="color:#d8d0c4">{html.escape(title)}</strong><br>
                <span style="font-size:0.75rem;color:#706860">{html.escape(desc)}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("---")
    st.caption("Requires `MISTRAL_API_KEY` and `TAVILY_API_KEY` in your `.env` file.")


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(
    """
<div class="hero">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <h1>Research<span>Mind</span></h1>
    <p class="hero-sub">
        Enter any topic and watch four AI agents collaborate — searching, reading,
        writing, and critiquing — to deliver a polished research report.
    </p>
</div>
<div class="divider"></div>
""",
    unsafe_allow_html=True,
)

col_input, col_pipeline = st.columns([1.15, 1], gap="large")

with col_input:
    st.markdown('<div class="input-card-wrap">', unsafe_allow_html=True)
    st.markdown('<div class="input-card-label">Research Topic</div>', unsafe_allow_html=True)
    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Quantum computing breakthroughs in 2026",
        key="topic_input",
        label_visibility="collapsed",
    )

    btn_col1, btn_col2 = st.columns([2, 1])
    with btn_col1:
        run_btn = st.button(
            "⚡ Run Research Pipeline",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.running,
        )
    with btn_col2:
        if st.button("Clear", use_container_width=True, disabled=st.session_state.running):
            st.session_state.reset_all = True
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="chips-label">Try an example</div>', unsafe_allow_html=True)
    chip_cols = st.columns(len(EXAMPLES))
    for col, example in zip(chip_cols, EXAMPLES):
        with col:
            if st.button(example, key=f"chip_{example}", type="secondary", use_container_width=True):
                st.session_state.selected_example = example
                st.rerun()

with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)

    pct = progress_pct(st.session_state.results, st.session_state.running, st.session_state.done)
    status_text = (
        "Complete"
        if st.session_state.done
        else "Running…"
        if st.session_state.running
        else "Idle — waiting for a topic"
    )
    st.markdown(
        f"""
        <div class="progress-wrap">
            <div class="progress-track">
                <div class="progress-fill" style="width:{pct}%"></div>
            </div>
            <div class="progress-label">{pct}% · {html.escape(status_text)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    r = st.session_state.results
    for step_key, num, icon, title, desc in STEPS:
        render_step_card(num, icon, title, step_state(step_key, r, st.session_state.running), desc)


# ── Run / step execution ───────────────────────────────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.session_state.current_step = 0
        st.rerun()

if st.session_state.running and not st.session_state.done:
    results = dict(st.session_state.results)
    topic_val = st.session_state.topic_input
    step_idx = st.session_state.current_step

    try:
        if step_idx == 0:
            with st.spinner("🔍 Search Agent is gathering sources…"):
                search_agent = build_search_agent()
                sr = search_agent.invoke(
                    {"messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]}
                )
                results["search"] = to_text(sr["messages"][-1].content)
            st.session_state.results = results
            st.session_state.current_step = 1
            st.rerun()

        elif step_idx == 1:
            with st.spinner("📄 Reader Agent is scraping top resources…"):
                reader_agent = build_reader_agent()
                rr = reader_agent.invoke(
                    {
                        "messages": [
                            (
                                "user",
                                f"Based on the following search results about '{topic_val}', "
                                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                                f"Search Results:\n{to_text(results['search'])[:800]}",
                            )
                        ]
                    }
                )
                results["reader"] = to_text(rr["messages"][-1].content)
            st.session_state.results = results
            st.session_state.current_step = 2
            st.rerun()

        elif step_idx == 2:
            with st.spinner("✍️ Writer is drafting the report…"):
                search_text = to_text(results["search"])
                reader_text = to_text(results["reader"])
                research_combined = (
                    f"SEARCH RESULTS:\n{search_text}\n\n"
                    f"DETAILED SCRAPED CONTENT:\n{reader_text}"
                )
                results["writer"] = to_text(writer_chain.invoke({"topic": topic_val, "research": research_combined}))
            st.session_state.results = results
            st.session_state.current_step = 3
            st.rerun()

        elif step_idx == 3:
            with st.spinner("🧐 Critic is reviewing the report…"):
                results["critic"] = to_text(critic_chain.invoke({"report": to_text(results["writer"])}))
            st.session_state.results = results
            st.session_state.running = False
            st.session_state.done = True
            st.session_state.current_step = 0
            st.rerun()

    except Exception as exc:
        st.session_state.running = False
        st.error(f"Pipeline failed at step {step_idx + 1}: {exc}")


# ── Results ───────────────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

    if st.session_state.done:
        score = extract_score(r.get("critic", ""))
        word_count = len(to_text(r.get("writer", "")).split())
        st.markdown(
            f"""
            <div class="metric-row">
                <div class="metric-card">
                    <div class="metric-value">{score or "—"}{"/10" if score else ""}</div>
                    <div class="metric-label">Critic Score</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{len(STEPS)}</div>
                    <div class="metric-label">Agents Run</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{word_count}</div>
                    <div class="metric-label">Report Words</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">✓</div>
                    <div class="metric-label">Status</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tab_raw, tab_report = st.tabs(["📋 Intermediate outputs", "📝 Final report & feedback"])

    with tab_raw:
        raw_cols = st.columns(2)
        with raw_cols[0]:
            if "search" in r:
                with st.expander("🔍 Search results", expanded=False):
                    st.markdown(
                        f'<div class="result-panel"><div class="result-panel-title">Search Agent</div>'
                        f'<div class="result-content">{html.escape(to_text(r["search"]))}</div></div>',
                        unsafe_allow_html=True,
                    )
        with raw_cols[1]:
            if "reader" in r:
                with st.expander("📄 Scraped content", expanded=False):
                    st.markdown(
                        f'<div class="result-panel"><div class="result-panel-title">Reader Agent</div>'
                        f'<div class="result-content">{html.escape(to_text(r["reader"]))}</div></div>',
                        unsafe_allow_html=True,
                    )

    with tab_report:
        if "writer" in r:
            report_col, feedback_col = st.columns(2, gap="medium")
            with report_col:
                st.markdown(
                    '<div class="report-panel"><div class="panel-label orange">Final Research Report</div>',
                    unsafe_allow_html=True,
                )
                writer_text = to_text(r["writer"])
                st.markdown(writer_text)
                st.markdown("</div>", unsafe_allow_html=True)
                st.download_button(
                    label="⬇ Download Report (.md)",
                    data=writer_text,
                    file_name=f"research_report_{int(time.time())}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with feedback_col:
                if "critic" in r:
                    score = extract_score(r["critic"])
                    st.markdown(
                        '<div class="feedback-panel"><div class="panel-label green">Critic Feedback</div>',
                        unsafe_allow_html=True,
                    )
                    if score:
                        st.markdown(
                            f'<div class="score-badge">{html.escape(score)}/10</div>',
                            unsafe_allow_html=True,
                        )
                    st.markdown(to_text(r["critic"]))
                    st.markdown("</div>", unsafe_allow_html=True)
                elif st.session_state.running:
                    st.info("Critic feedback will appear once the report is complete.")
        else:
            st.markdown(
                """
                <div class="empty-state">
                    <div class="empty-state-icon">📝</div>
                    <p>Your report will appear here once the writer and critic agents finish.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

elif not st.session_state.running:
    st.markdown(
        """
        <div class="empty-state">
            <div class="empty-state-icon">🔬</div>
            <p>Enter a topic above and run the pipeline to see your research report here.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
<div class="notice">
    ResearchMind · LangChain multi-agent pipeline · Streamlit
</div>
""",
    unsafe_allow_html=True,
)
