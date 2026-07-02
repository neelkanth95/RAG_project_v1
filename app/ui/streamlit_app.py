import time
import streamlit as st
import requests

# Page setup for high-fidelity RAG Analytics Control Center
st.set_page_config(
    page_title="RAG Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Space-Dark Glassmorphic CSS stylesheet injection
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: radial-gradient(circle at top right, #17122e 0%, #0d0f19 60%, #090a0f 100%);
        color: #f1f3f9;
    }
    
    /* Glowing Title Card */
    .dashboard-header {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 2.25rem;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px 0 rgba(0, 0, 0, 0.45);
        backdrop-filter: blur(12px);
        background-image: linear-gradient(135deg, rgba(99, 102, 241, 0.08) 0%, rgba(168, 85, 247, 0.08) 100%);
        position: relative;
        overflow: hidden;
    }
    
    .dashboard-header::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 3px;
        background: linear-gradient(90deg, #6366f1, #a855f7, #ec4899);
    }
    
    .header-title-text {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(90deg, #818cf8 0%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.02em;
    }
    
    .header-desc {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-top: 0.5rem;
    }

    /* Grid KPI Analytics Cards */
    .analytics-grid {
        display: flex;
        gap: 1.25rem;
        margin-bottom: 2rem;
        flex-wrap: wrap;
    }
    
    .kpi-card {
        flex: 1;
        min-width: 200px;
        background: rgba(255, 255, 255, 0.01);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 12px;
        padding: 1.25rem;
        box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        background-image: linear-gradient(180deg, rgba(255, 255, 255, 0.01) 0%, rgba(255, 255, 255, 0.0) 100%);
    }
    
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(99, 102, 241, 0.25);
        box-shadow: 0 8px 30px 0 rgba(99, 102, 241, 0.1);
    }
    
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #f1f3f9;
        margin-bottom: 0.2rem;
        letter-spacing: -0.01em;
    }
    
    .kpi-label {
        font-size: 0.8rem;
        font-weight: 500;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.07em;
    }

    /* Glass Panels */
    .glass-panel {
        background: rgba(255, 255, 255, 0.015);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 14px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.25);
        margin-bottom: 1.5rem;
    }

    /* Chat workspace design styling */
    .message-container {
        display: flex;
        flex-direction: column;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    .bubble-user {
        align-self: flex-end;
        max-width: 80%;
        background: linear-gradient(135deg, #4f46e5 0%, #3730a3 100%);
        color: #ffffff;
        border-radius: 14px 14px 2px 14px;
        padding: 0.85rem 1.25rem;
        box-shadow: 0 4px 15px 0 rgba(79, 70, 229, 0.25);
    }

    .bubble-assistant {
        align-self: flex-start;
        max-width: 85%;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        color: #e2e8f0;
        border-radius: 14px 14px 14px 2px;
        padding: 1rem 1.4rem;
        box-shadow: 0 4px 15px 0 rgba(0, 0, 0, 0.15);
    }

    .bubble-meta {
        font-size: 0.75rem;
        color: #64748b;
        margin-top: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }

    /* Document context cards in inspect panel */
    .source-card {
        background: rgba(255, 255, 255, 0.01);
        border-left: 3px solid #818cf8;
        border-top: 1px solid rgba(255, 255, 255, 0.03);
        border-bottom: 1px solid rgba(255, 255, 255, 0.03);
        border-right: 1px solid rgba(255, 255, 255, 0.03);
        border-radius: 4px 8px 8px 4px;
        padding: 1rem;
        margin-bottom: 0.75rem;
    }

    .source-title {
        font-weight: 600;
        font-size: 0.9rem;
        color: #c084fc;
        display: flex;
        justify-content: space-between;
    }

    .source-snippet {
        font-size: 0.825rem;
        color: #94a3b8;
        margin-top: 0.5rem;
        font-style: italic;
        line-height: 1.5;
    }

    /* Active connection badge styling */
    .status-badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    
    .badge-online {
        background: rgba(16, 185, 129, 0.1);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.2);
    }

    .badge-offline {
        background: rgba(239, 68, 68, 0.1);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.2);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Host API setup
API_HOST = "http://127.0.0.1:8000"

# Fetch stats helper
def fetch_api_stats() -> dict:
    try:
        resp = requests.get(f"{API_HOST}/stats", timeout=3)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return {
        "total_chunks": 0,
        "collection_name": "documents",
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "llm_model": "llama3.2"
    }

# Session state initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "last_query_sources" not in st.session_state:
    st.session_state.last_query_sources = []
if "kpis" not in st.session_state:
    st.session_state.kpis = {"latency": 0.0, "retrieval_count": 0}

# Fetch starting configurations
stats = fetch_api_stats()

# Sidebar: Controls panel configuration
with st.sidebar:
    st.markdown("### System Connection")
    try:
        health_check = requests.get(f"{API_HOST}/health", timeout=3)
        if health_check.status_code == 200:
            st.markdown('<span class="status-badge badge-online">● SERVER ONLINE</span>', unsafe_allow_html=True)
            server_online = True
        else:
            st.markdown('<span class="status-badge badge-offline">■ SERVER ERROR</span>', unsafe_allow_html=True)
            server_online = False
    except Exception:
        st.markdown('<span class="status-badge badge-offline">● SERVER OFFLINE</span>', unsafe_allow_html=True)
        server_online = False

    st.markdown("---")
    
    # PDF Ingestion block
    st.markdown("### Document Ingestion")
    uploaded_files = st.file_uploader(
        "Upload PDF files directly to database storage:",
        type=["pdf"],
        accept_multiple_files=True,
    )
    
    if uploaded_files and st.button("Upload to Storage", type="secondary"):
        with st.spinner("Uploading file streams..."):
            files_payload = [("files", (file.name, file.read(), "application/pdf")) for file in uploaded_files]
            try:
                upload_resp = requests.post(f"{API_HOST}/upload", files=files_payload, timeout=30)
                if upload_resp.status_code == 200:
                    st.success("Files saved successfully.")
                else:
                    st.error(f"Upload failed: {upload_resp.text}")
            except Exception as e:
                st.error(f"Error connecting: {e}")

    # Index run button
    if st.button("Run Document Indexing", type="primary", use_container_width=True):
        with st.spinner("Processing index updates..."):
            try:
                idx_resp = requests.post(f"{API_HOST}/index", timeout=180)
                if idx_resp.status_code == 200:
                    st.success("Indexing run completed successfully!")
                    st.rerun()
                else:
                    st.error(f"Indexing failed: {idx_resp.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")

    st.markdown("---")
    
    # Collection cleanup
    st.markdown("### Collection Management")
    if st.button("Wipe Database Collection", use_container_width=True):
        with st.spinner("Wiping collection..."):
            try:
                reset_resp = requests.post(f"{API_HOST}/reset", timeout=20)
                if reset_resp.status_code == 200:
                    st.warning("Collection wiped successfully.")
                    st.session_state.chat_history = []
                    st.session_state.last_query_sources = []
                    st.session_state.kpis = {"latency": 0.0, "retrieval_count": 0}
                    st.rerun()
                else:
                    st.error(f"Reset failed: {reset_resp.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")

# Header title banner
st.markdown(
    """
    <div class="dashboard-header">
        <h1 class="header-title-text">RAG Analytics Dashboard</h1>
        <p class="header-desc">Enterprise-grade Retrieval-Augmented Generation execution interface & system analytics panel.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Top row: Analytics Cards
st.markdown(
    f"""
    <div class="analytics-grid">
        <div class="kpi-card">
            <div class="kpi-value">{st.session_state.kpis['latency']:.2f}s</div>
            <div class="kpi-label">Pipeline Latency</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-value">{st.session_state.kpis['retrieval_count']}</div>
            <div class="kpi-label">Retrieved Chunks</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-value">{stats['total_chunks']}</div>
            <div class="kpi-label">Stored Vector Chunks</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-value" style="font-size: 1.15rem; color: #a855f7; padding-top:0.4rem;">{stats['llm_model']}</div>
            <div class="kpi-label">Inference Model</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-value" style="font-size: 0.95rem; color: #818cf8; padding-top:0.6rem; word-break: break-all;">{stats['embedding_model'].split('/')[-1]}</div>
            <div class="kpi-label">Embedding Model</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Multi-column Workspace
workspace_left, workspace_right = st.columns([13, 10], gap="large")

with workspace_left:
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.subheader("Conversations Workspace")
    
    # Scrolling message container
    st.markdown('<div class="message-container">', unsafe_allow_html=True)
    for q, a in st.session_state.chat_history:
        st.markdown(
            f"""
            <div class="bubble-user">
                <div style="font-size: 0.95rem;">{q}</div>
                <div class="bubble-meta">User</div>
            </div>
            <div class="bubble-assistant">
                <div style="font-size: 0.95rem; white-space: pre-wrap;">{a}</div>
                <div class="bubble-meta">RAG Assistant</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Input panel
    with st.form("query_form", clear_on_submit=True):
        user_query = st.text_input(
            "Ask a question to your knowledge base:",
            placeholder="e.g. Summarize the key sections of the document.",
        )
        submit_query = st.form_submit_button("Send Query", type="primary")

    if submit_query:
        if not server_online:
            st.error("API server is offline. Please start the backend service first.")
        elif not user_query.strip():
            st.warning("Please enter a valid query string.")
        else:
            with st.spinner("Retrieving document chunks and generating completion..."):
                try:
                    resp = requests.post(f"{API_HOST}/ask", json={"question": user_query}, timeout=120)
                    if resp.status_code == 200:
                        data = resp.json()
                        
                        # Save execution details and memory metrics
                        st.session_state.chat_history.append((user_query, data["answer"]))
                        st.session_state.last_query_sources = data.get("sources", [])
                        st.session_state.kpis = {
                            "latency": data["latency"],
                            "retrieval_count": data["retrieval_count"]
                        }
                        st.rerun()
                    else:
                        st.error(f"API request failed with status code {resp.status_code}: {resp.text}")
                except Exception as e:
                    st.error(f"Connection error to backend server: {e}")

    # Clear chat helper
    if st.session_state.chat_history:
        if st.button("Clear Conversation History"):
            st.session_state.chat_history = []
            st.session_state.last_query_sources = []
            st.session_state.kpis = {"latency": 0.0, "retrieval_count": 0}
            st.rerun()
            
    st.markdown('</div>', unsafe_allow_html=True)

with workspace_right:
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.subheader("Context & Document Sources")
    st.caption("Active context chunks injected into the model prompt during the last query turn:")
    
    if not st.session_state.last_query_sources:
        st.info("Ask a question in the Workspace to inspect matching document sources.")
    else:
        for idx, src in enumerate(st.session_state.last_query_sources):
            # Display source card
            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-title">
                        <span>Doc: {src['source'].split('/')[-1]}</span>
                        <span class="status-badge badge-online" style="font-size:0.75rem;">PAGE {src['page']}</span>
                    </div>
                    <div class="source-snippet">
                        \"{src['content']}\"
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            
    st.markdown('</div>', unsafe_allow_html=True)
