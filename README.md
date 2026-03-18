 What This Project Does
You type a company name → AI automatically researches it → gives you a full investment research report as PDF

- You type:  "Apple Inc (AAPL)"
            |
- AI Agent researches autonomously
            |
- You get:   Professional 10-page Investment Report (PDF)





Three AI Agents:
    Agent 1 — Market Research Agent
    Role    : Senior Market Research Analyst
    Tools   : get_stock_info, get_income_statement,
              get_company_news, search_web
    Output  : Market Summary (price, revenue, news)
    Agent 2 — Risk Analysis Agent
    Role    : Senior Risk Analyst
    Tools   : calculate_risk_score, get_competitor_data
    Output  : Risk Assessment (score 0-10, competitors)
    Agent 3 — Report Writer Agent
    Role    : Managing Director
    Tools   : None (pure synthesis)
    Input   : Agent 1 + Agent 2 outputs
    Output  : Full Investment Research Report



Six Custom Tools
Tool                  What It Fetches                 DataSource
get_stock_info        Live price, P/E, market capy    finance
get_income_statement  3-year revenue, profit, marginsy finance
get_company_news      8 recent news + sentimenty        finance
search_web            Strategy, qualitative info       Tavily API
calculate_risk_score   Risk score 0-10                Derived metrics
get_competitor_data    Side-by-side comparison         yfinance



Tech Stack
Technology           
LangChainAgent         
Groq               
FastAPI             
LangServeAPI 
Streamlit
yfinance
Tavily
LangSmit 
pdf2PDF 





Setup & Installation
Step 1 — Clone Repository
bashgit clone https://github.com/YOUR_USERNAME/financial-research-agent.git
cd financial-research-agent
Step 2 — Create Virtual Environment
bashpython -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
Step 3 — Install Dependencies
bashpip install -r requirements.txt
pip install curl_cffi 
Step 4 — Setup API Keys
bash# Copy example file
cp .env.example .env

# Edit .env and add your keys
env# .env file

# Groq API (FREE) → https://console.groq.com
GROQ_API_KEY=your_groq_key_here

# Tavily Search (FREE tier) → https://app.tavily.com
TAVILY_API_KEY=your_tavily_key_here

# LangSmith (FREE) → https://smith.langchain.com
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=your_langsmith_key_here
LANGCHAIN_PROJECT=financial-research-agent



How to Run:

Terminal 1 — Start FastAPI Server
bashcd agentic_ai_project
uvicorn server.app:app --reload --port 8000
You should see:
✅ Uvicorn running on http://127.0.0.1:8000
✅ LangSmith tracking: true
✅ LANGSERVE: Playground at /research/playground/


Terminal 2 — Start Streamlit UI
bashcd agentic_ai_project
streamlit run ui/streamlit_app.py
You should see:
✅ Local URL: http://localhost:8501

url                                                what it does
http://localhost:8501Streamlit                       Web UI

http://localhost:8000/docsSwagger                    API docs

http://localhost:8000/research/playgroundLangServe   Playground

http://localhost:8000/research/invokeAPI             endpoint (POST)



How to Use:

Via Streamlit UI (Recommended):
1. Open http://localhost:8501
2. Enter company details:
   Company Name : Apple Inc
   Ticker       : AAPL
   Competitors  : MSFT, GOOGL, META
3. Click "Generate Research Report"
4. Wait 2-3 minutes
5. Download PDF report

Via LangServe Playground:
1. Open http://localhost:8000/research/playground
2. Fill in fields:
   company     : Apple Inc
   ticker      : AAPL
   competitors : ["MSFT", "GOOGL", "META"]
3. Click Submit
4. See JSON output


Via API (Python):
pythonimport requests

response = requests.post(
    "http://localhost:8000/research/invoke",
    json={
        "input": {
            "company":     "Apple Inc",
            "ticker":      "AAPL",
            "competitors": ["MSFT", "GOOGL", "META"]
        }
    },
    timeout=600
)

result = response.json()["output"]
print(result["final_report"])