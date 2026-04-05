import streamlit as st
import os
import re
from dotenv import load_dotenv
from github_utils import GitHubClient, parse_github_url
from rag_utils import CodeChunker, retrieve_relevant_chunks
from llm_utils import LlamaClient

# PAGE CONFIG
st.set_page_config(
    page_title="GitHub AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# LOAD ENV
load_dotenv()

# CUSTOM CSS FOR PREMIUM LOOK
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }

    /* Professional Dark Theme */
    .stApp {
        background: #0b0c15;
    }
    
    /* Center the container */
    [data-testid="stMainViewContainer"] {
        max-width: 1100px;
        margin: 0 auto;
    }
    
    /* Modern Scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
    }
    ::-webkit-scrollbar-thumb {
        background: #2a2c42;
        border-radius: 10px;
    }

    /* Advanced Banner */
    .title-banner {
        text-align: center;
        background: linear-gradient(135deg, #ffffff 0%, #a5a9ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        margin-top: 2rem;
        letter-spacing: -1px;
    }
    
    .subtitle {
        text-align: center;
        color: #8a8ca3;
        font-size: 1.1rem;
        font-weight: 400;
        margin-bottom: 2rem;
    }

    /* Refined Chat Bubbles with Avatars */
    .chat-row {
        display: flex;
        align-items: flex-start;
        margin-bottom: 1.5rem;
    }
    
    .user-row {
        justify-content: flex-end;
    }
    
    .ai-row {
        justify-content: flex-start;
    }

    .user-bubble {
        background: #2a2c42;
        padding: 1rem 1.4rem;
        border-radius: 18px 18px 4px 18px;
        color: #ffffff;
        max-width: 80%;
        line-height: 1.6;
        border: 1px solid rgba(255,255,255,0.05);
    }
    
    .ai-bubble {
        background: #15162b;
        padding: 1rem 1.4rem;
        border-radius: 18px 18px 18px 4px;
        color: #e2e8f0;
        max-width: 90%;
        line-height: 1.6;
        border: 1px solid rgba(138, 140, 163, 0.1);
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }
    
    .bubble-header {
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.6rem;
        color: #8a8ca3;
        display: flex;
        align-items: center;
        gap: 8px;
        font-family: 'SF Mono', 'Fira Code', monospace;
    }

    /* Advanced File Chips */
    .referenced-section {
        margin-top: 1.2rem;
        padding-top: 0.8rem;
        border-top: 1px solid rgba(138, 140, 163, 0.1);
    }

    .file-tag {
        background: rgba(138, 140, 163, 0.1);
        color: #a5a9ff;
        padding: 4px 12px;
        border-radius: 99px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 8px;
        display: inline-flex;
        align-items: center;
        gap: 5px;
        border: 1px solid rgba(165, 169, 255, 0.2);
        margin-bottom: 8px;
        text-decoration: none;
    }
    
    .file-tag:hover {
        background: rgba(165, 169, 255, 0.15);
        border-color: #a5a9ff;
    }
    
    /* Modern Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0d0e1a;
        border-right: 1px solid rgba(255,255,255,0.05);
    }
    
    /* Input Field Customization */
    .stTextInput > div > div > input {
        background-color: #1a1b2e !important;
        border: 1px solid #2a2c42 !important;
        color: white !important;
        border-radius: 12px !important;
        padding: 0.7rem !important;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }

    /* Spinner */
    .stSpinner > div {
        border-top-color: #a5a9ff !important;
    }
</style>
""", unsafe_allow_html=True)

# INITIALIZE SESSION STATE
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "repo_data_loaded" not in st.session_state:
    st.session_state.repo_data_loaded = False
if "repo_chunks" not in st.session_state:
    st.session_state.repo_chunks = []
if "repo_files" not in st.session_state:
    st.session_state.repo_files = []
if "current_repo_url" not in st.session_state:
    st.session_state.current_repo_url = ""

# API CLIENTS
gh_client = GitHubClient(os.getenv("GITHUB_TOKEN"))
llama_client = LlamaClient(
    api_key=os.getenv("LLAMA_API_KEY"),
    base_url=os.getenv("BASE_URL"),
    model_name=os.getenv("MODEL_NAME")
)
chunker = CodeChunker()

def process_repo(url):
    if url:
        parsed = parse_github_url(url)
        if parsed:
            owner, repo = parsed
            st.session_state.current_repo_url = url
            with st.spinner(f"Fetching repository structure for {repo}..."):
                files_data = gh_client.fetch_repo_files(owner, repo)
                if files_data:
                    st.session_state.repo_files = files_data
                    st.session_state.repo_chunks = chunker.get_chunks(files_data)
                    st.session_state.repo_data_loaded = True
                    st.session_state.chat_history = [] 
                    st.success(f"Successfully indexed {len(files_data)} files.")
                    st.rerun()
                else:
                    st.error("Access denied or repository not found. Verify GITHUB_TOKEN.")
        else:
            st.error("Invalid repository URL format.")
    else:
        st.warning("Input URL required.")

# SIDEBAR: REPO MANAGEMENT
with st.sidebar:
    st.markdown("## Configuration")
    repo_url_sidebar = st.text_input("Repository URL", placeholder="https://github.com/owner/repo", value=st.session_state.current_repo_url, key="sidebar_url")
    
    if st.button("Load Repository", use_container_width=True, key="sidebar_load"):
        process_repo(repo_url_sidebar)

    if st.session_state.repo_data_loaded:
        st.markdown("---")
        st.write(f"Files Indexed: {len(st.session_state.repo_files)}")
        st.write(f"Context Chunks: {len(st.session_state.repo_chunks)}")
        
        if st.button("Generate Summary", use_container_width=True):
            st.session_state.triggered_query = "Provide a comprehensive technical overview of this project architecture and logic."
        
        if st.button("Clear Buffer", use_container_width=True):
            st.session_state.repo_data_loaded = False
            st.session_state.repo_files = []
            st.session_state.repo_chunks = []
            st.session_state.chat_history = []
            st.rerun()

# MAIN UI: LANDING & CHAT
st.markdown('<div class="title-banner">GitHub AI Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI-Powered codebase understanding in seconds.</div>', unsafe_allow_html=True)

if not st.session_state.repo_data_loaded:
    # LANDING
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown("""
        <div style='background: rgba(255,255,255,0.05); padding: 2rem; border-radius: 4px; border: 1px solid rgba(255,255,255,0.1); backdrop-filter: blur(10px);'>
            <h3 style='text-align: center; color: white; margin-bottom: 1.5rem; text-transform: uppercase; letter-spacing: 2px;'>Repository Analysis Engine</h3>
        </div>
        """, unsafe_allow_html=True)
        
        main_url = st.text_input("Repository URL", placeholder="https://github.com/owner/repo", key="main_url_input", label_visibility="collapsed")
        
        load_col1, load_col2, load_col3 = st.columns([1, 1, 1])
        if load_col2.button("Index Repository", use_container_width=True, key="main_load_btn"):
            process_repo(main_url)
            
        st.markdown("<div style='text-align: center; opacity: 0.5; margin-top: 20px; font-size: 0.8rem; font-family: monospace;'>Source format: https://github.com/owner/repo</div>", unsafe_allow_html=True)

else:
    # CHAT AREA
    chat_container = st.container()
    
    # Display History
    with chat_container:
        for message in st.session_state.chat_history:
            if message["role"] == "user":
                st.markdown(f"""
                <div class="chat-row user-row">
                    <div class="user-bubble">
                        <div class="bubble-header">USER_REQUEST</div>
                        {message["content"]}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-row ai-row">
                    <div class="ai-bubble">
                        <div class="bubble-header">SYSTEM_ANALYSIS</div>
                        {message["content"]}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # CHECK FOR TRIGGERED QUERY (from "Explain this Repo" button)
    initial_val = ""
    if hasattr(st.session_state, 'triggered_query'):
        initial_val = st.session_state.triggered_query
        del st.session_state.triggered_query

    # INPUT BAR
    with st.form("chat_form", clear_on_submit=True):
        col1, col2 = st.columns([9, 1])
        user_input = col1.text_input("Ask about the codebase:", placeholder="e.g., Where is authentication handled?", value=initial_val)
        submit_btn = col2.form_submit_button("Send")

    if (submit_btn or initial_val) and user_input:
        # Add user query to history
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        
        # Display user query immediately
        st.rerun()

    # GENERATE RESPONSE
    if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
        latest_query = st.session_state.chat_history[-1]["content"]
        
        with st.spinner("🧠 Senior Engineer is thinking..."):
            # 1. RAG Retrieve
            relevant_chunks = retrieve_relevant_chunks(latest_query, st.session_state.repo_chunks)
            
            # 2. LLM Respond (Streaming)
            response_generator = llama_client.generate_response(relevant_chunks, latest_query, st.session_state.chat_history[:-1])
            
            # Display response as it streams
            full_response = st.write_stream(response_generator)
            
            # Append relevant files for UI (if any mentioned)
            mentioned_files = list(set([chunk['path'] for chunk in relevant_chunks]))
            if mentioned_files:
                file_tags = "".join([f'<span class="file-tag">{f}</span>' for f in mentioned_files])
                full_response += f"\n\n<div class='referenced-section'>**ANALYSIS_CONTEXT:**<br>{file_tags}</div>"
            
            # Save to history
            st.session_state.chat_history.append({"role": "assistant", "content": full_response})
            st.rerun()

st.markdown("<br><br>", unsafe_allow_html=True)
st.caption("Engineered for Expert Codebase Exploration | Llama 3 Performance")
