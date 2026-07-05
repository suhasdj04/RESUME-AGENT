# app1.py
# ─────────────────────────────────────────────
# Resume Builder Agentic System
# Streamlit UI — styled to match HTML mockup
# White cards, clean tabs, colored badges,
# tag pills, gap cards, project cards
# ─────────────────────────────────────────────

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from utils.pdf_extractor import extract_resume_text
from utils.jd_scraper import fetch_jd_from_url
from utils.resume_generator import generate_resume_docx
from graph.pipeline import run_pipeline

# ── Page Config ──
st.set_page_config(
    page_title="AI Resume Builder",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CSS — matches HTML mockup exactly ──
st.markdown("""
<style>
/* ══════════════════════════════════════════════════════════════
   DESIGN CONCEPT — "The Case File"
   This tool runs a resume through an automated review: parsed,
   scored, flagged, rewritten. The chrome reads like a reviewer's
   desk at night (ink navy, monospace labels, ink-stamp badges).
   Wherever *actual document content* appears — the JD summary,
   the score seal, the final resume — the surface switches to
   paper. That switch is the whole idea: dark = the tool talking,
   paper = the document being handled.
   ══════════════════════════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=Spectral:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --ink:          #10131A;   /* app background */
    --ink-panel:    #171B24;   /* card / panel surface */
    --ink-panel-2:  #1D222D;   /* slightly raised surface */
    --ink-border:   #272C38;
    --ink-border-2: #333A48;

    --text:         #E7E5DD;   /* primary text on ink */
    --text-dim:     #9497A3;
    --text-faint:   #656B7A;

    --paper:        #F3EFE4;   /* document surfaces */
    --paper-line:   #D9D3C2;
    --paper-ink:    #262218;   /* text on paper */
    --paper-ink-dim:#6B6455;

    --stamp-blue:   #4C7EA8;   /* Agent 1 · JD Parser */
    --stamp-amber:  #C1922E;   /* Agent 2 · Resume Evaluator */
    --stamp-red:    #B3453A;   /* Agent 3 · Gap Analyst / errors / high priority */
    --stamp-green:  #5C8A52;   /* Agent 4 · Resume Writer / success / matched */
    --stamp-violet: #8172B8;   /* reserved accent */

    --radius-card: 10px;
    --radius-pill: 20px;
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    background: var(--ink) !important;
    color: var(--text) !important;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── App Header ── */
.app-header {
    background: var(--ink-panel);
    border-bottom: 1px solid var(--ink-border);
    padding: 20px 32px;
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 0;
    position: relative;
}
.app-header::before {
    content: "CASE FILE · RESUME REVIEW";
    position: absolute;
    top: 6px;
    right: 32px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 1.5px;
    color: var(--text-faint);
}
.app-header h1 {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 17px;
    font-weight: 600;
    letter-spacing: 0.2px;
    margin: 0;
    color: var(--text);
}
.app-header span {
    font-size: 13px;
    color: var(--text-dim);
}

/* ── Content wrapper ── */
.main-content { max-width: 900px; margin: 0 auto; padding: 32px 24px 64px; }

/* ── Cards ── */
.card {
    background: var(--ink-panel);
    border: 1px solid var(--ink-border);
    border-radius: var(--radius-card);
    padding: 22px 26px;
    margin-bottom: 16px;
}

/* ── Section labels ── */
.section-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 500;
    color: var(--text-faint);
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-bottom: 10px;
}

/* ── Agent badges — styled as ink stamps ── */
.agent-badge {
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    padding: 5px 14px;
    border-radius: 3px;
    border: 1px dashed currentColor;
    background: transparent;
    margin-bottom: 16px;
    transform: rotate(-1deg);
}
.badge-coral  { color: var(--stamp-blue);   background: rgba(76,126,168,0.08); }
.badge-amber  { color: var(--stamp-amber);  background: rgba(193,146,46,0.08); }
.badge-blue   { color: var(--stamp-blue);   background: rgba(76,126,168,0.08); }
.badge-green  { color: var(--stamp-green);  background: rgba(92,138,82,0.08); }
.badge-purple { color: var(--stamp-red);    background: rgba(179,69,58,0.08); }

/* ── Tag pills ── */
.tag-wrap { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 6px; }
.tag {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    font-weight: 500;
    padding: 5px 11px;
    border-radius: var(--radius-pill);
    border: 1px solid transparent;
}
.tag-blue  { background: rgba(76,126,168,0.12);  color: #8FB8DC; border-color: rgba(76,126,168,0.3); }
.tag-green { background: rgba(92,138,82,0.12);   color: #9FC494; border-color: rgba(92,138,82,0.3); }
.tag-red   { background: rgba(179,69,58,0.12);   color: #E0958C; border-color: rgba(179,69,58,0.3); }
.tag-gray  { background: rgba(255,255,255,0.05); color: var(--text-dim); border-color: var(--ink-border-2); }

/* ── Score display — the "seal" ── */
.score-big {
    text-align: center;
    padding: 36px 28px;
    background: var(--paper);
    border-radius: var(--radius-card);
    border: 1px solid var(--paper-line);
    margin-bottom: 22px;
    position: relative;
}
.score-num {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 58px;
    font-weight: 700;
    color: var(--stamp-green);
    line-height: 1;
    display: inline-block;
    padding: 14px 26px;
    border: 3px dashed var(--stamp-green);
    border-radius: 50%;
    transform: rotate(-2deg);
}
.score-num.amber { color: var(--stamp-amber); border-color: var(--stamp-amber); }
.score-num.red   { color: var(--stamp-red);   border-color: var(--stamp-red); }
.score-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: var(--paper-ink-dim);
    margin-top: 14px;
}

/* ── Progress bars ── */
.progress-item { margin-bottom: 16px; }
.progress-row  {
    display: flex; justify-content: space-between;
    font-size: 13px; margin-bottom: 6px; color: var(--text);
}
.progress-row span:last-child {
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
    color: var(--text-dim);
}
.progress-track { height: 6px; background: var(--ink-border); border-radius: 4px; overflow: hidden; }
.progress-fill  { height: 100%; border-radius: 4px; background: var(--stamp-blue); }
.progress-fill.green { background: var(--stamp-green); }
.progress-fill.amber { background: var(--stamp-amber); }

/* ── Verdict box ── */
.verdict {
    background: var(--paper);
    border: 1px solid var(--paper-line);
    border-left: 3px solid var(--stamp-amber);
    border-radius: 0 8px 8px 0;
    padding: 16px 18px;
    font-family: 'Spectral', Georgia, serif;
    font-size: 14px;
    font-style: italic;
    color: var(--paper-ink);
    line-height: 1.65;
}

/* ── KV rows ── */
.kv-row {
    display: flex; justify-content: space-between;
    font-size: 13px; padding: 8px 0;
    border-bottom: 1px solid var(--ink-border);
}
.kv-row:last-child { border-bottom: none; }
.kv-key { color: var(--text-faint); }
.kv-val { font-weight: 600; color: var(--text); }

/* ── Gap cards ── */
.gap-card {
    border-left: 3px solid var(--stamp-red);
    padding: 14px 16px;
    background: rgba(179,69,58,0.08);
    border-radius: 0 8px 8px 0;
    margin-bottom: 10px;
}
.gap-card-medium { border-left-color: var(--stamp-amber) !important; background: rgba(193,146,46,0.08) !important; }
.gap-title { font-size: 13.5px; font-weight: 600; margin-bottom: 4px; color: var(--text); }
.gap-fix   { font-size: 12.5px; color: var(--text-dim); }

.priority-high,
.priority-medium,
.priority-low {
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    padding: 3px 9px;
    border-radius: 3px;
    margin-bottom: 6px;
}
.priority-high   { background: rgba(179,69,58,0.15);  color: #E0958C; }
.priority-medium { background: rgba(193,146,46,0.15); color: #E3BE7A; }
.priority-low    { background: rgba(255,255,255,0.06); color: var(--text-dim); }

/* ── Project cards ── */
.project-card {
    background: rgba(92,138,82,0.08);
    border-left: 3px solid var(--stamp-green);
    border-radius: 0 10px 10px 0;
    padding: 16px 18px;
    margin-bottom: 12px;
}
.project-title  { font-size: 14.5px; font-weight: 600; margin-bottom: 4px; color: var(--text); }
.project-tech   { font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: #9FC494; margin-bottom: 8px; }
.project-desc   { font-size: 13px; color: var(--text-dim); line-height: 1.6; margin-bottom: 8px; }
.project-metric {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px; font-weight: 500;
    background: rgba(92,138,82,0.18); color: #9FC494;
    padding: 4px 10px; border-radius: 6px; display: inline-block;
}

/* ── Resume preview — the actual "paper" ── */
.resume-preview {
    background: var(--paper);
    border: 1px solid var(--paper-line);
    border-radius: var(--radius-card);
    padding: 40px 44px;
    font-family: 'Spectral', Georgia, serif;
    line-height: 1.65;
    font-size: 13.5px;
    color: var(--paper-ink);
    box-shadow: 0 1px 0 var(--paper-line), 0 20px 40px -30px rgba(0,0,0,0.6);
}
.resume-name    { font-size: 24px; font-weight: 600; text-align: center; margin-bottom: 5px; color: var(--paper-ink); }
.resume-contact { text-align: center; font-family: 'IBM Plex Mono', monospace; font-size: 11.5px; color: var(--paper-ink-dim); margin-bottom: 22px; }
.resume-section {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px; font-weight: 600; letter-spacing: 1.5px;
    text-transform: uppercase; color: var(--paper-ink);
    border-bottom: 1.5px solid var(--paper-ink);
    margin: 20px 0 10px; padding-bottom: 4px;
}

/* ── 2-col grid ── */
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }

/* ── Success / info boxes ── */
.success-box {
    background: rgba(92,138,82,0.1); border: 1px solid rgba(92,138,82,0.35);
    border-radius: 8px; padding: 13px 16px;
    font-size: 13px; color: #9FC494; margin-bottom: 14px;
}
.info-box {
    background: rgba(76,126,168,0.1); border: 1px solid rgba(76,126,168,0.35);
    border-radius: 8px; padding: 13px 16px;
    font-size: 13px; color: #8FB8DC; margin-bottom: 14px;
}

/* ── Upload zone ── */
.upload-zone {
    border: 1.5px dashed var(--ink-border-2); border-radius: 10px;
    padding: 36px; text-align: center; background: var(--ink-panel-2);
    cursor: pointer;
}
.upload-icon { font-size: 32px; margin-bottom: 8px; }

/* ── Streamlit overrides ── */
div[data-testid="stTabs"] {
    border-bottom: 1px solid var(--ink-border);
}
div[data-testid="stTabs"] button {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 12.5px !important;
    font-weight: 500 !important;
    letter-spacing: 0.3px;
    color: var(--text-faint) !important;
    padding: 14px 20px !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--text) !important;
    border-bottom-color: var(--stamp-red) !important;
}

div[data-testid="stFileUploader"] {
    background: var(--ink-panel-2) !important;
    border: 1.5px dashed var(--ink-border-2) !important;
    border-radius: 10px !important;
}
div[data-testid="stFileUploader"] * { color: var(--text-dim) !important; }

.stButton button {
    font-family: 'IBM Plex Mono', monospace !important;
    background: var(--stamp-red) !important;
    color: #F3EFE4 !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    letter-spacing: 0.3px;
    text-transform: uppercase;
}
.stButton button:hover { background: #9C3B31 !important; }

.stTextInput input, .stTextArea textarea {
    background: var(--ink-panel-2) !important;
    border: 1px solid var(--ink-border-2) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-size: 14px !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--stamp-blue) !important;
    box-shadow: 0 0 0 3px rgba(76,126,168,0.15) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color: var(--text-faint) !important; }

.stRadio label, .stCheckbox label { font-size: 14px !important; color: var(--text) !important; }

div[data-testid="stExpander"] {
    border: 1px solid var(--ink-border) !important;
    border-radius: 8px !important;
    background: var(--ink-panel) !important;
}

hr { border: none; border-top: 1px solid var(--ink-border); margin: 20px 0; }
</style>
""", unsafe_allow_html=True)

# ── App Header ──
st.markdown("""
<div class="app-header">
    <span style="font-size:22px">&#128196;</span>
    <div>
        <h1>AI Resume Builder</h1>
        <span>4-agent system that tailors your resume to any job description</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Session State ──
if "pipeline_result" not in st.session_state:
    st.session_state.pipeline_result = None
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "jd_text" not in st.session_state:
    st.session_state.jd_text = ""

# ── Tabs ──
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📥 Input",
    "🔍 JD Analysis",
    "⭐ Score Card",
    "💡 Suggestions",
    "✅ Final Resume"
])


# ════════════════════════════════════════
# TAB 1 — INPUT
# ════════════════════════════════════════
with tab1:
    st.markdown('<div class="main-content">', unsafe_allow_html=True)

    # Step 1 — Upload
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Step 1 — Upload your resume</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Upload Resume (PDF or DOCX)",
        type=["pdf", "docx"],
        label_visibility="collapsed"
    )
    if uploaded_file:
        try:
            st.session_state.resume_text = extract_resume_text(uploaded_file)
            st.markdown(f"""
            <div class="success-box">
                ✅ <strong>{uploaded_file.name}</strong> loaded —
                {len(st.session_state.resume_text):,} characters extracted
            </div>
            """, unsafe_allow_html=True)
            with st.expander("👀 Preview extracted text"):
                st.text(st.session_state.resume_text[:1500] + "...")
        except Exception as e:
            st.error(f"❌ Could not read file: {e}")
    else:
        st.markdown("""
        <div class="upload-zone">
            <div class="upload-icon">📎</div>
            <p style="font-size:14px;color:#666">Drag and drop your resume here</p>
            <small style="color:#aaa">Supports PDF and DOCX</small>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Step 2 — Target Role
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Step 2 — Target role</div>', unsafe_allow_html=True)
    target_role = st.text_input(
        "Target Role",
        placeholder="e.g. Senior Data Scientist, ML Engineer, Backend Developer",
        label_visibility="collapsed"
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # Step 3 — Job Description
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Step 3 — Job description</div>', unsafe_allow_html=True)
    jd_mode = st.radio(
        "JD Input Mode",
        ["🔗 Paste a Job URL", "📋 Paste JD Text Directly"],
        horizontal=True,
        label_visibility="collapsed"
    )
    if jd_mode == "🔗 Paste a Job URL":
        job_url = st.text_input(
            "Job URL",
            placeholder="https://linkedin.com/jobs/view/...",
            label_visibility="collapsed"
        )
        if job_url and st.button("🌐 Fetch JD from URL"):
            with st.spinner("Fetching job description..."):
                try:
                    st.session_state.jd_text = fetch_jd_from_url(job_url)
                    st.markdown(f"""
                    <div class="success-box">
                        ✅ JD fetched — {len(st.session_state.jd_text):,} characters received
                    </div>
                    """, unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"❌ {e}")
    else:
        jd_paste = st.text_area(
            "Paste JD",
            height=180,
            placeholder="Copy and paste the complete job description here...",
            label_visibility="collapsed"
        )
        if jd_paste:
            st.session_state.jd_text = jd_paste
            st.markdown(f"""
            <div class="success-box">
                ✅ JD received — {len(jd_paste):,} characters
            </div>
            """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Step 4 — Options
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Step 4 — Options</div>', unsafe_allow_html=True)
    include_projects = st.checkbox(
        "Include suggested projects in final resume",
        value=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # Readiness checklist
    ready = (
        st.session_state.resume_text
        and st.session_state.jd_text
        and target_role
    )
    missing = []
    if not st.session_state.resume_text: missing.append("resume")
    if not target_role:                  missing.append("target role")
    if not st.session_state.jd_text:    missing.append("job description")

    st.markdown('<div class="card" style="background:#fafaf8">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Ready checklist</div>', unsafe_allow_html=True)

    checks = {
        "Resume uploaded (PDF/DOCX)":    bool(st.session_state.resume_text),
        "Target role entered":            bool(target_role),
        "Job description provided":       bool(st.session_state.jd_text),
        "Click Analyze to start pipeline": False,
    }
    items_html = ""
    for label, done in checks.items():
        icon  = "✓" if done else "○"
        color = "#16a34a" if done else "#aaa"
        items_html += f'<li style="display:flex;gap:8px;font-size:13px;padding:4px 0"><span style="color:{color};font-weight:700">{icon}</span>{label}</li>'
    st.markdown(f'<ul style="list-style:none;padding:0">{items_html}</ul>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Run button
    if st.button(
        "🚀 Analyze & Build My Resume",
        disabled=not ready,
        type="primary",
        use_container_width=True
    ):
        with st.status("🤖 Running 4-agent pipeline...", expanded=True) as status:
            st.write("🔍 Agent 1: Parsing job description...")
            st.write("⭐ Agent 2: Evaluating your resume...")
            st.write("💡 Agent 3: Analyzing gaps & suggesting projects...")
            st.write("✍️ Agent 4: Writing your tailored resume...")
            try:
                result = run_pipeline(
                    resume_text=st.session_state.resume_text,
                    jd_text=st.session_state.jd_text,
                    include_suggested_projects=include_projects
                )
                if result.get("error"):
                    status.update(label="❌ Error occurred", state="error")
                    st.error(result["error"])
                else:
                    st.session_state.pipeline_result = result
                    status.update(label="✅ All 4 agents completed!", state="complete")
                    st.success("Done! Check the other tabs for results →")
            except Exception as e:
                status.update(label="❌ Pipeline failed", state="error")
                st.error(f"Error: {e}")

    st.markdown('</div>', unsafe_allow_html=True)


# ── Helper ──
def no_results():
    st.markdown("""
    <div class="main-content">
    <div class="info-box">
        👈 Complete the <strong>Input</strong> tab first and
        click <strong>Analyze & Build My Resume</strong>
    </div>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════
# TAB 2 — JD ANALYSIS
# ════════════════════════════════════════
with tab2:
    result = st.session_state.pipeline_result
    if not result:
        no_results()
    else:
        st.markdown('<div class="main-content">', unsafe_allow_html=True)
        st.markdown('<span class="agent-badge badge-coral">Agent 1 — JD Parser · jd_parser.py</span>', unsafe_allow_html=True)

        jd = result["parsed_jd"]

        # Role details card
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Role details</div>', unsafe_allow_html=True)
        kv_items = [
            ("Role",       jd.get("role", "N/A")),
            ("Company",    jd.get("company", "N/A")),
            ("Experience", jd.get("experience_years", "N/A")),
            ("Education",  jd.get("education", "N/A")),
        ]
        kv_html = "".join([
            f'<div class="kv-row"><span class="kv-key">{k}</span><span class="kv-val">{v}</span></div>'
            for k, v in kv_items
        ])
        st.markdown(kv_html, unsafe_allow_html=True)
        st.markdown(f"""
        <div style="margin-top:14px">
            <div class="section-label">Summary</div>
            <div class="info-box">{jd.get("summary", "N/A")}</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Skills grid
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-label">Required skills</div>', unsafe_allow_html=True)
            tags = "".join([f'<span class="tag tag-blue">{s}</span>' for s in jd.get("required_skills", [])])
            st.markdown(f'<div class="tag-wrap">{tags}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with col2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-label">Preferred skills</div>', unsafe_allow_html=True)
            tags = "".join([f'<span class="tag tag-gray">{s}</span>' for s in jd.get("preferred_skills", [])])
            st.markdown(f'<div class="tag-wrap">{tags}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # Responsibilities
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Key responsibilities</div>', unsafe_allow_html=True)
        items = "".join([f"<li style='font-size:13px;color:#444;padding:3px 0'>{r}</li>" for r in jd.get("responsibilities", [])])
        st.markdown(f'<ul style="padding-left:18px;line-height:2">{items}</ul>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ATS Keywords
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">ATS keywords to include in resume</div>', unsafe_allow_html=True)
        tags = "".join([f'<span class="tag tag-blue">{k}</span>' for k in jd.get("keywords", [])])
        st.markdown(f'<div class="tag-wrap">{tags}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════
# TAB 3 — SCORE CARD
# ════════════════════════════════════════
with tab3:
    result = st.session_state.pipeline_result
    if not result:
        no_results()
    else:
        st.markdown('<div class="main-content">', unsafe_allow_html=True)
        st.markdown('<span class="agent-badge badge-amber">Agent 2 — Resume Evaluator · resume_evaluator.py</span>', unsafe_allow_html=True)

        ev      = result["evaluation"]
        overall = ev.get("overall_score", 0)
        color_class = "green" if overall >= 7 else "amber" if overall >= 5 else "red"
        border_color = "#86efac" if overall >= 7 else "#fcd34d" if overall >= 5 else "#fca5a5"
        bg_color     = "#f0fdf4" if overall >= 7 else "#fffbeb" if overall >= 5 else "#fef2f2"

        # Big score
        _, mid, _ = st.columns([1, 2, 1])
        with mid:
            st.markdown(f"""
            <div style="text-align:center;padding:28px;background:{bg_color};
                        border-radius:12px;border:1.5px solid {border_color};margin-bottom:20px">
                <div class="score-num {color_class}">{overall}/10</div>
                <div class="score-label">Overall resume score for this role</div>
            </div>
            """, unsafe_allow_html=True)

        # Score breakdown
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Score breakdown</div>', unsafe_allow_html=True)
        breakdown = ev.get("breakdown", {})
        for metric, score in breakdown.items():
            label  = metric.replace("_", " ").title()
            pct    = int((score / 10) * 100)
            fc     = "green" if score >= 7 else "amber" if score >= 5 else ""
            st.markdown(f"""
            <div class="progress-item">
                <div class="progress-row">
                    <span>{label}</span>
                    <span style="font-weight:500">{score}/10</span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill {fc}" style="width:{pct}%"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Matched vs Missing
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-label">Matched skills</div>', unsafe_allow_html=True)
            tags = "".join([f'<span class="tag tag-green">✅ {s}</span>' for s in ev.get("matched_skills", [])])
            st.markdown(f'<div class="tag-wrap">{tags}</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-label" style="margin-top:16px">Strengths</div>', unsafe_allow_html=True)
            items = "".join([f"<li style='font-size:13px;color:#444;padding:2px 0'>{s}</li>" for s in ev.get("strengths", [])])
            st.markdown(f'<ul style="padding-left:16px;line-height:1.9">{items}</ul>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with col2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-label">Missing skills</div>', unsafe_allow_html=True)
            tags = "".join([f'<span class="tag tag-red">❌ {s}</span>' for s in ev.get("missing_skills", [])])
            st.markdown(f'<div class="tag-wrap">{tags}</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-label" style="margin-top:16px">Weaknesses</div>', unsafe_allow_html=True)
            items = "".join([f"<li style='font-size:13px;color:#444;padding:2px 0'>{s}</li>" for s in ev.get("weaknesses", [])])
            st.markdown(f'<ul style="padding-left:16px;line-height:1.9">{items}</ul>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # Verdict
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Hiring manager\'s verdict</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="verdict">{ev.get("verdict", "N/A")}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════
# TAB 4 — SUGGESTIONS
# ════════════════════════════════════════
with tab4:
    result = st.session_state.pipeline_result
    if not result:
        no_results()
    else:
        st.markdown('<div class="main-content">', unsafe_allow_html=True)
        st.markdown('<span class="agent-badge badge-blue">Agent 3 — Gap Analyst · gap_analyst.py</span>', unsafe_allow_html=True)

        gap = result["gap_analysis"]

        # What they want
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">What they\'re really looking for</div>', unsafe_allow_html=True)
        items = "".join([f"<li style='font-size:13px;color:#444;padding:3px 0'>{w}</li>" for w in gap.get("what_they_want", [])])
        st.markdown(f'<ul style="padding-left:18px;line-height:2">{items}</ul>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Critical gaps
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Critical gaps</div>', unsafe_allow_html=True)
        for g in gap.get("critical_gaps", []):
            imp        = g.get("importance", "Medium")
            extra_cls  = "gap-card-medium" if imp == "Medium" else ""
            badge_cls  = "priority-high" if imp == "High" else "priority-medium" if imp == "Medium" else "priority-low"
            st.markdown(f"""
            <div class="gap-card {extra_cls}">
                <span class="{badge_cls}">{imp} priority</span>
                <div class="gap-title">{g.get("gap")}</div>
                <div class="gap-fix">💡 {g.get("how_to_fix")}</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Suggested projects
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Suggested projects to add</div>', unsafe_allow_html=True)
        for p in gap.get("suggested_projects", []):
            tech = " · ".join(p.get("tech_stack", []))
            st.markdown(f"""
            <div class="project-card">
                <div class="project-title">🛠️ {p.get("title")}</div>
                <div class="project-tech">{tech}</div>
                <div class="project-desc">{p.get("description")}</div>
                <div style="font-size:12px;color:#444;margin-bottom:6px">
                    <strong>Why it helps:</strong> {p.get("why_it_helps")}
                </div>
                <span class="project-metric">⚡ {p.get("sample_metric")}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Quick wins
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Quick wins — fix these immediately</div>', unsafe_allow_html=True)
        items = "".join([f"<li style='font-size:13px;color:#444;padding:3px 0'>✅ {qw}</li>" for qw in gap.get("quick_wins", [])])
        st.markdown(f'<ul style="padding-left:18px;line-height:2">{items}</ul>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


# ════════════════════════════════════════
# TAB 5 — FINAL RESUME
# ════════════════════════════════════════
with tab5:
    result = st.session_state.pipeline_result
    if not result:
        no_results()
    else:
        st.markdown('<div class="main-content">', unsafe_allow_html=True)
        st.markdown('<span class="agent-badge badge-green">Agent 4 — Resume Writer · resume_writer.py</span>', unsafe_allow_html=True)

        final_resume = result.get("final_resume", "")

        if final_resume:
            # Download button
            try:
                docx_bytes = generate_resume_docx(final_resume)
                st.download_button(
                    label="⬇ Download Resume as DOCX",
                    data=docx_bytes,
                    file_name="tailored_resume.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
            except Exception as e:
                st.warning(f"DOCX generation failed: {e}")

            # Resume preview card
            st.markdown("""
            <div class="card" style="padding:0;overflow:hidden;margin-top:16px">
                <div style="background:#f8f7f4;padding:10px 16px;border-bottom:1px solid #e5e3db;
                            font-size:12px;color:#888;font-weight:500">
                    FINAL RESUME PREVIEW — tailored_resume.docx
                </div>
                <div style="padding:24px">
            """, unsafe_allow_html=True)

            # Render resume lines as styled HTML
            lines      = final_resume.strip().split("\n")
            resume_html = '<div class="resume-preview">'
            for i, line in enumerate(lines):
                line = line.strip()
                if not line:
                    resume_html += "<br/>"
                    continue
                is_header = line.startswith("##") or line.isupper() or (len(line) < 40 and line.endswith(":"))
                if i == 0:
                    resume_html += f'<div class="resume-name">{line.replace("#","").strip()}</div>'
                elif i == 1 and any(c in line for c in ["@", "|", "·"]):
                    resume_html += f'<div class="resume-contact">{line}</div>'
                elif is_header:
                    resume_html += f'<div class="resume-section">{line.replace("##","").replace(":","").strip()}</div>'
                elif line.startswith(("•", "-", "*")):
                    resume_html += f'<div style="font-size:13px;color:#333;padding:2px 0 2px 16px">• {line.lstrip("•-* ").strip()}</div>'
                else:
                    resume_html += f'<div style="font-size:13px;color:#333;padding:2px 0">{line}</div>'
            resume_html += '</div>'

            st.markdown(resume_html, unsafe_allow_html=True)
            st.markdown('</div></div>', unsafe_allow_html=True)

            # Footer note
            role = result["parsed_jd"].get("role", "this role")
            company = result["parsed_jd"].get("company", "")
            st.markdown(f"""
            <div style="margin-top:12px;font-size:12px;color:#888;text-align:center">
                Resume generated by Agent 4 · Tailored for {role}
                {f"at {company}" if company != "Unknown" else ""}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.error("Resume writer returned empty output. Please try again.")

        st.markdown('</div>', unsafe_allow_html=True)