import time
import random
import streamlit as st
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Theme state ───────────────────────────────────────────────────────────────
if "theme" not in st.session_state:
    st.session_state.theme = "light"

THEMES = {
    "dark": {
        "bg": "#171718",
        "bg_glow_1": "rgba(255,140,50,0.12)",
        "bg_glow_2": "rgba(255,80,30,0.08)",
        "text": "#e8e4dc",
        "text_bright": "#f0ebe0",
        "text_dim": "#a09890",
        "text_dimmer": "#605850",
        "card_bg": "rgba(255,255,255,0.03)",
        "card_border": "rgba(255,255,255,0.07)",
        "input_bg": "rgba(255,255,255,0.05)",
        "panel_bg": "rgba(255,255,255,0.025)",
        "accent": "#ff8c32",
        "accent_border": "rgba(255,140,50,0.2)",
        "accent_border_soft": "rgba(255,140,50,0.15)",
        "green": "#50c878",
        "green_border": "rgba(80,200,120,0.2)",
        "green_border_soft": "rgba(80,200,120,0.15)",
    },
    "light": {
        "bg": "#faf8f5",
        "bg_glow_1": "rgba(255,140,50,0.10)",
        "bg_glow_2": "rgba(255,80,30,0.06)",
        "text": "#2a2620",
        "text_bright": "#1a1712",
        "text_dim": "#6b6258",
        "text_dimmer": "#9a9186",
        "card_bg": "rgba(0,0,0,0.02)",
        "card_border": "rgba(0,0,0,0.08)",
        "input_bg": "rgba(0,0,0,0.03)",
        "panel_bg": "rgba(0,0,0,0.015)",
        "accent": "#e5701c",
        "accent_border": "rgba(229,112,28,0.3)",
        "accent_border_soft": "rgba(229,112,28,0.2)",
        "green": "#2f9e5c",
        "green_border": "rgba(47,158,92,0.3)",
        "green_border_soft": "rgba(47,158,92,0.2)",
    },
}

t = THEMES[st.session_state.theme]

# ── Custom CSS (theme-driven) ─────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

html, body, [class*="css"] {{
    font-family: 'DM Sans', sans-serif;
    color: {t["text"]};
}}

.stApp {{
    background: {t["bg"]};
    background-image:
        radial-gradient(ellipse 80% 50% at 20% -10%, {t["bg_glow_1"]} 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 110%, {t["bg_glow_2"]} 0%, transparent 55%);
}}

#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding: 1.5rem 3rem 4rem; max-width: 1200px; }}

.theme-toggle-row {{ display: flex; justify-content: flex-end; margin-bottom: -0.5rem; }}
div[data-testid="stButton"] button[kind="secondary"] {{
    background: {t["card_bg"]} !important;
    border: 1px solid {t["card_border"]} !important;
    color: {t["text"]} !important;
    border-radius: 8px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    padding: 0.35rem 0.9rem !important;
    box-shadow: none !important;
}}

.hero {{ text-align: center; padding: 2rem 0 2.5rem; }}
.hero-eyebrow {{
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: {t["accent"]};
    margin-bottom: 1rem;
    opacity: 0.9;
}}
.hero h1 {{
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.03em;
    color: {t["text_bright"]};
    margin: 0 0 1rem;
}}
.hero h1 span {{ color: {t["accent"]}; }}
.hero-sub {{
    font-size: 1.05rem;
    font-weight: 300;
    color: {t["text_dim"]};
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.65;
}}

.divider {{
    height: 1px;
    background: linear-gradient(90deg, transparent, {t["accent_border_soft"]}, transparent);
    margin: 2rem 0;
}}

.input-card {{
    background: {t["card_bg"]};
    border: 1px solid {t["accent_border_soft"]};
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.2rem;
    backdrop-filter: blur(8px);
}}

.stTextInput > div > div > input {{
    background: {t["input_bg"]} !important;
    border: 1px solid {t["accent_border_soft"]} !important;
    border-radius: 10px !important;
    color: {t["text_bright"]} !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}}
.stTextInput > div > div > input:focus {{
    border-color: {t["accent"]} !important;
    box-shadow: 0 0 0 3px {t["accent_border_soft"]} !important;
}}
.stTextInput > label {{
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    color: {t["accent"]} !important;
    font-weight: 500 !important;
}}

div[data-testid="stButton"] button[kind="primary"],
.stButton > button {{
    background: linear-gradient(135deg, {t["accent"]} 0%, #ff5a1a 100%) !important;
    color: #0a0a0f !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.04em !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.7rem 2.2rem !important;
    cursor: pointer !important;
    transition: transform 0.15s, box-shadow 0.15s, opacity 0.15s !important;
    box-shadow: 0 4px 20px {t["accent_border_soft"]} !important;
    width: 100%;
}}
.stButton > button:hover {{
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px {t["accent_border"]} !important;
    opacity: 0.95 !important;
}}

.step-card {{
    background: {t["card_bg"]};
    border: 1px solid {t["card_border"]};
    border-radius: 14px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.2rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s;
}}
.step-card.active {{ border-color: {t["accent_border"]}; background: {t["accent_border_soft"]}; }}
.step-card.done {{ border-color: {t["green_border"]}; background: {t["green_border_soft"]}; }}
.step-card::before {{
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    border-radius: 14px 0 0 14px;
    background: {t["card_border"]};
    transition: background 0.3s;
}}
.step-card.active::before {{ background: {t["accent"]}; }}
.step-card.done::before   {{ background: {t["green"]}; }}

.step-header {{ display: flex; align-items: center; gap: 0.8rem; margin-bottom: 0.3rem; }}
.step-num {{
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.15em;
    color: {t["accent"]};
    opacity: 0.7;
}}
.step-title {{
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: {t["text_bright"]};
}}
.step-status {{ margin-left: auto; font-family: 'DM Mono', monospace; font-size: 0.68rem; letter-spacing: 0.1em; }}
.status-waiting  {{ color: {t["text_dimmer"]}; }}
.status-running  {{ color: {t["accent"]}; }}
.status-done     {{ color: {t["green"]}; }}

.result-panel {{
    background: {t["panel_bg"]};
    border: 1px solid {t["card_border"]};
    border-radius: 14px;
    padding: 1.8rem 2rem;
    margin-top: 1rem;
    margin-bottom: 1.5rem;
}}
.result-panel-title {{
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: {t["accent"]};
    margin-bottom: 1rem;
    padding-bottom: 0.7rem;
    border-bottom: 1px solid {t["accent_border_soft"]};
}}
.result-content {{
    font-size: 0.92rem;
    line-height: 1.8;
    color: {t["text_dim"]};
    white-space: pre-wrap;
    font-family: 'DM Sans', sans-serif;
}}

.report-panel {{
    background: {t["panel_bg"]};
    border: 1px solid {t["accent_border"]};
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
}}
.feedback-panel {{
    background: {t["panel_bg"]};
    border: 1px solid {t["green_border"]};
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
}}
.panel-label {{
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
    padding-bottom: 0.7rem;
}}
.panel-label.orange {{ color: {t["accent"]}; border-bottom: 1px solid {t["accent_border_soft"]}; }}
.panel-label.green  {{ color: {t["green"]};  border-bottom: 1px solid {t["green_border_soft"]}; }}

.report-panel *, .feedback-panel * {{ color: {t["text"]} !important; }}

.stSpinner > div {{ color: {t["accent"]} !important; }}

details summary {{
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    color: {t["text_dim"]} !important;
    letter-spacing: 0.1em !important;
    cursor: pointer;
}}

.section-heading {{
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: {t["text_bright"]};
    margin: 2rem 0 1rem;
}}

.chip {{
    background: {t["card_bg"]};
    border: 1px solid {t["card_border"]};
    border-radius: 6px;
    padding: 0.25rem 0.7rem;
    font-size: 0.75rem;
    color: {t["text_dim"]};
    font-family: 'DM Sans', sans-serif;
}}

.footer {{
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: {t["text_dimmer"]};
    text-align: center;
    margin-top: 3rem;
    letter-spacing: 0.08em;
}}
.footer b {{ color: {t["accent"]}; }}

/* ── FORCE text color everywhere Streamlit renders its own markdown/text ──
   Streamlit's markdown output does NOT nest inside our custom <div> wrappers,
   so it never inherits their color. Force it explicitly on every element
   Streamlit could render, or content silently goes invisible on theme switch. */
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main, .block-container {{
    background: transparent !important;
    color: {t["text"]} !important;
}}
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] em,
[data-testid="stMarkdownContainer"] a,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4 {{
    color: {t["text"]} !important;
}}
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {{
    color: {t["text_bright"]} !important;
    font-family: 'Syne', sans-serif !important;
}}
[data-testid="stMarkdownContainer"] code {{
    background: {t["card_bg"]} !important;
    color: {t["accent"]} !important;
    border: 1px solid {t["card_border"]} !important;
    border-radius: 4px;
    padding: 0.1rem 0.35rem;
}}
[data-testid="stMarkdownContainer"] a {{ color: {t["accent"]} !important; }}

/* Alerts (st.warning / st.success / st.error) */
[data-testid="stAlert"] {{
    background: {t["card_bg"]} !important;
    border: 1px solid {t["card_border"]} !important;
}}
[data-testid="stAlert"] p {{ color: {t["text"]} !important; }}

/* Expander header + body */
[data-testid="stExpander"] {{
    background: transparent !important;
    border: 1px solid {t["card_border"]} !important;
    border-radius: 10px !important;
}}
[data-testid="stExpander"] summary {{ color: {t["text"]} !important; }}
[data-testid="stExpander"] p {{ color: {t["text"]} !important; }}

/* Download button (separate widget from stButton) */
[data-testid="stDownloadButton"] button {{
    background: linear-gradient(135deg, {t["accent"]} 0%, #ff5a1a 100%) !important;
    color: #0a0a0f !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
}}

/* st.spinner caption text */
[data-testid="stSpinner"] p {{ color: {t["text_dim"]} !important; }}

/* Text input placeholder */
.stTextInput input::placeholder {{ color: {t["text_dim"]} !important; opacity: 0.85 !important; }}
</style>
""", unsafe_allow_html=True)


# ── Helper: render a step card ────────────────────────────────────────────────
def step_card(num: str, title: str, state: str, desc: str = ""):
    status_map = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done":    ("✓ DONE",   "status-done"),
    }
    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done"}.get(state, "")
    st.markdown(f"""
    <div class="step-card {card_cls}">
        <div class="step-header">
            <span class="step-num">{num}</span>
            <span class="step-title">{title}</span>
            <span class="step-status {cls}">{label}</span>
        </div>
        {"<div style='font-size:0.82rem;color:" + t["text_dimmer"] + ";margin-top:0.3rem;'>" + desc + "</div>" if desc else ""}
    </div>
    """, unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
if "results" not in st.session_state:
    st.session_state.results = {}
if "stage" not in st.session_state:
    st.session_state.stage = 0   # 0=idle 1=search 2=reader 3=writer 4=critic 5=done
if "topic" not in st.session_state:
    st.session_state.topic = ""

STEP_ORDER = ["search", "reader", "writer", "critic"]

TOPIC_POOL = [
    "LLM agents 2025", "CRISPR gene editing", "Fusion energy progress",
    "Quantum computing breakthroughs", "Autonomous vehicles regulation",
    "Space tourism industry", "Brain-computer interfaces", "Carbon capture technology",
    "Web3 and decentralized finance", "AI in drug discovery", "Renewable energy storage",
    "Synthetic biology advances",
]
if "example_topics" not in st.session_state:
    st.session_state.example_topics = random.sample(TOPIC_POOL, 3)

# ── Top bar: theme toggle ─────────────────────────────────────────────────────
tcol1, tcol2 = st.columns([10, 1])
with tcol2:
    icon = "☀️ Light" if st.session_state.theme == "dark" else "🌙 Dark"
    if st.button(icon, key="theme_toggle"):
        st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
        st.rerun()

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <h1>Research<span>Mind</span></h1>
    <p class="hero-sub">
        Four specialized AI agents collaborate — searching, scraping, writing,
        and critiquing — to deliver a polished research report on any topic.
    </p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)


# ── Layout: input left, pipeline right ───────────────────────────────────────
col_input, col_spacer, col_pipeline = st.columns([5, 0.5, 4])
busy = st.session_state.stage not in (0, 5)

with col_input:
    st.markdown('<div class="input-card">', unsafe_allow_html=True)
    topic_input = st.text_input(
        "Research Topic",
        value=st.session_state.topic,
        placeholder="e.g. Quantum computing breakthroughs in 2025",
        key="topic_field",
        disabled=busy,
    )
    run_btn = st.button("⚡  Run Research Pipeline", use_container_width=True, disabled=busy)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<span class="chip" style="border:none;background:none;">TRY →</span>', unsafe_allow_html=True)
    ex_cols = st.columns(3)
    for c, ex in zip(ex_cols, st.session_state.example_topics):
        with c:
            if st.button(ex, key=f"ex_{ex}", disabled=busy, use_container_width=True):
                st.session_state.topic = ex
                st.rerun()

with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)

    def step_state(step_key: str) -> str:
        idx = STEP_ORDER.index(step_key)
        if step_key in st.session_state.results:
            return "done"
        if st.session_state.stage == idx + 1:
            return "running"
        return "waiting"

    step_card("01", "Search Agent", step_state("search"), "Gathers recent web information")
    step_card("02", "Reader Agent", step_state("reader"), "Scrapes & extracts deep content")
    step_card("03", "Writer Chain", step_state("writer"), "Drafts the full research report")
    step_card("04", "Critic Chain", step_state("critic"), "Reviews & scores the report")


# ── Kick off pipeline ─────────────────────────────────────────────────────────
if run_btn:
    if not topic_input.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.topic = topic_input
        st.session_state.results = {}
        st.session_state.stage = 1
        st.rerun()

# ── Run exactly ONE step per rerun, so the UI above reflects live progress ────
if st.session_state.stage == 1:
    with st.spinner("🔍  Search Agent is working…"):
        search_agent = build_search_agent()
        sr = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {st.session_state.topic}")]
        })
        st.session_state.results["search"] = sr["messages"][-1].content
    st.session_state.stage = 2
    st.rerun()

elif st.session_state.stage == 2:
    with st.spinner("📄  Reader Agent is scraping top resources…"):
        reader_agent = build_reader_agent()
        rr = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{st.session_state.topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{st.session_state.results['search'][:800]}"
            )]
        })
        st.session_state.results["reader"] = rr["messages"][-1].content
    st.session_state.stage = 3
    st.rerun()

elif st.session_state.stage == 3:
    with st.spinner("✍️  Writer is drafting the report…"):
        research_combined = (
            f"SEARCH RESULTS:\n{st.session_state.results['search']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{st.session_state.results['reader']}"
        )
        st.session_state.results["writer"] = writer_chain.invoke({
            "topic": st.session_state.topic,
            "research": research_combined
        })
    st.session_state.stage = 4
    st.rerun()

elif st.session_state.stage == 4:
    with st.spinner("🧐  Critic is reviewing the report…"):
        st.session_state.results["critic"] = critic_chain.invoke({
            "report": st.session_state.results["writer"]
        })
    st.session_state.stage = 5
    st.rerun()


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r and st.session_state.stage == 5:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

    if "search" in r:
        with st.expander("🔍 Search Results (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Search Agent Output</div>'
                        f'<div class="result-content">{r["search"]}</div></div>', unsafe_allow_html=True)

    if "reader" in r:
        with st.expander("📄 Scraped Content (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Reader Agent Output</div>'
                        f'<div class="result-content">{r["reader"]}</div></div>', unsafe_allow_html=True)

    if "writer" in r:
        st.markdown('<div class="report-panel"><div class="panel-label orange">📝 Final Research Report</div>', unsafe_allow_html=True)
        st.markdown(r["writer"])
        st.markdown("</div>", unsafe_allow_html=True)

        st.download_button(
            label="⬇  Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )

    if "critic" in r:
        st.markdown('<div class="feedback-panel"><div class="panel-label green">🧐 Critic Feedback</div>', unsafe_allow_html=True)
        st.markdown(r["critic"])
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("🔄  Run a New Research", use_container_width=False):
        st.session_state.results = {}
        st.session_state.stage = 0
        st.session_state.topic = ""
        st.rerun()


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    ResearchMind · Powered by LangChain multi-agent pipeline · Built by <b>AJ Developers</b>
</div>
""", unsafe_allow_html=True)