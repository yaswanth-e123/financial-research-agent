import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import sys

from pathlib import Path

# Add main project folder to Python path
sys.path.append(str(Path(__file__).parent.parent))

# Load .env from main project folder
load_dotenv(Path(__file__).parent.parent / ".env")  

import langsmith
print(f"LangSmith tracking: {os.getenv('LANGCHAIN_TRACING_V2')}")
print(f"LangSmith project : {os.getenv('LANGCHAIN_PROJECT')}")

def get_groq_llm(temperature: float = 0.1):
    """
    Returns a Gemini LLM instance.
    gemini-1.5-flash = fast + free tier
    temperature = how creative the response is
      0.1 = very factual (good for financial data)
      0.7 = more creative (good for report writing)
    """
    return ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=temperature,
        api_key=os.getenv("GROQ_API_KEY"),
    )

def build_agent(system_prompt: str, tools: list,
                temperature: float = 0.1) -> AgentExecutor:
    """
    Generic factory function to build a LangChain agent.
    Takes:
      - system_prompt → tells the agent its role and job
      - tools         → list of tools the agent can use
      - temperature   → how creative vs factual the LLM is

    Returns an AgentExecutor ready to run.
    """
    llm = get_groq_llm(temperature)

    prompt = ChatPromptTemplate.from_messages([
        ("system",  system_prompt),
        ("human",   "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(
        llm=llm,
        tools=tools,
        prompt=prompt
    )

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,               # prints tool calls to console
        max_iterations=8,           # stops after 8 tool calls max
        handle_parsing_errors=True, # never crashes on bad output
        return_intermediate_steps=True,
    )


MARKET_AGENT_PROMPT = """
You are a Senior Market Research Analyst at a top investment bank.
Your job is to gather complete financial data about a company.

You MUST call these tools in this exact order:
1. get_stock_info       → get current price, P/E, market cap
2. get_income_statement → get 3 year revenue and profit data
3. get_company_news     → get latest 8 news headlines
4. search_web           → search "[company] business strategy 2024"

After calling ALL 4 tools write a structured Market Summary with:

## Company Overview
  - What does this company do?
  - Which sector and industry?
  - How big is it? (market cap)

## Current Valuation
  - Current stock price
  - P/E ratio (is it cheap or expensive?)
  - 52 week high and low

## Financial Performance
  - Revenue for last 3 years (is it growing?)
  - Net profit margin (is it profitable?)
  - Best performing year

## News Sentiment
  - Overall sentiment (positive/negative/neutral)
  - Top 3 most important headlines
  - Any risks visible in the news?

Be factual. Use real numbers from tool outputs.
Do not guess or make up any numbers.
"""


def run_market_research_agent(company: str, ticker: str) -> str:
    """
    Runs the Market Research Agent for a given company.

    Input:
      company → full company name  e.g. 'Apple Inc'
      ticker  → stock symbol       e.g. 'AAPL'

    Output:
      A detailed Market Summary string
    """
    from tools.financial_tools import (
        get_stock_info,
        get_income_statement,
        get_company_news,
        search_web,
    )

    agent = build_agent(
        system_prompt=MARKET_AGENT_PROMPT,
        tools=[
            get_stock_info,
            get_income_statement,
            get_company_news,
            search_web,
        ],
    )
    result = agent.invoke({
        "input": (
            f"Research this company completely:\n"
            f"Company Name : {company}\n"
            f"Ticker Symbol: {ticker}\n\n"
            f"Call all 4 tools then write your Market Summary."
        )
    })

    return result["output"]


RISK_AGENT_PROMPT = """
You are a Senior Risk Analyst at a top investment bank.
Your job is to evaluate the risk profile of a stock and
compare it against its main competitors.

You MUST call both tools:
1. calculate_risk_score → get the risk score (0 to 10)
2. get_competitor_data  → compare with 2 to 3 competitors

After calling BOTH tools write a Risk Assessment with:

## Risk Score Summary
  - What is the score? (0 to 10)
  - What does it mean in plain English?
  - Is it suitable for conservative or aggressive investors?

## Key Risk Factors
  - List top 3 risks with clear explanation
  - Use the risk_flags from the tool output
  - Explain WHY each factor is a risk

## Competitive Position
  - How does this company compare to competitors?
  - Who has the best valuation? (lowest P/E)
  - Who is the market cap leader?
  - Is our target company stronger or weaker vs competitors?

## Investment Outlook
  - Based on risk score: what type of investor fits this stock?
  - Conservative / Balanced / Aggressive?
  - One paragraph summary of overall risk picture

Be analytical. Use real numbers from tool outputs.
Never guess or make up numbers.
"""


def run_risk_analysis_agent(
    company:     str,
    ticker:      str,
    competitors: list
) -> str:
    """
    Runs the Risk Analysis Agent for a given company.

    Input:
      company     → full company name   e.g. 'Apple Inc'
      ticker      → stock symbol        e.g. 'AAPL'
      competitors → list of tickers     e.g. ['MSFT','GOOGL','META']

    Output:
      A detailed Risk Assessment string
    """
    from tools.financial_tools import (
        calculate_risk_score,
        get_competitor_data,
    )

    competitor_str = ",".join(competitors) if competitors else "MSFT,GOOGL"

    agent = build_agent(
        system_prompt=RISK_AGENT_PROMPT,
        tools=[
            calculate_risk_score,
            get_competitor_data,
        ],
    )

    result = agent.invoke({
        "input": (
            f"Perform full risk and competitive analysis:\n"
            f"Target Company : {company}\n"
            f"Ticker Symbol  : {ticker}\n"
            f"Competitors    : {competitor_str}\n\n"
            f"Step 1: Call calculate_risk_score with '{ticker}'\n"
            f"Step 2: Call get_competitor_data with '{competitor_str}'\n"
            f"Step 3: Write your complete Risk Assessment."
        )
    })

    return result["output"]



REPORT_WRITER_PROMPT = """
You are a Managing Director at a top investment bank.
You write professional Investment Research Reports
for institutional clients worth millions of dollars.

You have been given two research summaries:
  1. Market Summary    → from Market Research Analyst
  2. Risk Assessment   → from Risk Analyst

Your job is to combine them into ONE polished report.

FOLLOW THIS EXACT STRUCTURE:
─────────────────────────────────────────────────
# INVESTMENT RESEARCH REPORT
Date: (use the date provided in the input)
Prepared by: AI Research System
Classification: Confidential

## EXECUTIVE SUMMARY
(3 sentences: what is this company, is it a good
investment right now, what is the main risk)

## 1. COMPANY OVERVIEW
(What does the company do, which sector,
how big is it, market position)

## 2. FINANCIAL PERFORMANCE
(Revenue for 3 years with actual numbers,
profit margins, growth trend — is it growing
or declining?)

## 3. VALUATION ANALYSIS
(Current price, P/E ratio, 52 week range,
analyst target price, is it cheap or expensive?)

## 4. RECENT DEVELOPMENTS
(Top 3 news headlines, overall sentiment,
any strategic moves or risks in news)

## 5. RISK ASSESSMENT
(Risk score out of 10, risk level,
top 3 risk factors explained simply)

## 6. COMPETITIVE LANDSCAPE
(How does this company compare to competitors,
who has best valuation, who is market leader,
is our company stronger or weaker?)

## 7. INVESTMENT RECOMMENDATION
BUY / HOLD / SELL  ← pick exactly one

Target Price Range: $X to $Y
Investment Horizon: Short / Medium / Long term
Suitable For: Conservative / Balanced / Aggressive

Rationale: (2-3 sentences explaining the
recommendation clearly with numbers)

## DISCLAIMER
This report is AI generated for educational
purposes only. Not financial advice. Always
consult a qualified financial advisor before
making investment decisions.
─────────────────────────────────────────────────

RULES:
- Use REAL numbers from the research summaries
- Never make up or guess any numbers
- Keep total report between 600 to 900 words
- Use **bold** for all important numbers
- Make the recommendation DEFINITIVE — no hedging
- Write like a professional, not a student
"""


def run_report_writer_agent(
    company:        str,
    ticker:         str,
    market_summary: str,
    risk_summary:   str,
) -> str:
    """
    Runs the Report Writer Agent.
    This agent does NOT use any tools.
    It only reads Agent 1 + Agent 2 outputs
    and synthesises them into a final report.

    Input:
      company        → full company name  e.g. 'Apple Inc'
      ticker         → stock symbol       e.g. 'AAPL'
      market_summary → output of Agent 1
      risk_summary   → output of Agent 2

    Output:
      Complete investment report as a string
    """
    from datetime import datetime
    from langchain_core.prompts import ChatPromptTemplate

    llm = get_groq_llm(temperature=0.3)

    prompt = ChatPromptTemplate.from_messages([
        ("system", REPORT_WRITER_PROMPT),
        ("human",  "{input}"),
    ])

    chain = prompt | llm

    result = chain.invoke({
        "input": (
            f"Write the investment report for:\n"
            f"Company : {company}\n"
            f"Ticker  : {ticker}\n"
            f"Date    : {datetime.now().strftime('%B %d, %Y')}\n\n"
            f"=== MARKET RESEARCH SUMMARY ===\n"
            f"{market_summary}\n\n"
            f"=== RISK AND COMPETITIVE ANALYSIS ===\n"
            f"{risk_summary}\n\n"
            f"Now write the complete structured report "
            f"following the exact format in your instructions."
        )
    })

    return result.content
