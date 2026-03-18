import os
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# ── Fix imports ───────────────────────────────
sys.path.append(str(Path(__file__).parent.parent))

# ── Load .env from ROOT folder ────────────────
load_dotenv(Path(__file__).parent.parent / ".env")

from agents.agents import (
    run_market_research_agent,
    run_risk_analysis_agent,
    run_report_writer_agent,
)
from chains.pdf_export import export_to_pdf, get_output_dir


# ─────────────────────────────────────────────────────────────────
# MAIN PIPELINE FUNCTION
# ─────────────────────────────────────────────────────────────────

def run_full_research(
    company:     str,
    ticker:      str,
    competitors: list,
) -> dict:
    """
    Runs the complete 3-agent research pipeline.

    Input:
      company     → full company name  e.g. 'Apple Inc'
      ticker      → stock symbol       e.g. 'AAPL'
      competitors → list of tickers    e.g. ['MSFT','GOOGL']

    Output:
      dictionary with keys:
        company        → company name
        ticker         → ticker symbol
        market_summary → Agent 1 output
        risk_summary   → Agent 2 output
        final_report   → Agent 3 output
        pdf_path       → path to saved PDF file
        timestamp      → when report was generated
        status         → 'success' or 'error'
    """

    result = {
        "company":        company,
        "ticker":         ticker.upper(),
        "market_summary": "",
        "risk_summary":   "",
        "final_report":   "",
        "pdf_path":       "",        # ← PDF only ✅
        "timestamp":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status":         "success",
    }

    try:
        # ── STEP 1: Market Research ───────────
        print(f"\n🔍 Step 1: Market Research Agent running...")
        print(f"   Researching: {company} ({ticker.upper()})")

        market_summary = run_market_research_agent(
            company=company,
            ticker=ticker,
        )
        result["market_summary"] = market_summary
        print(f"   ✅ Market Research complete!")

        # ── STEP 2: Risk Analysis ─────────────
        print(f"\n⚠️  Step 2: Risk Analysis Agent running...")
        print(f"   Comparing with: {', '.join(competitors)}")

        risk_summary = run_risk_analysis_agent(
            company=company,
            ticker=ticker,
            competitors=competitors,
        )
        result["risk_summary"] = risk_summary
        print(f"   ✅ Risk Analysis complete!")

        # ── STEP 3: Report Writer ─────────────
        print(f"\n✍️  Step 3: Report Writer Agent running...")

        final_report = run_report_writer_agent(
            company=company,
            ticker=ticker,
            market_summary=market_summary,
            risk_summary=risk_summary,
        )
        result["final_report"] = final_report
        print(f"   ✅ Report written!")

        # ── STEP 4: Save PDF only ─────────────
        print(f"\n💾 Step 4: Saving PDF...")

        paths = _save_report(
            report=final_report,
            ticker=ticker,
            company=company,
        )
        result["pdf_path"] = paths["pdf_path"]
        print(f"   ✅ PDF saved → {paths['pdf_path']}")

    except Exception as e:
        result["status"]       = "error"
        result["final_report"] = f"Error during research: {str(e)}"
        print(f"\n❌ Error: {str(e)}")

    return result


# ─────────────────────────────────────────────────────────────────
# Helper: Save PDF Only
# ─────────────────────────────────────────────────────────────────

def _save_report(
    report:  str,
    ticker:  str,
    company: str,
) -> dict:
    """
    Saves report as PDF only.
    Always saves to ROOT/output/ folder.
    No .md file — PDF only! ✅
    """

    # ── Call pdf_export → creates PDF ────────
    pdf_filepath = export_to_pdf(
        report_markdown=report,
        company=company,
        ticker=ticker,
        # no output_dir passed
        # pdf_export auto uses ROOT/output/
    )

    return {
        "pdf_path": pdf_filepath,
    }