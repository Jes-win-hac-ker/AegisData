import streamlit as st
import requests
import os

# Set page configuration with a terminal-like icon
st.set_page_config(
    page_title="AegisData Terminal",
    page_icon="📟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a premium Retro-Cyberpunk Terminal look
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@300;400;500;700&display=swap');
    
    /* Global styles override to enforce terminal aesthetic */
    html, body, [class*="css"], .stApp {
        font-family: 'Fira Code', monospace !important;
        background-color: #040608 !important;
        color: #33ff33 !important;
    }
    
    /* Override code, text area and system elements */
    code, pre {
        font-family: 'Fira Code', monospace !important;
        background-color: #06090d !important;
        color: #33ff33 !important;
        border: 1px solid rgba(51, 255, 51, 0.2) !important;
    }

    [data-testid="stTextArea"] {
        margin-top: 0px !important;
    }

    .stTextArea textarea {
        background-color: #06090d !important;
        color: #33ff33 !important;
        border: 1px solid #33ff33 !important;
        border-radius: 6px !important;
        border-top-left-radius: 0px !important;
        border-top-right-radius: 0px !important;
        border-bottom-left-radius: 6px !important;
        border-bottom-right-radius: 6px !important;
        font-family: 'Fira Code', monospace !important;
        box-shadow: inset 0 0 5px rgba(51, 255, 51, 0.2) !important;
        height: 260px !important;
    }
    
    .stTextArea textarea:focus {
        border-color: #00ff66 !important;
        box-shadow: 0 0 10px rgba(0, 255, 102, 0.4) !important;
    }

    /* Premium Headers */
    .terminal-title {
        font-weight: 700;
        color: #33ff33;
        text-shadow: 0 0 8px rgba(51, 255, 51, 0.6);
        font-size: 32px;
        margin-bottom: 2px;
    }

    .terminal-subtitle {
        font-weight: 300;
        color: #00ff66;
        opacity: 0.8;
        font-size: 14px;
        margin-top: 0;
        margin-bottom: 25px;
    }

    /* Terminal-style Cards */
    .terminal-window {
        background-color: #06090d;
        border: 1px solid #33ff33;
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 0 15px rgba(51, 255, 51, 0.1);
        font-family: 'Fira Code', monospace;
    }
    
    .terminal-window-header {
        background-color: #0e131b;
        margin: -20px -20px 15px -20px;
        padding: 8px 20px;
        border-bottom: 1px solid #33ff33;
        color: #33ff33;
        font-weight: bold;
        font-size: 13px;
        display: flex;
        justify-content: space-between;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        position: sticky;
        top: -20px;
        z-index: 10;
    }
    
    [data-testid="stCodeBlock"] {
        background-color: #06090d !important;
        border: 1px solid #33ff33 !important;
        border-radius: 6px !important;
        border-top-left-radius: 0px !important;
        border-top-right-radius: 0px !important;
        box-shadow: 0 0 15px rgba(51, 255, 51, 0.15) !important;
        height: 72vh !important;
        margin-top: 0px !important;
    }

    [data-testid="stCodeBlock"] pre {
        background-color: #06090d !important;
        padding: 15px !important;
        height: 72vh !important;
        overflow-y: auto !important;
        scrollbar-width: thin !important;
        scrollbar-color: #33ff33 #06090d !important;
    }

    /* Scrollbars for webkit */
    [data-testid="stCodeBlock"] pre::-webkit-scrollbar {
        width: 6px;
    }
    [data-testid="stCodeBlock"] pre::-webkit-scrollbar-track {
        background: #06090d;
    }
    [data-testid="stCodeBlock"] pre::-webkit-scrollbar-thumb {
        background-color: #33ff33;
        border-radius: 3px;
    }
    
    /* Custom Badges */
    .terminal-badge {
        padding: 4px 10px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 12px;
        display: inline-block;
        font-family: 'Fira Code', monospace;
        margin-bottom: 15px;
    }
    
    .badge-success {
        background-color: rgba(51, 255, 51, 0.15);
        color: #33ff33;
        border: 1px solid #33ff33;
    }

    .badge-error {
        background-color: rgba(255, 51, 51, 0.15);
        color: #ff3333;
        border: 1px solid #ff3333;
    }

    /* Terminal buttons */
    div.stButton > button {
        background-color: transparent !important;
        color: #33ff33 !important;
        border: 1px solid #33ff33 !important;
        font-family: 'Fira Code', monospace !important;
        font-weight: 500 !important;
        border-radius: 4px !important;
        padding: 8px 20px !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 0 5px rgba(51, 255, 51, 0.2) !important;
    }
    
    div.stButton > button:hover {
        background-color: rgba(51, 255, 51, 0.1) !important;
        box-shadow: 0 0 12px rgba(51, 255, 51, 0.5) !important;
        transform: scale(1.02);
    }
    
    div.stButton > button:active {
        background-color: rgba(51, 255, 51, 0.2) !important;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #06090d !important;
        border-right: 1px solid rgba(51, 255, 51, 0.3) !important;
    }
    
    /* Clean Divider */
    .terminal-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(51, 255, 51, 0.4), transparent);
        margin: 25px 0;
    }
    </style>
    """,
    unsafe_allow_html=True
)

def draw_terminal_metric(label, value):
    st.markdown(
        f"""
        <div style="border: 1px dashed rgba(51, 255, 51, 0.5); padding: 12px 18px; border-radius: 4px; background-color: #080c12; margin-bottom: 15px; font-family: 'Fira Code', monospace;">
            <div style="color: #00ff66; font-size: 11px; text-transform: uppercase; font-weight: 500; letter-spacing: 1px;">[ {label} ]</div>
            <div style="color: #33ff33; font-size: 22px; font-weight: bold; text-shadow: 0 0 5px rgba(51, 255, 51, 0.4); margin-top: 5px;">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# Initialize Session State Variables for results persistence
if "pyspark_code" not in st.session_state:
    st.session_state.pyspark_code = ""
if "execution_output" not in st.session_state:
    st.session_state.execution_output = ""
if "status" not in st.session_state:
    st.session_state.status = ""
if "retry_count" not in st.session_state:
    st.session_state.retry_count = 0

# Sidebar configurations
st.sidebar.markdown("### **[ CORE CONFIG ]**")
api_url = st.sidebar.text_input("API_ENDPOINT", value="http://localhost:8000/run_agent")

st.sidebar.markdown("<div class='terminal-divider'></div>", unsafe_allow_html=True)
st.sidebar.markdown(
    """
    <div style='color: #00ff66; font-size: 12px; line-height: 1.6; font-family: "Fira Code", monospace;'>
    SYSTEM STATUS: ONLINE<br>
    OLLAMA PORT: 11434<br>
    ENGINE: PySpark 4.1.2<br>
    BYPASS AGENT: JVM Patched
    </div>
    """,
    unsafe_allow_html=True
)

if st.sidebar.button("[ HARD RESET SESSION ]"):
    st.session_state.status = ""
    st.session_state.pyspark_code = ""
    st.session_state.execution_output = ""
    st.session_state.retry_count = 0
    st.rerun()

# Main Dashboard Header
st.markdown("<h1 class='terminal-title'>$ aegisdata --run</h1>", unsafe_allow_html=True)
st.markdown("<h4 class='terminal-subtitle'>Self-Healing PySpark Execution Terminal</h4>", unsafe_allow_html=True)

# Divide the screen into 3 columns: Output (left), Code (middle), Chat (right)
col_output, col_code, col_chat = st.columns([1.1, 1.1, 0.8])

# 1. Right Column: NLP Chat Input & Stats Panel
with col_chat:
    st.markdown(
        """
        <div style="background-color: #0e131b; border: 1px solid #33ff33; border-bottom: none; border-top-left-radius: 6px; border-top-right-radius: 6px; padding: 6px 15px; color: #33ff33; font-weight: bold; font-size: 12px; display: flex; justify-content: space-between; font-family: 'Fira Code', monospace; margin-bottom: -1px; z-index: 10; position: relative;">
            <span>COMMAND_INPUT_PROMPT</span>
            <span>SYS@AEGISDATA:~</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    user_prompt = st.text_area(
        "sys@aegisdata:~$ request_task",
        placeholder="Enter your PySpark dataset transformation query...",
        height=260,
        label_visibility="collapsed"
    )
    
    submit_btn = st.button("[ RUN TASK ]", use_container_width=True)

    # Execution Flow Trigger
    if submit_btn:
        if not user_prompt.strip():
            st.error("Please enter a valid task description.")
        else:
            with st.status(">> CONNECTING ENGINE AND DEPLOYING SANDBOX...", expanded=True) as status_box:
                try:
                    # Call FastAPI Microservice
                    st.write(">> Initiating model query pipeline...")
                    response = requests.post(
                        api_url, 
                        json={"prompt": user_prompt},
                        headers={"Content-Type": "application/json"}
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.status = data.get("status", "success")
                        st.session_state.pyspark_code = data.get("pyspark_code", "")
                        st.session_state.execution_output = data.get("execution_output", "")
                        st.session_state.retry_count = data.get("retry_count", 0)
                        status_box.update(label=">> EXECUTION SUCCESSFUL. LOGS RETRIEVED.", state="complete")
                        st.rerun()
                    else:
                        st.session_state.status = "error"
                        st.session_state.pyspark_code = ""
                        st.session_state.execution_output = f">> ERROR CODE {response.status_code}: {response.text}"
                        st.session_state.retry_count = 0
                        status_box.update(label=">> SYSTEM INTERRUPT: RUN FAILURE.", state="error")
                        st.rerun()
                        
                except requests.exceptions.ConnectionError:
                    st.session_state.status = "error"
                    st.session_state.pyspark_code = ""
                    st.session_state.execution_output = f">> CONNECTION TIMEOUT: API OFFLINE AT {api_url}."
                    st.session_state.retry_count = 0
                    status_box.update(label=">> CONNECTION TIMEOUT.", state="error")
                    st.rerun()
                except Exception as e:
                    st.session_state.status = "error"
                    st.session_state.pyspark_code = ""
                    st.session_state.execution_output = f">> CORE ERROR: {str(e)}"
                    st.session_state.retry_count = 0
                    status_box.update(label=">> CORE ERROR.", state="error")
                    st.rerun()

    # Metrics Panel
    if st.session_state.status:
        st.markdown("<div class='terminal-window'>", unsafe_allow_html=True)
        if st.session_state.status == "success":
            st.markdown(
                "<span class='terminal-badge badge-success'>🟢 STATUS: SUCCESS</span>", 
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                "<span class='terminal-badge badge-error'>🔴 STATUS: EXCEPTION_DETECTED</span>", 
                unsafe_allow_html=True
            )
        draw_terminal_metric("Self-Correction Retries", st.session_state.retry_count)
        draw_terminal_metric("Target LLM", "qwen2.5-coder:7b")
        st.markdown("</div>", unsafe_allow_html=True)

# 2. Middle Column: Generated PySpark Code
with col_code:
    st.markdown(
        """
        <div style="background-color: #0e131b; border: 1px solid #33ff33; border-bottom: none; border-top-left-radius: 6px; border-top-right-radius: 6px; padding: 6px 15px; color: #33ff33; font-weight: bold; font-size: 12px; display: flex; justify-content: space-between; font-family: 'Fira Code', monospace; margin-bottom: -1px; z-index: 10; position: relative;">
            <span>COMPILATION_OUTPUT (PYTHON)</span>
            <span>CODE_VIEWER</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    if st.session_state.pyspark_code:
        st.code(st.session_state.pyspark_code, language="python")
    else:
        st.code("# [Awaiting command execution to render generated code...]", language="python")

# 3. Left Column: Execution Output / Logs
with col_output:
    st.markdown(
        """
        <div style="background-color: #0e131b; border: 1px solid #33ff33; border-bottom: none; border-top-left-radius: 6px; border-top-right-radius: 6px; padding: 6px 15px; color: #33ff33; font-weight: bold; font-size: 12px; display: flex; justify-content: space-between; font-family: 'Fira Code', monospace; margin-bottom: -1px; z-index: 10; position: relative;">
            <span>SYSTEM_EXECUTION_DUMP</span>
            <span>LOGS</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    if st.session_state.execution_output:
        st.code(st.session_state.execution_output, language="text")
    else:
        st.code("# [Awaiting execution sandbox environment logging...]", language="text")
