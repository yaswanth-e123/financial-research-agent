import sys
import os
from pathlib import Path
import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

API_URL = "http://localhost:8000/research/invoke"

st.set_page_config(
    page_title="AI Financial Research Agent",
    page_icon="🤖",
    layout="wide",
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #0F1E3C;
        text-align: center;
        padding: 20px 0;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 30px;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-header">🤖 AI Financial Research Agent</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="sub-header">Autonomous multi-agent system — researches any company and generates a professional investment report</div>',
    unsafe_allow_html=True
)

st.divider()

with st.sidebar:
    st.header("ℹ️ How It Works")
    st.markdown("""
    **Step 1 — Market Research Agent**
    - Fetches live stock price
    - Gets 3 years of financials
    - Reads latest news
    - Searches web for strategy

    **Step 2 — Risk Analysis Agent**
    - Calculates risk score (0-10)
    - Compares with competitors

    **Step 3 — Report Writer Agent**
    - Combines all research
    - Writes investment report
    - Saves as PDF
    """)

    st.divider()

    st.markdown("""
    **Tools Used:**
    -  LangChain Agents
    -  Groq (LLaMA 3.3)
    -  yfinance
    -  Tavily Web Search
    -  FastAPI + LangServe
    -  LangSmith Monitoring
    """)

    st.divider()

    st.subheader("🖥️ Server Status")
    try:
        health = requests.get(
            "http://localhost:8000/",
            timeout=3
        )
        if health.status_code == 200:
            st.success("✅ FastAPI Server Online")
        else:
            st.error("❌ Server Error")
    except Exception:
        st.error("❌ Server Offline!")
        st.markdown("""
        **Start server first:**
```
        uvicorn server.app:app
        --reload --port 8000
```
        """)

    st.divider()
    st.markdown("""
    **⚠️ Disclaimer**
    AI-generated for educational
    purposes only.
    Not financial advice.
    """)


st.subheader("📝 Enter Company Details")

col1, col2 = st.columns(2)

with col1:
    company = st.text_input(
        "Company Name",
        value=st.session_state.get("company", ""),
        placeholder="e.g. Apple Inc",
    )
    ticker = st.text_input(
        "Ticker Symbol",
        value=st.session_state.get("ticker", ""),
        placeholder="e.g. AAPL",
    )

with col2:
    competitors_input = st.text_input(
        "Competitor Tickers (comma separated)",
        value=st.session_state.get("competitors", ""),
        placeholder="e.g. MSFT, GOOGL, META",
    )
    research_depth = st.selectbox(
        "Research Depth",
        options=["Standard", "Quick", "Deep"],
    )

st.markdown("**Quick Examples:**")
ex1, ex2, ex3, ex4 = st.columns(4)

with ex1:
    if st.button(" Apple"):
        st.session_state["company"]     = "Apple Inc"
        st.session_state["ticker"]      = "AAPL"
        st.session_state["competitors"] = "MSFT, GOOGL, META"
        st.rerun()

with ex2:
    if st.button(" Microsoft"):
        st.session_state["company"]     = "Microsoft Corporation"
        st.session_state["ticker"]      = "MSFT"
        st.session_state["competitors"] = "AAPL, GOOGL, AMZN"
        st.rerun()

with ex3:
    if st.button(" Tesla"):
        st.session_state["company"]     = "Tesla Inc"
        st.session_state["ticker"]      = "TSLA"
        st.session_state["competitors"] = "GM, F, RIVN"
        st.rerun()

with ex4:
    if st.button(" Google"):
        st.session_state["company"]     = "Alphabet Inc"
        st.session_state["ticker"]      = "GOOGL"
        st.session_state["competitors"] = "MSFT, META, AMZN"
        st.rerun()

st.divider()

generate = st.button(
    "🔍 Generate Research Report",
    type="primary",
    use_container_width=True,
)

if generate:

    if not company:
        st.error("❌ Please enter company name!")
        st.stop()
    if not ticker:
        st.error("❌ Please enter ticker symbol!")
        st.stop()
    if not competitors_input:
        st.error("❌ Please enter competitors!")
        st.stop()

    competitors = [
        c.strip().upper()
        for c in competitors_input.split(",")
        if c.strip()
    ]

    st.divider()
    st.subheader(f"🔄 Researching {company} ({ticker.upper()})...")

    progress_bar = st.progress(0)
    status_text  = st.empty()

    status_text.markdown("**📨 Sending request to FastAPI server...**")
    progress_bar.progress(10)

    st.markdown(f"""
    <div class="info-box">
        <b>Sending to FastAPI:</b> {API_URL}<br>
        Company     : {company}<br>
        Ticker      : {ticker.upper()}<br>
        Competitors : {', '.join(competitors)}<br><br>
        ⏳ This takes 2-3 minutes. Please wait...
    </div>
    """, unsafe_allow_html=True)

    try:
        status_text.markdown("**🤖 Agents are running...**")
        progress_bar.progress(30)

        response = requests.post(
            API_URL,
            json={
                "input": {
                    "company":     company,
                    "ticker":      ticker.upper(),
                    "competitors": competitors,
                }
            },
            timeout=600,    # 10 min timeout
        )

        progress_bar.progress(90)

        if response.status_code == 200:
            data   = response.json()
            result = data["output"]    # ← LangServe wraps in output

            progress_bar.progress(100)
            status_text.markdown("**✅ Research Complete!**")

            st.markdown("""
            <div class="success-box">
                <b>✅ Report Generated Successfully!</b>
            </div>
            """, unsafe_allow_html=True)

            s1, s2, s3 = st.columns(3)
            with s1:
                st.metric("Company", result["company"])
            with s2:
                st.metric("Ticker",  result["ticker"])
            with s3:
                st.metric("Status",  "✅ Success")

            st.divider()

            st.subheader(" Investment Report")
            st.markdown(result["final_report"])

            st.divider()

            st.subheader("⬇ Download Report")

            pdf_path = result.get("pdf_path", "")

            if pdf_path and os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    pdf_bytes = f.read()

                st.download_button(
                    label="⬇ Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"{ticker.upper()}_research_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
                st.success(f"✅ PDF saved at: {pdf_path}")

            else:
                st.warning("⚠️ PDF not available for download.")

        else:
            progress_bar.progress(0)
            status_text.markdown("**❌ Server Error!**")
            st.markdown(f"""
            <div class="error-box">
                <b>❌ API Error {response.status_code}</b><br>
                {response.text}
            </div>
            """, unsafe_allow_html=True)

    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to FastAPI server!")
        st.markdown("""
        **Fix: Start the server first:**
```bash
        uvicorn server.app:app --reload --port 8000
```
        """)

    except requests.exceptions.Timeout:
        st.error("❌ Request timed out!")
        st.markdown("Agents are taking too long. Try again.")

    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        st.exception(e)

st.divider()
st.markdown("""
<div style='text-align:center; color:#666; font-size:0.8rem;'>
    Built with LangChain + Groq + FastAPI + LangServe + Streamlit |
    AI-generated for educational purposes only |
    Not financial advice
</div>
""", unsafe_allow_html=True)