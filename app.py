import os
import streamlit as st
import pandas as pd
from modules.confidence_score import calculate_confidence
from modules.pdf_processor import extract_pdf_text
from modules.docx_processor import extract_docx_text
from modules.ppt_processor import extract_ppt_text
from modules.excel_processor import extract_excel_text
from modules.generate_response import generate_answer
from modules.chunking import split_text
from modules.embeddings import get_embeddings
from modules.retriever import retrieve_chunks
from agents.web_retrieval_agent import web_search
from vectorstore.faiss_store import create_vector_store
from agents.verification_agent import verify_answer
from agents.hallucination_agent import detect_hallucination
from agents.ocr_agent import process_image
from modules.fake_info_detector import detect_fake_information
from modules.query_classifier import classify_query
from database.feedback_db import save_feedback
from modules.report_generator import generate_pdf_report
from dashboard.analytics_dashboard import get_feedback_data, show_charts
from agents.ml_analytics_agent import calculate_metrics

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="InsightRAG-X",
    page_icon="🚀",
    layout="wide"
)

# --------------------------------------------------
# GLOBAL CSS
# --------------------------------------------------
st.markdown("""
<style>

/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

* { font-family: 'Inter', sans-serif; }

/* ── Main background ── */
.main { background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); min-height: 100vh; }
[data-testid="stAppViewContainer"] { background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); }
[data-testid="stHeader"] { background: transparent; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    border-right: 1px solid rgba(99,102,241,0.3);
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

/* Sidebar title */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    font-size: 1.4rem !important;
    font-weight: 700 !important;
    color: #a78bfa !important;
    letter-spacing: 0.05em;
}

/* Sidebar radio label */
[data-testid="stSidebar"] .stRadio label {
    font-size: 1.15rem !important;
    font-weight: 600 !important;
    color: #e2e8f0 !important;
    padding: 10px 14px !important;
    border-radius: 10px !important;
    transition: all 0.2s ease;
    display: block;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(167,139,250,0.15) !important;
    color: #a78bfa !important;
}

/* ── Metric cards ── */
div[data-testid="metric-container"] {
    background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(167,139,250,0.1));
    border: 1px solid rgba(167,139,250,0.4);
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 8px 32px rgba(99,102,241,0.2);
    backdrop-filter: blur(10px);
}
div[data-testid="metric-container"] label {
    color: #a78bfa !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #f1f5f9 !important;
    font-size: 1.6rem !important;
    font-weight: 700 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white !important;
    border: none;
    border-radius: 12px;
    padding: 12px 28px;
    font-size: 1rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    box-shadow: 0 4px 15px rgba(99,102,241,0.4);
    transition: all 0.3s ease;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    box-shadow: 0 6px 25px rgba(99,102,241,0.6);
    transform: translateY(-2px);
}

/* ── Download button ── */
.stDownloadButton > button {
    background: linear-gradient(135deg, #059669, #10b981);
    color: white !important;
    border: none;
    border-radius: 12px;
    padding: 12px 28px;
    font-size: 1rem;
    font-weight: 600;
    box-shadow: 0 4px 15px rgba(5,150,105,0.4);
    transition: all 0.3s ease;
    width: 100%;
}
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 25px rgba(5,150,105,0.6);
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: rgba(99,102,241,0.08);
    border: 2px dashed rgba(167,139,250,0.5);
    border-radius: 16px;
    padding: 20px;
}

/* ── Text input ── */
.stTextInput > div > div > input {
    background: rgba(15,12,41,0.6) !important;
    border: 1px solid rgba(167,139,250,0.4) !important;
    border-radius: 12px !important;
    color: #f1f5f9 !important;
    font-size: 1rem !important;
    padding: 12px 16px !important;
}
.stTextInput > div > div > input:focus {
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 3px rgba(139,92,246,0.25) !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: rgba(99,102,241,0.1) !important;
    border: 1px solid rgba(167,139,250,0.3) !important;
    border-radius: 12px !important;
    color: #a78bfa !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
}

/* ── Alert / info / success / warning / error ── */
.stAlert { border-radius: 12px !important; }
[data-testid="stAlert"] { border-radius: 12px !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* ── Divider ── */
hr { border-color: rgba(167,139,250,0.2) !important; }

/* ── General text ── */
p, li, span { color: #cbd5e1; }
h1, h2, h3, h4 { color: #f1f5f9 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #1a1a2e; }
::-webkit-scrollbar-thumb { background: #6366f1; border-radius: 3px; }

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER BANNER
# --------------------------------------------------
st.markdown("""
<div style="
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a78bfa 100%);
    padding: 2.5rem 3rem;
    border-radius: 24px;
    margin-bottom: 2rem;
    box-shadow: 0 20px 60px rgba(99,102,241,0.4);
    text-align: center;
">
    <h1 style="
        color: white;
        font-size: 3rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
        text-shadow: 0 2px 10px rgba(0,0,0,0.3);
    "> InsightRAG-X</h1>
    <p style="
        color: rgba(255,255,255,0.9);
        font-size: 1.2rem;
        font-weight: 400;
        margin: 0.6rem 0 0 0;
        letter-spacing: 0.05em;
    ">Multimodal Analytics Platform</p>
    <p style="
        color: rgba(255,255,255,0.7);
        font-size: 0.9rem;
        margin: 0.4rem 0 0 0;
        letter-spacing: 0.12em;
    ">AI-POWERED RETRIEVAL &nbsp;•&nbsp; VERIFICATION &nbsp;•&nbsp; ANALYTICS</p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
st.sidebar.markdown("""
<div style="
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    padding: 1.2rem 1.5rem;
    border-radius: 16px;
    margin-bottom: 1.5rem;
    text-align: center;
    box-shadow: 0 8px 25px rgba(99,102,241,0.4);
">
    <p style="
        color: white;
        font-size: 1.5rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: 0.02em;
    ">InsightRAG-X</p>
    <p style="color: rgba(255,255,255,0.8); font-size: 0.8rem; margin: 4px 0 0 0; letter-spacing: 0.1em;">NAVIGATION</p>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Workspace",
        "📊 Analytics",
        "📈 Charts",
        "ℹ️ About"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("""
<div style="
    margin-top: 2rem;
    padding: 1rem;
    background: rgba(99,102,241,0.1);
    border: 1px solid rgba(167,139,250,0.3);
    border-radius: 12px;
    font-size: 0.82rem;
    color: #94a3b8;
    line-height: 1.6;
">
    <p style="color:#a78bfa; font-weight:700; margin:0 0 8px 0; font-size:0.88rem;">⚡ SUPPORTED FORMATS</p>
    PDF &nbsp;•&nbsp; DOCX &nbsp;•&nbsp; PPTX<br>
    XLSX &nbsp;•&nbsp; JPG &nbsp;•&nbsp; PNG
</div>
""", unsafe_allow_html=True)

# ==================================================
# PAGE: WORKSPACE
# ==================================================
if page == "🏠 Workspace":

    st.markdown("""
    <h2 style="color:#a78bfa; font-size:1.8rem; font-weight:700; margin-bottom:0.2rem;">
        📂 Document Workspace
    </h2>
    <p style="color:#94a3b8; margin-bottom:1.5rem;">
        Upload a document and ask questions — powered by Gemini AI
    </p>
    """, unsafe_allow_html=True)

    col_up, col_q = st.columns([1, 1], gap="large")

    with col_up:
        st.markdown('<p style="color:#a78bfa; font-weight:600; font-size:0.95rem; margin-bottom:6px;">📎 UPLOAD FILE</p>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Upload File",
            type=["pdf", "docx", "pptx", "xlsx", "jpg", "jpeg", "png"],
            label_visibility="collapsed"
        )

    with col_q:
        st.markdown('<p style="color:#a78bfa; font-weight:600; font-size:0.95rem; margin-bottom:6px;"> YOUR QUESTION</p>', unsafe_allow_html=True)
        query = st.text_input(
            "Ask Question",
            placeholder="e.g. Summarize the key findings...",
            label_visibility="collapsed"
        )

    if uploaded_file is None:
        st.markdown("""
        <div style="
            background: rgba(99,102,241,0.08);
            border: 1px solid rgba(167,139,250,0.3);
            border-radius: 16px;
            padding: 2.5rem;
            text-align: center;
            margin-top: 1rem;
        ">
            <p style="font-size:3rem; margin:0;">📄</p>
            <p style="color:#a78bfa; font-size:1.1rem; font-weight:600; margin:0.5rem 0 0.3rem 0;">No file uploaded yet</p>
            <p style="color:#64748b; font-size:0.9rem; margin:0;">Upload a PDF, Word, PowerPoint, Excel or Image file to get started</p>
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    os.makedirs("uploads", exist_ok=True)
    file_path = os.path.join("uploads", uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # --------------------------------------------------
    # TEXT EXTRACTION
    # --------------------------------------------------
    extracted_text = ""
    with st.spinner("⚙️ Extracting content..."):
        if uploaded_file.name.endswith(".pdf"):
            extracted_text = extract_pdf_text(file_path)
        elif uploaded_file.name.endswith(".docx"):
            extracted_text = extract_docx_text(file_path)
        elif uploaded_file.name.endswith(".pptx"):
            extracted_text = extract_ppt_text(file_path)
        elif uploaded_file.name.endswith(".xlsx"):
            extracted_text = extract_excel_text(file_path)
        elif uploaded_file.name.endswith((".jpg", ".jpeg", ".png")):
            extracted_text = process_image(file_path)

    if not extracted_text or not extracted_text.strip():
        st.markdown("""
        <div style="background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.4);
            border-radius:12px; padding:1rem 1.5rem;">
            ⚠️ <strong style="color:#fca5a5;">No text could be extracted from this file.</strong>
            <span style="color:#94a3b8;"> Try a different file.</span>
        </div>""", unsafe_allow_html=True)
        st.stop()

    # --------------------------------------------------
    # CHUNKING & INDEXING
    # --------------------------------------------------
    with st.spinner("🧠 Building vector index..."):
        chunks = split_text(extracted_text)

    if not chunks:
        st.error("No chunks could be created from the extracted text.")
        st.session_state.vector_store = None
        st.stop()

    with st.spinner("🔍 Indexing..."):
        embeddings = get_embeddings()
        st.session_state.vector_store = create_vector_store(chunks, embeddings)

    # Success status bar
    st.markdown(f"""
    <div style="
        display: flex; gap: 1rem; margin: 1rem 0;
    ">
        <div style="
            flex:1; background:linear-gradient(135deg,rgba(5,150,105,0.2),rgba(16,185,129,0.1));
            border:1px solid rgba(16,185,129,0.4); border-radius:12px; padding:0.8rem 1.2rem;
            display:flex; align-items:center; gap:0.6rem;
        ">
            <span style="font-size:1.3rem;">✅</span>
            <div>
                <p style="color:#34d399; font-weight:700; margin:0; font-size:0.9rem;">FILE PROCESSED</p>
                <p style="color:#6ee7b7; margin:0; font-size:0.8rem;">{uploaded_file.name}</p>
            </div>
        </div>
        <div style="
            flex:1; background:linear-gradient(135deg,rgba(99,102,241,0.2),rgba(139,92,246,0.1));
            border:1px solid rgba(139,92,246,0.4); border-radius:12px; padding:0.8rem 1.2rem;
            display:flex; align-items:center; gap:0.6rem;
        ">
            <span style="font-size:1.3rem;">🗂️</span>
            <div>
                <p style="color:#a78bfa; font-weight:700; margin:0; font-size:0.9rem;">INDEXED</p>
                <p style="color:#c4b5fd; margin:0; font-size:0.8rem;">{len(chunks)} chunks ready</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("📄 View Extracted Text", expanded=False):
        st.text_area("Content", extracted_text, height=300)

    # --------------------------------------------------
    # QUESTION ANSWERING
    # --------------------------------------------------
    st.markdown("<div style='margin-top:1rem;'>", unsafe_allow_html=True)
    if st.button(" Submit Question"):

        if st.session_state.vector_store is None:
            st.error("Please upload a file first.")

        elif not query or not query.strip():
            st.warning("Please enter a question.")

        else:
            with st.spinner("🤖 Thinking..."):
                query_type = classify_query(query)
                docs = retrieve_chunks(st.session_state.vector_store, query)
                context = "\n".join([doc.page_content for doc in docs])
                answer = generate_answer(context, query)

                if (
                    "don't know" in answer.lower()
                    or "not found" in answer.lower()
                    or "no information" in answer.lower()
                ):
                    web_answer = web_search(query)
                    answer = f"**🌐 Web Retrieved Answer**\n\n{web_answer}"

                reliability_score, reliability_status = detect_fake_information(answer)
                confidence = calculate_confidence(docs)
                verification_result = verify_answer(answer, context)
                hallucination_risk = detect_hallucination(answer, verification_result)

            st.session_state.query = query
            st.session_state.answer = answer
            st.session_state.confidence = confidence
            st.session_state.verification = verification_result
            st.session_state.hallucination = hallucination_risk
            st.session_state.query_type = query_type
            st.session_state.reliability = reliability_status
            st.session_state.reliability_score = reliability_score

            # Answer box
            source_label = "🌐 Web Retrieval" if "🌐 Web Retrieved Answer" in answer else " Uploaded Document"
            source_color = "#f59e0b" if "🌐" in source_label else "#10b981"
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.08));
                border: 1px solid rgba(167,139,250,0.5);
                border-left: 5px solid #8b5cf6;
                border-radius: 16px;
                padding: 1.8rem;
                margin: 1.5rem 0 1rem 0;
            ">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
                    <p style="color:#a78bfa; font-weight:700; font-size:1rem; margin:0; letter-spacing:0.05em;">🤖 AI ANSWER</p>
                    <span style="
                        background: rgba(255,255,255,0.08);
                        border: 1px solid {source_color}55;
                        color: {source_color};
                        font-size: 0.75rem;
                        font-weight: 600;
                        padding: 3px 10px;
                        border-radius: 20px;
                        letter-spacing: 0.05em;
                    ">SOURCE: {source_label}</span>
                </div>
                <p style="color:#e2e8f0; font-size:1.05rem; line-height:1.7; margin:0;">{answer}</p>
            </div>
            """, unsafe_allow_html=True)

            # Metrics row
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Confidence", f"{confidence}%")
            with col2:
                st.metric("Verification", verification_result)
            with col3:
                st.metric("Hallucination Risk", hallucination_risk)
            with col4:
                st.metric("Reliability", f"{reliability_score}%")

            with st.expander("📚 View Source Chunks", expanded=False):
                for i, doc in enumerate(docs, start=1):
                    st.markdown(f"""
                    <div style="
                        background:rgba(99,102,241,0.08);
                        border:1px solid rgba(167,139,250,0.25);
                        border-left:3px solid #8b5cf6;
                        border-radius:10px;
                        padding:0.8rem 1rem;
                        margin-bottom:0.6rem;
                    ">
                        <p style="color:#a78bfa; font-size:0.78rem; font-weight:700;
                            margin:0 0 0.4rem 0; letter-spacing:0.06em;">CHUNK {i}</p>
                        <p style="color:#cbd5e1; font-size:0.88rem; line-height:1.6; margin:0;">
                            {doc.page_content[:500]}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------
    # FEEDBACK
    # --------------------------------------------------
    if "answer" in st.session_state:
        st.markdown("<hr style='margin:2rem 0;'>", unsafe_allow_html=True)
        st.markdown('<p style="color:#a78bfa; font-weight:700; font-size:1.1rem; letter-spacing:0.05em;">RATE THIS ANSWER</p>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("  Helpful"):
                try:
                    save_feedback(
                        st.session_state.query, st.session_state.answer,
                        st.session_state.confidence, st.session_state.verification,
                        st.session_state.hallucination, "Helpful"
                    )
                    st.success("Feedback saved — thank you!")
                except Exception as e:
                    st.error(f"Could not save feedback: {e}")

        with col2:
            if st.button(" Not Helpful"):
                try:
                    save_feedback(
                        st.session_state.query, st.session_state.answer,
                        st.session_state.confidence, st.session_state.verification,
                        st.session_state.hallucination, "Not Helpful"
                    )
                    st.success(" Feedback saved — thank you!")
                except Exception as e:
                    st.error(f"Could not save feedback: {e}")

        # --------------------------------------------------
        # REPORT
        # --------------------------------------------------
        st.markdown("<hr style='margin:1.5rem 0;'>", unsafe_allow_html=True)
        st.markdown('<p style="color:#a78bfa; font-weight:700; font-size:1.1rem; letter-spacing:0.05em;"> REPORT GENERATION</p>', unsafe_allow_html=True)

        if st.button("📄 Generate PDF Report"):
            try:
                os.makedirs("reports", exist_ok=True)
                report_path = generate_pdf_report(
                    st.session_state.query, st.session_state.answer,
                    st.session_state.confidence, st.session_state.verification,
                    st.session_state.reliability, st.session_state.query_type,
                    "reports/report.pdf"
                )
                st.session_state["report_path"] = report_path
                st.success(" Report generated successfully!")
            except Exception as e:
                st.error(f"Report generation failed: {e}")

        if "report_path" in st.session_state:
            try:
                with open(st.session_state["report_path"], "rb") as file:
                    st.download_button(
                        "⬇️  Download PDF Report",
                        file,
                        file_name="InsightRAG_Report.pdf",
                        mime="application/pdf"
                    )
            except FileNotFoundError:
                st.error("Report file not found. Please regenerate.")

# ==================================================
# PAGE: ANALYTICS
# ==================================================
elif page == "📊 Analytics":

    st.markdown("""
    <h2 style="color:#a78bfa; font-size:1.8rem; font-weight:700; margin-bottom:0.2rem;">
        📊 Analytics Dashboard
    </h2>
    <p style="color:#94a3b8; margin-bottom:1.5rem;">System performance metrics and feedback insights</p>
    """, unsafe_allow_html=True)

    df = get_feedback_data()
    metrics = calculate_metrics(df)

    if not df.empty:

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("System Accuracy", f"{metrics['accuracy']}%")
        with col2:
            st.metric("Helpful %", f"{metrics['helpful_percent']}%")
        with col3:
            st.metric("Avg Confidence", f"{metrics['avg_confidence']}%")
        with col4:
            st.metric("Total Queries", len(df))

        st.markdown("<hr style='margin:1.5rem 0;'>", unsafe_allow_html=True)
        st.markdown('<p style="color:#a78bfa; font-weight:700; font-size:1rem; letter-spacing:0.05em;">📋 FEEDBACK RECORDS</p>', unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True)

        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥  Download Analytics CSV",
                data=csv,
                file_name="analytics_report.csv",
                mime="text/csv"
            )
        with col_dl2:
            if st.button("📄  Generate PDF Report"):
                try:
                    os.makedirs("reports", exist_ok=True)
                    report_path = generate_pdf_report(
                        question=st.session_state.get("query", "Analytics Session"),
                        answer=st.session_state.get("answer", "N/A"),
                        confidence=st.session_state.get("confidence", 0),
                        verification=st.session_state.get("verification", "N/A"),
                        reliability=st.session_state.get("reliability", "N/A"),
                        query_type=st.session_state.get("query_type", "unknown"),
                        output_file="reports/analytics_report.pdf"
                    )
                    st.session_state["analytics_report_path"] = report_path
                    st.success("✅ Report generated successfully!")
                except Exception as e:
                    st.error(f"Report generation failed: {e}")

        if "analytics_report_path" in st.session_state:
            try:
                with open(st.session_state["analytics_report_path"], "rb") as f:
                    st.download_button(
                        label="⬇️  Download PDF Report",
                        data=f,
                        file_name="insightRAGX_report.pdf",
                        mime="application/pdf"
                    )
            except FileNotFoundError:
                st.error("Report file not found. Please regenerate.")

    else:
        st.markdown("""
        <div style="
            background:rgba(99,102,241,0.08); border:1px solid rgba(167,139,250,0.3);
            border-radius:16px; padding:3rem; text-align:center;
        ">
            <p style="font-size:3rem; margin:0;">📊</p>
            <p style="color:#a78bfa; font-size:1.1rem; font-weight:600; margin:0.5rem 0 0.3rem 0;">No analytics data yet</p>
            <p style="color:#64748b; font-size:0.9rem; margin:0;">Submit queries and provide feedback to see insights here</p>
        </div>
        """, unsafe_allow_html=True)

# ==================================================
# PAGE: CHARTS
# ==================================================
elif page == "📈 Charts":

    st.markdown("""
    <h2 style="color:#a78bfa; font-size:1.8rem; font-weight:700; margin-bottom:0.2rem;">
        📈 Visual Analytics
    </h2>
    <p style="color:#94a3b8; margin-bottom:1.5rem;">Interactive charts from your feedback data</p>
    """, unsafe_allow_html=True)

    df = get_feedback_data()

    if not df.empty:
        show_charts(df)
    else:
        st.markdown("""
        <div style="
            background:rgba(99,102,241,0.08); border:1px solid rgba(167,139,250,0.3);
            border-radius:16px; padding:3rem; text-align:center;
        ">
            <p style="font-size:3rem; margin:0;">📈</p>
            <p style="color:#a78bfa; font-size:1.1rem; font-weight:600; margin:0.5rem 0 0.3rem 0;">No chart data yet</p>
            <p style="color:#64748b; font-size:0.9rem; margin:0;">Submit queries and rate answers to generate charts</p>
        </div>
        """, unsafe_allow_html=True)

# ==================================================
# PAGE: ABOUT
# ==================================================
elif page == "ℹ️ About":

    # Load Google Material Icons font
    st.markdown("""
    <link href="https://fonts.googleapis.com/icon?family=Material+Icons+Round" rel="stylesheet">
    <style>
    .material-icons-round {
        font-size: 2rem !important;
        line-height: 1 !important;
        vertical-align: middle;
    }
    .feature-card {
        background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.08));
        border: 1px solid rgba(167,139,250,0.3);
        border-radius: 16px;
        padding: 1.4rem 1.3rem;
        margin-bottom: 1rem;
        transition: all 0.25s ease;
        height: 100%;
    }
    .feature-card:hover {
        border-color: rgba(167,139,250,0.7);
        background: linear-gradient(135deg, rgba(99,102,241,0.25), rgba(139,92,246,0.15));
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(99,102,241,0.25);
    }
    .icon-circle {
        width: 52px; height: 52px;
        border-radius: 14px;
        display: flex; align-items: center; justify-content: center;
        margin-bottom: 0.9rem;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <h2 style="color:#a78bfa; font-size:1.8rem; font-weight:700; margin-bottom:0.2rem;">
        About InsightRAG-X
    </h2>
    <p style="color:#94a3b8; margin-bottom:1.8rem;">
        Your intelligent multimodal document analysis platform
    </p>
    """, unsafe_allow_html=True)

    # Each tuple: (material_icon_name, icon_bg, icon_color, title, desc)
    features = [
        ("description",      "rgba(99,102,241,0.25)",  "#a78bfa", "Multimodal RAG",        "PDF · DOCX · PPTX · XLSX · Images"),
        ("manage_search",    "rgba(16,185,129,0.2)",   "#34d399", "FAISS Vector Search",    "Fast semantic similarity retrieval"),
        ("smart_toy",        "rgba(245,158,11,0.2)",   "#fbbf24", "Gemini 2.5 Flash",       "Google's latest AI model"),
        ("verified",         "rgba(16,185,129,0.2)",   "#34d399", "Verification Agent",     "Answers checked against source context"),
        ("radar",            "rgba(239,68,68,0.2)",    "#f87171", "Hallucination Detection","Flags low-evidence AI responses"),
        ("travel_explore",   "rgba(59,130,246,0.2)",   "#60a5fa", "Web Fallback",           "DuckDuckGo retrieval when docs fall short"),
        ("insights",         "rgba(99,102,241,0.25)",  "#a78bfa", "Analytics Dashboard",    "Feedback metrics & confidence trends"),
        ("download_for_offline","rgba(16,185,129,0.2)","#34d399", "CSV & PDF Export",       "Download reports and raw data"),
        ("document_scanner", "rgba(245,158,11,0.2)",   "#fbbf24", "OCR Processing",         "Tesseract-powered image text extraction"),
    ]

    cols = st.columns(3)
    for i, (icon, bg, color, title, desc) in enumerate(features):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="feature-card">
                <div class="icon-circle" style="background:{bg};">
                    <span class="material-icons-round" style="color:{color}; font-size:1.6rem !important;">{icon}</span>
                </div>
                <p style="color:#e2e8f0; font-weight:700; font-size:0.95rem;
                    margin:0 0 0.3rem 0; letter-spacing:0.02em;">{title}</p>
                <p style="color:#64748b; font-size:0.83rem; margin:0; line-height:1.5;">{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<hr style='margin:2rem 0;'>", unsafe_allow_html=True)

    # Tech stack
    stack = [
        ("layers",           "#a78bfa", "Streamlit"),
        ("bolt",             "#fbbf24", "Gemini 2.5 Flash"),
        ("storage",          "#60a5fa", "FAISS"),
        ("link",             "#34d399", "LangChain"),
        ("hub",              "#f472b6", "sentence-transformers"),
        ("table_chart",      "#a78bfa", "MySQL"),
        ("picture_as_pdf",   "#f87171", "ReportLab"),
        ("center_focus_strong","#fbbf24","Tesseract OCR"),
        ("article",          "#60a5fa", "PyMuPDF"),
    ]

    st.markdown("""
    <div style="background:rgba(99,102,241,0.08); border:1px solid rgba(167,139,250,0.3);
        border-radius:16px; padding:1.5rem 2rem;">
        <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:1.2rem;">
            <span class="material-icons-round" style="color:#a78bfa; font-size:1.3rem !important;">build</span>
            <p style="color:#a78bfa; font-weight:700; font-size:1rem; margin:0; letter-spacing:0.06em;">TECH STACK</p>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:0.6rem;">
    """ + "".join([
        f'<span style="display:inline-flex; align-items:center; gap:5px; background:rgba(99,102,241,0.18); '
        f'color:{c}; padding:5px 14px; border-radius:20px; font-size:0.82rem; font-weight:600; '
        f'border:1px solid rgba(167,139,250,0.25);">'
        f'<span class="material-icons-round" style="font-size:0.95rem !important; color:{c};">{ico}</span>{label}</span>'
        for ico, c, label in stack
    ]) + """
        </div>
    </div>
    """, unsafe_allow_html=True)
