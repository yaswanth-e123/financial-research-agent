import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langserve import add_routes
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv

load_dotenv()

from chains.research_chain import run_full_research


# ── Input Schema ──────────────────────────────
class ResearchInput(BaseModel):
    company:     str       = "Apple Inc"
    ticker:      str       = "AAPL"
    competitors: List[str] = ["MSFT", "GOOGL", "META"]


# ── Output Schema ─────────────────────────────
class ResearchOutput(BaseModel):
    company:        str = ""
    ticker:         str = ""
    market_summary: str = ""
    risk_summary:   str = ""
    final_report:   str = ""
    pdf_path:       str = ""
    timestamp:      str = ""
    status:         str = ""


app = FastAPI(
    title="AI Financial Research Agent",
    description=(
        "Autonomous multi-agent system that researches "
        "any company and generates an investment report."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def research_pipeline(input: dict) -> dict:
    """
    Wrapper for LangServe.
    Input comes as plain dict — use .get() not dot notation.
    """
    # ── Extract from dict safely ──────────────
    company     = input.get("company",     "Apple Inc")
    ticker      = input.get("ticker",      "AAPL")
    competitors = input.get("competitors", ["MSFT", "GOOGL"])

    print(f"\n📨 Pipeline called:")
    print(f"   Company     : {company}")
    print(f"   Ticker      : {ticker}")
    print(f"   Competitors : {competitors}")

    return run_full_research(
        company=company,
        ticker=ticker,
        competitors=competitors,
    )


# ── Wrap as Runnable with schema ──────────────
research_runnable = RunnableLambda(research_pipeline).with_types(
    input_type=ResearchInput,
    output_type=ResearchOutput,
)

add_routes(
    app,
    research_runnable,
    path="/research",
)


@app.get("/")
def root():
    return {
        "message":    "AI Financial Research Agent",
        "docs":       "http://localhost:8000/docs",
        "playground": "http://localhost:8000/research/playground",
        "invoke":     "http://localhost:8000/research/invoke",
        "status":     "healthy"
    }